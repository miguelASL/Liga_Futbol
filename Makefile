UV ?= uv
DBT_DIR := dbt

.PHONY: install pipeline ingest transform export dashboard test lint dbt-docs clean

install:
	$(UV) sync

pipeline:
	$(UV) run python -m barcelona_analytics pipeline --offline

ingest:
	$(UV) run python -m barcelona_analytics ingest --offline

transform:
	$(UV) run python -m barcelona_analytics transform

export:
	$(UV) run python -m barcelona_analytics export

dashboard:
	$(UV) run python -m barcelona_analytics dashboard

test:
	$(UV) run pytest
	$(UV) run python -m barcelona_analytics transform
	cd $(DBT_DIR) && $(UV) run dbt test --profiles-dir .

lint:
	$(UV) run ruff check src tests
	$(UV) run ruff format --check src tests

dbt-docs:
	cd $(DBT_DIR) && $(UV) run dbt docs generate --profiles-dir .

clean:
	$(UV) run python -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in ['data/warehouse','data/bronze','data/gold','dbt/target','dbt/logs','.pytest_cache','.ruff_cache']]"
