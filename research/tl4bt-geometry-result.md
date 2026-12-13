# TL4BT geometry result

Reopened original Estudios.xlsx, sheet TL4B FOVHP 6, heading A39 (16.04 + 16.09 = 32.13 km), summary K47 (33.3 km), street list image32 and TransCAD map image45. Historical cycle 118 minutes, interval 20 minutes, six vehicles.

[Run 49125174893](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49125174893), commit 3b7831f34345a94a70ce92d572567f1cd891a919, [artifact 16681220994](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49125174893/artifacts/16681220994). Job logs confirm five regression tests passed and 33/33 chunks accepted.

| Direction | OSM reference m | Routed m | Drive seconds | Chunks | Max anchor m | Hausdorff m |
|---|---:|---:|---:|---|---:|---:|
| 0 | 16766.2 | 16765.0 | 1556 | 17/17 | 0.1 | 0.7 |
| 1 | 15992.3 | 15990.9 | 1412 | 16/16 | 0.1 | 0.5 |

Total 32755.9m, -1.63% versus 33300m, +1.95% versus 32130m. Both pass 5% round-trip source-length screening. Geometrically checked against an OSM hypothesis, not verified historical street-by-street service. Anchor config records sources for company address, Megacolegio Bicentenario, Parque Carlos Albán and historic carriageway names. Exact depot, turnaround, Calle 1N crossing and historical street alignment remain unresolved. No stops inferred. Current activity unknown. No GTFS published.

Park-side anchors independently supported by official road plans and OSM monument identity; reuse in TP6BT correction. Do not select points just to match distance.
