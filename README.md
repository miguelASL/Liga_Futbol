# FC Barcelona Analytics

Pipeline local de data engineering para unificar los resultados de La Liga (2024/25 y 2026/27) y el snapshot de plantilla del FC Barcelona. El producto corre en el portátil: Python, DuckDB, dbt y un dashboard Streamlit. En el dashboard se puede elegir temporada y cualquier equipo de la liga.

## Problema

El análisis original vivía en un notebook y en un informe Power BI desconectado:

- El notebook cargaba seis columnas de `SP1.csv`, filtraba al Barcelona y pintaba gráficas.
- El modelo de plantilla parseaba mal el valor de mercado y trataba la altura como si viniera en centímetros.

Este repo deja una sola cadena reproducible: ingesta, capas bronze/silver/gold, calidad, tests y un dashboard sobre el modelo en estrella.

## Arquitectura

```text
CSV locales / Football-Data
        │
        ▼
   Bronze (DuckDB + Parquet)
        │
        ▼
   Silver (dbt: tipos, nombres, euros, metros)
        │
        ▼
   Gold (estrella + marts)
        │
        ├── data/gold/*.parquet|csv
        └── Streamlit
```

- **Bronze**: aterrizaje inmutable de partidos y plantilla, con `ingested_at`, `source_file` y `season`.
- **Silver**: fechas, equipos canónicos, valor de mercado en euros, altura en metros y coherencia del marcador.
- **Gold**: dimensiones, hechos y marts de negocio. El grano `fact_team_match` tiene dos filas por partido (local y visitante).

El warehouse es el fichero `data/warehouse/barcelona.duckdb` (no se versiona). El dashboard lee ese warehouse; si no existe, usa los Parquet de `data/gold/`.

## Requisitos

- Python 3.11 o superior
- [uv](https://docs.astral.sh/uv/)
- Windows, macOS o Linux

```powershell
uv sync
```

Eso crea `.venv`, instala el paquete y las dependencias de desarrollo según `uv.lock`.

## Cómo ejecutar

Pipeline completo, con fallback al seed local si no hay red. Sin `--season` carga todas las temporadas con `SP1.csv` en `data/raw/matches/`:

```powershell
uv run python -m barcelona_analytics pipeline --offline
```

Para una sola temporada:

```powershell
uv run python -m barcelona_analytics pipeline --season 2026-27 --offline
```

Pasos sueltos:

```powershell
uv run python -m barcelona_analytics ingest --offline
uv run python -m barcelona_analytics transform
uv run python -m barcelona_analytics export
```

Dashboard:

```powershell
uv run python -m barcelona_analytics dashboard
```

Abre `http://localhost:8501`. **Actualizar datos** lanza el pipeline con red y recarga el dashboard.

Con Make (Git Bash / WSL):

```bash
make pipeline
make dashboard
make test
```

## Qué muestra el dashboard

- **Filtros**: temporada y cualquier equipo de esa liga (Barça por defecto).
- **Resumen**: posición, puntos, goles y forma del equipo elegido.
- **Liga / Clasificación**: tabla y puntos por equipo.
- **Temporada**: forma, puntos acumulados y partidos del equipo elegido.
- **Comparativa**: dos equipos y el cara a cara.
- **Rendimiento**: tiros, córners, porterías a cero y disciplina de cualquier club.
- Los colores del dashboard cambian con el equipo seleccionado.

Los meses sin partidos no se rellenan con media 0: desaparecen de la serie mensual.

## Calidad y tests

```powershell
uv run ruff check src tests
uv run pytest
cd dbt
uv run dbt test --profiles-dir .
```

La CI de GitHub Actions instala el entorno con `uv sync`, lanza `ruff`, `pytest`, el pipeline offline y los tests de dbt.

Checks principales:

- 20 equipos y clave única `(season, date, home, away)`
- `FTR` coherente con el marcador
- dorsales únicos
- altura de plantilla en metros
- dos filas de `fact_team_match` por partido

## Estructura

```text
.
├── src/barcelona_analytics/   # CLI, ingesta, calidad, export, dashboard
├── pyproject.toml             # dependencias
├── uv.lock                    # entorno reproducible con uv
├── dbt/                       # bronze / silver / gold
├── data/raw/                  # seeds de partidos y plantilla
├── data/gold/                 # extractos CSV/Parquet (generados)
├── data/warehouse/            # DuckDB (generado)
├── notebooks/eda.ipynb        # EDA sobre tablas gold
├── docs/                      # diccionario gold y refresh
├── tests/
└── .github/workflows/ci.yml
```

## Fuentes y limitaciones

- Partidos: [Football-Data](https://www.football-data.co.uk/) `SP1.csv`. Seeds locales en `data/raw/matches/2024-25/` y `data/raw/matches/2026-27/`.
- Plantilla: snapshot documentado en `data/raw/squad/2024-25/squad.csv` (fecha de snapshot `2025-01-15`). No hay scraping de Transfermarkt. El dashboard no muestra plantilla porque solo hay datos del Barça; usa métricas de partido disponibles para todos los equipos.
- 2024/25: el seed local tiene **370 de 380** partidos; un pipeline con red puede completar los 380 si Football-Data ya los publica. 2026/27: temporada en curso; el seed local llega hasta el 21/12/2026.
- Las cuotas de apuestas se conservan en bronze y no entran en gold.
- El dashboard se ejecuta en local con Streamlit.

Más detalle: [docs/data_dictionary.md](docs/data_dictionary.md) y [docs/dashboard.md](docs/dashboard.md).

## Notebook

`notebooks/eda.ipynb` lee las tablas gold después de ejecutar el pipeline.

## Licencia

MIT. Autor: Miguel Ángel Sarmiento Levy.
