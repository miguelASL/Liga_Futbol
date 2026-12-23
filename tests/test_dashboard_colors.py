from barcelona_analytics.dashboard.colors import (
    TEAM_PALETTES,
    chart_colors,
    hex_to_rgba,
    palette_for,
    relative_luminance,
)


def test_palette_for_known_teams_are_distinct() -> None:
    barcelona = palette_for("barcelona")
    madrid = palette_for("real_madrid")
    athletic = palette_for("athletic_club")
    assert barcelona.primary != madrid.primary
    assert athletic.primary != barcelona.primary
    assert palette_for("unknown_club").primary == barcelona.primary


def test_all_seed_teams_have_a_palette() -> None:
    expected = {
        "alaves",
        "athletic_club",
        "atletico_madrid",
        "barcelona",
        "betis",
        "celta",
        "deportivo",
        "elche",
        "espanyol",
        "getafe",
        "girona",
        "las_palmas",
        "leganes",
        "levante",
        "malaga",
        "mallorca",
        "osasuna",
        "racing_santander",
        "rayo_vallecano",
        "real_madrid",
        "real_sociedad",
        "sevilla",
        "valencia",
        "valladolid",
        "villarreal",
    }
    assert expected <= set(TEAM_PALETTES)


def test_hex_to_rgba() -> None:
    assert hex_to_rgba("#A50044", 0.16) == "rgba(165, 0, 68, 0.16)"


def test_chart_colors_replace_white_with_visible_tones() -> None:
    athletic = chart_colors(palette_for("athletic_club"))
    madrid = chart_colors(palette_for("real_madrid"))
    barcelona = chart_colors(palette_for("barcelona"))

    assert athletic.accent.upper() != "#FFFFFF"
    assert madrid.accent.upper() != "#FFFFFF"
    assert relative_luminance(athletic.accent) < 0.90
    assert relative_luminance(madrid.accent) < 0.90
    assert barcelona.primary == palette_for("barcelona").primary
    assert barcelona.accent == palette_for("barcelona").accent

    for palette in TEAM_PALETTES.values():
        chart = chart_colors(palette)
        assert relative_luminance(chart.primary) < 0.90
        assert relative_luminance(chart.secondary) < 0.90
        assert relative_luminance(chart.accent) < 0.90
        assert len({chart.primary.upper(), chart.secondary.upper(), chart.accent.upper()}) == 3
