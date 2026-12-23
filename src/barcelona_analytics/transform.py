from __future__ import annotations

import logging
import os
import subprocess
import sys
from pathlib import Path

from barcelona_analytics.paths import DBT_DIR, WAREHOUSE_PATH

LOGGER = logging.getLogger(__name__)


def _dbt_command(command: str) -> list[str]:
    scripts_dir = Path(sys.executable).parent
    dbt_executable = scripts_dir / ("dbt.exe" if os.name == "nt" else "dbt")
    args = [
        command,
        "--profiles-dir",
        str(DBT_DIR),
        "--project-dir",
        str(DBT_DIR),
    ]
    if dbt_executable.exists():
        return [str(dbt_executable), *args]
    return [sys.executable, "-m", "dbt.cli.main", *args]


def run_dbt(command: str = "build") -> None:
    if not WAREHOUSE_PATH.exists():
        raise FileNotFoundError(
            f"Warehouse not found: {WAREHOUSE_PATH}. Run ingest before transform."
        )
    env = os.environ.copy()
    env["BARCELONA_DUCKDB_PATH"] = str(WAREHOUSE_PATH)
    cmd = _dbt_command(command)
    LOGGER.info("Running: %s", " ".join(cmd))
    completed = subprocess.run(cmd, check=False, env=env)
    if completed.returncode != 0:
        raise RuntimeError(f"dbt {command} failed with exit code {completed.returncode}")
