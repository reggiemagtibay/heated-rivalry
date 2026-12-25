# Heated Rivalry: The Economics of Obsession

*Anatomy of a cultural and commercial phenomenon*

[Website](https://reggiemagtibay.github.io/heated-rivalry/) · [Online report](https://reggiemagtibay.github.io/heated-rivalry/season-1/report/) · [PDF](site/season-1/Heated_Rivalry_Final_Report.pdf) · [Power BI](powerbi/Heated_Rivalry_Season_1.pbix) · [Excel dataset](data/season-1/Heated_Rivalry_Season_1_Dataset.xlsx)

The first season of *Heated Rivalry* ended on December 26, 2025. People went on looking it up, reading about its stars, buying the book behind it and streaming its songs for months. This independent study follows a queer hockey romance through its first season and the year that followed.

![Dashboard comparing viewing, article views and search interest. Article views peak on January 12 and search interest on December 26.](powerbi/screenshots/dashboard-1-the-rise.png)

## Findings

- **Watching and reading told different stories.** Reported HBO Max viewing minutes grew about elevenfold between the premiere and finale weeks. English Wikipedia views rose 28.2% in the same assumed weeks.
- **Reading peaked after searching.** Search interest peaked on the day of the finale. Article traffic peaked 17 days later.
- **Attention outlasted the season.** By days 85–112, *Heated Rivalry* and *Fellow Travelers*, both released weekly, kept about a third of their opening article traffic. *Off Campus* and *Heartstopper*, released all at once, kept about a tenth.
- **The two leads drew similar totals at different moments.** Hudson Williams and Connor Storrie each drew more than 5.5 million article views over the same 373 days.
- **Demand appeared in several separate markets.** The novel sold 266,693 print copies in the first quarter of 2026, according to Circana BookScan, reported by *Publishers Weekly*. Music, hockey tickets and one cardigan each tell their own story.

These patterns happened together. The study doesn't show that one caused another. See the [limits](docs/methodology.md#limits).

## Dashboards

| | |
| --- | --- |
| ![The Making of a Phenomenon](powerbi/screenshots/dashboard-1-the-rise.png) | ![The Staying Power of a Hit](powerbi/screenshots/dashboard-2-after-the-finale.png) |
| ![In Their Own Spotlight](powerbi/screenshots/dashboard-3-the-two-leads.png) | ![The Cultural Currency of Heated Rivalry](powerbi/screenshots/dashboard-4-beyond-the-screen.png) |

The [Power BI file](powerbi/README.md) stores its own data, so it works as soon as you open it.

## How it works

1. Daily Wikipedia article views and Google Trends exports were collected, then fixed as one dataset on December 23, 2026.
2. Python loads the cleaned source tables into DuckDB and checks for gaps, duplicates and mismatched dates.
3. SQL views build the comparable windows, using common table expressions and window functions.
4. The results go to CSV, Excel and Power BI, and tests compare them with the figures in the report.

**Tools:** Python, SQL, DuckDB, pandas, Power BI, DAX, Excel

## What's here

| Folder | Contents |
| --- | --- |
| [`data/season-1`](data/season-1) | Source and analytical CSV tables, Excel workbook, DuckDB database, results |
| [`sql`](sql) | Schema, views, checks and example queries |
| [`src`](src/heated_rivalry) | Python scripts to collect, build, analyze and export |
| [`powerbi`](powerbi) | PBIX file, project source, DAX measures, screenshots |
| [`docs`](docs) | [Methodology](docs/methodology.md), [data dictionary](docs/data-dictionary.md), [reproducibility](docs/reproducibility.md) |
| [`tests`](tests) | Checks on the report's figures and data rules |
| [`site`](site) | Website, online report and PDF |

## Run it

```bash
pip install -e ".[test]"
python -m heated_rivalry.build_database
python -m heated_rivalry.analyze
pytest
```

[Reproducibility](docs/reproducibility.md) has the full steps.

## Sources, rights and citation

Article views come from the Wikimedia Analytics API, search interest from [Google Trends](https://www.google.com/trends) and episode dates from [TVmaze](https://www.tvmaze.com/). Viewing, sales, music and ticket figures are attributed row by row. [Data sources](DATA_SOURCES.md) gives the terms of each and explains what isn't included.

The code is available under the [MIT License](LICENSE). The report, website design and dashboards are © 2026 Reginald Magtibay, all rights reserved. See [content rights](LICENSE-CONTENT.md).

> Magtibay, R. (2026). *Heated Rivalry: The Economics of Obsession*. Independent research. https://reggiemagtibay.github.io/heated-rivalry/

This is an independent, non-commercial study. It is not affiliated with the series, its cast, its distributors or any commercial partner.

[Reginald Magtibay](https://reginald-magtibay-portfolio.pages.dev/)
