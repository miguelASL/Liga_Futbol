from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from barcelona_analytics.config import format_season_label
from barcelona_analytics.export.gold import GOLD_TABLES
from barcelona_analytics.paths import GOLD_DIR, WAREHOUSE_PATH

BARCELONA_TEAM_ID = "barcelona"
SEASON_TABLES = (
    "fact_match",
    "fact_team_match",
    "mart_league_table",
    "mart_team_form",
    "mart_team_monthly",
    "mart_head_to_head",
)


class GoldDataError(FileNotFoundError):
    """Raised when gold tables are not available for the dashboard."""


def gold_source() -> str:
    if WAREHOUSE_PATH.exists():
        return "warehouse"
    if all((GOLD_DIR / f"{table}.parquet").exists() for table in GOLD_TABLES):
        return "parquet"
    raise GoldDataError(
        "No gold data found. Run " "`python -m barcelona_analytics pipeline --offline`."
    )


def load_gold_tables() -> dict[str, pd.DataFrame]:
    source = gold_source()
    if source == "warehouse":
        return _load_from_warehouse(WAREHOUSE_PATH)
    return _load_from_parquet(GOLD_DIR)


def _load_from_warehouse(path: Path) -> dict[str, pd.DataFrame]:
    tables: dict[str, pd.DataFrame] = {}
    with duckdb.connect(str(path), read_only=True) as con:
        available = {
            row[0]
            for row in con.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'gold'
                """
            ).fetchall()
        }
        missing = [table for table in GOLD_TABLES if table not in available]
        if missing:
            raise GoldDataError(f"Gold tables missing from warehouse: {missing}")
        for table in GOLD_TABLES:
            tables[table] = con.execute(f"SELECT * FROM gold.{table}").fetchdf()
    return _normalize_tables(tables)


def _load_from_parquet(gold_dir: Path) -> dict[str, pd.DataFrame]:
    tables = {table: pd.read_parquet(gold_dir / f"{table}.parquet") for table in GOLD_TABLES}
    return _normalize_tables(tables)


def _normalize_tables(tables: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    date_columns = {
        "dim_date": ["date"],
        "fact_match": ["match_date"],
        "fact_team_match": ["match_date"],
        "fact_squad_snapshot": ["snapshot_date", "signed_on", "contract_until"],
        "mart_squad_kpis": ["snapshot_date", "earliest_contract_end", "latest_contract_end"],
    }
    for table, columns in date_columns.items():
        frame = tables[table]
        for column in columns:
            if column in frame.columns:
                frame[column] = pd.to_datetime(frame[column])
    return tables


def team_lookup(teams: pd.DataFrame) -> dict[str, str]:
    return dict(zip(teams["team_id"], teams["canonical_name"], strict=True))


def with_team_names(matches: pd.DataFrame, teams: pd.DataFrame) -> pd.DataFrame:
    names = team_lookup(teams)
    enriched = matches.copy()
    enriched["team_name"] = enriched["team_id"].map(names)
    if "opponent_team_id" in enriched.columns:
        enriched["opponent_name"] = enriched["opponent_team_id"].map(names)
    return enriched


def available_seasons(tables: dict[str, pd.DataFrame]) -> list[str]:
    seasons = tables["fact_match"]["season"].dropna().astype(str).unique().tolist()
    return sorted(seasons)


def latest_season(tables: dict[str, pd.DataFrame]) -> str:
    seasons = available_seasons(tables)
    if not seasons:
        raise GoldDataError("Gold match tables do not contain any season.")
    return seasons[-1]


def season_label(season: str) -> str:
    return format_season_label(season)


def filter_tables_by_season(
    tables: dict[str, pd.DataFrame], season: str
) -> dict[str, pd.DataFrame]:
    filtered = {name: frame.copy() for name, frame in tables.items()}
    for name in SEASON_TABLES:
        frame = filtered[name]
        if "season" in frame.columns:
            filtered[name] = frame.loc[frame["season"] == season].copy()
    return filtered


def teams_in_season(tables: dict[str, pd.DataFrame], season: str) -> pd.DataFrame:
    season_tables = filter_tables_by_season(tables, season)
    team_ids = set(season_tables["mart_league_table"]["team_id"])
    teams = tables["dim_team"]
    return teams.loc[teams["team_id"].isin(team_ids)].sort_values("canonical_name")


def squad_season_for(tables: dict[str, pd.DataFrame], season: str) -> str:
    squad_seasons = sorted(
        tables["fact_squad_snapshot"]["season"].dropna().astype(str).unique().tolist()
    )
    if not squad_seasons:
        raise GoldDataError("Gold squad tables do not contain any snapshot.")
    if season in squad_seasons:
        return season
    return squad_seasons[-1]
