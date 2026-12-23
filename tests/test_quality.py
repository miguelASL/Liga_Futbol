import pandas as pd
import pytest

from barcelona_analytics.quality.checks import QualityError, validate_matches, validate_squad


def _matches_frame() -> pd.DataFrame:
    teams = [f"Team {i}" for i in range(20)]
    rows = []
    for index, home in enumerate(teams):
        away = teams[(index + 1) % 20]
        rows.append(
            {
                "Date": "15/08/2024",
                "HomeTeam": home,
                "AwayTeam": away,
                "FTHG": 1,
                "FTAG": 0,
                "FTR": "H",
            }
        )
    return pd.DataFrame(rows)


def test_validate_matches_accepts_consistent_fixture() -> None:
    validate_matches(_matches_frame())


def test_validate_matches_rejects_inconsistent_result() -> None:
    frame = _matches_frame()
    frame.loc[0, "FTR"] = "A"
    with pytest.raises(QualityError):
        validate_matches(frame)


def test_validate_squad_rejects_duplicate_shirt_numbers() -> None:
    frame = pd.DataFrame(
        {
            "Dorsal": [1, 1],
            "Jugador": ["A", "B"],
            "Posición": ["Portero", "Portero"],
            "Edad": [30, 28],
            "Nacionalidad(es)": ["España", "España"],
            "Altura": [1.85, 1.84],
            "Pie Dominante": ["Derecho", "Derecho"],
            "Fecha de Fichaje": ["01/07/2014", "01/07/2020"],
            "Procedencia": ["Club A", "Club B"],
            "Contrato Hasta": ["30/06/2028", "30/06/2026"],
            "Valor de Mercado": ["15,00 mill. €", "10,00 mill. €"],
        }
    )
    with pytest.raises(QualityError):
        validate_squad(frame)
