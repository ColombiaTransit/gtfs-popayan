# TP6BT second correction round

[Run 49123398739](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49123398739), commit e9650c4f36d1771c15a0b3e6079eb2d677d86c25; [artifact 16679679533](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49123398739/artifacts/16679679533). Logs confirm all five direct generalized-module regression tests pass, 36/36 chunks accepted, two complete geometric candidates.

| Direction | Reference m | Routed m | Drive seconds | Hausdorff m | Max anchor m |
|---|---:|---:|---:|---:|---:|
| 0 | 17858.5 | 17856.6 | 1697 | 0.6 | 0.1 |
| 1 | 17310.4 | 17309.0 | 1558 | 0.6 | 0.1 |

Total 35165.6m, down 159.1m from previous candidate, +8.20% versus 32500m. Workflow reports +8.21% using reference length. Source-length review still required, no tolerances changed.

## Source verification
Reopened supplied Estudios.xlsx: TP6B FOVHP 10 cell A40 reports 15.92 + 16.26 = 32.18 km; K48 reports 32.5 km. Embedded image46 street list and image37 TransCAD map visually inspected, not digitized. ETLF model December 2022 FI D51 reports 32.46 km; this is a model input rather than independent measured distance. Current candidate exceeds both directional values in A40.

## Road constraints (pinned OSM artifact 16678576201)
- Carrera 6A: node 2103407285 forced an exact 79.6m out-and-back from 2103407288 along way 833947675. Removed that node only; source-named Carrera 6A is still traversed. This does not certify the historical alignment.
- Bridge at Calle 47N: candidate uses way 427877753, tagged bridge=yes and highway=secondary, unnamed. The separately named Calle 47N (way 630333112) is a 56m residential connection on the local side of Carrera 6. Forcing passage through its far endpoint adds an unsupported 112m retrace in both directions. Keep the candidate bridge corridor provisionally; the historical road name remains unconfirmed.
- Western return: Carrera 41 way 448220400 is one-way from Calle 5 toward Calle 2. Source requires the second passage along Carrera 41 toward Calle 4; current candidate instead uses Calle 2 and Carrera 42. Do not ignore one-way restrictions. Exact intended route unresolved.
- Central route: at Carrera 3/Calle 1 (node 475315796) and Carrera 4/Calle 1 (429541197), directed connections do not allow the source-described continuous westbound Calle 1/1N crossing. The selected candidate uses connecting streets near Parque Carlos Alban; source alignment unresolved. OSM topology does not establish historical access in 2022.
- Carrera 17 to Chirimia: current directed reference contains unnamed connectors; no better source-supported anchor identified. Carrera 43/42B naming discrepancy remains. Two western Transpubenza parking facilities are not proof of the actual public boarding origin; no switch merely to reduce length.

## Disposition
Park residual source alignment/length discrepancy for operator or editor review; preserve corrected candidate and provenance. Do not mark as distance-validated or current service; no stops created. No artificial shortening. Continue independent next route TL4BT (shared northern bridge/SENA corridor, distinct depot and turning point). TP1BT remains unchanged. No GTFS released.
