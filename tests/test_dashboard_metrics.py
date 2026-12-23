import pandas as pd

from barcelona_analytics.dashboard.metrics import (
    cumulative_points,
    format_eur,
    format_eur_short,
    monthly_played,
    result_distribution,
    team_kpis,
    team_performance,
    venue_split,
)


def test_team_kpis_from_match_grain() -> None:
    matches = pd.DataFrame(
        {
            "result": ["W", "D", "L"],
            "points": [3, 1, 0],
            "goals_for": [2, 1, 0],
            "goals_against": [0, 1, 2],
        }
    )
    kpis = team_kpis(matches)
    assert kpis["played"] == 3
    assert kpis["points"] == 4
    assert kpis["goal_difference"] == 0
    assert kpis["points_per_match"] == 1.33


def test_monthly_played_drops_months_without_matches() -> None:
    monthly = pd.DataFrame(
        {
            "team_id": ["barcelona", "barcelona", "barcelona"],
            "year": [2024, 2024, 2025],
            "month": [8, 9, 6],
            "month_name": ["Agosto", "Septiembre", "Junio"],
            "avg_points": [3.0, None, 1.5],
        }
    )
    played = monthly_played(monthly, "barcelona")
    assert list(played["month_name"]) == ["Agosto", "Junio"]


def test_cumulative_points_and_distribution() -> None:
    matches = pd.DataFrame(
        {
            "match_id": ["b", "a"],
            "match_date": pd.to_datetime(["2024-08-20", "2024-08-15"]),
            "points": [1, 3],
            "result": ["D", "W"],
        }
    )
    cumulative = cumulative_points(matches)
    assert list(cumulative["cumulative_points"]) == [3, 4]
    distribution = result_distribution(matches)
    assert int(distribution.loc[distribution["resultado"] == "Victoria", "partidos"].iloc[0]) == 1


def test_team_performance_and_venue_split() -> None:
    matches = pd.DataFrame(
        {
            "is_home": [True, False],
            "result": ["W", "L"],
            "points": [3, 0],
            "goals_for": [2, 0],
            "goals_against": [0, 1],
            "shots_for": [12, 8],
            "shots_against": [7, 11],
            "shots_on_target_for": [6, 2],
            "shots_on_target_against": [3, 5],
            "corners_for": [5, 3],
            "corners_against": [2, 6],
            "yellow_cards": [1, 2],
            "red_cards": [0, 1],
        }
    )
    stats = team_performance(matches)
    assert stats["shots_for"] == 20
    assert stats["clean_sheets"] == 1
    assert stats["shot_accuracy"] == 0.4
    split = venue_split(matches)
    assert list(split["sede"]) == ["Local", "Visitante"]
    assert int(split.loc[split["sede"] == "Local", "puntos"].iloc[0]) == 3


def test_format_eur_uses_spanish_thousands() -> None:
    assert format_eur(1_019_000_000) == "1.019.000.000 €"
    assert format_eur_short(1_019_000_000) == "1.019 M€"
