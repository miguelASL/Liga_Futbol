import pandas as pd
import pytest

from barcelona_analytics.dashboard.data import (
    GoldDataError,
    available_seasons,
    filter_tables_by_season,
    gold_source,
    latest_season,
    load_gold_tables,
    squad_season_for,
    teams_in_season,
)
from barcelona_analytics.paths import WAREHOUSE_PATH


@pytest.mark.skipif(not WAREHOUSE_PATH.exists(), reason="warehouse is created by the pipeline")
def test_load_gold_tables_from_warehouse() -> None:
    assert gold_source() == "warehouse"
    tables = load_gold_tables()
    seasons = available_seasons(tables)
    assert "2024-25" in seasons
    assert latest_season(tables) == seasons[-1]

    season_2425 = filter_tables_by_season(tables, "2024-25")
    assert len(season_2425["mart_league_table"]) == 20
    matches_2425 = len(season_2425["fact_match"])
    assert matches_2425 in {370, 380}
    barca = season_2425["mart_league_table"].set_index("team_id").loc["barcelona"]
    if matches_2425 == 370:
        assert int(barca["played"]) == 37
        assert int(barca["points"]) == 85
    else:
        assert int(barca["played"]) == 38
        assert int(barca["points"]) == 88
    squad_season = squad_season_for(tables, "2024-25")
    squad = tables["fact_squad_snapshot"].loc[
        tables["fact_squad_snapshot"]["season"] == squad_season
    ]
    assert len(squad) == 26
    kpis = tables["mart_squad_kpis"].loc[tables["mart_squad_kpis"]["season"] == squad_season]
    avg_height = float(kpis.iloc[0]["avg_height_m"])
    assert avg_height == pytest.approx(1.817, abs=0.001)

    if "2026-27" in seasons:
        season_2627 = filter_tables_by_season(tables, "2026-27")
        assert len(season_2627["mart_league_table"]) == 20
        assert len(season_2627["fact_match"]) > 0
        teams = teams_in_season(tables, "2026-27")
        assert "barcelona" in set(teams["team_id"])
        assert "racing_santander" in set(teams["team_id"])
        madrid = season_2627["mart_league_table"].set_index("team_id").loc["real_madrid"]
        assert int(madrid["played"]) > 0


def test_filter_tables_by_season_keeps_requested_rows() -> None:
    tables = {
        "fact_match": pd.DataFrame({"season": ["2024-25", "2026-27"], "match_id": ["a", "b"]}),
        "fact_team_match": pd.DataFrame({"season": ["2024-25", "2026-27"], "team_id": ["x", "y"]}),
        "mart_league_table": pd.DataFrame(
            {"season": ["2024-25", "2026-27"], "team_id": ["barcelona", "real_madrid"]}
        ),
        "mart_team_form": pd.DataFrame({"season": ["2024-25", "2026-27"], "team_id": ["a", "b"]}),
        "mart_team_monthly": pd.DataFrame(
            {"season": ["2024-25", "2026-27"], "team_id": ["a", "b"]}
        ),
        "mart_head_to_head": pd.DataFrame(
            {"season": ["2024-25", "2026-27"], "team_id": ["a", "b"]}
        ),
        "dim_team": pd.DataFrame({"team_id": ["barcelona"]}),
    }
    filtered = filter_tables_by_season(tables, "2026-27")
    assert list(filtered["fact_match"]["match_id"]) == ["b"]
    assert list(filtered["mart_league_table"]["team_id"]) == ["real_madrid"]
    assert list(filtered["dim_team"]["team_id"]) == ["barcelona"]


def test_missing_gold_raises(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setattr(
        "barcelona_analytics.dashboard.data.WAREHOUSE_PATH",
        tmp_path / "missing.duckdb",
    )
    monkeypatch.setattr("barcelona_analytics.dashboard.data.GOLD_DIR", tmp_path)
    with pytest.raises(GoldDataError):
        gold_source()
