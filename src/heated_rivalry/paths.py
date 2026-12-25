"""Folder locations, all relative to the repository."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "sql"
SEASON = ROOT / "data" / "season-1"
SOURCE = SEASON / "source"
ANALYTICAL = SEASON / "analytical"
DATABASE = SEASON / "heated_rivalry.duckdb"
WORKBOOK = SEASON / "Heated_Rivalry_Season_1_Dataset.xlsx"
RESULTS = SEASON / "results.json"
