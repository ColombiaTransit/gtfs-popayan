# TP6BT first geometry candidate

Source: supplied Estudios.xlsx, TP6B FOVHP 10, street description image46 and route map image37; survey summary 32.5 km, 145-minute cycle, 12-minute interval. Street list and map were visually inspected again. Current service not confirmed.

[GraphHopper run 49123026661](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49123026661), commit febe6a3ebfbef2e45ce11d145398850d8c6081df; [artifact 16680021926](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49123026661/artifacts/16680021926). Job logs confirm:

| Direction | OSM reference m | Routed m | Drive seconds | Chunks | Max anchor m | Hausdorff m |
|---|---:|---:|---:|---|---:|---:|
| 0 | 17858.5 | 17856.6 | 1697 | 18/18 | 0.1 | 0.6 |
| 1 | 17469.5 | 17468.1 | 1580 | 18/18 | 0.1 | 0.5 |

Total routed distance 35324.7 m (+8.69% relative to survey). Both directions satisfy geometric QA against the hypothesized OSM reference, NOT historical street alignment or current service verification. Source length review flag is true. Do not mark this candidate as resolved or publishable. The source street list explicitly names Calle 73I Norte at Matamoros; OSM has the matching road. Provisional turnaround and depot road-side access are not verified stops. Route-specific differences (Calle 1N/Parque Carlos Alban, Carrera 6A, Calle 47N bridge, Carrera 41 and Carrera 43B) are documented in tp6bt-anchors.json. Current graph gives unlisted connecting streets and a possible reversal. Review these individually, not by forcing the target distance. No Moovit/Urbix imports.

The generalized reconstruction script is scripts/reconstruct_route_candidate.py. The workflow's five regression tests passed against the original TP1BT module; the shared implementation was copied from that module. A direct regression test against the generalized module is still needed. No GTFS feed or new stops published.
