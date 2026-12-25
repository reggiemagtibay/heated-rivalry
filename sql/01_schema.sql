-- Source layer. One table per published CSV in data/season-1/source.
CREATE SCHEMA IF NOT EXISTS source;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE source.entities (
    entity_id VARCHAR PRIMARY KEY, entity_name VARCHAR NOT NULL, entity_type VARCHAR NOT NULL
);
CREATE TABLE source.articles (
    article_id BIGINT PRIMARY KEY, entity_id VARCHAR NOT NULL REFERENCES source.entities(entity_id),
    wiki_project VARCHAR NOT NULL, article_title VARCHAR NOT NULL,
    valid_from DATE NOT NULL, valid_to DATE
);
CREATE TABLE source.release_dates (
    entity_id VARCHAR PRIMARY KEY REFERENCES source.entities(entity_id), series VARCHAR NOT NULL,
    article_id BIGINT NOT NULL REFERENCES source.articles(article_id),
    premiere DATE NOT NULL, finale DATE NOT NULL CHECK (finale >= premiere), release_cadence VARCHAR NOT NULL
);
CREATE TABLE source.episodes (
    entity_id VARCHAR NOT NULL REFERENCES source.entities(entity_id), episode_id BIGINT PRIMARY KEY,
    episode_number INTEGER NOT NULL, air_date DATE NOT NULL, source_url VARCHAR NOT NULL
);
CREATE TABLE source.wikipedia_pageviews_daily (
    observation_date DATE NOT NULL, entity_id VARCHAR NOT NULL REFERENCES source.entities(entity_id),
    article_id BIGINT NOT NULL REFERENCES source.articles(article_id), wiki_project VARCHAR NOT NULL,
    article_title VARCHAR NOT NULL, pageviews BIGINT NOT NULL CHECK (pageviews >= 0),
    PRIMARY KEY (article_id, observation_date)
);
CREATE TABLE source.wikipedia_pageviews_monthly (
    month_start DATE NOT NULL, entity_id VARCHAR NOT NULL REFERENCES source.entities(entity_id),
    article_id BIGINT NOT NULL REFERENCES source.articles(article_id), pageviews BIGINT NOT NULL CHECK (pageviews >= 0),
    PRIMARY KEY (article_id, month_start)
);
-- Scores share a scale only inside one query_group.
CREATE TABLE source.google_trends_daily (
    query_group VARCHAR NOT NULL, entity_id VARCHAR NOT NULL REFERENCES source.entities(entity_id),
    topic_label VARCHAR NOT NULL, topic_id VARCHAR NOT NULL, observation_date DATE NOT NULL,
    reported_value_raw VARCHAR, interest_index INTEGER CHECK (interest_index BETWEEN 0 AND 100),
    value_status VARCHAR NOT NULL, PRIMARY KEY (query_group, topic_id, observation_date)
);
CREATE TABLE source.google_trends_regions (
    query_group VARCHAR NOT NULL, entity_id VARCHAR NOT NULL REFERENCES source.entities(entity_id),
    topic_label VARCHAR NOT NULL, topic_id VARCHAR NOT NULL, region_label VARCHAR NOT NULL,
    interest_index INTEGER CHECK (interest_index BETWEEN 0 AND 100), value_status VARCHAR NOT NULL,
    PRIMARY KEY (query_group, topic_id, region_label)
);
CREATE TABLE source.reported_statistics (
    statistic_id VARCHAR PRIMARY KEY, domain VARCHAR NOT NULL, entity_id VARCHAR REFERENCES source.entities(entity_id),
    subject VARCHAR NOT NULL, metric VARCHAR NOT NULL, value DOUBLE NOT NULL, unit VARCHAR NOT NULL,
    qualifier VARCHAR NOT NULL, reported_period VARCHAR NOT NULL, coverage VARCHAR NOT NULL,
    provider VARCHAR NOT NULL, report_reference INTEGER, source_url VARCHAR NOT NULL, limitation VARCHAR
);
CREATE TABLE source.publicity_events (
    event_id VARCHAR PRIMARY KEY, event_date DATE NOT NULL, subject VARCHAR NOT NULL, event VARCHAR NOT NULL,
    event_type VARCHAR NOT NULL, report_reference INTEGER, source_url VARCHAR NOT NULL
);
