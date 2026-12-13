# SC2M and TP2BT geometry results

Reviewed automated hypotheses from batch artifact 16687539925 and route street itineraries from the 2022 field studies. Broad independent OSM data snapshot artifact 16688386251 (roads SHA-256 a4ab1f0b7d3d3808208bf750ee982c623b477ff08a75b9e369ded6df3dd97d6a). Detailed decisions and source gaps are retained in sc2m-anchors.json and tp2bt-anchors.json.

[Final run 49143113915](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49143113915), commit b488c395bf74f577e4dd160b5ba4bd5dcf79b293. Both matrix jobs passed five regression tests.

| Route | Direction | Routed m | Drive seconds | Chunks | Hausdorff m |
|---|---:|---:|---:|---|---:|
| SC2M | 0 | 13821.5 | 1237 | 14/14 | 0.5 |
| SC2M | 1 | 15397.3 | 1480 | 16/16 | 0.5 |
| TP2BT | 0 | 19536.8 | 1918 | 20/20 | 0.8 |
| TP2BT | 1 | 19383.0 | 1878 | 20/20 | 0.7 |

SC2M total 29218.8m versus 29240m (-0.07%). Replaced unsupported SENA and Carrera 7B backtracks; moved the return bridge chunk seam to existing reference vertex 799871905 without relaxing tolerances. Historical Matamoros/Calle 71N approach and Calle 1N crossing remain unresolved. [Artifact 16688158571](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49143113915/artifacts/16688158571).

TP2BT total 38919.8m versus 37600m (+3.51%). Added explicit source-required Calle 25N, Transversal 9 and Variante road connections. Historical destination Atardeceres de la Pradera in detailed street list conflicts with La Paz in summary. Actual depot gate, northern turnaround, Calle 1N crossing and current service remain unverified. [Artifact 16687763538](https://github.com/ColombiaTransit/gtfs-popayan/actions/runs/49143113915/artifacts/16687763538).

Both pass geometric QA against reviewed OSM reference and historical roundtrip length screening, not verified historical street-by-street service. Eligible only for expired editor preview with non-boarding reference points. No current service or verified route-stop associations.
