from __future__ import annotations

from dataclasses import dataclass

CHART_GOLD = "#C9A227"
CHART_SLATE = "#5C6B80"
CHART_NAVY = "#1B2A4A"
CHART_LIGHT_LUMINANCE = 0.90
CHART_MIN_DISTANCE = 55.0


@dataclass(frozen=True)
class TeamPalette:
    primary: str
    secondary: str
    accent: str
    on_primary: str
    hero_from: str
    hero_to: str


@dataclass(frozen=True)
class ChartColors:
    primary: str
    secondary: str
    accent: str


DEFAULT_PALETTE = TeamPalette(
    primary="#A50044",
    secondary="#004D98",
    accent="#D4AF37",
    on_primary="#FFFFFF",
    hero_from="#0A1628",
    hero_to="#A50044",
)

TEAM_PALETTES: dict[str, TeamPalette] = {
    "alaves": TeamPalette("#0761AF", "#C8102E", "#FFFFFF", "#FFFFFF", "#062445", "#0761AF"),
    "athletic_club": TeamPalette("#EE2523", "#1A1A1A", "#FFFFFF", "#FFFFFF", "#1A1A1A", "#EE2523"),
    "atletico_madrid": TeamPalette(
        "#CB3524", "#272E61", "#FFFFFF", "#FFFFFF", "#1A1F45", "#CB3524"
    ),
    "barcelona": DEFAULT_PALETTE,
    "betis": TeamPalette("#0BB363", "#0B3D2E", "#FFFFFF", "#FFFFFF", "#07281E", "#0BB363"),
    "celta": TeamPalette("#6CACE4", "#E31C23", "#FFFFFF", "#10182A", "#12324F", "#6CACE4"),
    "deportivo": TeamPalette("#0066B3", "#0B3A66", "#7EB6E0", "#FFFFFF", "#062844", "#0066B3"),
    "elche": TeamPalette("#05642C", "#0A3A1C", "#8FCB9B", "#FFFFFF", "#04331A", "#05642C"),
    "espanyol": TeamPalette("#007FC8", "#0A3E66", "#7EC8EA", "#FFFFFF", "#05324F", "#007FC8"),
    "getafe": TeamPalette("#005999", "#0A3358", "#7EB3D6", "#FFFFFF", "#04243F", "#005999"),
    "girona": TeamPalette("#CD2534", "#F5C518", "#FFFFFF", "#FFFFFF", "#4A1016", "#CD2534"),
    "las_palmas": TeamPalette("#FFE400", "#0055A5", "#FFFFFF", "#10182A", "#0A2A52", "#0055A5"),
    "leganes": TeamPalette("#005CA9", "#0A355C", "#7EB0D8", "#FFFFFF", "#042744", "#005CA9"),
    "levante": TeamPalette("#B5003D", "#0055A5", "#FFFFFF", "#FFFFFF", "#3A0A1C", "#0055A5"),
    "malaga": TeamPalette("#1B4F9C", "#0E2C58", "#7EA4D6", "#FFFFFF", "#0B2348", "#1B4F9C"),
    "mallorca": TeamPalette("#E20613", "#1A1A1A", "#FFFFFF", "#FFFFFF", "#1A1A1A", "#E20613"),
    "osasuna": TeamPalette("#D91A21", "#0A346F", "#FFFFFF", "#FFFFFF", "#0A1C3A", "#D91A21"),
    "racing_santander": TeamPalette(
        "#009B48", "#1A1A1A", "#FFFFFF", "#FFFFFF", "#06331A", "#009B48"
    ),
    "rayo_vallecano": TeamPalette("#E53027", "#1A1A1A", "#FFFFFF", "#FFFFFF", "#1A1A1A", "#E53027"),
    "real_madrid": TeamPalette("#C5A572", "#1B2A4A", "#FFFFFF", "#10182A", "#0E1628", "#1B2A4A"),
    "real_sociedad": TeamPalette("#0067B1", "#0A3A66", "#7EB6E0", "#FFFFFF", "#042844", "#0067B1"),
    "sevilla": TeamPalette("#D00027", "#6E1020", "#FFFFFF", "#FFFFFF", "#4A0A14", "#D00027"),
    "valencia": TeamPalette("#EE3524", "#1A1A1A", "#F5A623", "#FFFFFF", "#1A1A1A", "#EE3524"),
    "valladolid": TeamPalette("#921B88", "#4A1046", "#D48BCF", "#FFFFFF", "#3A0C36", "#921B88"),
    "villarreal": TeamPalette("#FBE122", "#005187", "#FFFFFF", "#10182A", "#042844", "#005187"),
}


def palette_for(team_id: str) -> TeamPalette:
    return TEAM_PALETTES.get(team_id, DEFAULT_PALETTE)


def _rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    if len(value) == 3:
        value = "".join(channel * 2 for channel in value)
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    red, green, blue = _rgb(hex_color)
    return f"rgba({red}, {green}, {blue}, {alpha})"


def relative_luminance(hex_color: str) -> float:
    def _channel(value: int) -> float:
        scaled = value / 255
        if scaled <= 0.04045:
            return scaled / 12.92
        return ((scaled + 0.055) / 1.055) ** 2.4

    red, green, blue = _rgb(hex_color)
    return 0.2126 * _channel(red) + 0.7152 * _channel(green) + 0.0722 * _channel(blue)


def _too_light_for_chart(hex_color: str) -> bool:
    return relative_luminance(hex_color) >= CHART_LIGHT_LUMINANCE


def _color_distance(left: str, right: str) -> float:
    left_rgb = _rgb(left)
    right_rgb = _rgb(right)
    return sum((a - b) ** 2 for a, b in zip(left_rgb, right_rgb, strict=True)) ** 0.5


def _first_visible(candidates: list[str], avoid: list[str]) -> str:
    for candidate in candidates:
        if _too_light_for_chart(candidate):
            continue
        if all(_color_distance(candidate, other) >= CHART_MIN_DISTANCE for other in avoid):
            return candidate
    return CHART_NAVY


def chart_colors(palette: TeamPalette) -> ChartColors:
    primary = palette.primary
    if _too_light_for_chart(primary):
        primary = _first_visible([palette.secondary, CHART_NAVY, CHART_SLATE], [])

    secondary = palette.secondary
    if _too_light_for_chart(secondary):
        secondary = _first_visible(
            [palette.primary, CHART_NAVY, CHART_SLATE, CHART_GOLD],
            [primary],
        )

    accent = palette.accent
    if _too_light_for_chart(accent):
        accent = _first_visible(
            [CHART_GOLD, palette.primary, palette.secondary, CHART_SLATE, CHART_NAVY],
            [primary, secondary],
        )
    return ChartColors(primary=primary, secondary=secondary, accent=accent)
