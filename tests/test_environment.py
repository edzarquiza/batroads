"""Phase 0 smoke tests: Python version, pinned packages, CLI behaviour."""

from __future__ import annotations

import importlib
import importlib.metadata
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

from pipeline.cli import REQUIRED_IMPORTS

ROOT = Path(__file__).resolve().parent.parent


def test_python_is_3_12() -> None:
    assert sys.version_info[:2] == (3, 12)


@pytest.mark.parametrize("module", sorted(REQUIRED_IMPORTS))
def test_package_imports(module: str) -> None:
    importlib.import_module(module)


def test_installed_versions_match_pins() -> None:
    """Every runtime dependency in pyproject.toml is pinned with == and installed at that version."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    deps = project["project"]["dependencies"] + project["dependency-groups"]["dev"]
    assert deps
    for dep in deps:
        name, _, pinned = dep.partition("==")
        assert pinned, f"{dep} is not pinned with =="
        assert importlib.metadata.version(name) == pinned, f"{name} installed != pinned {pinned}"


def test_defaults_yaml_has_no_invented_values() -> None:
    data = yaml.safe_load((ROOT / "pipeline" / "defaults.yaml").read_text(encoding="utf-8"))
    assert data == {"version": 0, "classes": {}}


def test_required_layout_exists() -> None:
    for folder in ("data/raw", "data/overrides", "data/survey", "data/processed",
                   "data/reports", "pipeline", "sim", "api", "web", "tests", "docs"):
        assert (ROOT / folder).is_dir(), folder


@pytest.mark.parametrize("command", ["fetch", "build", "validate", "sim", "dev"])
def test_stub_commands_fail_loudly(command: str) -> None:
    from typer.testing import CliRunner

    from pipeline.cli import app

    result = CliRunner().invoke(app, [command])
    assert result.exit_code == 2
    assert "not implemented" in result.output


def test_doctor_passes() -> None:
    from typer.testing import CliRunner

    from pipeline.cli import app

    result = CliRunner().invoke(app, ["doctor"])
    assert result.exit_code == 0, result.output
