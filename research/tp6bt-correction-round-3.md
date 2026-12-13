# TP6BT correction round 3

TL4BT research independently identified Parque Carlos Albán near OSM monument 5899417347 and the historic Carrera 6A western carriageway from official PMA Tramo 1 and Tramo 5. See tp6bt-anchors.json for exact sources and node changes. Replaced an incorrect outbound park proxy and the unrelated return excursion to Carrera 6A at Calle 18A. Preserved other anchors, source discrepancy notes and QA tolerances. The old park hypotheses in earlier reports are superseded.

[Run 49125269872](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49125269872), commit 4ff654c03b8a5dbef661325b3b12f1990c6ff56c, [artifact 16680741705](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49125269872/artifacts/16680741705). Job logs confirm five tests passed, both directions complete, 35/35 chunks accepted.

| Direction | Reference m | Routed m | Drive seconds | Chunks | Max anchor m | Hausdorff m |
|---|---:|---:|---:|---|---:|---:|
| 0 | 17080.2 | 17078.3 | 1525 | 18/18 | 0.1 | 0.8 |
| 1 | 16573.6 | 16572.2 | 1473 | 17/17 | 0.1 | 0.5 |

Total 33650.5m, down 1515.1m from round 2. +3.54% versus survey summary 32500m, +3.67% versus ETLF 32460m, +4.57% versus heading 32180m. All pass 5% round-trip source-length screening. Note outbound 17.078km is still +7.27% versus heading 15.92km; return 16.572km +1.92% versus 16.26km. Round-trip screening is not certification of both directional source lengths or historical alignment. Preserve remaining depot, Calle 1N, street naming and one-way differences for editor/operator review. Historical candidate passes geometrical and aggregate distance QA; no current 2026 activity confirmed, no stops inferred, no GTFS published. 
