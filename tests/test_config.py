from barcelona_analytics.config import (
    football_data_url,
    format_season_label,
    season_to_football_data_code,
)
from barcelona_analytics.ingest.sources import available_match_seasons, available_squad_seasons


def test_season_code_and_url() -> None:
    assert season_to_football_data_code("2024-25") == "2425"
    assert football_data_url("2024-25").endswith("/2425/SP1.csv")
    assert season_to_football_data_code("2026-27") == "2627"
    assert football_data_url("2026-27").endswith("/2627/SP1.csv")
    assert format_season_label("2026-27") == "2026/27"


def test_local_seeds_include_current_and_previous_season() -> None:
    seasons = available_match_seasons()
    assert "2024-25" in seasons
    assert "2026-27" in seasons
    assert "2024-25" in available_squad_seasons()
