"""Collect Wikipedia article views from the public Wikimedia Analytics API.

The published dataset was fixed on December 23, 2026. Running this creates a separate copy for comparison
and never overwrites data/season-1/source. Wikimedia asks callers to identify themselves:

    python -m heated_rivalry.collect_pageviews --contact "you@example.com" --output fresh_pageviews.csv
"""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from .paths import SOURCE

API = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"
RETRY = {429, 500, 502, 503, 504}


def request_url(project, title, start, end, granularity="daily"):
    return f"{API}/{project}/all-access/user/{quote(title, safe='')}/{granularity}/{start}/{end}"


def parse(payload, project, title):
    """Return (date, views) pairs after confirming the response describes the requested article."""
    rows = []
    for item in payload["items"]:
        if (item["project"], item["article"], item["access"], item["agent"]) != (project, title, "all-access", "user"):
            raise ValueError(f"Unexpected article in response: {item['project']} {item['article']}")
        rows.append((datetime.strptime(item["timestamp"][:8], "%Y%m%d").date().isoformat(), item["views"]))
    if len({day for day, _ in rows}) != len(rows):
        raise ValueError(f"Duplicate dates returned for {title}")
    return sorted(rows)


def fetch(url, contact, attempts=3, delay=2):
    """Request one address at a time, with a pause between calls and a limited number of retries."""
    request = Request(url, headers={"User-Agent": f"heated-rivalry-research/1.0 ({contact})", "Accept": "application/json"})
    for attempt in range(1, attempts + 1):
        wait = delay * 2 ** (attempt - 1)
        try:
            with urlopen(request, timeout=35) as response:
                payload = json.load(response)
            sleep(delay)
            return payload
        except HTTPError as error:
            if error.code not in RETRY or attempt == attempts:
                raise
            header = error.headers.get("Retry-After", "")
            wait = int(header) if header.isdecimal() else wait
        except URLError:
            if attempt == attempts:
                raise
        sleep(min(wait, 60))


def requests():
    """One daily request per article, covering exactly the dates in the published dataset."""
    spans = {}
    with (SOURCE / "wikipedia_pageviews_daily.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            key = (row["entity_id"], row["article_id"], row["wiki_project"], row["article_title"])
            first, last = spans.get(key, (row["observation_date"],) * 2)
            spans[key] = (min(first, row["observation_date"]), max(last, row["observation_date"]))
    return spans


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--contact", required=True, help="An email address or web page that identifies you")
    parser.add_argument("--output", type=Path, default=Path("fresh_pageviews.csv"))
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(SOURCE):
        parser.error("Choose an output outside the published source folder")
    with args.output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["observation_date", "entity_id", "article_id", "wiki_project", "article_title", "pageviews"])
        for (entity, article_id, project, title), (first, last) in requests().items():
            payload = fetch(request_url(project, title, first.replace("-", ""), last.replace("-", "")), args.contact)
            rows = parse(payload, project, title)
            writer.writerows((day, entity, article_id, project, title, views) for day, views in rows)
            print(f"{project} {title}: {len(rows)} days")


if __name__ == "__main__":
    main()
