# Data sources and licenses

Status of every license claim here: **"believed"** means written from general knowledge on 2026-12-17 and **not yet checked against the source's own terms**. Each must be checked and replaced with the exact license name, URL and date before the data is used or any derived data is published. Never treat a "believed" line as settled.

CLAUDE.md rule 4: no data from Google Maps, Street View, Waze or other proprietary maps.

| Source | Used for | License / terms | Status | Notes |
|---|---|---|---|---|
| OpenStreetMap | Road shape, connections, names, one-ways | ODbL 1.0, credit "© OpenStreetMap contributors" | Believed | Share-alike applies to derived databases. Check before publishing any derived dataset. Credit must show on the map. Download politely: cache, User-Agent, no Overpass loops. |
| DPWH Road Atlas / Road Data | National road names, numbers, lengths | Unknown | To verify | Government data. Terms of reuse not yet read. Route 434 for Batangas Port Diversion Rd is unverified. |
| Batangas City traffic ordinance, TDRO records | One-ways, truck, tricycle and jeepney rules, signals | Public ordinance text; other records by request | To verify | Ordinance No. 23 s. 2019 and Ordinance No. 4 s. 2023 come from CLAUDE.md and are unverified. Check for later amendments. |
| Microsoft RoadDetections | Leads for roads OSM may lack | Believed ODbL | To verify | Detected roads are leads, not facts (rule 5). Never merged without a person confirming. |
| Mapillary | Checking signs and lanes from photos | Believed CC BY-SA 4.0 for images; API has its own terms and needs a token | To verify | Check what the terms allow for derived map data. |
| Overture Maps (transportation) | Cross-check only | Believed ODbL for transportation theme | To verify | Built mostly from OSM, so agreement with OSM is not independent evidence. |
| PSA / city lists | Barangay list (105 barangays) | Unknown | To verify | Source of the 105 count in CLAUDE.md is not yet confirmed. |
| Own survey (photos, GPS tracks, counts) | Final word on disputed attributes | Owner's own work | n/a | Stored in `data/survey/` with date. |
| Eclipse SUMO | Simulation tools (not data) | Believed EPL-2.0 | To verify | Used through the `eclipse-sumo` pip wheel (D-009). |

## Phase 1 checklist

- [ ] Confirm OSM relation 6185647: name, admin level, parent province.
- [ ] Read the ODbL share-alike terms and decide what can be published.
- [ ] Read DPWH reuse terms.
- [ ] Read RoadDetections, Mapillary and Overture terms.
- [ ] Record each answer here with URL and date.
