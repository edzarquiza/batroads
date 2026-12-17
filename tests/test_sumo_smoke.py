"""Phase 0 smoke tests: SUMO tools run on the 4-node fixture (made-up, not map data)."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import sumolib
import traci

from conftest import SUMO_BIN, run_tool


@pytest.mark.parametrize("tool", ["netconvert", "duarouter", "sumo"])
def test_sumo_tool_runs(tool: str) -> None:
    result = run_tool(tool, "--version")
    assert result.returncode == 0, result.stderr
    assert "1.29.0" in result.stdout


def test_fixture_network(sample_net: Path) -> None:
    net = sumolib.net.readNet(str(sample_net))
    assert {e.getID() for e in net.getEdges()} == {"AB", "BA", "BC", "CD", "DC", "DA"}
    assert len(net.getNodes()) == 4
    # Nodes are 500 m apart, but SUMO shortens each edge at the junction corners (3 m here),
    # so the edge is 497 m. Exact value kept so any netconvert change is noticed.
    assert net.getEdge("AB").getLength() == pytest.approx(497.0, abs=0.01)
    root = ET.parse(sample_net).getroot()
    assert root.find("location").get("convBoundary") == "0.00,0.00,500.00,500.00"
    # The Philippines drives on the right. SUMO's default is right-hand; the net must not say lefthand.
    assert root.get("lefthand") != "true"


def test_duarouter_respects_one_way(sample_net: Path, tmp_path: Path) -> None:
    """A->D must go A-B-C-D (3 edges), because DA only runs D->A."""
    trips = tmp_path / "trips.xml"
    trips.write_text('<trips><trip id="t0" depart="0" from="AB" to="CD"/></trips>', encoding="utf-8")
    out = tmp_path / "routes.xml"
    result = run_tool("duarouter", "-n", sample_net, "--route-files", trips, "-o", out)
    assert result.returncode == 0, result.stderr
    edges = ET.parse(out).getroot().find(".//route").get("edges").split()
    assert edges == ["AB", "BC", "CD"]


def _write_cfg(tmp: Path, net: Path) -> Path:
    routes = tmp / "flow.rou.xml"
    routes.write_text(
        '<routes><route id="r" edges="AB BC CD DA"/>'
        '<flow id="f" route="r" begin="0" end="100" number="10"/></routes>',
        encoding="utf-8",
    )
    cfg = tmp / "run.sumocfg"
    cfg.write_text(
        f'<configuration><input><net-file value="{net.as_posix()}"/>'
        f'<route-files value="{routes.as_posix()}"/></input>'
        '<time><begin value="0"/><end value="600"/></time>'
        '<random><seed value="42"/></random></configuration>',
        encoding="utf-8",
    )
    return cfg


def test_sumo_batch_run_no_teleports(sample_net: Path, tmp_path: Path) -> None:
    cfg = _write_cfg(tmp_path, sample_net)
    tripinfo = tmp_path / "tripinfo.xml"
    result = run_tool("sumo", "-c", cfg, "--tripinfo-output", tripinfo, "--no-step-log", "true",
                      "--seed", "42")
    assert result.returncode == 0, result.stderr
    trips = ET.parse(tripinfo).getroot().findall("tripinfo")
    assert len(trips) == 10, "all 10 vehicles should finish"
    assert all(t.get("teleportingTime", "-1") in ("-1", "-1.00") for t in trips), "unexpected teleport"


def test_traci_steps_and_reads_vehicles(sample_net: Path, tmp_path: Path) -> None:
    cfg = _write_cfg(tmp_path, sample_net)
    traci.start([str(SUMO_BIN / "sumo.exe"), "-c", str(cfg), "--seed", "42", "--no-step-log", "true"],
                label="phase0")
    try:
        seen: set[str] = set()
        for _ in range(60):
            traci.simulationStep()
            seen.update(traci.vehicle.getIDList())
        assert seen, "TraCI saw no vehicles"
        assert traci.simulation.getTime() >= 60
    finally:
        traci.close()
