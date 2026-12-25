"""Check the figures printed in the report against a fresh calculation from the source data."""
import duckdb
import pytest

from heated_rivalry import analyze, build_database

WILLIAMS, STORRIE, SERIES = "Hudson Williams", "Connor Storrie", "Heated Rivalry"


@pytest.fixture(scope="module")
def results():
    return analyze.analyze()


@pytest.fixture(scope="module")
def database():
    connection = duckdb.connect()
    build_database.load(connection)
    yield connection
    connection.close()


def test_data_quality_checks_pass(database):
    assert build_database.failed_checks(database) == []


def test_attention(results):
    a = results["attention"]
    assert a["weekly_article_views"] == {"premiere": 617_935, "finale": 792_421, "following": 608_996}
    assert round(a["premiere_to_finale_week_change_pct"], 1) == 28.2
    assert (a["first_84_days"], a["day_85_to_december_15_2026"]) == (6_524_373, 2_423_091)
    assert a["article_peak"] == {"date": "2026-01-12", "views": 167_226}
    assert a["search_peak"] == {"date": "2025-12-26", "score": 100}
    assert (a["search_score_on_article_peak"], a["days_between_peaks"]) == (49, 17)


@pytest.mark.parametrize("series, index, after_finale", [
    ("Heated Rivalry", [100, 122.6, 54.7, 32.1], 44.3), ("Fellow Travelers", [100, 99.2, 69.5, 30.9], 50.1),
    ("Off Campus", [100, 38.9, 14.4, 10.0], 37.5), ("Heartstopper", [100, 27.5, 13.4, 8.3], 26.5)])
def test_staying_power(results, series, index, after_finale):
    row = next(r for r in results["staying_power"]["series"] if r["series"] == series)
    assert [round(v, 1) for v in row["index_by_28_day_block"]] == index
    assert round(row["after_finale_weeks_5_to_8_as_pct_of_1_to_4"], 1) == after_finale


def test_staying_power_without_the_march_spike(results):
    check = results["staying_power"]["heated_rivalry_block_4_without_march_1"]
    assert (check["days"], check["views"], round(check["pct_of_first_block"], 1)) == (27, 663_417, 28.2)


def test_two_leads(results):
    leads = results["two_leads"]
    assert leads["days_compared"] == 373
    assert leads["summary"][WILLIAMS] == {"total_views": 5_563_667, "median_day": 5881, "days_ahead_of_other_lead": 213,
        "days_ahead_of_series": 67, "busiest_day": "2026-01-12", "busiest_day_views": 166_776}
    assert leads["summary"][STORRIE] == {"total_views": 5_673_481, "median_day": 5611, "days_ahead_of_other_lead": 160,
        "days_ahead_of_series": 43, "busiest_day": "2026-03-01", "busiest_day_views": 258_578}
    assert {k: tuple(v.values()) for k, v in leads["total_views_by_dates_removed"].items()} == {
        "None": (5_563_667, 5_673_481), "January 7–13": (4_864_646, 5_118_081), "February 27–March 2": (5_399_504, 5_226_196),
        "May 3–9": (5_443_092, 5_461_863), "All three": (4_579_908, 4_459_178)}
    assert [round(v, 1) for v in leads["january_7_to_13_change_in_daily_average_pct"].values()] == [118.9, 74.6, 42.8]


@pytest.mark.parametrize("date, expected", [
    ("2026-01-11", 46.3), ("2026-01-25", -2.0), ("2026-02-28", 77.2), ("2026-05-04", 72.7), ("2026-09-30", -7.1),
    ("2026-01-07", 8.7), ("2026-01-12", 35.5), ("2026-01-16", -25.0), ("2026-05-02", 5.8), ("2026-07-08", 8.0),
    ("2026-09-06", -7.0), ("2026-10-07", -3.3), ("2026-05-31", 51.8)])
def test_series_traffic_around_events(results, date, expected):
    row = next(r for r in results["publicity"] if r["date"] == date)
    assert round(row["change_pct"][SERIES], 1) == expected


def test_kate_spade_summit_by_person(results):
    row = next(r for r in results["publicity"] if r["date"] == "2026-09-30")
    assert [round(row["change_pct"][n], 1) for n in (WILLIAMS, STORRIE)] == [64.3, -2.6]


def test_international(results):
    data = results["international"]
    assert (data["places"], data["places_scored"], len(data["highest_scores"])) == (250, 66, 13)
    assert data["highest_scores"]["Georgia"] == 100
    assert {k: (v["feb_1_to_4"], v["feb_5_to_8"], round(v["change_pct"], 1), round(v["change_same_weekdays_pct"], 1))
            for k, v in data["european_release"].items()} == {
        "de": (12_145, 27_779, 128.7, 107.5), "fr": (10_021, 19_200, 91.6, 68.5), "en": (186_029, 170_884, -8.1, -26.3)}


def test_featured_song(results):
    assert results["featured_song"] == {"december_5_to_8": 3_002, "december_12_to_15": 18_673,
        "typical_day_before_premiere": 618, "typical_day_january_to_june": 939}


def test_sql_and_python_agree(database, results):
    leads = results["two_leads"]
    sql = {name: {WILLIAMS: w, STORRIE: s} for name, w, s in database.execute(
        "SELECT dates_removed, hudson_williams, connor_storrie FROM analytics.actor_sensitivity").fetchall()}
    assert sql == leads["total_views_by_dates_removed"]
    for name, index in database.execute("""SELECT e.entity_name, list(w.index_vs_first_block ORDER BY w.block)
            FROM analytics.peer_windows w JOIN source.entities e USING (entity_id)
            WHERE alignment = 'premiere' GROUP BY 1""").fetchall():
        row = next(r for r in results["staying_power"]["series"] if r["series"] == name)
        assert index == pytest.approx(row["index_by_28_day_block"])
    for event_id, change in database.execute(
            "SELECT event_id, percent_change FROM analytics.event_windows WHERE entity_id = 'TV001'").fetchall():
        row = next(r for r in results["publicity"] if r["event_id"] == event_id)
        assert change == pytest.approx(row["change_pct"][SERIES])


def test_reported_statistics_match_the_report(database):
    values = dict(database.execute("SELECT metric || ' | ' || subject || ' | ' || reported_period, value FROM source.reported_statistics").fetchall())
    assert 266_693 in values.values() and 41_000 in values.values() and 28_000 in values.values()
    assert database.execute("SELECT count(*) FROM source.reported_statistics").fetchone() == (25,)
