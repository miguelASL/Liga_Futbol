from __future__ import annotations

import logging
from datetime import UTC, datetime

import duckdb
import pandas as pd

from barcelona_analytics.config import season_config, squad_snapshot_date
from barcelona_analytics.ingest.sources import (
    available_squad_seasons,
    bronze_parquet_path,
    bronze_partition_paths,
    resolve_matches_csv,
    resolve_squad_csv,
)
from barcelona_analytics.paths import WAREHOUSE_DIR, WAREHOUSE_PATH
from barcelona_analytics.quality.checks import validate_matches, validate_squad

LOGGER = logging.getLogger(__name__)


def _attach_metadata(
    df: pd.DataFrame,
    *,
    season: str,
    source_file: str,
    ingested_at: str,
    snapshot_date: str | None = None,
) -> pd.DataFrame:
    landed = df.copy()
    landed["season"] = season
    landed["source_file"] = source_file
    landed["ingested_at"] = ingested_at
    if snapshot_date is not None:
        landed["snapshot_date"] = snapshot_date
    return landed


def _write_bronze_table(con: duckdb.DuckDBPyConnection, table: str, df: pd.DataFrame) -> None:
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    con.register("incoming_df", df)
    con.execute(f"CREATE OR REPLACE TABLE bronze.{table} AS SELECT * FROM incoming_df")
    con.unregister("incoming_df")


def _concat_partitions(dataset: str) -> pd.DataFrame:
    paths = bronze_partition_paths(dataset)
    if not paths:
        return pd.DataFrame()
    frames = [pd.read_parquet(path) for path in paths]
    return pd.concat(frames, ignore_index=True, sort=False)


def _land_squad_snapshot(season: str, ingested_at: str) -> int:
    resolved = resolve_squad_csv(season)
    if resolved is None:
        return 0
    squad_path, squad_source = resolved
    squad = pd.read_csv(squad_path)
    validate_squad(squad)
    squad_bronze = _attach_metadata(
        squad,
        season=season,
        source_file=squad_source,
        ingested_at=ingested_at,
        snapshot_date=squad_snapshot_date(season),
    )
    squad_parquet = bronze_parquet_path("squad", season)
    squad_parquet.parent.mkdir(parents=True, exist_ok=True)
    squad_bronze.to_parquet(squad_parquet, index=False)
    return len(squad_bronze)


def _refresh_squad_snapshots(ingested_at: str) -> int:
    landed = 0
    for season in available_squad_seasons():
        landed += _land_squad_snapshot(season, ingested_at)
    if landed == 0 and not bronze_partition_paths("squad"):
        raise FileNotFoundError(
            "No squad snapshot found under data/raw/squad/. "
            "Add at least one season squad.csv before running the pipeline."
        )
    return landed


def _rebuild_bronze_tables(con: duckdb.DuckDBPyConnection) -> None:
    matches = _concat_partitions("matches")
    squad = _concat_partitions("squad")
    if matches.empty:
        raise FileNotFoundError("No bronze match partitions found. Run ingest first.")
    if squad.empty:
        raise FileNotFoundError("No bronze squad partitions found. Run ingest first.")
    _write_bronze_table(con, "matches", matches)
    _write_bronze_table(con, "squad", squad)


def ingest_bronze(season: str, *, offline: bool = False) -> dict[str, int]:
    ingested_at = datetime.now(UTC).replace(microsecond=0).isoformat()
    cfg = season_config(season)

    matches_path, matches_source = resolve_matches_csv(season, offline=offline)
    matches = pd.read_csv(matches_path)
    validate_matches(matches)

    matches_bronze = _attach_metadata(
        matches,
        season=cfg.season,
        source_file=matches_source,
        ingested_at=ingested_at,
    )
    matches_parquet = bronze_parquet_path("matches", season)
    matches_parquet.parent.mkdir(parents=True, exist_ok=True)
    matches_bronze.to_parquet(matches_parquet, index=False)

    squad_rows = _refresh_squad_snapshots(ingested_at)
    season_squad = resolve_squad_csv(season)
    squad_source = season_squad[1] if season_squad is not None else "none"

    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(WAREHOUSE_PATH)) as con:
        _rebuild_bronze_tables(con)
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS bronze.pipeline_runs (
                run_id VARCHAR,
                season VARCHAR,
                ingested_at VARCHAR,
                matches_rows INTEGER,
                squad_rows INTEGER,
                matches_source VARCHAR,
                squad_source VARCHAR,
                offline BOOLEAN
            )
            """
        )
        con.execute(
            """
            INSERT INTO bronze.pipeline_runs
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ingested_at,
                season,
                ingested_at,
                len(matches_bronze),
                squad_rows,
                matches_source,
                squad_source,
                offline,
            ],
        )

    LOGGER.info(
        "Bronze load complete for %s: %s matches, %s squad rows refreshed",
        season,
        len(matches_bronze),
        squad_rows,
    )
    return {"matches": len(matches_bronze), "squad": squad_rows}
