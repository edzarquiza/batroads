# BATROADS: Batangas City Traffic Simulation

BATROADS is a traffic simulation on the real road network of Batangas City, Philippines.
It is a personal project (not for real planning decisions).
The full plan, phases and exit checks are in `docs/PLAN.md`. Read it before starting any phase.
Decisions are logged in `docs/DECISIONS.md`.

**Top priority: map accuracy.** A correct small map beats an impressive wrong one.

## Project decisions (2026-12-17)

- **Phase 6 (calibration) is skipped.** Traffic stays "estimated" and the UI always says so.
- **Verification scope:** Poblacion, Alangilan and Diversion Road are verified first.
  Every road outside them is labelled `unverified` until the owner checks it.
  `unverified` is a verification status shown next to provenance. It does not replace provenance.
- **No accuracy rule is relaxed.** The targets in `docs/PLAN.md` still apply in full, inside the verified areas.

## Rules that are never broken

1. **Never invent map data.** No made-up roads, names, lanes, one-ways, signals or counts. If something is unknown, record it as unknown.
2. **Every road attribute has a provenance:** `osm`, `official`, `survey` or `default`. The UI and reports must be able to show it.
3. **Never edit `data/raw/`.** Every correction goes in `data/overrides/` with a source and date.
4. **Do not copy from Google Maps, Street View, Waze or other proprietary maps,** by hand or by script. Use the sources listed below.
5. **Detected roads are leads, not facts.** Satellite or AI-detected roads go in a review list. They enter the network only after a person confirms them.
6. **Traffic demand is "estimated"** until calibrated with real counts. Phase 6 is skipped, so it stays estimated. Say so in the UI.
6a. **Roads outside the verified areas are "unverified".** Never show them as checked. The UI and reports must show verification status.
7. **Stop at the end of each phase.** Show the exit-check results and wait for my approval.
8. **Report failures plainly.** Never loosen a check, skip a test or hide a warning to make a phase pass.

## Scope

- In: drivable public roads inside the Batangas City administrative boundary.
- Roads crossing the boundary are cut there and become entry/exit gateways.
- Verde Island (Isla Verde) roads: show on the map, exclude from the simulation, as they have no road link to the mainland.
- Private, gated and service roads: keep and tag them, but do not route through traffic on them.
- Out, for now: pedestrians, parking search, 3D, ferry operations, live traffic.

## Data sources, in order of authority

| Attribute | 1st | 2nd | 3rd |
|---|---|---|---|
| One-way, truck/tricycle/jeepney rules | Own survey of current signs | City traffic ordinance / TDRO | OSM |
| Road shape and connections | OSM | Own GPS survey | - |
| National road names and numbers | DPWH Road Atlas | OSM | - |
| Local road names | City/barangay sources, street signs | OSM | - |
| Lanes, signals, turn restrictions | Own survey | OSM | Documented default |
| Missing-road leads | Microsoft RoadDetections | Mapillary | - |
| Traffic volume | TDRO / DPWH counts | Own counts | Estimate |

When sources disagree, do not choose silently. Log it in `data/reports/conflicts.csv`.

Starting points (verify before relying on them):
- City boundary: OSM relation `6185647`. Confirm its name, admin level and parent province first. If it is wrong, search for the right one and tell me.
- Official list has 105 barangays.
- Batangas City Traffic Ordinance of 2020 (Ordinance No. 23 s. 2019), amended by Ordinance No. 4 s. 2023. Check for later amendments.
- DPWH lists the Batangas Port Diversion Rd as route 434.

## Stack

- Python 3.11+: `osmium`, `geopandas`, `shapely`, `networkx`, `pyproj`, `pydantic`, `pytest`
- Simulation: Eclipse SUMO (`netconvert`, `duarouter`, TraCI; consider `libsumo` if speed is a problem)
- Backend: FastAPI with WebSocket
- Frontend: React, TypeScript, Vite, MapLibre GL, deck.gl
- Storage: GeoPackage/GeoParquet files. No database unless I approve it.

Pin all versions. Ask before adding a major dependency.

## Layout

```
data/raw/         untouched downloads + manifest.json (URL, time, SHA-256)
data/overrides/   hand-checked corrections, YAML
data/survey/      field notes, GPS tracks, counts
data/processed/   generated, safe to delete and rebuild
data/reports/     quality reports and review lists
pipeline/         fetch, clean, validate, build network
sim/              SUMO config, demand, controller
api/              FastAPI
web/              React app
tests/
docs/             PLAN.md, DECISIONS.md, DATA_SOURCES.md
```

## Map conventions

- Store in EPSG:4326. Measure in EPSG:32651 (UTM zone 51N). Never measure length in degrees.
- The Philippines drives on the right. Never pass `--lefthand` to netconvert.
- Keep OSM way and node IDs all the way through to SUMO edges, so any road can be traced to its source.
- Respect `oneway=-1`, `junction=roundabout`, `access`, `motor_vehicle` and turn-restriction relations.
- Roads that cross without a shared node (bridges, flyovers) are not junctions. Never join them automatically.
- Missing `maxspeed` or `lanes`: use the default for the road class from `pipeline/defaults.yaml` and mark it `default`.
- Every signal's timing is `default`, even where OSM records the signal itself (D-007).

Override format:

```yaml
- osm_way_id: 123456789        # example only
  field: oneway
  old: null
  new: "yes"
  source: survey               # survey | official
  evidence: "Sign photo, data/survey/photos/0142.jpg"
  checked_on: 2027-01-10
```

If `old` no longer matches after a fresh download, fail and ask me to review it.

## netconvert starting options

`--geometry.remove --ramps.guess --roundabouts.guess --junctions.join --tls.guess-signals --tls.discard-simple --tls.join --tls.default-type actuated --output.street-names --output.original-names`

- Review every joined junction and every signal on a main road. Automatic guesses are often wrong.
- Do not use `--tls.guess`. It invents signals where none are recorded.
- Treat new netconvert warnings as issues to triage, not noise.

## Commands

Windows has no native `make`, so tasks run with `just` (decision D-006). The real logic is in `uv run batroads <command>`; `just` is a thin wrapper. Keep these working:

```
just fetch      download raw data
just build      clean, apply overrides, create SUMO network
just validate   run map checks and write reports
just sim        run the simulation without the UI
just dev        start API and web app
just test       run all tests
just doctor     check Python, imports and SUMO tools
```

Commands not yet built fail loudly (exit code 2, "not implemented"). Do not turn a stub into a silent success.

`just build` must give the same result every time from the same raw data.

## Working style

- Plan first, then code. Keep changes small and commit at each working step.
- Type hints in Python, strict mode in TypeScript.
- Write tests for geometry, direction, clipping, overrides and connectivity.
- Use a fixed random seed for simulations and save it with the results.
- Record important choices in `docs/DECISIONS.md`.
- Be polite to public servers: cache downloads, set a User-Agent, never loop on Overpass.
- The map must show "© OpenStreetMap contributors". OSM data is under ODbL; check the share-alike terms before publishing a derived dataset.
- Challenge me if I ask for something that would reduce accuracy.

## Current status

Phase: 0 complete, awaiting owner approval. Phase 1 has not started. Update this line after each approved phase.
