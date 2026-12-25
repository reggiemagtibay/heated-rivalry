# Methodology

The report's [Appendix A](https://reggiemagtibay.github.io/heated-rivalry/season-1/report/#appendix-a) gives the method in brief. This page adds the rules used in the code.

## Data

| Input | Coverage |
| --- | --- |
| Wikipedia article views | 2,249 daily rows for nine articles. All access types, with identified automated traffic excluded |
| Google Trends | 1,064 daily scores and 250 places, worldwide Web Search, Arts & Entertainment category |
| Reported statistics | 25 published figures on viewing, books, music, tickets and fashion |
| Publicity events | 16 dated events |

## Rules

**Missing data.** A period with a missing day has no total. A gap is never treated as zero, but a real zero counts as an observation.

**Days.** Wikipedia days follow Coordinated Universal Time (UTC). Premiere day is day 1 in the report and day 0 in the code.

**Series comparison.** Each series' article traffic is split into four consecutive 28-day periods from its premiere. Every period is shown against that series' own first period, which is set to 100. A second measure starts the day after the finale and divides days 29–56 by days 1–28.

**Search interest.** Google scores run from 0 to 100 inside one query. Scores from different queries are never compared or combined. The tables keep a `query_group` column for this reason.

**The two leads.** Both actors are compared over the same 373 days, December 8, 2025 to December 15, 2026. Monthly ratios use complete months only. When event dates are removed, the same dates are removed for both.

**Events.** An event window runs from one day before to two days after. It is compared with the four days from five to two days before. Events were chosen in hindsight, and some windows overlap.

**Reported figures.** Each keeps its own source, unit, period and coverage. Where a source issued a correction, the corrected figure is used.

## Where each finding is calculated

| Finding | View or table |
| --- | --- |
| Opening 84 days, peak date, days from premiere and finale | `analytics.series_headlines` |
| Staying power of four series | `analytics.peer_windows` |
| Actor totals and monthly ratios | `analytics.actor_daily`, `analytics.actor_monthly` |
| Actor totals without selected events | `analytics.actor_sensitivity` |
| Change around publicity events | `analytics.event_windows` |
| Featured song | `analytics.song_windows` |
| European release | `analytics.european_release` |
| Viewing, books, music, tickets, fashion | `source.reported_statistics` |

The views are in [`sql/02_views.sql`](../sql/02_views.sql).

## Limits

- Article views are requests, not people. Search scores carry no volume.
- Events that happen together may share a cause or none. No causal or predictive model was used.
- Four television titles that differ in year, genre, scale and publicity can't show that weekly release causes lasting attention.
- 184 of 250 places have no search score.
- Luminate's exact weeks and geography, and Warner Bros. Discovery's definition of a viewer, are unconfirmed.
- The data can't show whether the series changed attitudes toward queer lives.

[Appendix B](https://reggiemagtibay.github.io/heated-rivalry/season-1/report/#appendix-b) has the full list.
