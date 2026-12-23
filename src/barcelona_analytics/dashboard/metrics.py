from __future__ import annotations

import pandas as pd


def team_kpis(matches: pd.DataFrame) -> dict[str, float | int | None]:
    played = int(len(matches))
    if played == 0:
        return {
            "played": 0,
            "won": 0,
            "drawn": 0,
            "lost": 0,
            "goals_for": 0,
            "goals_against": 0,
            "goal_difference": 0,
            "points": 0,
            "points_per_match": None,
        }
    points = int(matches["points"].sum())
    goals_for = int(matches["goals_for"].sum())
    goals_against = int(matches["goals_against"].sum())
    return {
        "played": played,
        "won": int((matches["result"] == "W").sum()),
        "drawn": int((matches["result"] == "D").sum()),
        "lost": int((matches["result"] == "L").sum()),
        "goals_for": goals_for,
        "goals_against": goals_against,
        "goal_difference": goals_for - goals_against,
        "points": points,
        "points_per_match": round(points / played, 2),
    }


def monthly_played(monthly: pd.DataFrame, team_id: str, season: str | None = None) -> pd.DataFrame:
    frame = monthly.loc[monthly["team_id"] == team_id].copy()
    if season is not None and "season" in frame.columns:
        frame = frame.loc[frame["season"] == season]
    frame = frame.sort_values(["year", "month"])
    return frame.dropna(subset=["avg_points"]).reset_index(drop=True)


def cumulative_points(matches: pd.DataFrame) -> pd.DataFrame:
    ordered = matches.sort_values(["match_date", "match_id"]).copy()
    ordered["cumulative_points"] = ordered["points"].cumsum()
    ordered["match_number"] = range(1, len(ordered) + 1)
    return ordered


def team_performance(matches: pd.DataFrame) -> dict[str, float | int | None]:
    played = int(len(matches))
    empty = {
        "played": 0,
        "shots_for": 0,
        "shots_against": 0,
        "shots_per_match": None,
        "shots_on_target_for": 0,
        "shots_on_target_against": 0,
        "shots_on_target_per_match": None,
        "shot_accuracy": None,
        "corners_for": 0,
        "corners_against": 0,
        "corners_per_match": None,
        "yellow_cards": 0,
        "red_cards": 0,
        "clean_sheets": 0,
        "goals_for": 0,
        "goals_against": 0,
    }
    if played == 0:
        return empty
    shots_for = int(matches["shots_for"].sum())
    shots_on_target_for = int(matches["shots_on_target_for"].sum())
    return {
        "played": played,
        "shots_for": shots_for,
        "shots_against": int(matches["shots_against"].sum()),
        "shots_per_match": round(shots_for / played, 2),
        "shots_on_target_for": shots_on_target_for,
        "shots_on_target_against": int(matches["shots_on_target_against"].sum()),
        "shots_on_target_per_match": round(shots_on_target_for / played, 2),
        "shot_accuracy": round(shots_on_target_for / shots_for, 3) if shots_for else None,
        "corners_for": int(matches["corners_for"].sum()),
        "corners_against": int(matches["corners_against"].sum()),
        "corners_per_match": round(float(matches["corners_for"].sum()) / played, 2),
        "yellow_cards": int(matches["yellow_cards"].sum()),
        "red_cards": int(matches["red_cards"].sum()),
        "clean_sheets": int((matches["goals_against"] == 0).sum()),
        "goals_for": int(matches["goals_for"].sum()),
        "goals_against": int(matches["goals_against"].sum()),
    }


def venue_split(matches: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, float | int | str | None]] = []
    for is_home, label in ((True, "Local"), (False, "Visitante")):
        subset = matches.loc[matches["is_home"] == is_home]
        kpis = team_kpis(subset)
        performance = team_performance(subset)
        rows.append(
            {
                "sede": label,
                "pj": kpis["played"],
                "puntos": kpis["points"],
                "gf": kpis["goals_for"],
                "gc": kpis["goals_against"],
                "tiros": performance["shots_for"],
                "puerta": performance["shots_on_target_for"],
            }
        )
    return pd.DataFrame(rows)


def result_distribution(matches: pd.DataFrame) -> pd.DataFrame:
    labels = {"W": "Victoria", "D": "Empate", "L": "Derrota"}
    counts = (
        matches["result"]
        .map(labels)
        .value_counts()
        .reindex(["Victoria", "Empate", "Derrota"], fill_value=0)
        .rename_axis("resultado")
        .reset_index(name="partidos")
    )
    return counts


def format_eur(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{value:,.0f} €".replace(",", ".")


def format_eur_short(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "—"
    if abs(value) >= 1_000_000:
        millions = value / 1_000_000
        digits = 0 if millions >= 100 else 1
        return f"{millions:,.{digits}f} M€".replace(",", "X").replace(".", ",").replace("X", ".")
    return format_eur(value)


def format_decimal(value: float | int | None, digits: int = 2) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{value:.{digits}f}".replace(".", ",")
