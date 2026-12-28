# Popayán — realtime passenger information audit

**Research date:** 2026-12-28. **Decision:** no verified public production GTFS-Realtime or equivalent live source. Keep the existing static TPC feed unchanged. Priority follow-up: Movilidad Futura's technology contract and pilot. Urbix remains a developer/project lead, not a confirmed operational feed.

## 1. Official system and operators

- [Movilidad Futura plan 2024–2027](https://movilidadfutura.gov.co/wp-content/uploads/Plan-estrategico-2024-2027-2.pdf#page=23) describes installation and commissioning of fleet management/control, centralized fare collection and passenger information. It describes the 24-route TPC network and a different 20-route first SETP phase. Project scope does not establish operational data availability.
- [Municipal council, 7 June 2026](https://www.concejodepopayan.gov.co/news/show/title/concejo-de-popay-n-exige-resultados-concretos-para-destrabar-la-implementaci-n-del-setp/src/@random658aef0a5dabf) records 388 vehicles and 24 routes and delays in technology supervision.
- Existing [June letter follow-up](umus-june-2026-followup.md) recorded planned SIU availability in November 2026, technology milestones in December 2026 and May 2027, and full SETP service targeted for October 2027. These are milestones, not confirmation of delivery.
- [Municipal announcement, 3 August 2026](https://www.popayan.gov.co/NuestraAlcaldia/SaladePrensa/Paginas/Inicia-piloto-tecnol%C3%B3gico-para-transformar-el-transporte-p%C3%BAblico-colectivo-en-Popay%C3%A1n.aspx) reported an agreed pilot of approximately 50 buses. Search index and the existing [service follow-up](current-service-followup-2026.md) support this lead; the full municipal page could not be reopened by the search tool. No independently checked live pilot URL or fleet coverage was identified.
- [Contract index](https://movilidadfutura.gov.co/transparencia/contratacion/): MF-LP-001-2023, SECOP II CO1.PCCNTR.5653285, technology contractor identified in existing research as UT Tecnología SETP Popayán (consortium members unverified); replacement supervision MF-CMA-002-2026 / CO1.NTC.10327068. No authorized API credentials or operational API documentation obtained. A [December 3 secondary procurement record](https://colombialicita.com/licitacion/316837342) describes further technology support, not a commissioning certificate or feed.
- Direct GETs: [operations](https://movilidadfutura.gov.co/procesos/operaciones/), [open data](https://movilidadfutura.gov.co/datos-abiertos/), [Transtambo urban routes](https://rapidotambo.com.co/urbano/), [Sotracauca route page](https://sotracauca.wixsite.com/sotracaucamettro/nuestras-rutas) returned HTTP 200. No passenger realtime API was identified from their public pages. The operator maps remain static candidates already recorded in [source research](source-search-2026-12-13.md). No verified independent realtime source for Translibertad or Transpubenza.
- [Official RSS](https://movilidadfutura.gov.co/feed/) is XML RSS, 10 items in the sample, latest entry dated 14 December 2020. It is not a GTFS-RT ServiceAlerts feed and should not be automatically imported as current disruption information.
- [Vive Ruta APP](https://viverutaspopayan.weebly.com/) describes a route-finding concept based on the passenger's location, not observed bus GPS. No matching APK surfaced from a Library filename search for Popayán, Urbix, Movilidad Futura or Vive Ruta. The [URBIX Pasajero Android listing](https://play.google.com/store/apps/details?id=app.dvgeo.urbix.passenger) is a taxi/mototaxi platform, not the Popayán city bus project.

## 2. Urbix: code inspection, not a production feed

Public [Urbix repository snapshot](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/tree/6add0b6e88665f81c5e2539db6c155dbe5576c92), linked in previous Popayán static research. Last push shown as October 14 2026. No license declared. No source data or code was copied; documentation only. Django/API source and Render deployment configuration exist, but no verified public deployment URL, operator affiliation or real vehicle source was identified. A deployment configuration is not proof of a running service.

| Candidate path (relative to a confirmed host only) | Source-defined access / fields | Realtime decision |
| --- | --- | --- |
| /api/v1/rutas/ | Public read-only routes, path and timetable fields | Static; no reason to replace existing GTFS |
| /api/v1/buses/ | Public read-only bus metadata, route, latest position and speed/status | Potential VehiclePositions candidate; no GPS timestamp or origin flag in serializer |
| /api/v1/mapa/ | Public route and bus snapshot | Same caveats; source-only |
| /api/v1/gps/ | Authenticated GPS reads/writes; location, bus, speed, heading, recorded_at | Not accessed. Request authorized read-only access if real operational source exists |

Evidence: [API routes](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/blob/6add0b6e88665f81c5e2539db6c155dbe5576c92/api/urls.py), [views](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/blob/6add0b6e88665f81c5e2539db6c155dbe5576c92/api/views.py), [serializers](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/blob/6add0b6e88665f81c5e2539db6c155dbe5576c92/api/serializers.py), [GPS model](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/blob/6add0b6e88665f81c5e2539db6c155dbe5576c92/gps/models.py), [simulation command](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/blob/6add0b6e88665f81c5e2539db6c155dbe5576c92/gps/management/commands/simulate_gps.py) and [GPS service](https://github.com/tenoriobolanosjuandiego8-glitch/Urbix/blob/6add0b6e88665f81c5e2539db6c155dbe5576c92/gps/services.py).

The simulator writes to the same GPS location model as operational telemetry; movement alone does not distinguish it from real buses. The dashboard can poll frequently; poll rate does not prove sample freshness. The README documents approximate route coordinates, demo data and simulated occupancy. Its 24-route seed distribution (Transpubenza 9, Translibertad 6, Sotracauca 5, Transtambo 4) also differs from the published TPC GTFS (8/8/5/3). Do not merge on a route number alone. No ETA endpoint, actual arrivals, or operational alert data were verified. No private endpoints, guessed deployments, credentials, or write calls were used.

## 3. Pinned GTFS audit

Downloaded [v2026.12.22-1](https://github.com/ColombiaTransit/gtfs-popayan/releases/tag/v2026.12.22-1), published December 22, 2026; 262,912 bytes; SHA-256 `5adcff4660c1564bb4d3ee16e4ac8c12cec18d9cbcf50993a93a4f543e456993`. Feed version 20261222, validity 2026-12-22 through 2027-03-21; timezone America/Bogota.

| Metric | Count |
| --- | ---: |
| Agencies | 4 |
| Bus routes (type 3) | 24 |
| Trips (frequency templates) | 144 |
| Stops | 753 |
| Stop times | 8,145 |
| Shape points | 16,251 |
| Frequency rows (exact_times=0) | 144 |

All tested route/trip/stop references resolve. Seven short names collide across agencies. E.g. short name 1 is sc1m, tl1bt, tp1bt, tt1m. The route IDs combine operator, number and vehicle class. Seed counts or route similarity are not an ID crosswalk. Transtambo route 3 and Transpubenza 11 are not in the published 24-route inventory; no automatic mapping. Historic/estimated stops and operating windows are static estimates, not measured dispatches.

For reproducibility:
```sh
python3 research/tools/audit_popayan_realtime.py /path/to/gtfs-popayan.zip
POPAYAN_GTFS_ZIP=/path/to/gtfs-popayan.zip python3 -m unittest discover -s research/tools -p test_popayan_realtime.py -v
```
See [audit JSON](popayan-realtime-audit-2026-12-28.json) and [HTTP evidence](popayan-realtime-http-2026-12-28.json). Five tests passed against the pinned ZIP.

## 4. Integration gates and next steps

1. Ask Movilidad Futura to confirm pilot status, operator coverage, public SIU endpoint and the technology vendor's responsible contact. Request real vs simulated flag, stable anonymous vehicle and route identifiers, measurement timestamp and data license. See [Spanish draft](solicitud-gtfs-rt-popayan.md); not sent.
2. With authorized read access, sample multiple times during service. Compare GPS timestamps, freshness, repeated values, source flag and route/direction agreement; do not capture identifiable driver or passenger data. No fabricated locations or production GTFS-RT based on simulation.
3. Build mapping keyed by operator + source route ID + vehicle class + direction/geometry; distinguish current TPC from planned SETP. Use stable anonymized vehicle identifiers. Do not equate exact_times=0 frequency templates to actual departures. Use start_date/start_time and route/direction only when supported by real data and the GTFS-RT spec; never invent trip IDs/timestamps.
4. VehiclePositions first after telemetry is validated. TripUpdates only with actual departure/ETA and stop mapping; ServiceAlerts only with a maintained operational notices source. Validate freshness, payload and foreign keys before any publication. Static data, official notices and simulation remain separate.

**Status:** VehiclePositions not verified; TripUpdates not verified; ServiceAlerts not verified; no public protobuf endpoint identified. No static feed changes and no scheduled polling.
