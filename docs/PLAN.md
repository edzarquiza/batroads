# Plan: BATROADS (Batangas City Traffic Simulation)

**Project decisions (2026-12-17, see `docs/DECISIONS.md`):** personal project; Phase 6 is skipped and traffic stays "estimated"; Poblacion, Alangilan and Diversion Road are verified first and all other roads are labelled "unverified" until the owner checks them; no accuracy rule is relaxed.

## 1. Goal

Simulate vehicles on the real streets of Batangas City, and test changes such as closing a road or adjusting a signal.

There are two separate kinds of accuracy:

| | What it means | How we get it |
|---|---|---|
| **Map accuracy** | Streets, directions, names and junctions match reality | OSM + official sources + checking on the ground |
| **Traffic accuracy** | Simulated flow matches real flow | Real vehicle counts and calibration |

A perfect map does not give realistic traffic. Phases 1-3 deliver the map. Phase 6 would deal with traffic, but it is skipped (see section 6), so traffic is always labelled "estimated".

No source is guaranteed complete. The target is a map with measured accuracy and a list of what is still unverified.

## 2. Accuracy targets

| Check | Target |
|---|---|
| Main roads (trunk, primary, secondary, tertiary): name, direction, lanes checked | 100% |
| One-way streets in the Poblacion checked against signs or ordinance | 100% |
| Signals on main roads checked | 100% |
| Random sample of 100 local roads: exists, correct shape and direction | at least 95 of 100 |
| Mainland drivable roads in one connected network | at least 99% of length |
| Remaining disconnected pieces | All listed and explained |
| Road length lost between cleaned OSM and SUMO network | under 1%, explained |
| Attributes with recorded provenance | 100% |

The sample is stratified: Poblacion, urban barangays, rural barangays. With 100 roads, a 95% score still has a margin of several points, so report it as an estimate.

**Scope of the targets (decision 2026-12-17):** the numbers above are not lowered. They apply in full to the verified areas: Poblacion, Alangilan and Diversion Road. Outside them, roads are labelled `unverified`, and the quality report states what share of main roads, one-ways and signals is verified. Nobody should read a citywide "100%" from this table. The "Random sample of 100 local roads" row is drawn from the verified areas only. Connectivity and length-loss targets stay citywide because they are automatic checks.

## 3. Sources

| Source | Used for | Limits |
|---|---|---|
| OpenStreetMap | Base network, names, one-ways | Volunteer-made. Lanes, speeds and turn rules may be sparse. |
| DPWH Road Atlas | National road names, numbers, lengths | National roads only |
| City traffic ordinance, TDRO | One-ways, truck bans, tricycle and jeepney rules | May differ from what is now enforced |
| Microsoft RoadDetections | Finding roads OSM may lack | AI-detected, has errors, has no names or directions |
| Mapillary | Checking signs and lanes from photos | Patchy and may be old |
| Field survey | Final word on anything disputed | Takes time |

Overture Maps roads are mainly built from OSM, so agreement between the two is **not** independent proof.

### Request these early

Replies can take weeks, so send requests during Phase 0.

- [ ] **TDRO, Batangas City:** current traffic ordinance and amendments, one-way map, truck routes, jeepney routes, signal locations and timings, any traffic surveys. Its citizen's charter lists requests for traffic surveys and transport data.
- [ ] **DPWH, via foi.gov.ph:** traffic counts (AADT) for national roads in Batangas City, with hourly and vehicle-type breakdown if available.
- [ ] **City Planning Office:** road inventory and barangay boundaries, in GIS format if possible.

## 4. Phases

Each phase ends with a review. Do not start the next one without approval.

### Phase 0: Setup

- Create the repo layout, `just` commands (wrapping `uv run batroads <command>`), pinned versions and test setup.
- Install SUMO and confirm `netconvert` runs.
- Write `docs/DATA_SOURCES.md` with the license for each source.
- Draft the data requests above in `docs/requests/`. The owner reviews and sends them (nothing is sent by Claude).

**Exit check:** `just test` passes. It covers: SUMO tools (`netconvert`, `duarouter`, `sumo`) run; all pinned packages import at the pinned version; the 4-node fixture builds, routes (one-way respected) and runs with no teleports; TraCI steps a simulation. Unbuilt commands must fail loudly.

### Phase 1: Get the map

- Verify the boundary relation. Compare its area with the official land area, and compare barangays with the official list of 105.
- Download OSM data for the city plus a 2 km margin. Save the time and checksum.
- Extract drivable roads, restrictions, signals and barriers.
- Clip at the boundary and mark crossing roads as gateways.
- Build a simple web map colored by road class.

