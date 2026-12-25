# Data dictionary

The source layer holds the inputs. The analytical layer is calculated from it by [`sql/02_views.sql`](../sql/02_views.sql). The same tables are in the CSV files, the Excel workbook and the DuckDB database. The same descriptions are available as [`data_dictionary.csv`](../data/season-1/data_dictionary.csv).

## Source layer

### `entities`

People, series and works in the study.

| Column | Type | Description |
| --- | --- | --- |
| `entity_id` | text | Identifier used across all tables |
| `entity_name` | text | Name |
| `entity_type` | text | actor, author, novel, series or song |

### `articles`

Wikipedia articles and the dates for which each title is valid.

| Column | Type | Description |
| --- | --- | --- |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `entity_id` | text | Identifier in entities |
| `wiki_project` | text | Wikipedia edition, for example en.wikipedia |
| `article_title` | text | Exact article title used in the request |
| `valid_from` | date | First day used |
| `valid_to` | date | Last day used. Blank if open-ended |

### `release_dates`

Premiere and finale dates for the four series.

| Column | Type | Description |
| --- | --- | --- |
| `entity_id` | text | Identifier in entities |
| `series` | text | Series title |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `premiere` | date | First release date |
| `finale` | date | Last release date of the season |
| `release_cadence` | text | How episodes were released. “batch” means all at once |

### `episodes`

Heated Rivalry season one episodes, from TVmaze.

| Column | Type | Description |
| --- | --- | --- |
| `entity_id` | text | Identifier in entities |
| `episode_id` | integer | TVmaze episode ID |
| `episode_number` | integer | Number within the season |
| `air_date` | date | First release date |
| `source_url` | text | Address of the source |

### `wikipedia_pageviews_daily`

Daily views of nine articles. All access types, identified automated traffic excluded.

| Column | Type | Description |
| --- | --- | --- |
| `observation_date` | date | Day in Coordinated Universal Time (UTC) |
| `entity_id` | text | Identifier in entities |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `wiki_project` | text | Wikipedia edition, for example en.wikipedia |
| `article_title` | text | Exact article title used in the request |
| `pageviews` | integer | Requests to open the article. Not people |

### `wikipedia_pageviews_monthly`

Monthly views of the author and novel articles, January to August 2026.

| Column | Type | Description |
| --- | --- | --- |
| `month_start` | date | First day of the month |
| `entity_id` | text | Identifier in entities |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `pageviews` | integer | Requests to open the article. Not people |

### `google_trends_daily`

Daily worldwide search interest, Web Search, Arts & Entertainment category.

| Column | Type | Description |
| --- | --- | --- |
| `query_group` | text | Google Trends query. Scores can be compared only inside one group |
| `entity_id` | text | Identifier in entities |
| `topic_label` | text | Google Trends topic |
| `topic_id` | text | Google topic identifier |
| `observation_date` | date | Day reported by Google |
| `reported_value_raw` | text | Value exactly as exported |
| `interest_index` | integer | Relative interest from 0 to 100. Blank if Google suppressed it |
| `value_status` | text | Positive, reported zero or suppressed |

### `google_trends_regions`

Search interest by place, October 1, 2025 to March 31, 2026.

| Column | Type | Description |
| --- | --- | --- |
| `query_group` | text | Google Trends query. Scores can be compared only inside one group |
| `entity_id` | text | Identifier in entities |
| `topic_label` | text | Google Trends topic |
| `topic_id` | text | Google topic identifier |
| `region_label` | text | Place name used by Google. Georgia is the country |
| `interest_index` | integer | Share of local searches, scaled to 100. Blank means no score, not zero |
| `value_status` | text | scored or no_score |

### `reported_statistics`

Individual figures published by other organizations and cited in the report.

| Column | Type | Description |
| --- | --- | --- |
| `statistic_id` | text | Identifier |
| `domain` | text | Market or topic |
| `entity_id` | text | Identifier in entities |
| `subject` | text | What the figure describes |
| `metric` | text | What was measured |
| `value` | decimal | Published value |
| `unit` | text | Unit |
| `qualifier` | text | How exact the source says it is |
| `reported_period` | text | Period covered |
| `coverage` | text | Market or population covered |
| `provider` | text | Organization that produced or reported the figure |
| `report_reference` | integer | Number in the report’s source list. Blank if the source is not in the report |
| `source_url` | text | Address of the source |
| `limitation` | text | What to keep in mind |

### `publicity_events`

Dated appearances, announcements and news. Chosen in hindsight.

| Column | Type | Description |
| --- | --- | --- |
| `event_id` | text | Identifier |
| `event_date` | date | Local date of the event |
| `subject` | text | Who or what it concerned |
| `event` | text | Short description |
| `event_type` | text | Classification used in the analysis |
| `report_reference` | integer | Number in the report’s source list. Blank if the source is not in the report |
| `source_url` | text | Address of the source |

## Analytical layer

### `dim_date`

Calendar for Power BI and joins.

| Column | Type | Description |
| --- | --- | --- |
| `date_key` | integer | Date as YYYYMMDD |
| `calendar_date` | date | Date |
| `year` | integer | Year |
| `quarter` | integer | Quarter |
| `month_number` | integer | Month, 1 to 12 |
| `day_of_week` | integer | 1 is Monday |
| `month_name` | text | Month name |
| `year_month` | text | Year and month |
| `day_name` | text | Day name |
| `week_start_date` | date | Monday of the week |
| `is_weekend` | boolean | Saturday or Sunday |

### `pageviews_daily`

Daily views with date key and language.

