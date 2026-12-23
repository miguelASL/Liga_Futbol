from __future__ import annotations

import argparse
import logging
import subprocess
import sys

from barcelona_analytics.export.gold import export_gold
from barcelona_analytics.ingest.bronze import ingest_bronze
from barcelona_analytics.ingest.sources import available_match_seasons
from barcelona_analytics.logging_utils import configure_logging
from barcelona_analytics.paths import DASHBOARD_APP
from barcelona_analytics.transform import run_dbt

LOGGER = logging.getLogger(__name__)


def _seasons_to_ingest(season: str | None) -> list[str]:
    if season:
        return [season]
    seasons = available_match_seasons()
    if not seasons:
        raise FileNotFoundError(
            "No match seeds found under data/raw/matches/. "
            "Add SP1.csv for at least one season or pass --season."
        )
    return seasons


def _ingest_requested_seasons(season: str | None, *, offline: bool) -> None:
    for item in _seasons_to_ingest(season):
        ingest_bronze(item, offline=offline)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="barcelona-analytics",
        description="Local La Liga + FC Barcelona squad analytics pipeline.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest = subparsers.add_parser("ingest", help="Land bronze tables in DuckDB")
    ingest.add_argument(
        "--season",
        default=None,
        help="Season YYYY-YY. Omit to ingest every local match seed.",
    )
    ingest.add_argument("--offline", action="store_true", help="Skip remote download")

    subparsers.add_parser("transform", help="Run dbt build (silver + gold)")
    subparsers.add_parser("export", help="Export gold tables to CSV and Parquet")

    pipeline = subparsers.add_parser("pipeline", help="Run ingest, transform and export")
    pipeline.add_argument(
        "--season",
        default=None,
        help="Season YYYY-YY. Omit to ingest every local match seed.",
    )
    pipeline.add_argument("--offline", action="store_true", help="Skip remote download")

    dashboard = subparsers.add_parser("dashboard", help="Launch the Streamlit dashboard")
    dashboard.add_argument("--port", type=int, default=8501)
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "ingest":
        _ingest_requested_seasons(args.season, offline=args.offline)
    elif args.command == "transform":
        run_dbt("build")
    elif args.command == "export":
        export_gold()
    elif args.command == "pipeline":
        _ingest_requested_seasons(args.season, offline=args.offline)
        run_dbt("build")
        export_gold()
        LOGGER.info("Pipeline completed successfully")
    elif args.command == "dashboard":
        cmd = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(DASHBOARD_APP),
            "--server.port",
            str(args.port),
        ]
        LOGGER.info("Starting dashboard on port %s", args.port)
        completed = subprocess.run(cmd, check=False)
        return completed.returncode
    return 0
