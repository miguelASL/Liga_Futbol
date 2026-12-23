from __future__ import annotations

import subprocess
import sys

from barcelona_analytics.paths import ROOT

PIPELINE_TIMEOUT_SECONDS = 600


class PipelineRefreshError(RuntimeError):
    """Raised when the dashboard cannot rebuild the warehouse."""


def pipeline_command() -> list[str]:
    return [sys.executable, "-m", "barcelona_analytics", "pipeline"]


def run_pipeline_update(*, timeout_seconds: int = PIPELINE_TIMEOUT_SECONDS) -> str:
    try:
        completed = subprocess.run(
            pipeline_command(),
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PipelineRefreshError(
            "La actualización ha tardado demasiado y se ha cancelado."
        ) from exc
    except OSError as exc:
        raise PipelineRefreshError(f"No se ha podido lanzar el pipeline: {exc}") from exc

    output = "\n".join(
        part.strip() for part in (completed.stdout, completed.stderr) if part and part.strip()
    )
    if completed.returncode != 0:
        detail = output[-1200:] if output else "sin detalle"
        raise PipelineRefreshError(f"El pipeline ha fallado.\n{detail}")
    return output
