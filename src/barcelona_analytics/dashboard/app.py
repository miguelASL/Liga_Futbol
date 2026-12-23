from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from barcelona_analytics.dashboard.colors import (
    TeamPalette,
    chart_colors,
    hex_to_rgba,
    palette_for,
)
from barcelona_analytics.dashboard.data import (
    BARCELONA_TEAM_ID,
    GoldDataError,
    available_seasons,
    filter_tables_by_season,
    gold_source,
    latest_season,
    load_gold_tables,
    season_label,
    team_lookup,
    teams_in_season,
    with_team_names,
)
from barcelona_analytics.dashboard.metrics import (
    cumulative_points,
    format_decimal,
    monthly_played,
    result_distribution,
    team_kpis,
    team_performance,
    venue_split,
)
from barcelona_analytics.dashboard.refresh import PipelineRefreshError, run_pipeline_update
from barcelona_analytics.dashboard.theme import (
    MUTED_NAVY,
    inject_theme,
    note,
    render_form,
    render_hero,
    render_kpis,
    render_sidebar_brand,
    section_header,
    style_figure,
)

st.set_page_config(
    page_title="La Liga Analytics",
    page_icon="⚽",
    layout="wide",
)


@st.cache_data(show_spinner="Cargando tablas gold...")
def cached_gold() -> dict[str, pd.DataFrame]:
    return load_gold_tables()


def _selected_team_name(tables: dict[str, pd.DataFrame], team_id: str) -> str:
    return team_lookup(tables["dim_team"]).get(team_id, team_id)


