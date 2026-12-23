# Dashboard Streamlit

El informe se sirve en local con Streamlit y lee las tablas gold.

## Arranque

1. Ejecuta el pipeline para regenerar el warehouse y los extractos. Sin `--season`, carga todas las temporadas con seed local:

```powershell
uv run python -m barcelona_analytics pipeline --offline
```

2. Lanza el dashboard:

```powershell
uv run python -m barcelona_analytics dashboard
```

3. Abre [http://localhost:8501](http://localhost:8501).

## Refresh

**Actualizar datos** lanza el pipeline con red: descarga el `SP1.csv` más reciente, reconstruye bronze/silver/gold y recarga el dashboard.

También puedes actualizar a mano:

1. Vuelve a lanzar `pipeline` sin `--offline`.
2. Reinicia el proceso de Streamlit.

El dashboard prefiere `data/warehouse/barcelona.duckdb`. Si el warehouse no está, carga `data/gold/*.parquet`.

## Diseño

La interfaz cambia de color según el club elegido: cabecera, tarjetas, forma reciente
y gráficos usan la paleta de ese equipo. El club seleccionado queda resaltado
en la clasificación. Si un color de la paleta es blanco, el gráfico usa otro tono
visible sobre el fondo claro.

## Filtros

En la barra lateral eliges **temporada** y **equipo**. El valor por defecto es la temporada más reciente y el FC Barcelona. Cualquier club de esa liga se puede consultar en todas las páginas.

## Páginas

| Página | Contenido |
| --- | --- |
| Resumen | Posición, puntos, goles y forma del equipo seleccionado |
| Liga / Clasificación | Tabla completa y puntos por equipo; el club elegido queda resaltado |
| Temporada | Forma, evolución y partidos del equipo seleccionado |
| Comparativa | Dos equipos y cara a cara |
| Rendimiento | Tiros, tiros a puerta, córners, porterías a cero y disciplina |

## Notas de negocio

- Puntos, victorias y diferencia de goles salen de `fact_team_match`.
- Un mes sin partidos no aparece como media 0.
- El rendimiento sale de `fact_team_match`: tiros, córners y tarjetas de cada club.
- La plantilla del Barça sigue en el warehouse, pero el dashboard prioriza métricas disponibles para todos los equipos.
