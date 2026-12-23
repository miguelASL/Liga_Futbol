from subprocess import CompletedProcess, TimeoutExpired

import pytest

from barcelona_analytics.dashboard.refresh import (
    PipelineRefreshError,
    pipeline_command,
    run_pipeline_update,
)


def test_pipeline_command_downloads_latest_results() -> None:
    command = pipeline_command()
    assert command[-2:] == ["barcelona_analytics", "pipeline"]
    assert "--offline" not in command


def test_run_pipeline_update_returns_output(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_run(*_args, **_kwargs) -> CompletedProcess[str]:
        return CompletedProcess(args=pipeline_command(), returncode=0, stdout="ok", stderr="")

    monkeypatch.setattr("barcelona_analytics.dashboard.refresh.subprocess.run", _fake_run)
    assert run_pipeline_update() == "ok"


def test_run_pipeline_update_raises_on_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_run(*_args, **_kwargs) -> CompletedProcess[str]:
        return CompletedProcess(
            args=pipeline_command(),
            returncode=1,
            stdout="",
            stderr="download failed",
        )

    monkeypatch.setattr("barcelona_analytics.dashboard.refresh.subprocess.run", _fake_run)
    with pytest.raises(PipelineRefreshError, match="download failed"):
        run_pipeline_update()


def test_run_pipeline_update_raises_on_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_run(*_args, **_kwargs) -> CompletedProcess[str]:
        raise TimeoutExpired(cmd=pipeline_command(), timeout=1)

    monkeypatch.setattr("barcelona_analytics.dashboard.refresh.subprocess.run", _fake_run)
    with pytest.raises(PipelineRefreshError, match="tardado demasiado"):
        run_pipeline_update()
