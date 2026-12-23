from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
import requests

from barcelona_analytics.config import football_data_url, season_config
from barcelona_analytics.paths import BRONZE_DIR, RAW_DIR

LOGGER = logging.getLogger(__name__)


def _read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def available_match_seasons() -> list[str]:
    matches_dir = RAW_DIR / "matches"
    if not matches_dir.exists():
        return []
    seasons = [
        path.parent.name for path in sorted(matches_dir.glob("*/SP1.csv")) if path.parent.name
    ]
    return seasons


def available_squad_seasons() -> list[str]:
    squad_dir = RAW_DIR / "squad"
    if not squad_dir.exists():
        return []
    return [path.parent.name for path in sorted(squad_dir.glob("*/squad.csv")) if path.parent.name]


def resolve_matches_csv(season: str, *, offline: bool) -> tuple[Path, str]:
    cfg = season_config(season)
    seed_path = Path(cfg.matches_seed)
    download_path = RAW_DIR / "matches" / season / "SP1.download.csv"

    if not offline:
        url = football_data_url(season)
        try:
            LOGGER.info("Downloading match results from %s", url)
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            download_path.parent.mkdir(parents=True, exist_ok=True)
            download_path.write_bytes(response.content)
            frame = _read_csv(download_path)
            if frame.empty:
                raise ValueError("downloaded matches file is empty")
            return download_path, url
        except Exception as exc:  # noqa: BLE001 - fallback is intentional
            LOGGER.warning("Download failed (%s). Falling back to local seed.", exc)

    if not seed_path.exists():
        raise FileNotFoundError(f"Local matches seed not found: {seed_path}")
    LOGGER.info("Using local matches seed %s", seed_path)
    return seed_path, str(seed_path)


def resolve_squad_csv(season: str) -> tuple[Path, str] | None:
    cfg = season_config(season)
    seed_path = Path(cfg.squad_seed)
    if not seed_path.exists():
        LOGGER.warning("No squad snapshot for season %s at %s", season, seed_path)
        return None
    LOGGER.info("Using squad snapshot %s", seed_path)
    return seed_path, str(seed_path)


def bronze_parquet_path(dataset: str, season: str) -> Path:
    return BRONZE_DIR / dataset / f"season={season}" / f"{dataset}.parquet"


def bronze_partition_paths(dataset: str) -> list[Path]:
    root = BRONZE_DIR / dataset
    if not root.exists():
        return []
    return sorted(root.glob(f"season=*/{dataset}.parquet"))
