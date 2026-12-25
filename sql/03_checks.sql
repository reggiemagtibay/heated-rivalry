-- Each query returns the number of problems. Every result should be zero.
SELECT 'duplicate article days' AS check_name, count(*) AS problems FROM (
    SELECT article_id, observation_date FROM source.wikipedia_pageviews_daily GROUP BY ALL HAVING count(*) > 1)
UNION ALL SELECT 'missing days inside an article series', count(*) FROM (
    SELECT article_id FROM source.wikipedia_pageviews_daily GROUP BY article_id
    HAVING count(*) <> date_diff('day', min(observation_date), max(observation_date)) + 1)
UNION ALL SELECT 'views outside the article''s valid dates', count(*) FROM source.wikipedia_pageviews_daily p
    JOIN source.articles a USING (article_id)
    WHERE p.observation_date < a.valid_from OR p.observation_date > coalesce(a.valid_to, p.observation_date)
UNION ALL SELECT 'incomplete 28-day blocks', count(*) FROM analytics.peer_windows WHERE observed_days <> 28
UNION ALL SELECT 'actor days without a series match', count(*) FROM (
    SELECT entity_id FROM analytics.actor_daily GROUP BY entity_id HAVING count(*) <> 373)
UNION ALL SELECT 'search groups that do not peak at 100', count(*) FROM (
    SELECT query_group FROM source.google_trends_daily GROUP BY query_group HAVING max(interest_index) <> 100)
UNION ALL SELECT 'missing search scores stored as zero', count(*) FROM source.google_trends_regions
    WHERE value_status = 'no_score' AND interest_index IS NOT NULL
UNION ALL SELECT 'reported statistics without a source', count(*) FROM source.reported_statistics
    WHERE source_url NOT LIKE 'https://%';
