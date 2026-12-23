from __future__ import annotations

import re
from datetime import date, datetime

MARKET_VALUE_RE = re.compile(
    r"(?P<amount>\d+(?:[.,]\d+)?)\s*(?P<unit>mill\.?|mil(?:lones)?|k)?",
    re.IGNORECASE,
)


def parse_date(value: str | date | datetime | None) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unparseable date: {value!r}")


def parse_market_value_eur(value: str | float | int | None) -> float | None:
    """Parse Transfermarkt-style values such as '15,00 mill. €' into euros."""
    if value is None:
        return None
    if isinstance(value, int | float):
        return float(value)
    text = str(value).strip()
    if not text or text in {"-", "N/A"}:
        return None
    match = MARKET_VALUE_RE.search(text.replace("€", " "))
    if not match:
        raise ValueError(f"Unparseable market value: {value!r}")
    amount = float(match.group("amount").replace(",", "."))
    unit = (match.group("unit") or "").lower()
    if unit.startswith("mill"):
        return amount * 1_000_000
    if unit == "k":
        return amount * 1_000
    return amount


def parse_height_m(value: str | float | int | None) -> float | None:
    if value is None or value == "":
        return None
    height = float(str(value).replace(",", "."))
    if height > 3:
        return round(height / 100.0, 3)
    return height


def expected_full_time_result(home_goals: int, away_goals: int) -> str:
    if home_goals > away_goals:
        return "H"
    if home_goals < away_goals:
        return "A"
    return "D"


def points_for_team(*, is_home: bool, full_time_result: str) -> int:
    if full_time_result == "D":
        return 1
    if is_home and full_time_result == "H":
        return 3
    if (not is_home) and full_time_result == "A":
        return 3
    return 0


def match_result_label(*, is_home: bool, full_time_result: str) -> str:
    points = points_for_team(is_home=is_home, full_time_result=full_time_result)
    return {3: "W", 1: "D", 0: "L"}[points]
