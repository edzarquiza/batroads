"""Shared test helpers: locate SUMO tools from the eclipse-sumo wheel."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
import sumo

FIXTURES = Path(__file__).parent / "fixtures"
SUMO_BIN = Path(sumo.SUMO_HOME) / "bin"


def run_tool(tool: str, *args: str | Path, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Run a SUMO tool and return the result. Never raises on a non-zero exit."""
    env = {**os.environ, "SUMO_HOME": sumo.SUMO_HOME}
    return subprocess.run(
        [str(SUMO_BIN / f"{tool}.exe"), *map(str, args)],
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
    )


@pytest.fixture(scope="session")
def sample_net(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build the 4-node fixture network once per test session."""
    out = tmp_path_factory.mktemp("sample_net") / "sample.net.xml"
    result = run_tool(
        "netconvert",
        "--node-files", FIXTURES / "sample.nod.xml",
        "--edge-files", FIXTURES / "sample.edg.xml",
        "--output-file", out,
    )
    assert result.returncode == 0, result.stderr
    assert "warning" not in result.stderr.lower(), f"unexpected netconvert warning:\n{result.stderr}"
    return out
