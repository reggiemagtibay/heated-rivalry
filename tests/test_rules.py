"""Check the measurement rules on small made-up inputs."""
import duckdb
import pandas as pd
import pytest

from heated_rivalry import analyze, build_database, collect_pageviews


def line(values):
    return pd.Series(values, index=pd.date_range("2026-01-01", periods=len(values)))


def test_a_missing_day_blanks_the_total():
    assert analyze.total(line([5, 0, 7]), "2026-01-01", "2026-01-03") == 12
    assert analyze.total(line([5, 0, 7]), "2026-01-01", "2026-01-04") is None


def test_change_needs_a_baseline():
    assert analyze.change(150, 100) == pytest.approx(50)
    assert analyze.change(150, 0) is None and analyze.change(None, 100) is None


def test_sql_window_is_blank_when_a_day_is_missing():
    with duckdb.connect() as connection:
        build_database.load(connection)
        connection.execute("DELETE FROM source.wikipedia_pageviews_daily WHERE article_id = 81495353 AND observation_date = '2025-12-01'")
        views = connection.execute("SELECT views FROM analytics.peer_windows WHERE entity_id = 'TV001' AND alignment = 'premiere' AND block = 0").fetchone()
        assert views == (None,)
        assert ("missing days inside an article series", 1) in build_database.failed_checks(connection)


def test_request_address_escapes_the_title():
    url = collect_pageviews.request_url("en.wikipedia", "Heated_Rivalry_(novel)", "20260101", "20260831", "monthly")
    assert url.endswith("/en.wikipedia/all-access/user/Heated_Rivalry_%28novel%29/monthly/20260101/20260831")


def test_parse_rejects_the_wrong_article():
    item = {"project": "en.wikipedia", "article": "Off_Campus", "access": "all-access", "agent": "user",
            "timestamp": "2026051300", "views": 10}
    assert collect_pageviews.parse({"items": [item]}, "en.wikipedia", "Off_Campus") == [("2026-05-13", 10)]
    with pytest.raises(ValueError):
        collect_pageviews.parse({"items": [item]}, "en.wikipedia", "Heated_Rivalry")
