from __future__ import annotations

from dataclasses import dataclass

from barcelona_analytics.paths import RAW_DIR

DEFAULT_SEASON = "2026-27"
FOOTBALL_DATA_BASE_URL = "https://www.football-data.co.uk/mmz4281"
DIVISION = "SP1"
SQUAD_SNAPSHOT_DATES = {
    "2024-25": "2025-01-15",
}

MATCH_REQUIRED_COLUMNS = (
    "Date",
    "HomeTeam",
    "AwayTeam",
    "FTHG",
    "FTAG",
    "FTR",
)

SQUAD_REQUIRED_COLUMNS = (
    "Dorsal",
    "Jugador",
    "Posición",
    "Edad",
    "Nacionalidad(es)",
    "Altura",
    "Pie Dominante",
    "Fecha de Fichaje",
    "Procedencia",
    "Contrato Hasta",
    "Valor de Mercado",
)

EXPECTED_TEAM_COUNT = 20


@dataclass(frozen=True)
class SeasonConfig:
    season: str
    football_data_code: str
    matches_seed: str
    squad_seed: str


def season_to_football_data_code(season: str) -> str:
    start, end = season.split("-")
    if len(start) != 4 or len(end) != 2:
        raise ValueError(f"Season must look like YYYY-YY, got {season!r}")
    return f"{start[2:]}{end}"


def season_config(season: str) -> SeasonConfig:
    return SeasonConfig(
        season=season,
        football_data_code=season_to_football_data_code(season),
        matches_seed=str(RAW_DIR / "matches" / season / "SP1.csv"),
        squad_seed=str(RAW_DIR / "squad" / season / "squad.csv"),
    )


def football_data_url(season: str) -> str:
    code = season_to_football_data_code(season)
    return f"{FOOTBALL_DATA_BASE_URL}/{code}/{DIVISION}.csv"


def squad_snapshot_date(season: str) -> str:
    return SQUAD_SNAPSHOT_DATES.get(season, f"{season[:4]}-08-15")


def format_season_label(season: str) -> str:
    return season.replace("-", "/")
