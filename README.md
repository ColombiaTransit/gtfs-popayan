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

## Historical editor preview — not a passenger feed

The historical prerelease workflow builds an **incomplete, expired historical GTFS for editing**. Version 0.1 contains four routes; version 0.2 adds SC2M and TP2BT for six routes (12 candidate directions). It must not be used by journey planners or advertised as current service.

- The original survey data is from 2022; exact active routes in 2026 are unresolved. The user authorized reuse of the supplied source data, but source documents and map images are not redistributed.
- Route candidates were independently reconstructed on OSM and checked by GraphHopper. Passing geometry QA does not establish historical or current operation.
- Service dates are April–June 2022, weekday examples only; intervals and cycle times derive from 2022 field studies, service windows from 2015 records are illustrative, and directional times are estimates. Colombian weekday holidays are excluded.
- OSM stop objects near the candidate paths and explicit geometric endpoint references are included only for editing; **all pickup and drop-off are disabled**. No actual stop-to-route assignment is verified. No Flex operation is inferred.
- Batch research produces additional unreviewed route hypotheses as separate GeoJSON and diagnostic JSON, not in the GTFS.
- OSM-derived data: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Source inputs and reconstruction code remain available in this repository; release reports pin geometry artifacts. The municipal stop layer remains unavailable.

The workflow publishes a historical prerelease only after zero MobilityData validator errors; it is never promoted to `latest`. A current passenger GTFS remains blocked on current route inventory, reliable stop assignments and day-type service windows.
