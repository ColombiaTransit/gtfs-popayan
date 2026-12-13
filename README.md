# GTFS Popayán

Research for an independently sourced GTFS feed for the current transporte público colectivo (TPC), not the future SETP.

## Scope

The municipal development plan 2024–2027 (PDF page 285) records 24 routes operating since 2022. A municipal council report in 2026 also records 24 routes and 388 vehicles. Use 24 as the provisional route-family audit target, not a confirmed count of GTFS variants.

Provisional agency IDs: TL (Translibertad), TT (Transtambo), SC (Sotracauca Mettro), TP (Transpubenza).

## Sources

| Source | Status |
| --- | --- |
| [Municipal development plan](https://www.popayan.gov.co/SecretariasyEntidades/secPlaneacion/Documents/Documento%20PDM%20Popay%C3%A1n%202024-2027%20ultima%20version.pdf#page=285) | Scope and historical count |
| [Council report, 2026](https://www.concejodepopayan.gov.co/news/show/title/concejo-de-popay-n-exige-resultados-concretos-para-destrabar-la-implementaci-n-del-setp/src/%40random658aef0a5dabf) | Corroborates route count |
| [SIGPOP municipal stops](https://sig.popayan.gov.co/serverwa/rest/services/Hosted/Paraderos_/FeatureServer/0) | Point layer; count, date, current operation and reuse rights pending |
| [2018 transport study](https://repositorio.uniautonoma.edu.co/bitstream/handle/123456789/57/T%20A-M%20244%202018.pdf#page=38) | Historical authorized and observed routes; find underlying official acts; not a current timetable |
| OpenStreetMap | ODbL, attribution required; coverage audit pending |
| [Urbix](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix) | No license detected; research lead only; no data/code imported |
| Moovit | Comparison only; no data imported |

## Method

1. Obtain current municipal route authorizations and route geometry or street itineraries, reconcile route families and variants.
2. Check municipal stop layer and OSM coverage; verify reuse rights before incorporating municipal data.
3. Reconstruct independently sourced geometry on the road network, retaining provenance. Use Flex only where flag-stop operation is supported by evidence.
4. Obtain frequencies and service windows by day type; clearly mark any estimates. Colombian holidays via Python holidays.
5. Build and validate GTFS; no release until data provenance and service coverage are reviewed.

No GTFS data is published yet.
