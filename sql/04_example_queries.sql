-- Queries behind the main findings. Run against data/season-1/heated_rivalry.duckdb.

-- 1. Article traffic in the premiere, finale and following weeks
SELECT week, sum(pageviews) AS article_views
FROM analytics.pageviews_daily
JOIN (VALUES ('Premiere', DATE '2025-11-28'), ('Finale', DATE '2025-12-26'), ('Following', DATE '2026-01-02')) w(week, start_date)
  ON observation_date BETWEEN start_date AND start_date + 6
WHERE article_id = 81495353
GROUP BY week, start_date ORDER BY start_date;

-- 2. The gap between the search peak and the reading peak
WITH search AS (SELECT observation_date FROM source.google_trends_daily WHERE query_group = 'T1' ORDER BY interest_index DESC LIMIT 1)
SELECT s.observation_date AS search_peak, h.peak_utc_date AS reading_peak,
       date_diff('day', s.observation_date, h.peak_utc_date) AS days_between
FROM search s CROSS JOIN analytics.series_headlines h;

-- 3. Staying power: each 28-day block against the series' own first block
SELECT e.entity_name, w.release_cadence, w.start_day + 1 AS from_day, w.end_day + 1 AS to_day, round(w.index_vs_first_block, 1) AS index
FROM analytics.peer_windows w JOIN source.entities e USING (entity_id)
WHERE w.alignment = 'premiere' ORDER BY e.entity_name, from_day;

-- 4. How the ranking of the two leads changes with the dates removed
SELECT dates_removed, hudson_williams, connor_storrie,
       CASE WHEN hudson_williams > connor_storrie THEN 'Williams' ELSE 'Storrie' END AS leads
FROM analytics.actor_sensitivity ORDER BY scenario_order;

-- 5. Seven-day rolling average and the day-on-day rank of each article's traffic
SELECT observation_date, pageviews,
       round(avg(pageviews) OVER (ORDER BY observation_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)) AS seven_day_average,
       rank() OVER (ORDER BY pageviews DESC) AS busiest_day_rank
FROM analytics.pageviews_daily WHERE article_id = 81495353
ORDER BY observation_date;

-- 6. Series traffic around publicity events
SELECT event_date, event, event_type, round(percent_change, 1) AS percent_change
FROM analytics.event_windows WHERE entity_id = 'TV001' ORDER BY event_date;
