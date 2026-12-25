"""Calculate the report's Wikipedia and Google Trends findings with pandas.

This is a second, independent route to the numbers in sql/02_views.sql. The tests compare the two.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

from .paths import RESULTS, SOURCE

PREMIERE, FINALE = pd.Timestamp("2025-11-28"), pd.Timestamp("2025-12-26")
START, END = pd.Timestamp("2025-12-08"), pd.Timestamp("2026-12-15")
SERIES, ACTORS = "Heated Rivalry", ["Hudson Williams", "Connor Storrie"]
EXCLUSIONS = {
    "January 7–13": ("2026-01-07", "2026-01-13"),
    "February 27–March 2": ("2026-02-27", "2026-03-02"),
    "May 3–9": ("2026-05-03", "2026-05-09"),
}


def read(name, date_column=None, source=SOURCE):
    frame = pd.read_csv(source / f"{name}.csv", parse_dates=[date_column] if date_column else None)
    return frame


def total(series, start, end):
    """Sum an inclusive window, or return None if any day is missing. A gap is never treated as zero."""
    window = series.reindex(pd.date_range(start, end))
    return None if window.isna().any() else int(window.sum())


def change(value, baseline):
    return None if value is None or not baseline else 100 * (value / baseline - 1)


def article_series(daily):
    """One column of daily views per English article, plus the series article in three languages."""
    names = read("entities").set_index("entity_id").entity_name
    english = daily[daily.wiki_project.eq("en.wikipedia")]
    wide = english.pivot(index="observation_date", columns="entity_id", values="pageviews").rename(columns=names)
    editions = (daily[daily.entity_id.eq("TV001")].assign(edition=lambda d: d.wiki_project.str[:2])
                .pivot(index="observation_date", columns="edition", values="pageviews"))
    return wide, editions


def attention(wide, trends):
    article = wide[SERIES].dropna()
    weeks = {label: total(article, start, pd.Timestamp(start) + pd.Timedelta(days=6)) for label, start in
             [("premiere", "2025-11-28"), ("finale", "2025-12-26"), ("following", "2026-01-02")]}
    search = trends[trends.query_group.eq("T1")].set_index("observation_date").interest_index
    peak, search_peak = article.loc[PREMIERE:END].idxmax(), search.idxmax()
    return {
        "weekly_article_views": weeks,
        "premiere_to_finale_week_change_pct": change(weeks["finale"], weeks["premiere"]),
        "first_84_days": total(article, PREMIERE, PREMIERE + pd.Timedelta(days=83)),
        "day_85_to_december_15_2026": total(article, PREMIERE + pd.Timedelta(days=84), END),
        "article_peak": {"date": str(peak.date()), "views": int(article[peak])},
        "search_peak": {"date": str(search_peak.date()), "score": int(search[search_peak])},
        "search_score_on_article_peak": int(search[peak]),
        "days_between_peaks": int((peak - search_peak).days),
    }


def staying_power(wide):
    rows = []
    for item in read("release_dates", "premiere").itertuples():
        line, finale = wide[item.series].dropna(), pd.Timestamp(item.finale)
        blocks = [total(line, item.premiere + pd.Timedelta(days=d), item.premiere + pd.Timedelta(days=d + 27))
                  for d in (0, 28, 56, 84)]
        after = [total(line, finale + pd.Timedelta(days=d), finale + pd.Timedelta(days=d + 27)) for d in (1, 29)]
        rows.append({"series": item.series, "release": item.release_cadence, "views_by_28_day_block": blocks,
                     "index_by_28_day_block": [100 * b / blocks[0] for b in blocks],
                     "after_finale_weeks_5_to_8_as_pct_of_1_to_4": 100 * after[1] / after[0]})
    line = wide[SERIES].drop(pd.Timestamp("2026-03-01"))
    fourth = line.loc[PREMIERE + pd.Timedelta(days=84):PREMIERE + pd.Timedelta(days=111)]
    first = total(wide[SERIES], PREMIERE, PREMIERE + pd.Timedelta(days=27))
    return {"series": rows, "heated_rivalry_block_4_without_march_1": {
        "days": len(fourth), "views": int(fourth.sum()), "pct_of_first_block": 100 * fourth.sum() / first}}


def two_leads(wide):
    common = wide.loc[START:END, [*ACTORS, SERIES]].dropna()
    summary = {}
    for actor, other in (ACTORS, ACTORS[::-1]):
        views = common[actor]
        summary[actor] = {"total_views": int(views.sum()), "median_day": float(views.median()),
                          "days_ahead_of_other_lead": int(views.gt(common[other]).sum()),
                          "days_ahead_of_series": int(views.gt(common[SERIES]).sum()),
                          "busiest_day": str(views.idxmax().date()), "busiest_day_views": int(views.max())}
    removed = {name: common.index.isin(pd.date_range(*bounds)) for name, bounds in EXCLUSIONS.items()}
    scenarios = {"None": common.index.isin([]), **removed, "All three": sum(removed.values()).astype(bool)}
    monthly = common.groupby(common.index.to_period("M")).agg(["sum", "size"])
    ratios = {str(m): {a: monthly.loc[m, (a, "sum")] / monthly.loc[m, (SERIES, "sum")] for a in ACTORS}
              for m in monthly.index if monthly.loc[m, (SERIES, "size")] == m.days_in_month}
    january = {}
    for name in common:
        before, during = total(common[name], "2026-01-03", "2026-01-06"), total(common[name], "2026-01-07", "2026-01-13")
        january[name] = change(during / 7, before / 4)
    return {"days_compared": len(common), "summary": summary,
            "total_views_by_dates_removed": {k: {a: int(common.loc[~mask, a].sum()) for a in ACTORS} for k, mask in scenarios.items()},
            "monthly_actor_to_series_ratio": ratios, "january_7_to_13_change_in_daily_average_pct": january}


def publicity(wide):
    rows = []
    for event in read("publicity_events", "event_date").itertuples():
        day, result = event.event_date, {}
        for name in (*ACTORS, SERIES):
            before = total(wide[name], day - pd.Timedelta(days=5), day - pd.Timedelta(days=2))
            around = total(wide[name], day - pd.Timedelta(days=1), day + pd.Timedelta(days=2))
            result[name] = change(around, before)
        rows.append({"event_id": event.event_id, "date": str(day.date()), "event": event.event, "change_pct": result})
    return rows


def international(editions):
    regions = read("google_trends_regions")
    scored = regions.dropna(subset="interest_index").sort_values(["interest_index", "region_label"], ascending=[False, True])
    cutoff = scored.interest_index.iloc[9]
    release = {}
    for edition in ("de", "fr", "en"):
        week = total(editions[edition], "2026-02-05", "2026-02-08")
        release[edition] = {"feb_1_to_4": total(editions[edition], "2026-02-01", "2026-02-04"), "feb_5_to_8": week,
                            "change_pct": change(week, total(editions[edition], "2026-02-01", "2026-02-04")),
                            "change_same_weekdays_pct": change(week, total(editions[edition], "2026-01-29", "2026-02-01"))}
    return {"places": len(regions), "places_scored": len(scored),
            "highest_scores": {r.region_label: int(r.interest_index) for r in scored[scored.interest_index.ge(cutoff)].itertuples()},
            "european_release": release}


def song(wide):
    views = wide["All the Things She Said"].dropna()
    return {"december_5_to_8": total(views, "2025-12-05", "2025-12-08"), "december_12_to_15": total(views, "2025-12-12", "2025-12-15"),
            "typical_day_before_premiere": float(views.loc[:PREMIERE - pd.Timedelta(days=1)].median()),
            "typical_day_january_to_june": float(views.loc["2026-01-01":"2026-06-30"].median())}


def analyze():
    wide, editions = article_series(read("wikipedia_pageviews_daily", "observation_date"))
    trends = read("google_trends_daily", "observation_date")
    return {"attention": attention(wide, trends), "staying_power": staying_power(wide), "two_leads": two_leads(wide),
            "publicity": publicity(wide), "international": international(editions), "featured_song": song(wide)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    args.output.write_text(json.dumps(analyze(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output.name}")


if __name__ == "__main__":
    main()
