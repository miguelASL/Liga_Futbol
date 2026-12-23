from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

from barcelona_analytics.config import (
    EXPECTED_TEAM_COUNT,
    MATCH_REQUIRED_COLUMNS,
    SQUAD_REQUIRED_COLUMNS,
)
from barcelona_analytics.parsers import (
    expected_full_time_result,
    parse_date,
    parse_market_value_eur,
)


class QualityError(ValueError):
    """Raised when a dataset fails a blocking quality check."""


def _require_columns(df: pd.DataFrame, required: Iterable[str], dataset: str) -> None:
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise QualityError(f"{dataset} is missing required columns: {missing}")


def validate_matches(df: pd.DataFrame) -> None:
    _require_columns(df, MATCH_REQUIRED_COLUMNS, "matches")
    if df.empty:
        raise QualityError("matches dataset is empty")

    teams = set(df["HomeTeam"].astype(str).str.strip()) | set(
        df["AwayTeam"].astype(str).str.strip()
    )
    if len(teams) != EXPECTED_TEAM_COUNT:
        raise QualityError(
            f"expected {EXPECTED_TEAM_COUNT} teams, found {len(teams)}: {sorted(teams)}"
        )

    keys = df.assign(
        Date=df["Date"].map(lambda value: parse_date(value).isoformat()),
        HomeTeam=df["HomeTeam"].astype(str).str.strip(),
        AwayTeam=df["AwayTeam"].astype(str).str.strip(),
    )
    duplicated = keys.duplicated(subset=["Date", "HomeTeam", "AwayTeam"], keep=False)
    if duplicated.any():
        raise QualityError("duplicate match keys found on (Date, HomeTeam, AwayTeam)")

    invalid_results = ~df["FTR"].isin(["H", "D", "A"])
    if invalid_results.any():
        raise QualityError("FTR contains values outside {H, D, A}")

    mismatches = []
    for row in df.itertuples(index=False):
        expected = expected_full_time_result(int(row.FTHG), int(row.FTAG))
        if str(row.FTR) != expected:
            mismatches.append((row.Date, row.HomeTeam, row.AwayTeam, row.FTR, expected))
    if mismatches:
        raise QualityError(f"FTR is inconsistent with the scoreline for {len(mismatches)} matches")


def validate_squad(df: pd.DataFrame) -> None:
    _require_columns(df, SQUAD_REQUIRED_COLUMNS, "squad")
    if df.empty:
        raise QualityError("squad dataset is empty")
    if df["Dorsal"].duplicated().any():
        raise QualityError("squad shirt numbers (Dorsal) must be unique")
    if df["Jugador"].duplicated().any():
        raise QualityError("squad player names must be unique")
    for value in df["Valor de Mercado"]:
        parsed = parse_market_value_eur(value)
        if parsed is None or parsed <= 0:
            raise QualityError(f"invalid market value: {value!r}")
    for column in ("Fecha de Fichaje", "Contrato Hasta"):
        for value in df[column]:
            parse_date(value)
