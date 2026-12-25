-- Analytical layer. Every view is derived from the source tables.
-- A window total is NULL unless every day in the window was observed.

CREATE VIEW analytics.dim_date AS
SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER) AS date_key, d::DATE AS calendar_date,
       year(d)::INTEGER AS year, quarter(d)::INTEGER AS quarter, month(d)::INTEGER AS month_number,
       isodow(d)::INTEGER AS day_of_week, monthname(d) AS month_name, strftime(d, '%Y-%m') AS year_month,
       dayname(d) AS day_name, date_trunc('week', d)::DATE AS week_start_date, isodow(d) >= 6 AS is_weekend
FROM generate_series(DATE '2022-01-01', DATE '2028-12-31', INTERVAL 1 DAY) t(d);

CREATE VIEW analytics.pageviews_daily AS
SELECT d.date_key, p.observation_date, p.entity_id, p.article_id, p.wiki_project,
       split_part(p.wiki_project, '.', 1) AS language_edition, p.article_title, p.pageviews
FROM source.wikipedia_pageviews_daily p
JOIN analytics.dim_date d ON d.calendar_date = p.observation_date;

-- Incomplete weeks stay NULL.
CREATE VIEW analytics.pageviews_weekly AS
SELECT article_id, entity_id, wiki_project, date_trunc('week', observation_date)::DATE AS week_start_date,
       count(pageviews) AS observed_days, CASE WHEN count(pageviews) = 7 THEN sum(pageviews)::BIGINT END AS weekly_views
FROM analytics.pageviews_daily GROUP BY ALL;

CREATE VIEW analytics.peer_daily AS
SELECT p.*, r.premiere, r.finale, r.release_cadence,
       date_diff('day', r.premiere, p.observation_date) AS premiere_day,
       date_diff('day', r.finale, p.observation_date) AS finale_day
FROM analytics.pageviews_daily p JOIN source.release_dates r USING (article_id)
WHERE date_diff('day', r.premiere, p.observation_date) BETWEEN 0 AND 111
   OR date_diff('day', r.finale, p.observation_date) BETWEEN 0 AND 56;

-- Four 28-day blocks from each premiere (day 0) and two from the day after each finale.
CREATE VIEW analytics.peer_windows AS
WITH windows AS (
    SELECT * FROM (VALUES ('premiere',0,0,27), ('premiere',1,28,55), ('premiere',2,56,83), ('premiere',3,84,111),
                          ('finale',0,1,28), ('finale',1,29,56)) t(alignment, block, start_day, end_day)
), totals AS (
    SELECT r.entity_id, r.article_id, r.release_cadence, w.*, count(p.pageviews) AS observed_days,
           CASE WHEN count(p.pageviews) = 28 THEN sum(p.pageviews)::BIGINT END AS views
    FROM source.release_dates r CROSS JOIN windows w
    LEFT JOIN analytics.peer_daily p ON p.article_id = r.article_id
         AND (CASE WHEN w.alignment = 'premiere' THEN p.premiere_day ELSE p.finale_day END) BETWEEN w.start_day AND w.end_day
    GROUP BY ALL
)
SELECT *, 100.0 * views / nullif(max(CASE WHEN block = 0 THEN views END)
       OVER (PARTITION BY article_id, alignment), 0) AS index_vs_first_block
FROM totals;

CREATE VIEW analytics.series_headlines AS
WITH peak AS (
    SELECT observation_date, pageviews FROM analytics.peer_daily
    WHERE entity_id = 'TV001' AND premiere_day BETWEEN 0 AND 83
    ORDER BY pageviews DESC, observation_date LIMIT 1
), blocks AS (
    SELECT sum(views) FILTER (WHERE block < 3) AS first_84_days,
           100.0 * (max(views) FILTER (WHERE block = 1) / max(views) FILTER (WHERE block = 0) - 1) AS block_2_growth_percent
    FROM analytics.peer_windows WHERE entity_id = 'TV001' AND alignment = 'premiere'
)
SELECT b.first_84_days::BIGINT AS first_84_days, b.block_2_growth_percent, p.observation_date AS peak_utc_date,
       p.pageviews AS peak_views, date_diff('day', r.premiere, p.observation_date) AS premiere_to_peak_days,
       date_diff('day', r.finale, p.observation_date) AS finale_to_peak_days
FROM blocks b CROSS JOIN peak p CROSS JOIN source.release_dates r WHERE r.entity_id = 'TV001';

-- The 373 days on which both actor articles and the series article have data.
CREATE VIEW analytics.actor_daily AS
SELECT a.date_key, a.observation_date, a.entity_id, a.article_id, a.pageviews AS actor_views, s.pageviews AS series_views,
       a.pageviews::DOUBLE / nullif(s.pageviews, 0) AS same_day_actor_to_series_ratio
FROM analytics.pageviews_daily a
JOIN analytics.pageviews_daily s ON s.observation_date = a.observation_date AND s.article_id = 81495353
WHERE a.entity_id IN ('ACT001', 'ACT002') AND a.observation_date BETWEEN DATE '2025-12-08' AND DATE '2026-12-15';

