# Reproducing the results

You need Python 3.12 or later.

```bash
git clone https://github.com/reggiemagtibay/heated-rivalry.git
cd heated-rivalry
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[test]"

python -m heated_rivalry.build_database   # source CSV files to DuckDB and analytical CSV files
python -m heated_rivalry.analyze          # results.json
python -m heated_rivalry.export_excel     # Excel workbook
pytest
```

The tests check the report's main figures and the rules for missing days, search query groups and matching exclusions.

## Collecting article views again

```bash
python -m heated_rivalry.collect_pageviews --contact "you@example.com" --output fresh_pageviews.csv
```

This writes a separate file and leaves the published dataset alone. Wikimedia can revise its counts, so a new collection may differ slightly.

Google Trends has no public download interface that returns identical results each time. Its scores are based on samples, so a new export can differ too.

## Exploring the database

```python
import duckdb
db = duckdb.connect("data/season-1/heated_rivalry.duckdb", read_only=True)
db.sql("SELECT * FROM analytics.peer_windows ORDER BY entity_id, alignment, block").show()
```

More examples are in [`sql/04_example_queries.sql`](../sql/04_example_queries.sql).
