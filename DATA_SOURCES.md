# Data sources

The dataset was fixed on December 23, 2026. Tables are in `data/season-1`.

| Source | Tables | Terms |
| --- | --- | --- |
| [Wikimedia Analytics API](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/) | `wikipedia_pageviews_daily`, `wikipedia_pageviews_monthly`, and the analytical tables calculated from them | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [Google Trends](https://www.google.com/trends) | `google_trends_daily`, `google_trends_regions` | Google allows reuse with attribution. Data source: Google Trends (https://www.google.com/trends) |
| [TVmaze](https://www.tvmaze.com/) | `episodes`, `release_dates` | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Fields were selected and dates reformatted |
| Published reports, named row by row | `reported_statistics`, `publicity_events` | Individual facts with attribution. The underlying databases belong to their owners and are not included |

## Reported statistics

`reported_statistics` holds 25 figures that appear in the report. Each row names its provider, publisher, period, coverage and known limitation, with the report's reference number and a link. These figures came from published articles and company statements. They have different units and periods, so they are never added together.

Providers include Luminate, Circana BookScan, SeatGeek and Warner Bros. Discovery. None of them supplied data for, reviewed or endorsed this study.

## What isn't included

| Left out | Why |
| --- | --- |
| Luminate, Circana BookScan and SeatGeek databases | Proprietary. Only published figures were used |
| Figures that were collected but not used in the report | Not needed to check any finding, and some had been corrected or could not be traced to a current source |
| Copies of articles and web pages | They belong to their publishers. Links are given instead |
| Original download files | The cleaned tables hold the same values |