-- Complete calendar months only.
CREATE VIEW analytics.actor_monthly AS
SELECT entity_id, date_trunc('month', observation_date)::DATE AS month_start, count(*) AS observed_days,
       sum(actor_views)::BIGINT AS actor_views, sum(series_views)::BIGINT AS series_views,
       sum(actor_views)::DOUBLE / sum(series_views) AS actor_to_series_ratio
FROM analytics.actor_daily GROUP BY ALL
HAVING count(*) = date_part('day', last_day(month_start));

-- The same dates are removed for both actors.
CREATE VIEW analytics.actor_sensitivity AS
WITH scenarios AS (
    SELECT * FROM (VALUES
        (0, 'None', NULL::DATE, NULL::DATE),
        (1, 'January 7–13', DATE '2026-01-07', DATE '2026-01-13'),
        (2, 'February 27–March 2', DATE '2026-02-27', DATE '2026-03-02'),
        (3, 'May 3–9', DATE '2026-05-03', DATE '2026-05-09')) t(scenario_order, dates_removed, start_date, end_date)
), single AS (
    SELECT s.scenario_order, s.dates_removed, a.entity_id, sum(a.actor_views)::BIGINT AS views
    FROM scenarios s JOIN analytics.actor_daily a
      ON s.start_date IS NULL OR a.observation_date NOT BETWEEN s.start_date AND s.end_date
    GROUP BY ALL
), combined AS (
    SELECT 4 AS scenario_order, 'All three' AS dates_removed, a.entity_id, sum(a.actor_views)::BIGINT AS views
    FROM analytics.actor_daily a
    WHERE NOT EXISTS (SELECT 1 FROM scenarios s WHERE a.observation_date BETWEEN s.start_date AND s.end_date)
    GROUP BY ALL
)
SELECT scenario_order, dates_removed,
       max(views) FILTER (WHERE entity_id = 'ACT001') AS hudson_williams,
       max(views) FILTER (WHERE entity_id = 'ACT002') AS connor_storrie
FROM (SELECT * FROM single UNION ALL SELECT * FROM combined) GROUP BY ALL;

-- Four days from one day before each event, compared with days five to two before it.
CREATE VIEW analytics.event_windows AS
SELECT e.event_id, e.event_date, e.event, e.event_type, p.entity_id,
       sum(p.pageviews) FILTER (WHERE date_diff('day', e.event_date, p.observation_date) BETWEEN -5 AND -2)::BIGINT AS baseline_views,
       sum(p.pageviews) FILTER (WHERE date_diff('day', e.event_date, p.observation_date) BETWEEN -1 AND 2)::BIGINT AS event_views,
       100.0 * (event_views::DOUBLE / baseline_views - 1) AS percent_change
FROM source.publicity_events e
JOIN analytics.pageviews_daily p ON p.article_id IN (81495353, 81745249, 81719589)
     AND date_diff('day', e.event_date, p.observation_date) BETWEEN -5 AND 2
GROUP BY ALL HAVING count(*) = 8;

CREATE VIEW analytics.song_windows AS
WITH windows AS (
    SELECT * FROM (VALUES ('comparison', DATE '2025-12-05', DATE '2025-12-08'),
                          ('event', DATE '2025-12-12', DATE '2025-12-15')) w(window_role, start_date, end_date)
), totals AS (
    SELECT w.*, count(p.pageviews) AS observed_days,
           CASE WHEN count(p.pageviews) = 4 THEN sum(p.pageviews)::BIGINT END AS views
    FROM windows w LEFT JOIN analytics.pageviews_daily p
         ON p.entity_id = 'MUSIC001' AND p.observation_date BETWEEN w.start_date AND w.end_date
    GROUP BY ALL
)
SELECT *, CASE WHEN window_role = 'event' THEN views::DOUBLE /
       nullif(max(views) FILTER (WHERE window_role = 'comparison') OVER (), 0) END AS event_to_comparison_multiplier
FROM totals;

CREATE VIEW analytics.european_release AS
WITH spans AS (
    SELECT * FROM (VALUES ('Feb 1–4', DATE '2026-02-01', DATE '2026-02-04'), ('Feb 5–8', DATE '2026-02-05', DATE '2026-02-08'),
                          ('Jan 29–Feb 1', DATE '2026-01-29', DATE '2026-02-01')) t(span, start_date, end_date)
), totals AS (
    SELECT p.language_edition, s.span, sum(p.pageviews)::BIGINT AS views
    FROM spans s JOIN analytics.pageviews_daily p ON p.entity_id = 'TV001' AND p.observation_date BETWEEN s.start_date AND s.end_date
    GROUP BY ALL HAVING count(*) = 4
)
SELECT language_edition, max(views) FILTER (WHERE span = 'Feb 1–4') AS feb_1_to_4,
       max(views) FILTER (WHERE span = 'Feb 5–8') AS feb_5_to_8,
       100.0 * (feb_5_to_8::DOUBLE / feb_1_to_4 - 1) AS percent_change,
       100.0 * (feb_5_to_8::DOUBLE / max(views) FILTER (WHERE span = 'Jan 29–Feb 1') - 1) AS percent_change_same_weekdays
FROM totals GROUP BY language_edition;
