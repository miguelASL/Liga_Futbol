# Diccionario de datos gold

Todas las tablas viven en el esquema `gold` de `data/warehouse/barcelona.duckdb` y se exportan a `data/gold/`.

## Dimensiones

### `dim_date`

| Columna | Tipo | Descripción |
| --- | --- | --- |
| date_key | entero | Clave `YYYYMMDD` |
| date | fecha | Día natural entre el primer y el último partido |
| year, month, day | entero | Componentes de calendario |
| year_month | texto | `YYYY-MM` |
| month_name | texto | Nombre del mes en español |
| weekday_number | entero | Día de la semana según DuckDB |
| season | texto | Temporada `YYYY-YY` |

### `dim_team`

| Columna | Tipo | Descripción |
| --- | --- | --- |
| team_id | texto | Identificador estable (`barcelona`, `real_madrid`, …) |
| source_name | texto | Nombre en Football-Data (`Ath Madrid`, `Barcelona`) |
| canonical_name | texto | Nombre de negocio (`Atletico de Madrid`, `FC Barcelona`) |
| short_name | texto | Etiqueta corta para tablas y ejes |

### `dim_player`

| Columna | Tipo | Descripción |
| --- | --- | --- |
| player_id | texto | `md5(season \| player_name)` |
| season | texto | Temporada del snapshot |
| shirt_number | entero | Dorsal |
| player_name | texto | Nombre en la plantilla |
| nationality | texto | Nacionalidad declarada |
| preferred_foot | texto | Pie dominante |
| height_m | decimal | Altura en metros |
| previous_club | texto | Club de procedencia |

### `dim_position`

| Columna | Tipo | Descripción |
| --- | --- | --- |
| position_id | texto | Identificador (`portero`, `pivote`, …) |
| position_name | texto | Posición de la plantilla |
| position_group | texto | Portero, Defensa, Centrocampista, Delantero |
| position_group_order | entero | Orden de grupo para visualización |

## Hechos

### `fact_match`

Una fila por partido.

| Columna | Tipo | Descripción |
| --- | --- | --- |
| match_id | texto | Hash de temporada, fecha, local y visitante |
| season | texto | Temporada |
| date_key | entero | FK a `dim_date` |
| match_date | fecha | Fecha del partido |
| kickoff_time | texto | Hora de inicio |
| home_team_id, away_team_id | texto | FK a `dim_team` |
| home_goals, away_goals | entero | Goles a tiempo completo |
| full_time_result | texto | `H`, `D` o `A` |
| home_ht_goals, away_ht_goals | entero | Goles al descanso |
| half_time_result | texto | Resultado al descanso |
| home_shots, away_shots | entero | Tiros |
| home_shots_on_target, away_shots_on_target | entero | Tiros a puerta |
| home_fouls, away_fouls | entero | Faltas |
| home_corners, away_corners | entero | Córners |
| home_yellow_cards, away_yellow_cards | entero | Amarillas |
| home_red_cards, away_red_cards | entero | Rojas |
| total_goals | entero | Suma de goles |

### `fact_team_match`

Dos filas por partido: perspectiva local y visitante. Es el grano para puntos, forma y clasificación.

| Columna | Tipo | Descripción |
| --- | --- | --- |
| team_match_id | texto | `match_id \| team_id` |
| match_id | texto | FK a `fact_match` |
| season | texto | Temporada |
| date_key | entero | FK a `dim_date` |
| match_date | fecha | Fecha |
| team_id | texto | Equipo de la fila |
| opponent_team_id | texto | Rival |
| is_home | booleano | `true` si jugó en casa |
| goals_for, goals_against | entero | Goles a favor y en contra |
| goal_difference | entero | `goals_for - goals_against` |
| shots_for, shots_against | entero | Tiros |
| shots_on_target_for, shots_on_target_against | entero | Tiros a puerta |
| corners_for, corners_against | entero | Córners |
| yellow_cards, red_cards | entero | Tarjetas del equipo |
| result | texto | `W`, `D` o `L` |
| points | entero | 3, 1 o 0 |

### `fact_squad_snapshot`

Una fila por jugador y temporada de snapshot. `player_id` incluye la temporada.

| Columna | Tipo | Descripción |
| --- | --- | --- |
| player_id | texto | FK a `dim_player` |
| season | texto | Temporada |
| snapshot_date | fecha | Fecha del snapshot (`2025-01-15`) |
| shirt_number | entero | Dorsal |
| player_name | texto | Nombre |
| position_id | texto | FK a `dim_position` |
| position_name, position_group | texto | Posición y grupo |
| age | entero | Edad en el snapshot |
| nationality | texto | Nacionalidad |
| height_m | decimal | Altura en metros |
| preferred_foot | texto | Pie dominante |
| signed_on | fecha | Fecha de fichaje |
| previous_club | texto | Procedencia |
| contract_until | fecha | Fin de contrato |
| contract_end_year | entero | Año de fin de contrato |
| market_value_eur | decimal | Valor de mercado en euros |

## Marts

### `mart_league_table`

Clasificación por temporada. Grano `(season, team_id)`. Desempate: puntos, diferencia de goles, goles a favor, nombre.

### `mart_team_form`

Últimos cinco partidos de cada equipo: `last_5_results`, `last_5_points`, `last_5_played`.

### `mart_team_monthly`

Serie mensual por equipo. Si el equipo no jugó ese mes, `matches_played`, `avg_points` y el resto de métricas quedan `NULL`.

### `mart_head_to_head`

Agregado de enfrentamientos desde la perspectiva de `team_id` frente a `opponent_team_id`.

### `mart_squad_kpis`

KPIs del snapshot: número de jugadores, valor total, edad media, altura media, nacionalidades y rango de contratos.

## Lineage

```text
bronze.matches  → silver.stg_matches → gold.fact_match → gold.fact_team_match
                                                      → gold.mart_league_table
                                                      → gold.mart_team_form
                                                      → gold.mart_team_monthly
                                                      → gold.mart_head_to_head
bronze.squad    → silver.stg_squad   → gold.fact_squad_snapshot → gold.mart_squad_kpis
silver.team_names → gold.dim_team
silver.positions  → gold.dim_position
```
