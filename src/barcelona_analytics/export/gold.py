from __future__ import annotations

import logging

import duckdb

from barcelona_analytics.paths import GOLD_DIR, WAREHOUSE_PATH

LOGGER = logging.getLogger(__name__)

GOLD_TABLES = (
    "dim_date",
    "dim_team",
    "dim_player",
    "dim_position",
    "fact_match",
    "fact_team_match",
    "fact_squad_snapshot",
    "mart_league_table",
    "mart_team_form",
    "mart_team_monthly",
    "mart_head_to_head",
    "mart_squad_kpis",
)


def export_gold() -> list[str]:
    if not WAREHOUSE_PATH.exists():
        raise FileNotFoundError(f"Warehouse not found: {WAREHOUSE_PATH}")

    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    exported: list[str] = []
    with duckdb.connect(str(WAREHOUSE_PATH), read_only=True) as con:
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
            raise RuntimeError(f"Gold tables missing from warehouse: {missing}")

        for table in GOLD_TABLES:
            csv_path = GOLD_DIR / f"{table}.csv"
            parquet_path = GOLD_DIR / f"{table}.parquet"
            con.execute(f"COPY gold.{table} TO '{csv_path.as_posix()}' (HEADER, DELIMITER ',')")
            con.execute(f"COPY gold.{table} TO '{parquet_path.as_posix()}' (FORMAT PARQUET)")
            exported.append(table)
            LOGGER.info("Exported gold.%s", table)
    return exported