def _as_ints(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    formatted = frame.copy()
    for column in columns:
        if column in formatted.columns:
            formatted[column] = formatted[column].astype(int)
    return formatted


def _style_rank_table(
    frame: pd.DataFrame,
    selected_name: str,
    palette: TeamPalette,
) -> pd.io.formats.style.Styler:
    highlight = hex_to_rgba(palette.primary, 0.16)

    def _row(row: pd.Series) -> list[str]:
        if row["Equipo"] == selected_name:
            return [f"background-color: {highlight}; font-weight: 700"] * len(row)
        position = int(row["Pos"])
        if position <= 4:
            return ["background-color: #F8F1DC"] * len(row)
        if position >= 18:
            return ["background-color: #EEF1F5"] * len(row)
        return [""] * len(row)

    numeric = [column for column in frame.columns if column != "Equipo"]
    return _as_ints(frame, numeric).style.apply(_row, axis=1)


def _style_results(frame: pd.DataFrame, palette: TeamPalette) -> pd.io.formats.style.Styler:
    def _result(value: str) -> str:
        if value == "W":
            return f"color:{palette.primary};font-weight:700"
        if value == "D":
            return "color:#8A7020;font-weight:700"
        if value == "L":
            return f"color:{palette.secondary};font-weight:700"
        return ""

    return frame.style.map(_result, subset=["Res"])


def league_page(
    tables: dict[str, pd.DataFrame],
    *,
    season: str,
    selected_team_id: str,
    palette: TeamPalette,
) -> None:
    league = tables["mart_league_table"].sort_values("table_rank")
    matches_played = len(tables["fact_match"])
    selected_name = _selected_team_name(tables, selected_team_id)
    section_header(
        "Clasificación de La Liga",
        f"Temporada {season_label(season)} · {matches_played} partidos disputados de 380.",
    )
    display = league.rename(
        columns={
            "table_rank": "Pos",
            "canonical_name": "Equipo",
            "played": "PJ",
            "won": "PG",
            "drawn": "PE",
            "lost": "PP",
            "goals_for": "GF",
            "goals_against": "GC",
            "goal_difference": "DG",
            "points": "Pts",
        }
    )[["Pos", "Equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "Pts"]]
    st.dataframe(
        _style_rank_table(display, selected_name, palette),
        hide_index=True,
        use_container_width=True,
    )

    chart_frame = league.sort_values("points")
    selected_chart = chart_colors(palette)
    colors = [
        selected_chart.primary if team_id == selected_team_id else MUTED_NAVY
        for team_id in chart_frame["team_id"]
    ]
    figure = go.Figure(
        go.Bar(
            x=chart_frame["points"],
            y=chart_frame["canonical_name"],
            orientation="h",
            marker_color=colors,
            text=chart_frame["points"].astype(int),
            textposition="outside",
        )
    )
    figure.update_layout(title="Puntos por equipo", xaxis_title="Puntos", yaxis_title="")
    st.plotly_chart(style_figure(figure, height=640), use_container_width=True)


def team_page(
    tables: dict[str, pd.DataFrame],
    *,
    season: str,
    team_id: str,
    palette: TeamPalette,
) -> None:
    teams = tables["dim_team"]
    selected_name = _selected_team_name(tables, team_id)

    matches = with_team_names(
        tables["fact_team_match"].loc[tables["fact_team_match"]["team_id"] == team_id],
        teams,
    )
    kpis = team_kpis(matches)
    rank = tables["mart_league_table"].loc[
        tables["mart_league_table"]["team_id"] == team_id, "table_rank"
    ]
    position = int(rank.iloc[0]) if not rank.empty else None
    form = tables["mart_team_form"].loc[tables["mart_team_form"]["team_id"] == team_id]

    section_header(f"Temporada {season_label(season)}", selected_name)
    render_kpis(
        [
            ("Posición", str(position) if position is not None else "—"),
            ("Puntos", str(kpis["points"])),
            ("PJ", str(kpis["played"])),
            ("PG/PE/PP", f"{kpis['won']}/{kpis['drawn']}/{kpis['lost']}"),
            ("DG", str(kpis["goal_difference"])),
            ("Pts/partido", format_decimal(kpis["points_per_match"])),
        ],
        accents=["", "navy", "", "gold", "navy", ""],
    )
    if not form.empty:
        render_form(str(form.iloc[0]["last_5_results"]), int(form.iloc[0]["last_5_points"]))

    monthly = monthly_played(tables["mart_team_monthly"], team_id, season=season)
    chart = chart_colors(palette)
    left, right = st.columns(2)
    with left:
        monthly_fig = px.line(
            monthly,
            x="month_name",
            y="avg_points",
            markers=True,
            title="Media de puntos por mes",
        )
        monthly_fig.update_traces(line_color=chart.primary, marker=dict(size=9))
        monthly_fig.update_layout(
            yaxis_title="Puntos por partido",
            xaxis_title="",
            yaxis_range=[0, 3.1],
        )
        st.plotly_chart(style_figure(monthly_fig), use_container_width=True)
        st.caption("Los meses sin partidos quedan fuera de la serie; no se imputan como media 0.")
    with right:
        cumulative = cumulative_points(matches)
        cum_fig = px.line(
            cumulative,
            x="match_number",
            y="cumulative_points",
            markers=True,
            title="Puntos acumulados",
        )
        cum_fig.update_traces(line_color=chart.secondary, marker=dict(size=8))
        cum_fig.update_layout(xaxis_title="Partido", yaxis_title="Puntos")
        st.plotly_chart(style_figure(cum_fig), use_container_width=True)

    dist = result_distribution(matches)
    dist_fig = px.bar(
        dist,
        x="resultado",
        y="partidos",
        title="Distribución de resultados",
        color="resultado",
        color_discrete_map={
            "Victoria": chart.primary,
            "Empate": chart.accent,
            "Derrota": chart.secondary,
        },
    )
    st.plotly_chart(style_figure(dist_fig, height=380), use_container_width=True)

    match_table = matches.sort_values("match_date")[
        ["match_date", "opponent_name", "is_home", "goals_for", "goals_against", "result", "points"]
    ].rename(
        columns={
            "match_date": "Fecha",
            "opponent_name": "Rival",
            "is_home": "Local",
            "goals_for": "GF",
            "goals_against": "GC",
            "result": "Res",
            "points": "Pts",
        }
    )
    match_table["Fecha"] = match_table["Fecha"].dt.strftime("%Y-%m-%d")
    match_table["Local"] = match_table["Local"].map({True: "Sí", False: "No"})
    match_table = _as_ints(match_table, ["GF", "GC", "Pts"])
    st.dataframe(_style_results(match_table, palette), hide_index=True, use_container_width=True)


def compare_page(
    tables: dict[str, pd.DataFrame],
    *,
    season: str,
    default_team_id: str,
) -> None:
    teams = tables["dim_team"].sort_values("canonical_name")
    names = teams["canonical_name"].tolist()
    default_name = team_lookup(teams).get(default_team_id, names[0])
    left_name, right_name = st.columns(2)
    team_a = left_name.selectbox(
        "Equipo A",
        names,
        index=names.index(default_name) if default_name in names else 0,
    )
    default_b = "Real Madrid" if default_name != "Real Madrid" else "FC Barcelona"
    team_b = right_name.selectbox(
        "Equipo B",
        names,
        index=names.index(default_b) if default_b in names else 0,
    )

    id_a = teams.loc[teams["canonical_name"] == team_a, "team_id"].iloc[0]
    id_b = teams.loc[teams["canonical_name"] == team_b, "team_id"].iloc[0]
    palette_a = palette_for(id_a)
    palette_b = palette_for(id_b)
    matches = tables["fact_team_match"]
    kpis_a = team_kpis(matches.loc[matches["team_id"] == id_a])
    kpis_b = team_kpis(matches.loc[matches["team_id"] == id_b])

    section_header(f"{team_a} vs {team_b}", f"Temporada {season_label(season)}")
    render_kpis(
        [
            (f"Puntos {team_a}", str(kpis_a["points"])),
            (f"Puntos {team_b}", str(kpis_b["points"])),
            (f"DG {team_a}", str(kpis_a["goal_difference"])),
            (f"DG {team_b}", str(kpis_b["goal_difference"])),
        ],
        accents=["", "navy", "gold", "navy"],
    )
    compare = pd.DataFrame(
        {
            "Métrica": [
                "Puntos",
                "Victorias",
                "Empates",
                "Derrotas",
                "GF",
                "GC",
                "DG",
                "Pts/partido",
            ],
            team_a: [
                kpis_a["points"],
                kpis_a["won"],
                kpis_a["drawn"],
                kpis_a["lost"],
                kpis_a["goals_for"],
                kpis_a["goals_against"],
                kpis_a["goal_difference"],
                format_decimal(kpis_a["points_per_match"]),
            ],
            team_b: [
                kpis_b["points"],
                kpis_b["won"],
                kpis_b["drawn"],
                kpis_b["lost"],
                kpis_b["goals_for"],
                kpis_b["goals_against"],
                kpis_b["goal_difference"],
                format_decimal(kpis_b["points_per_match"]),
            ],
        }
    )
    compare[team_a] = compare[team_a].astype(str)
    compare[team_b] = compare[team_b].astype(str)
    st.dataframe(compare, hide_index=True, use_container_width=True)

    monthly_a = monthly_played(tables["mart_team_monthly"], id_a, season=season).assign(
        equipo=team_a
    )
    monthly_b = monthly_played(tables["mart_team_monthly"], id_b, season=season).assign(
        equipo=team_b
    )
    monthly = pd.concat([monthly_a, monthly_b], ignore_index=True)
    monthly_fig = px.line(
        monthly,
        x="month_name",
        y="avg_points",
        color="equipo",
        markers=True,
        title="Media de puntos por mes",
        color_discrete_sequence=[
            chart_colors(palette_a).primary,
            chart_colors(palette_b).primary,
        ],
    )
    st.plotly_chart(style_figure(monthly_fig), use_container_width=True)

    h2h = tables["mart_head_to_head"]
    pair = h2h.loc[(h2h["team_id"] == id_a) & (h2h["opponent_team_id"] == id_b)]
    section_header("Cara a cara", "Perspectiva del equipo A")
    if pair.empty:
        st.info("No hay partidos entre estos equipos en el extracto.")
    else:
        row = pair.iloc[0]
        render_kpis(
            [
                ("Partidos", str(int(row["matches"]))),
                ("Victorias A", str(int(row["wins"]))),
                ("Empates", str(int(row["draws"]))),
                ("Victorias B", str(int(row["losses"]))),
                ("Goles A-B", f"{int(row['goals_for'])}-{int(row['goals_against'])}"),
            ]
        )


def performance_page(
    tables: dict[str, pd.DataFrame],
    *,
    season: str,
    team_id: str,
    palette: TeamPalette,
) -> None:
    teams = tables["dim_team"]
    selected_name = _selected_team_name(tables, team_id)
    matches = with_team_names(
        tables["fact_team_match"].loc[tables["fact_team_match"]["team_id"] == team_id],
        teams,
    ).sort_values("match_date")
    stats = team_performance(matches)
    accuracy = (
        f"{format_decimal((stats['shot_accuracy'] or 0) * 100, 1)} %"
        if stats["shot_accuracy"] is not None
        else "—"
    )

    section_header(
        "Rendimiento",
        f"{selected_name} · temporada {season_label(season)} · tiros, córners y disciplina",
    )
    render_kpis(
        [
            ("Tiros/partido", format_decimal(stats["shots_per_match"])),
            ("A puerta", format_decimal(stats["shots_on_target_per_match"])),
            ("Precisión", accuracy),
            ("Córners", format_decimal(stats["corners_per_match"])),
            ("Porterías a cero", str(stats["clean_sheets"])),
            ("Amarillas", str(stats["yellow_cards"])),
        ],
        accents=["", "navy", "gold", "", "navy", "gold"],
    )

    chart = chart_colors(palette)
    comparison = pd.DataFrame(
        {
            "métrica": ["Goles", "Tiros", "A puerta", "Córners"],
            "A favor": [
                stats["goals_for"],
                stats["shots_for"],
                stats["shots_on_target_for"],
                stats["corners_for"],
            ],
            "En contra": [
                stats["goals_against"],
                stats["shots_against"],
                stats["shots_on_target_against"],
                stats["corners_against"],
            ],
        }
    )
    left, right = st.columns(2)
    with left:
        volume_fig = go.Figure()
        volume_fig.add_bar(
            name="A favor",
            x=comparison["métrica"],
            y=comparison["A favor"],
            marker_color=chart.primary,
        )
        volume_fig.add_bar(
            name="En contra",
            x=comparison["métrica"],
            y=comparison["En contra"],
            marker_color=chart.secondary,
        )
        volume_fig.update_layout(title="Volumen a favor y en contra", barmode="group")
        st.plotly_chart(style_figure(volume_fig, height=420), use_container_width=True)
    with right:
        shots = matches.copy()
        shots["partido"] = range(1, len(shots) + 1)
        shots_fig = px.line(
            shots,
            x="partido",
            y=["shots_for", "shots_against"],
            markers=True,
            title="Tiros por partido",
            color_discrete_sequence=[chart.primary, chart.secondary],
        )
        shots_fig.update_layout(xaxis_title="Partido", yaxis_title="Tiros")
        shots_fig.for_each_trace(
            lambda trace: trace.update(
                name={"shots_for": "A favor", "shots_against": "En contra"}.get(
                    trace.name, trace.name
                )
            )
        )
        st.plotly_chart(style_figure(shots_fig, height=420), use_container_width=True)

    split = venue_split(matches).rename(
        columns={
            "sede": "Sede",
            "pj": "PJ",
            "puntos": "Pts",
            "gf": "GF",
            "gc": "GC",
            "tiros": "Tiros",
            "puerta": "A puerta",
        }
    )
    section_header("Local y visitante")
    st.dataframe(_as_ints(split, ["PJ", "Pts", "GF", "GC", "Tiros", "A puerta"]), hide_index=True)

    match_table = matches[
        [
            "match_date",
            "opponent_name",
            "is_home",
            "goals_for",
            "goals_against",
            "shots_for",
            "shots_on_target_for",
            "corners_for",
            "yellow_cards",
            "red_cards",
        ]
    ].rename(
        columns={
            "match_date": "Fecha",
            "opponent_name": "Rival",
            "is_home": "Local",
            "goals_for": "GF",
            "goals_against": "GC",
            "shots_for": "Tiros",
            "shots_on_target_for": "Puerta",
            "corners_for": "Córners",
            "yellow_cards": "TA",
            "red_cards": "TR",
        }
    )
    match_table["Fecha"] = match_table["Fecha"].dt.strftime("%Y-%m-%d")
    match_table["Local"] = match_table["Local"].map({True: "Sí", False: "No"})
    match_table = _as_ints(
        match_table,
        ["GF", "GC", "Tiros", "Puerta", "Córners", "TA", "TR"],
    )
    st.dataframe(match_table, hide_index=True, use_container_width=True)


def overview_page(
    tables: dict[str, pd.DataFrame],
    *,
    season: str,
    team_id: str,
    palette: TeamPalette,
) -> None:
    league = tables["mart_league_table"]
    team_row = league.loc[league["team_id"] == team_id]
    matches = tables["fact_match"]
    team_matches = tables["fact_team_match"].loc[tables["fact_team_match"]["team_id"] == team_id]
    kpis = team_kpis(team_matches)
    team_name = _selected_team_name(tables, team_id)
    form = tables["mart_team_form"].loc[tables["mart_team_form"]["team_id"] == team_id]
    section_header(f"Resumen {season_label(season)}", team_name)
    if team_row.empty:
        st.warning(f"{team_name} no aparece en la clasificación de esta temporada.")
        position = "—"
        points = "—"
    else:
        position = str(int(team_row.iloc[0]["table_rank"]))
        points = str(int(team_row.iloc[0]["points"]))
    render_kpis(
        [
            ("Posición", position),
            ("Puntos", points),
            ("PJ", str(kpis["played"])),
            ("GF", str(kpis["goals_for"])),
            ("GC", str(kpis["goals_against"])),
        ],
        accents=["", "navy", "gold", "", "navy"],
    )
    if not form.empty:
        render_form(str(form.iloc[0]["last_5_results"]), int(form.iloc[0]["last_5_points"]))
    note(
        "Elige temporada y equipo en la barra lateral para ver clasificación, "
        "forma, rendimiento y comparativas de cualquier club."
    )
    top = (
        league.sort_values("table_rank")[
            ["table_rank", "canonical_name", "played", "points", "goal_difference"]
        ]
        .head(5)
        .rename(
            columns={
                "table_rank": "Pos",
                "canonical_name": "Equipo",
                "played": "PJ",
                "points": "Pts",
                "goal_difference": "DG",
            }
        )
    )
    st.dataframe(
        _style_rank_table(top, team_name, palette),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(f"Partidos de liga en el extracto: {len(matches)}.")


def _refresh_pipeline() -> None:
    with st.spinner("Descargando partidos y reconstruyendo el warehouse..."):
        run_pipeline_update()
    cached_gold.clear()
    st.session_state["pipeline_updated"] = True
    st.rerun()


def main() -> None:
    inject_theme()

    try:
        tables = cached_gold()
        source = gold_source()
    except GoldDataError as exc:
        st.error(str(exc))
        if st.button("Actualizar datos"):
            try:
                _refresh_pipeline()
            except PipelineRefreshError as refresh_exc:
                st.error(str(refresh_exc))
        st.stop()

    seasons = available_seasons(tables)
    default_season = latest_season(tables)
    render_sidebar_brand()
    st.sidebar.markdown("**Filtros**")
    season = st.sidebar.selectbox(
        "Temporada",
        seasons,
        index=seasons.index(default_season),
        format_func=season_label,
    )
    season_teams = teams_in_season(tables, season)
    team_labels = season_teams["canonical_name"].tolist()
    default_team_name = team_lookup(season_teams).get(
        BARCELONA_TEAM_ID,
        team_labels[0] if team_labels else "",
    )
    selected_name = st.sidebar.selectbox(
        "Equipo",
        team_labels,
        index=team_labels.index(default_team_name) if default_team_name in team_labels else 0,
        key=f"team_{season}",
    )
    team_id = season_teams.loc[season_teams["canonical_name"] == selected_name, "team_id"].iloc[0]
    palette = palette_for(team_id)
    inject_theme(palette)

    season_tables = filter_tables_by_season(tables, season)
    season_tables["dim_team"] = season_teams

    st.sidebar.markdown("**Navegación**")
    page = st.sidebar.radio(
        "Sección",
        ["Resumen", "Liga / Clasificación", "Temporada", "Comparativa", "Rendimiento"],
        label_visibility="collapsed",
    )
    st.sidebar.caption(f"Fuente gold: {source}")
    st.sidebar.caption("Actualizar descarga los partidos más recientes y reconstruye el warehouse.")
    if st.session_state.pop("pipeline_updated", False):
        st.sidebar.success("Datos actualizados.")
    if st.sidebar.button("Actualizar datos"):
        try:
            _refresh_pipeline()
        except PipelineRefreshError as exc:
            st.sidebar.error(str(exc))

    team_row = season_tables["mart_league_table"].loc[
        season_tables["mart_league_table"]["team_id"] == team_id
    ]
    position = str(int(team_row.iloc[0]["table_rank"])) if not team_row.empty else None
    points = str(int(team_row.iloc[0]["points"])) if not team_row.empty else None
    render_hero(
        season_label=season_label(season),
        team_name=selected_name,
        page=page,
        position=position,
        points=points,
    )

    if page == "Resumen":
        overview_page(season_tables, season=season, team_id=team_id, palette=palette)
    elif page == "Liga / Clasificación":
        league_page(
            season_tables,
            season=season,
            selected_team_id=team_id,
            palette=palette,
        )
    elif page == "Temporada":
        team_page(season_tables, season=season, team_id=team_id, palette=palette)
    elif page == "Comparativa":
        compare_page(season_tables, season=season, default_team_id=team_id)
    else:
        performance_page(season_tables, season=season, team_id=team_id, palette=palette)


if __name__ == "__main__":
    main()
