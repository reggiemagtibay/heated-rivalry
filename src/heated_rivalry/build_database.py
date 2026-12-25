"""Build the DuckDB database from the source CSV files and export the analytical tables."""
import argparse
from contextlib import closing
from pathlib import Path

import duckdb

from .paths import ANALYTICAL, DATABASE, SOURCE, SQL

# Order matters: parents load before the tables that reference them.
SOURCE_TABLES = ("entities", "articles", "release_dates", "episodes", "wikipedia_pageviews_daily",
                 "wikipedia_pageviews_monthly", "google_trends_daily", "google_trends_regions",
                 "reported_statistics", "publicity_events")
VIEWS = ("dim_date", "pageviews_daily", "pageviews_weekly", "peer_daily", "peer_windows", "series_headlines",
         "actor_daily", "actor_monthly", "actor_sensitivity", "event_windows", "song_windows", "european_release")


def load(connection, source=SOURCE):
    """Create the schema, load every CSV with typed columns, then create the views."""
    connection.execute((SQL / "01_schema.sql").read_text(encoding="utf-8"))
    for table in SOURCE_TABLES:
        connection.execute(f"COPY source.{table} FROM '{(source / f'{table}.csv').as_posix()}' (HEADER, DELIMITER ',')")
    connection.execute((SQL / "02_views.sql").read_text(encoding="utf-8"))


def failed_checks(connection):
    """Return the name and count of every data quality check that found a problem."""
    rows = connection.execute((SQL / "03_checks.sql").read_text(encoding="utf-8")).fetchall()
    return [(name, problems) for name, problems in rows if problems]


def export_views(connection, output=ANALYTICAL):
    output.mkdir(parents=True, exist_ok=True)
    counts = {}
    for view in VIEWS:
        target = (output / f"{view}.csv").as_posix()
        connection.execute(f"COPY (SELECT * FROM analytics.{view} ORDER BY ALL) TO '{target}' (HEADER, DELIMITER ',')")
        counts[view] = connection.execute(f"SELECT count(*) FROM analytics.{view}").fetchone()[0]
    return counts


def build(database=DATABASE, output=ANALYTICAL):
    """Rebuild from scratch. The old database is replaced only after the new one passes its checks."""
    database.parent.mkdir(parents=True, exist_ok=True)
    temporary = database.with_suffix(".building")
    temporary.unlink(missing_ok=True)
    with closing(duckdb.connect(str(temporary))) as connection:
        load(connection)
        problems = failed_checks(connection)
        if problems:
            raise ValueError(f"Data quality checks failed: {problems}")
        counts = export_views(connection, output)
        connection.execute("CHECKPOINT")
    temporary.replace(database)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DATABASE)
    parser.add_argument("--output", type=Path, default=ANALYTICAL)
    args = parser.parse_args()
    for view, rows in build(args.database, args.output).items():
        print(f"{view:<20}{rows:>7,} rows")


if __name__ == "__main__":
    main()
