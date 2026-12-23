from __future__ import annotations

from html import escape

import plotly.graph_objects as go
import streamlit as st

from barcelona_analytics.dashboard.colors import DEFAULT_PALETTE, TeamPalette, hex_to_rgba

BLAUGRANA = "#A50044"
NAVY = "#004D98"
GOLD = "#D4AF37"
INK = "#10182A"
CREAM = "#F4EFE6"
DEEP = "#0A1628"
MUTED_NAVY = "#7A8BA3"

RESULT_CLASS = {"W": "win", "D": "draw", "L": "loss"}
CHART_FONT = "Source Sans 3, Segoe UI, sans-serif"

FONT_IMPORT = (
    '@import url("https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700'
    '&family=Source+Sans+3:wght@400;600;700&display=swap");'
)

THEME_CSS = """

html, body, [data-testid="stAppViewContainer"] {
  font-family: "Source Sans 3", "Segoe UI", sans-serif;
  color: #10182A;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(1200px 480px at 12% -10%, var(--team-primary-soft), transparent 55%),
    radial-gradient(900px 420px at 100% 0%, var(--team-secondary-soft), transparent 50%),
    #F4EFE6;
}

[data-testid="stHeader"] {
  background: transparent;
}

[data-testid="stToolbar"] {
  right: 0.6rem;
}

.block-container {
  padding-top: 1.1rem;
  padding-bottom: 2.4rem;
  max-width: 1240px;
}

#MainMenu, footer, [data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"] {
  visibility: hidden;
}

[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0A1628 0%, #12243F 58%, #1A1230 100%);
  border-right: 1px solid var(--team-accent-soft);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #F4EFE6 !important;
}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stRadio > label {
  color: var(--team-accent) !important;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-size: 0.72rem;
  font-weight: 700;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background: rgba(255, 255, 255, 0.96);
  border-radius: 12px;
  border: 1px solid var(--team-accent-soft);
}

[data-testid="stSidebar"] .stButton > button {
  width: 100%;
  background: transparent;
  color: #F4EFE6;
  border: 1px solid var(--team-accent);
  border-radius: 999px;
  font-weight: 700;
}

[data-testid="stSidebar"] .stButton > button:hover {
  background: var(--team-accent-soft);
  border-color: var(--team-accent);
  color: #FFFFFF;
}

.side-brand {
  display: flex;
  gap: 0.8rem;
  align-items: center;
  margin: 0.2rem 0 1.2rem 0;
}

.side-mark {
  width: 14px;
  height: 42px;
  border-radius: 999px;
  background: linear-gradient(180deg, var(--team-primary) 0 50%, var(--team-secondary) 50% 100%);
  box-shadow: 0 0 0 3px var(--team-accent-soft);
}

.side-title {
  font-family: "Playfair Display", Georgia, serif;
  font-size: 1.15rem;
  color: #FFFFFF;
  line-height: 1.1;
}

.side-sub {
  color: var(--team-accent);
  font-size: 0.75rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-top: 0.15rem;
}

.hero {
  position: relative;
  overflow: hidden;
  border-radius: 24px;
  padding: 1.6rem 1.8rem 1.5rem 1.8rem;
  margin-bottom: 1.2rem;
  color: #FFFFFF;
  background:
    linear-gradient(120deg, var(--hero-from), var(--team-secondary) 52%, var(--hero-to));
  box-shadow: 0 18px 40px rgba(10, 22, 40, 0.18);
}

.hero::after {
  content: "";
  position: absolute;
  inset: auto -40px -70px auto;
  width: 220px;
  height: 220px;
  border-radius: 50%;
  background: var(--team-accent-soft);
}

.hero-kicker {
  color: var(--team-accent);
  letter-spacing: 0.16em;
  text-transform: uppercase;
  font-size: 0.74rem;
  font-weight: 700;
  margin-bottom: 0.35rem;
}

.hero h1 {
  font-family: "Playfair Display", Georgia, serif;
  font-size: 2.35rem;
  line-height: 1.05;
  margin: 0;
  color: #FFFFFF;
}

.hero-copy {
  margin: 0.45rem 0 0.9rem 0;
  color: rgba(244, 239, 230, 0.86);
  max-width: 42rem;
}

.hero-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.hero-chip {
  border: 1px solid var(--team-accent);
  background: rgba(10, 22, 40, 0.28);
  color: #FFFFFF;
  border-radius: 999px;
  padding: 0.22rem 0.75rem;
  font-size: 0.86rem;
  font-weight: 600;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.8rem;
  margin: 0.2rem 0 1.1rem 0;
}

.kpi-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.kpi-grid.cols-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.kpi-grid.cols-6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }

@media (max-width: 980px) {
  .kpi-grid.cols-4,
  .kpi-grid.cols-5,
  .kpi-grid.cols-6 {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.kpi-card {
  background: rgba(255, 255, 255, 0.86);
  border: 1px solid rgba(16, 24, 42, 0.06);
  border-top: 3px solid var(--team-primary);
  border-radius: 16px;
  padding: 0.85rem 0.95rem 0.8rem 0.95rem;
  box-shadow: 0 10px 24px rgba(16, 24, 42, 0.05);
}

.kpi-card.navy { border-top-color: var(--team-secondary); }
.kpi-card.gold { border-top-color: var(--team-accent); }

.kpi-label {
  color: #5C6778;
  font-size: 0.74rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-weight: 700;
}

.kpi-value {
  font-family: "Playfair Display", Georgia, serif;
  font-size: 1.7rem;
  line-height: 1.15;
  color: #10182A;
  margin-top: 0.2rem;
  white-space: nowrap;
}

.section-title {
  font-family: "Playfair Display", Georgia, serif;
  font-size: 1.55rem;
  margin: 0.4rem 0 0.15rem 0;
  color: #10182A;
}

.section-caption {
  color: #5C6778;
  margin: 0 0 0.8rem 0;
}

.form-row {
  display: flex;
  gap: 0.4rem;
  align-items: center;
  margin: 0.15rem 0 1rem 0;
}

.form-label {
  color: #5C6778;
  font-size: 0.82rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  margin-right: 0.25rem;
}

.form-pill {
  width: 1.7rem;
  height: 1.7rem;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 0.82rem;
  color: #FFFFFF;
}

.form-pill.win { background: var(--team-primary); color: var(--team-on-primary); }
.form-pill.draw { background: #C4A35A; color: #10182A; }
.form-pill.loss { background: var(--team-secondary); }

.note-card {
  background: rgba(255, 255, 255, 0.72);
  border-left: 3px solid var(--team-accent);
  border-radius: 12px;
  padding: 0.8rem 1rem;
  color: #3C4656;
  margin-bottom: 1rem;
}

[data-testid="stDataFrame"] {
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid rgba(16, 24, 42, 0.08);
  box-shadow: 0 10px 24px rgba(16, 24, 42, 0.04);
}

div[data-testid="stPlotlyChart"] {
  background: rgba(255, 255, 255, 0.78);
  border-radius: 18px;
  padding: 0.4rem 0.4rem 0.1rem 0.4rem;
  border: 1px solid rgba(16, 24, 42, 0.06);
}
"""


