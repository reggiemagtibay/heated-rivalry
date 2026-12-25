"""Write the cleaned dataset to one formatted Excel workbook."""
import argparse
import csv
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .build_database import SOURCE_TABLES
from .paths import ANALYTICAL, SEASON, SOURCE, WORKBOOK

ANALYTICAL_TABLES = ("pageviews_weekly", "peer_windows", "actor_daily", "actor_monthly", "actor_sensitivity",
                     "event_windows", "song_windows", "european_release")
SHEET_NAMES = {"wikipedia_pageviews_daily": "wikipedia_daily", "wikipedia_pageviews_monthly": "wikipedia_monthly"}
HEADER = PatternFill("solid", fgColor="B8230F")
FONT = "Arial"
# (label, formula, number format, note). The formulas read the data sheets, so a reader can trace each figure.
D, V, A = "wikipedia_daily!$A:$A", "wikipedia_daily!$F:$F", "wikipedia_daily!$C:$C"


def window(article, first, last):
    return (f"SUMIFS({V},{A},{article},{D},\">=\"&DATE({first.year},{first.month},{first.day}),"
            f"{D},\"<=\"&DATE({last.year},{last.month},{last.day}))")


PREMIERE_WEEK = window(81495353, date(2025, 11, 28), date(2025, 12, 4))
FINALE_WEEK = window(81495353, date(2025, 12, 26), date(2026, 1, 1))
FINDINGS = (
    ("Series article views, premiere week", f"={PREMIERE_WEEK}", "#,##0", "November 28–December 4, 2025"),
    ("Series article views, finale week", f"={FINALE_WEEK}", "#,##0", "December 26, 2025–January 1, 2026"),
    ("Change from premiere to finale week", "=B5/B4-1", "0.0%", "Weeks assumed to match the reported viewing data"),
    ("Series article views, first 84 days", f"={window(81495353, date(2025, 11, 28), date(2026, 2, 19))}", "#,##0", "November 28, 2025–February 19, 2026"),
    ("Series article views, day 85 to December 15, 2026", f"={window(81495353, date(2026, 2, 20), date(2026, 12, 15))}", "#,##0", ""),
    ("Hudson Williams article views, 373 shared days", f"={window(81745249, date(2025, 12, 8), date(2026, 12, 15))}", "#,##0", "December 8, 2025–December 15, 2026"),
    ("Connor Storrie article views, 373 shared days", f"={window(81719589, date(2025, 12, 8), date(2026, 12, 15))}", "#,##0", "December 8, 2025–December 15, 2026"),
    ("Places with a Google Trends score", "=COUNT(google_trends_regions!$F:$F)", "0", "Of 250 places. No score does not mean zero interest"),
)


def value(text):
    """Convert CSV text to a typed cell value. Blank stays blank."""
    if text == "":
        return None
    if text in ("true", "false"):
        return text == "true"
    try:
        return date.fromisoformat(text) if len(text) == 10 else float(text) if "." in text else int(text)
    except ValueError:
        return text


def add_table(book, title, path):
    sheet = book.create_sheet(title)
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    sheet.append(rows[0])
    for row in rows[1:]:
        sheet.append([value(cell) for cell in row])
    for index, name in enumerate(rows[0], 1):
        letter, sample = get_column_letter(index), rows[1:300]
        sheet.column_dimensions[letter].width = min(48, max(len(name), *(len(r[index - 1]) for r in sample)) + 3)
        header = sheet.cell(1, index)
        header.fill, header.font = HEADER, Font(name=FONT, bold=True, color="FFFFFF")
        whole = name.endswith(("views", "_to_4", "_to_8", "williams", "storrie", "peak_views"))
        for cell in sheet[letter][1:]:
            cell.font = Font(name=FONT, size=10)
            if isinstance(cell.value, date):
                cell.number_format = "yyyy-mm-dd"
            elif isinstance(cell.value, float):
                cell.number_format = "0.0##"
            elif whole or (name == "value" and isinstance(cell.value, int)):
                cell.number_format = "#,##0"
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    return len(rows) - 1


def write(output=WORKBOOK):
    book = Workbook()
    cover = book.active
    cover.title = "README"
    counts = {}
    findings = book.create_sheet("headline_checks")
    for layer, tables in ((SOURCE, SOURCE_TABLES), (ANALYTICAL, ANALYTICAL_TABLES)):
        for table in tables:
            counts[SHEET_NAMES.get(table, table)] = (layer.name, table, add_table(book, SHEET_NAMES.get(table, table), layer / f"{table}.csv"))
    add_table(book, "data_dictionary", SEASON / "data_dictionary.csv")
    with (SEASON / "data_dictionary.csv").open(encoding="utf-8", newline="") as file:
        descriptions = {row["table"]: row["table_description"] for row in csv.DictReader(file)}

    lines = [("Heated Rivalry: The Economics of Obsession",), ("Season 1 dataset, fixed on December 23, 2026. Reginald Magtibay, independent research.",),
             ("Article views are requests, not people. Search scores are relative. Blank means no data, never zero.",),
             ("Sources and reuse terms differ by table. See DATA_SOURCES.md in the repository.",), (), ("Sheet", "Layer", "Rows", "Contents")]
    lines += [(sheet, layer, rows, descriptions[table]) for sheet, (layer, table, rows) in counts.items()]
    for row in lines:
        cover.append(row)
    findings.append(("Headline figures, calculated from this workbook",))
    findings.append(("Change a data sheet and these formulas update.",))
    findings.append(("Measure", "Value", "Note"))
    for label, formula, number_format, note in FINDINGS:
        findings.append((label, formula, note))
        findings.cell(findings.max_row, 2).number_format = number_format
    for sheet, table_row, widths in ((cover, 6, (30, 14, 10, 90)), (findings, 3, (52, 16, 56))):
        for row in sheet.iter_rows():
            for cell in row:
                cell.font = Font(name=FONT, size=10)
        sheet["A1"].font = Font(name=FONT, size=16, bold=True, color="B8230F")
        for cell in sheet[table_row]:
            cell.fill, cell.font = HEADER, Font(name=FONT, bold=True, color="FFFFFF")
        for index, width in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(index)].width = width
        sheet.sheet_view.showGridLines = False
    for row in range(7, cover.max_row + 1):
        cover.cell(row, 1).hyperlink = f"#'{cover.cell(row, 1).value}'!A1"
        cover.cell(row, 1).font = Font(name=FONT, size=10, color="B8230F", underline="single")
        cover.cell(row, 4).alignment = Alignment(wrap_text=True, vertical="top")
    book.properties.creator, book.properties.title = "Reginald Magtibay", "Heated Rivalry Season 1 dataset"
    book.save(output)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=WORKBOOK)
    args = parser.parse_args()
    print(f"Wrote {args.output.name} with {len(write(args.output))} data sheets")


if __name__ == "__main__":
    main()
