"""The `batroads` command line. `just <task>` calls this.

Phase 0: only `doctor` and `test` do real work. The other commands fail loudly
on purpose, so nobody mistakes a stub for a working step.
"""

from __future__ import annotations

import importlib
import importlib.metadata
import subprocess
import sys
from pathlib import Path

import typer

app = typer.Typer(add_completion=False, no_args_is_help=True, help="BATROADS tasks.")

ROOT = Path(__file__).resolve().parent.parent

# Packages that must import, with the exact versions pinned in pyproject.toml.
REQUIRED_IMPORTS: dict[str, str] = {
    "osmium": "osmium",
    "geopandas": "geopandas",
    "shapely": "shapely",
    "networkx": "networkx",
    "pyproj": "pyproj",
    "pydantic": "pydantic",
    "yaml": "pyyaml",
    "traci": "traci",
    "libsumo": "libsumo",
    "sumolib": "sumolib",
}


def _not_implemented(command: str, phase: int) -> None:
    typer.echo(f"batroads {command}: not implemented in Phase 0 (arrives in Phase {phase}).", err=True)
    raise typer.Exit(code=2)


@app.command()
def fetch() -> None:
    """Download raw data into data/raw/ (Phase 1)."""
    _not_implemented("fetch", 1)


@app.command()
def build() -> None:
    """Clean, apply overrides, create the SUMO network (Phases 1 and 4)."""
    _not_implemented("build", 1)


@app.command()
def validate() -> None:
    """Run map checks and write reports (Phase 2)."""
    _not_implemented("validate", 2)


@app.command()
def sim() -> None:
    """Run the simulation without the UI (Phase 4)."""
    _not_implemented("sim", 4)


@app.command()
def dev() -> None:
    """Start the API and web app (Phase 5)."""
    _not_implemented("dev", 5)


@app.command()
def doctor() -> None:
    """Check Python, package imports and SUMO tools. Exit 1 if anything is wrong."""
    problems: list[str] = []
    typer.echo(f"Python {sys.version.split()[0]}")
    if sys.version_info[:2] != (3, 12):
        problems.append("Python is not 3.12")

    for module, dist in REQUIRED_IMPORTS.items():
        try:
            importlib.import_module(module)
            typer.echo(f"ok   {module} {importlib.metadata.version(dist)}")
        except Exception as exc:  # report every failure, not just the first
            problems.append(f"import {module} failed: {exc}")

    try:
        import sumo

        bin_dir = Path(sumo.SUMO_HOME) / "bin"
        for tool in ("netconvert", "duarouter", "sumo"):
            exe = bin_dir / f"{tool}.exe"
            if exe.exists():
                typer.echo(f"ok   {tool} at {exe}")
            else:
                problems.append(f"missing SUMO tool: {exe}")
    except Exception as exc:
        problems.append(f"eclipse-sumo not usable: {exc}")

    for problem in problems:
        typer.echo(f"FAIL {problem}", err=True)
    raise typer.Exit(code=1 if problems else 0)


@app.command()
def test(args: list[str] = typer.Argument(None)) -> None:
    """Run all tests (pytest)."""
    result = subprocess.run([sys.executable, "-m", "pytest", *(args or [])], cwd=ROOT)
    raise typer.Exit(code=result.returncode)


if __name__ == "__main__":
    app()
