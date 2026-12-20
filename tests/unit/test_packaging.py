from __future__ import annotations

import os
import runpy
import shutil
import sys
import tomllib
from pathlib import Path

import pytest

from sikumon.config.constants import APP_VERSION
from sikumon.services.audio.metadata import AudioMetadataService
from sikumon.storage.resources import application_bundle_root, bundled_tool_path


def test_package_and_runtime_versions_match() -> None:
    project_root = Path(__file__).resolve().parents[2]
    project = tomllib.loads((project_root / "pyproject.toml").read_text(encoding="utf-8"))

    assert project["project"]["version"] == APP_VERSION


def test_development_bundle_root_is_project_root() -> None:
    project_root = Path(__file__).resolve().parents[2]

    assert application_bundle_root() == project_root


@pytest.mark.parametrize(("platform", "suffix"), [("win32", ".exe"), ("darwin", "")])
def test_frozen_bundle_resolves_media_tools(
    monkeypatch, tmp_path: Path, platform: str, suffix: str
) -> None:
    executable = tmp_path / f"Sikumon{suffix}"
    resources = tmp_path / ("Frameworks" if platform == "darwin" else "_internal")
    tools = resources / "tools"
    tools.mkdir(parents=True)
    ffprobe = tools / f"ffprobe{suffix}"
    ffprobe.write_bytes(b"probe")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(resources), raising=False)
    monkeypatch.setattr(sys, "executable", str(executable))
    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setattr(shutil, "which", lambda name: None)

    assert application_bundle_root() == resources
    assert bundled_tool_path("ffprobe") == ffprobe
    assert AudioMetadataService().resolve_ffprobe() == ffprobe


def test_packaging_configuration_exists() -> None:
    packaging = Path(__file__).resolve().parents[2] / "packaging"

    assert (packaging / "Sikumon.spec").is_file()
    assert (packaging / "Sikumon.iss").is_file()
    assert (packaging / "build.ps1").is_file()


@pytest.mark.parametrize("has_console", [False, True])
def test_gui_download_hook_disables_console_progress_without_stderr(
    monkeypatch: pytest.MonkeyPatch, has_console: bool
) -> None:
    hook = Path(__file__).resolve().parents[2] / "packaging" / "configure_gui_downloads.py"
    setting = "HF_HUB_DISABLE_PROGRESS_BARS"
    monkeypatch.setenv(setting, "0")
    with monkeypatch.context() as streams:
        if not has_console:
            streams.setattr(sys, "stderr", None)
        runpy.run_path(str(hook))

    assert os.environ[setting] == ("0" if has_console else "1")
