"""Check the built feed and print the release notes in Markdown."""
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path


def main(directory):
    notices = json.loads((directory / "validation/report.json").read_text())["notices"]
    count = lambda level: sum(n.get("totalNotices", 0) for n in notices if n.get("severity") == level)
    if count("ERROR"):
        raise SystemExit("Validator errors; refusing release")
    with zipfile.ZipFile(directory / "gtfs-popayan.zip") as z:
        rows = lambda name: list(csv.DictReader(io.StringIO(z.read(name + ".txt").decode())))
        routes, stops, info, trips, bands = rows("routes"), rows("stops"), rows("feed_info")[0], rows("trips"), rows("frequencies")
        agency = {a["agency_id"]: a["agency_name"] for a in rows("agency")}
    day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    route = {t["trip_id"]: (t["route_id"], t["service_id"]) for t in trips}
    minutes = defaultdict(str)
    for f in bands:
        minutes[route[f["trip_id"]]] = f"{int(f['headway_secs']) // 60} min"
    print("""GTFS feed for the city buses of Popayán, in Cauca. Unofficial: made by ColombiaTransit, not by the city or the bus companies.

**The routes and headways are from 2022 and may have changed.** They come from a field study of Movilidad Futura, the municipal transport agency. No newer route list was found. The description of every route in the feed repeats this warning.

**It is not certain that all 24 routes still run.** The city counted 24 active routes in 2026, but it does not say which ones. In the counts per company, Translibertad has one minibus route less than this feed. Route 11 of Transpubenza ran in 2026 but is missing here, so one other route of Transpubenza may have stopped.

**All stops and passing times are estimates.**

**Download:** https://github.com/ColombiaTransit/gtfs-popayan/releases/latest/download/gtfs-popayan.zip

| Company | Route | Weekdays and Saturday | Sunday and public holidays |
|---|---|---|---|""")
    for r in routes:
        rid = r["route_id"]
        print(f"| {agency[r['agency_id']]} | {r['route_short_name']} {r['route_long_name']} | {minutes[rid, 'weekday']} | {minutes[rid, 'sunday']} |")
    print(f"""
An M is a minibus route. Translibertad and Transpubenza use some numbers twice, for a bus and for a minibus with another route.

Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## From published or official sources

- **Lines and headways:** the field study of April to June 2022, with maps of Movilidad Futura for both directions of each route. The maps were made in 2020.
- **Number of routes in 2026:** the [proposal for a fare fund](https://www.concejodepopayan.gov.co/files/ESTABILIZACI%C3%93N%20TARIFARIA%20TRANSPORTE%2020261130005302.pdf) of the city.
- **Transpubenza 9M ends at Río Blanco:** the company [shortened it in April 2026](https://periodicovirtual.com/transpubenza-ajusta-operacion-de-rutas-9-y-11-hasta-rio-blanco-por-situacion-de-orden-publico/) for safety reasons. It was called temporary. It is not known if buses go on to La Venta again.

## Assumptions

- **Lines:** traced over the streets of OpenStreetMap along these maps, with respect for one-way streets.
- **Hours:** Sotracauca 06:00 to 20:00, Translibertad and Transpubenza 05:50 to 20:00 (10M from 05:40), Transtambo 05:40 to 19:00. These are the hours in a mobility study of 2015.
- **Weekends:** no source was found. Saturdays run as weekdays. Sundays and public holidays have half the service.
- **Travel times:** from the round trip times in the study of 2022, with a speed between 14 and 21 km/h. Transtambo 6 uses 20 km/h, because its round trip time is not plausible, and so does Transpubenza 9M, because it is shorter now.
- **Bus stops:** placed near street crossings, about every 300 metres in town and 700 metres outside town. The city has marked stops, but the list was not available.

## Take care at the edge of the city

In October 2026 the [city council](https://www.concejodepopayan.gov.co/news/show/title/concejo-de-popay-n-cuestiona-la-crisis-del-transporte-p-blico-y-la-personer-a-anuncia-seguimiento-a-las-rutas-incumplidas/src/%40random659027f921135) named Aida Lucía, Complejo Deportivo, Cajete, Julumito, Puelenje and Torres as areas with too few buses or none. The city also names Figueroa and La Playa as areas without service. This affects the ends of Sotracauca 7, 8 and 9, Transtambo 1 and 6, and Transpubenza 8M.

**Not included:** Transpubenza 11, because the study has the wrong map for it, Transtambo 3, because its route is only known by neighbourhood, and fares.

Corrections are welcome as an [issue](https://github.com/ColombiaTransit/gtfs-popayan/issues), in Spanish or English. [PROVENANCE.md](https://github.com/ColombiaTransit/gtfs-popayan/blob/main/data/PROVENANCE.md) describes how the data was made.

Lines, stops and stop names contain data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright).

> **En español:** feed no oficial. Los recorridos y las frecuencias vienen de un estudio de campo de Movilidad Futura de 2022 y pueden haber cambiado. No es seguro que las 24 rutas sigan prestando servicio. Los horarios son de 2015 y los fines de semana son una suposición. Todos los paraderos y las horas de paso son aproximados.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
