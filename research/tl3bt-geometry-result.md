# TL3BT geometry result

Original Estudios.xlsx sheet TL3B FOVHP 14 A39: 14.80 + 17.42 = 32.22 km; I47: 39.00 km. ETLF December 2022 FI D27: 32.24 km. The explicit directional sum and ETLF model agree; the operational summary remains a conflicting value. Historical cycle 102 minutes, interval 14 minutes and eight available vehicles. Source street description image31 and TransCAD map image4 visually inspected.

First run 49128459006 rejected two adjacent outbound chunks due to 37.4m snap error at the shared boundary on the unnamed bridge. Moved only boundary 12 to existing anchor 9369839550, not the reference geometry, and retained all QA tolerances.

Final [run 49128570663](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49128570663), commit b5a93f7f6d2d09f503ce0f73b5be2395cefd3f07, [artifact 16682416107](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49128570663/artifacts/16682416107). Job logs confirm five regression tests passed and 35/35 chunks accepted.

| Direction | Reference m | Routed m | Drive seconds | Chunks | Max anchor m | Hausdorff m |
|---|---:|---:|---:|---|---:|---:|
| 0 | 15247.5 | 15246.6 | 1370 | 16/16 | 0.1 | 0.6 |
| 1 | 18098.1 | 18096.7 | 1732 | 19/19 | 0.1 | 0.7 |

Total 33343.3m, +3.49% relative to 32220m, +3.42% relative to 32240m, -14.50% relative to conflicting 39000m summary. Both directions within 5% of explicit directional values (outbound +3.02%, return +3.88%). Northern return loop retained. Exact Carrera 4 turnaround near Terraplaza, depot gate, interrupted central street connections, bridge naming and one-way differences remain unconfirmed; see tl3bt-anchors.json. The route passes geometry and primary source-distance screening only, not independent historical alignment or 2026 activity certification. No stops inferred or GTFS published.
