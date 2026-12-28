# GTFS Popayán

GTFS feed for the city buses of Popayán, Cauca, Colombia.

**Download:** https://github.com/ColombiaTransit/gtfs-popayan/releases/latest/download/gtfs-popayan.zip

This feed is unofficial. The 24 routes and their headways come from a field study of 2022 and may have changed. All stops and passing times are estimates. The [release notes](https://github.com/ColombiaTransit/gtfs-popayan/releases/latest) list all assumptions.

| Company | Routes |
|---|---|
| Sotracauca Mettro | 1, 2, 7, 8, 9 |
| Translibertad | 1, 2, 3, 4, 7 and minibus 1M, 3M, 5M |
| Transpubenza | 1, 2, 6, 8 and minibus 5M, 8M, 9M, 10M |
| Transtambo | 1, 4, 6 |

The planned system of the city (SETP) is not in this feed. It does not run yet.

## Building and releasing

```sh
pip install 'holidays>=0.60,<1'
python scripts/build_gtfs.py
```

This writes `build/gtfs-popayan.zip` from the tables in `data/`. The calendar covers three months from the build date; use `--start` for another date. [PROVENANCE.md](data/PROVENANCE.md) describes every table and how it was made.

*Build and validate GTFS* does the same with tests and the MobilityData validator. *Release GTFS* publishes the feed when the data or scripts change on `main`, and every month to extend the calendar. The download address stays the same.

## Research

- [Values of the field study of 2022](research/field-studies-2022.csv) and its street lists for [Sotracauca](research/itineraries-2022-sotracauca.json), [Translibertad](research/itineraries-2022-translibertad.json), [Transpubenza](research/itineraries-2022-transpubenza.json) and [Transtambo](research/itineraries-2022-transtambo.json)
- [Number of routes in 2026](research/tpc-2026-fet-evidence.md) and [current service](research/current-service-followup-2026.md)
- [Sources for stops](research/2023-2026-followup-and-stop-sources.md) and [for hours and fares](research/operations-and-fares-sources.md)

The notes mention scripts and data that are no longer in the repository. They are in the history, up to commit `1bdf2d0`.

## Next steps

- Ask the Secretaría de Tránsito for the list of the 24 active routes, with hours and weekend service.
- Find the route of Transpubenza 11 and Transtambo 3.
- Find the municipal list of stops.
- Check if Transpubenza 9M goes to La Venta again.

## Realtime research

[Popayán realtime audit (2026-12-28)](research/popayan-realtime-2026-12-28.md): official fleet technology pilot, Urbix source and simulation caveat, current GTFS identifier audit, and follow-up request. No verified production realtime feed yet.