def inject_theme(palette: TeamPalette = DEFAULT_PALETTE) -> None:
    variables = f"""
    :root {{
      --team-primary: {palette.primary};
      --team-secondary: {palette.secondary};
      --team-accent: {palette.accent};
      --team-on-primary: {palette.on_primary};
      --hero-from: {palette.hero_from};
      --hero-to: {palette.hero_to};
      --team-primary-soft: {hex_to_rgba(palette.primary, 0.12)};
      --team-secondary-soft: {hex_to_rgba(palette.secondary, 0.12)};
      --team-accent-soft: {hex_to_rgba(palette.accent, 0.28)};
    }}
    """
    st.markdown(
        f"<style>{FONT_IMPORT}{variables}{THEME_CSS}</style>",
        unsafe_allow_html=True,
    )


def render_sidebar_brand(team_name: str | None = None) -> None:
    subtitle = escape(team_name) if team_name else "La Liga · local"
    st.sidebar.markdown(
        f"""
        <div class="side-brand">
          <div class="side-mark"></div>
          <div>
            <div class="side-title">La Liga Analytics</div>
            <div class="side-sub">{subtitle}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(
    *,
    season_label: str,
    team_name: str,
    page: str,
    position: str | None = None,
    points: str | None = None,
) -> None:
    chips = [f'<span class="hero-chip">{escape(page)}</span>']
    if position:
        chips.append(f'<span class="hero-chip">{escape(position)}º</span>')
    if points:
        chips.append(f'<span class="hero-chip">{escape(points)} pts</span>')
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-kicker">La Liga Analytics · {escape(season_label)}</div>
          <h1>{escape(team_name)}</h1>
          <p class="hero-copy">
            Posición, puntos, forma y partidos del club seleccionado.
          </p>
          <div class="hero-chips">{"".join(chips)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpis(items: list[tuple[str, str]], accents: list[str] | None = None) -> None:
    cards: list[str] = []
    for index, (label, value) in enumerate(items):
        accent = ""
        if accents and index < len(accents) and accents[index]:
            accent = f" {accents[index]}"
        cards.append(
            f'<div class="kpi-card{accent}">'
            f'<div class="kpi-label">{escape(label)}</div>'
            f'<div class="kpi-value">{escape(str(value))}</div>'
            "</div>"
        )
    count = len(items)
    grid_class = f"kpi-grid cols-{count}" if count in {4, 5, 6} else "kpi-grid"
    st.markdown(
        f'<div class="{grid_class}">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )


def section_header(title: str, caption: str | None = None) -> None:
    st.markdown(f'<h2 class="section-title">{escape(title)}</h2>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<p class="section-caption">{escape(caption)}</p>', unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="note-card">{escape(text)}</div>', unsafe_allow_html=True)


def form_pills_html(results: str, points: int | None = None) -> str:
    pills = []
    for char in results:
        css = RESULT_CLASS.get(char, "draw")
        pills.append(f'<span class="form-pill {css}">{escape(char)}</span>')
    suffix = f'<span class="form-label">{points} pts</span>' if points is not None else ""
    return (
        '<div class="form-row"><span class="form-label">Últimos 5</span>'
        + "".join(pills)
        + suffix
        + "</div>"
    )


def render_form(results: str, points: int | None = None) -> None:
    st.markdown(form_pills_html(results, points), unsafe_allow_html=True)


def style_figure(figure: go.Figure, *, height: int | None = None) -> go.Figure:
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=CHART_FONT, color=INK, size=13),
        title_font=dict(family="Playfair Display, Georgia, serif", size=20, color=INK),
        margin=dict(l=16, r=24, t=58, b=56),
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0),
        xaxis=dict(gridcolor="rgba(16,24,42,0.08)", zeroline=False),
        yaxis=dict(gridcolor="rgba(16,24,42,0.08)", zeroline=False),
    )
    if height is not None:
        figure.update_layout(height=height)
    return figure