**Exit check:** you open the map and confirm the boundary and main roads look right.

### Phase 2: Find the errors

Write `data/reports/quality.html` covering:

- Road count and length by class and barangay
- Percentage missing name, lanes, speed and surface
- Disconnected pieces and dead ends near another road (possible gaps)
- Crossings without a shared node, separating real bridges from likely errors
- One-way streets that trap vehicles
- Suspicious values and duplicate roads
- National roads compared with the DPWH list
- Microsoft-detected roads with no OSM road within about 15 m

Produce `review_list.csv`, sorted by importance, with a map link for each item.

**Exit check:** every check runs, and you approve the review order.

### Phase 3: Correct and verify

Verify in this order. Only items 1-3 are in scope for now; 4-6 stay `unverified` until the owner chooses to check them.

1. Diversion Road (national road, route 434) and, if it lies in the verified area, the STAR Tollway exit
2. Poblacion streets and one-ways
3. Alangilan, including Grand Terminal and Batangas State University
4. Port access roads and truck routes (unverified for now)
5. Other secondary and tertiary roads (unverified for now)
6. Random sample of local roads (drawn from areas 1-3)

For each item: check the sources, visit if unclear, then add an override with evidence. Passengers should do the recording, or stop safely first.

Where possible, also fix the error in OpenStreetMap, using your own survey or a source whose license allows it. That improves the map for everyone and reduces overrides.

**Exit check:** accuracy targets in section 2 are met inside the verified areas, or each miss is listed and accepted by you. Every road outside them carries the `unverified` label.

### Phase 4: Build the simulation network

- Convert to SUMO and keep the OSM IDs.
- Review joined junctions, roundabouts, ramps and signals.
- Compare road length and direction with the cleaned map.
- Test 50 routes between known places. Flag strange detours.
- Pilot on Alangilan and Diversion Road, then expand to the whole mainland.

**Exit check:** all 50 routes make sense, and a light-traffic run finishes with no unexplained teleports. A SUMO teleport means a vehicle was stuck and got moved.

### Phase 5: App

- FastAPI controls SUMO and streams vehicle positions.
- Map with vehicles, road details and data provenance on tap.
- Controls: play, pause, speed, demand level, close road, signal timing.
- Metrics: average speed, delay, queue length, trips completed.
- Compare a scenario with the baseline using the same random seeds.
- Clear "estimated traffic" label.

**Exit check:** closing a road reroutes vehicles correctly, and the map stays usable on a mid-range phone. Set the vehicle limit by measurement.

### Phase 6: Traffic demand and calibration (SKIPPED, decision 2026-12-17)

Not planned. Traffic demand remains an estimate, and the UI keeps the "estimated" label. Phase 5 includes a simple estimated demand model with basic vehicle types (decision D-008). The motorcycle sublane model, jeepney stops and port-truck surges are optional extras, not blockers. The text below is kept for reference only.

Start with estimates based on population and major destinations. Then replace them with real counts.

- Vehicle types: car, motorcycle, tricycle, jeepney, bus, van, truck. Motorcycles need SUMO's sublane model to filter between lanes realistically.
- Jeepneys need routes and frequent roadside stops.
- Port trucks and ferry arrivals create surges.
- Count at 8-12 key points for morning peak, midday and evening peak.
- Keep some count points out of calibration and use them for testing.

A common measure is GEH, which compares simulated and counted hourly flow. Target GEH below 5 at 85% or more of count points.

**Exit check:** the target is met on the held-out points. Otherwise, keep the "estimated" label.

## 5. Main risks

| Risk | Response |
|---|---|
| OSM lacks small barangay roads | Review list from detected roads, then survey |
| One-way rules changed recently | Current signs win over documents; record the date |
| SUMO merges junctions wrongly | Manual review of all main-road junctions |
| No traffic counts available | Do your own counts, keep the label |
| Whole city runs too slowly | Measure first, then try `libsumo`, smaller areas or recorded playback |
| Scope grows too early | Finish the Alangilan pilot before the full city |

## 6. Decisions for you

1. ~~Portfolio or real decisions?~~ **Decided:** personal project. Phase 6 is skipped.
2. ~~How much field checking?~~ **Decided:** verify Poblacion, Alangilan and Diversion Road first; label the rest `unverified`.
3. Should it run live or play recorded runs? Recorded runs are cheaper to host and easier to share. **Still open**, needed before Phase 5.

## 7. First prompt for Claude Code

```
Read CLAUDE.md and docs/PLAN.md. Do Phase 0 only.
First show me your plan and any problems you see in these
documents. Wait for my approval before writing code.
```
