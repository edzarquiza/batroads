# Decisions

Newest last. Each entry: date, decision, reason, consequence.

## D-001 (2026-12-17): Project name is BATROADS

The project is called BATROADS. `CLAUDE.md` and `docs/PLAN.md` were updated.

## D-002 (2026-12-17): Personal project, Phase 6 skipped

- **Decision:** Skip Phase 6 (traffic calibration). Use estimated traffic demand.
- **Reason:** Personal project, not used for real decisions.
- **Consequence:** The UI and reports always show traffic as "estimated" (rule 6). Simulation results must not be read as predictions of real flow. If real decisions are ever based on BATROADS, this decision must be reopened.

## D-003 (2026-12-17): Verify three areas first, label the rest "unverified"

- **Decision:** Poblacion, Alangilan and Diversion Road are verified first. Every other road is labelled `unverified` until the owner checks it.
- **Reason:** Limited time for field checking.
- **Consequence:** `unverified` is a verification status, separate from provenance (`osm`, `official`, `survey`, `default`). Both are stored per attribute and shown in the UI and reports. The accuracy targets in `docs/PLAN.md` section 2 keep their numbers but apply inside the verified areas. Verified-area boundaries must be defined in Phase 1 or 3 (open question, see Phase 0 plan).

## D-004 (2026-12-17): No accuracy rule is relaxed

All rules in `CLAUDE.md` and all targets in `docs/PLAN.md` stay as written. D-002 and D-003 change scope, not thresholds.

## D-005 (2026-12-17): PLAN.md moved to docs/

`PLAN.md` was in the project root. `CLAUDE.md` refers to `docs/PLAN.md`, so it was moved there.

## D-006 (2026-12-17): `just` replaces `make`; logic lives in `uv run batroads <command>`

- **Reason:** Windows has no native GNU make, and make falls back to `cmd.exe` recipes. `just` was installed with winget (1.59.0).
- **Consequence:** `justfile` is a thin wrapper (PowerShell shell). Commands: fetch, build, validate, sim, dev, test, doctor. `CLAUDE.md` and `PLAN.md` say `just`. Commands not yet built exit with code 2 and "not implemented".
- **Note:** `just` reports a failed recipe as exit code 1, whatever the inner code was.

## D-007 (2026-12-17): Every signal timing is labelled `default`

Even where OSM records a signal, its timing is not known, and netconvert's `--tls.default-type actuated` supplies it. So signal timing always carries provenance `default`. Only a survey or the city's signal data can change that.

## D-008 (2026-12-17): Phase 5 gets a simple estimated demand model

Basic vehicle types and estimated demand are part of Phase 5. Motorcycle sublane model, jeepney stops and port-truck surges are optional extras, not blockers. Demand stays labelled "estimated" (D-002).

## D-009 (2026-12-17): SUMO comes from the `eclipse-sumo` pip wheel

- **Decision:** Use the PyPI wheels (`eclipse-sumo`, `libsumo`, `traci`, `sumolib` all 1.29.0) pinned in `uv.lock`. No system SUMO and no `SUMO_HOME` needed.
- **Check (2026-12-17, Windows 11, Python 3.12.10):** `netconvert`, `duarouter`, `sumo` and `sumo-gui` exist in the wheel and run; TraCI and libsumo import; a TraCI session steps a simulation. Nothing was missing, so the system installer was not needed.
- **Consequence:** tests find tools through `sumo.SUMO_HOME`. Python is pinned to 3.12 (`.python-version`, `requires-python`).

## D-010 (2026-12-17): Git setup

Repository initialised on branch `main`. Repo-local identity: name "Edz". The owner's message had the placeholder `YOUR_EMAIL_HERE` for the email, so the account email already known to the session was used. **Change it with `git config --local user.email <address>` if you prefer another address, before pushing anywhere public.** Commit history is local only.

## D-011 (2026-12-17): DRAFT verified-area definitions (NOT implemented, NOT frozen)

Nothing below is coded until Phase 1. In Phase 1 I will show what the real boundary and road data say, and we freeze the definitions only after you approve them.

| Area | Draft definition | What Phase 1 must confirm |
|---|---|---|
| Alangilan | The barangay Alangilan, Batangas City | One barangay boundary exists with this name; check the spelling and whether OSM, the city list and PSA agree |
| Poblacion | Barangays 1 to 24 | That "Barangay 1" to "Barangay 24" are the Poblacion barangays and that their boundaries are in the data. If the data says otherwise, report it and do not guess |
| Diversion Road | All roads named "Diversion Road" or "Batangas Port Diversion Road", plus a 150 m buffer each side (measured in EPSG:32651) | Which ways carry these names in OSM and whether other spellings or `ref` values (route 434) exist. Also check how the buffer behaves where it overlaps the other two areas, and where roads leave the city |

Rules while these are draft:
- A road outside every area is `unverified`.
- A road inside an area is also `unverified` until the owner actually checks it. Being in an area means "to be verified first", not "verified".
- Overlaps are allowed. A road in two areas is listed once.