| Column | Type | Description |
| --- | --- | --- |
| `date_key` | integer | Date as YYYYMMDD |
| `observation_date` | date | Day in Coordinated Universal Time (UTC) |
| `entity_id` | text | Identifier in entities |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `wiki_project` | text | Wikipedia edition, for example en.wikipedia |
| `language_edition` | text | Language code. Shows the language read, not the reader’s location |
| `article_title` | text | Exact article title used in the request |
| `pageviews` | integer | Requests to open the article. Not people |

### `pageviews_weekly`

Weekly views, Monday to Sunday.

| Column | Type | Description |
| --- | --- | --- |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `entity_id` | text | Identifier in entities |
| `wiki_project` | text | Wikipedia edition, for example en.wikipedia |
| `week_start_date` | date | Monday of the week |
| `observed_days` | integer | Days with data |
| `weekly_views` | integer | Total. Blank unless all seven days were observed |

### `peer_daily`

Daily views of the four series, aligned to premiere and finale.

| Column | Type | Description |
| --- | --- | --- |
| `date_key` | integer | Date as YYYYMMDD |
| `observation_date` | date | Day in Coordinated Universal Time (UTC) |
| `entity_id` | text | Identifier in entities |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `wiki_project` | text | Wikipedia edition, for example en.wikipedia |
| `language_edition` | text | Language code. Shows the language read, not the reader’s location |
| `article_title` | text | Exact article title used in the request |
| `pageviews` | integer | Requests to open the article. Not people |
| `premiere` | date | First release date |
| `finale` | date | Last release date of the season |
| `release_cadence` | text | How episodes were released. “batch” means all at once |
| `premiere_day` | integer | Days since premiere. Premiere day is 0 |
| `finale_day` | integer | Days since finale. Finale day is 0 |

### `peer_windows`

28-day totals after premiere and after finale.

| Column | Type | Description |
| --- | --- | --- |
| `entity_id` | text | Identifier in entities |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `release_cadence` | text | How episodes were released. “batch” means all at once |
| `alignment` | text | Counted from premiere or finale |
| `block` | integer | Position in sequence, starting at 0 |
| `start_day` | integer | First day of the block |
| `end_day` | integer | Last day of the block |
| `observed_days` | integer | Days with data |
| `views` | integer | Total. Blank unless all 28 days were observed |
| `index_vs_first_block` | decimal | First block of the same series and alignment = 100 |

### `series_headlines`

One row of headline measures for the series article.

| Column | Type | Description |
| --- | --- | --- |
| `first_84_days` | integer | Views in days 1 to 84 |
| `block_2_growth_percent` | decimal | Second 28 days compared with the first |
| `peak_utc_date` | date | Busiest day in the first 84 |
| `peak_views` | integer | Views on that day |
| `premiere_to_peak_days` | integer | Days from premiere to peak |
| `finale_to_peak_days` | integer | Days from finale to peak |

### `actor_daily`

The two leads and the series on the same 373 days.

| Column | Type | Description |
| --- | --- | --- |
| `date_key` | integer | Date as YYYYMMDD |
| `observation_date` | date | Day in Coordinated Universal Time (UTC) |
| `entity_id` | text | Identifier in entities |
| `article_id` | integer | Wikipedia page ID, unique within a language edition |
| `actor_views` | integer | Views of the actor’s article |
| `series_views` | integer | Views of the series article that day |
| `same_day_actor_to_series_ratio` | decimal | Actor views divided by series views |

### `actor_monthly`

Actor and series views by complete month, January to November 2026.

| Column | Type | Description |
| --- | --- | --- |
| `entity_id` | text | Identifier in entities |
| `month_start` | date | First day of the month |
| `observed_days` | integer | Days with data |
| `actor_views` | integer | Views of the actor’s article |
| `series_views` | integer | Views of the series article |
| `actor_to_series_ratio` | decimal | Can rise simply because series traffic falls |

### `actor_sensitivity`

Totals for the two leads after removing the same busy dates from both.

| Column | Type | Description |
| --- | --- | --- |
| `scenario_order` | integer | Display order |
| `dates_removed` | text | Dates left out, 2026 |
| `hudson_williams` | integer | Total article views |
| `connor_storrie` | integer | Total article views |

### `event_windows`

Traffic around each event. Describes timing, not cause.

| Column | Type | Description |
| --- | --- | --- |
| `event_id` | text | Identifier in publicity_events |
| `event_date` | date | Local date of the event |
| `event` | text | Short description |
| `event_type` | text | Classification |
| `entity_id` | text | Identifier in entities |
| `baseline_views` | integer | Views from five to two days before |
| `event_views` | integer | Views from one day before to two days after |
| `percent_change` | decimal | Event window compared with baseline |

### `song_windows`

Views of the featured song’s article around episode four.

| Column | Type | Description |
| --- | --- | --- |
| `window_role` | text | comparison or event |
| `start_date` | date | First day |
| `end_date` | date | Last day |
| `observed_days` | integer | Days with data |
| `views` | integer | Total |
| `event_to_comparison_multiplier` | decimal | Event total divided by comparison total |

### `european_release`

Series article views around the February 6 European release.

| Column | Type | Description |
| --- | --- | --- |
| `language_edition` | text | Language code. Shows the language read, not the reader’s location |
| `feb_1_to_4` | integer | Views, February 1–4 |
| `feb_5_to_8` | integer | Views, February 5–8 |
| `percent_change` | decimal | Change between the two |
| `percent_change_same_weekdays` | decimal | February 5–8 compared with January 29–February 1 |
