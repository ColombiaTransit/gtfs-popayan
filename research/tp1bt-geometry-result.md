# TP1BT geometry result

Verified final [GraphHopper run 49120266889](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49120266889), commit cceced4b3d03dbc30818f5a6fe0b082fc13a87d3, [artifact 16678094453](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49120266889/artifacts/16678094453), archive digest sha256:fe4ff617c436c0d2eef832134f57188e3c0fb37977f4a1fed884449cc95f1cc5. Downloaded and inspected report.json and graphhopper-candidates.geojson: two complete candidate directions.

| Direction | Reference m | Routed m | Drive seconds | Chunks accepted | Max anchor m | Hausdorff m |
|---|---:|---:|---:|---|---:|---:|
| 0 | 14422.6 | 14425.6 | 1358 | 15/15 | 0.1 | 7.0 |
| 1 | 14087.2 | 14085.8 | 1309 | 15/15 | 0.1 | 0.5 |

Total 28511.4 m, +1.46% relative to 2022 field-study distance 28100 m. Five ordered-passage regression tests passed. Replaced global nearest projections with ordered tolerance-disc passages. Removed artificial return reversals at Carrera 38 and Calle 15/Carrera 31; exact historic Carrera 38 traversal remains uncertain. No spatial tolerances widened. Both direction candidates pass geometry checks against the hypothesized OSM reference, not independent historical street-by-street certification. See tp1bt-anchors.json for unresolved depot, terminal approaches, turnaround, street-name discrepancies. GraphHopper 2667 seconds total excludes service dwell and is not a timetable. No stops inferred, no passenger feed published, no current 2026 activity confirmed. Next candidate TP6BT or TL4BT shares the Calle 5/SENA/La Paz corridor; route-specific differences must be preserved. Artifact is retained for 90 days; reconstruction inputs and code are on main.
