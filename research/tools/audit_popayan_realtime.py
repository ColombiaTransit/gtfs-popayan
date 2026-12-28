"""Offline audit of a published Popayán static GTFS ZIP for realtime mapping."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile


def audit(path):
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        def rows(name):
            with archive.open(name + ".txt") as source:
                return list(csv.DictReader(io.TextIOWrapper(source, encoding="utf-8-sig")))

        routes, trips, frequencies, agencies, stops, times = (
            rows(n) for n in ("routes", "trips", "frequencies", "agency", "stops", "stop_times"))
        route_ids = {r["route_id"] for r in routes}
        trip_ids = {t["trip_id"] for t in trips}
        stop_ids = {s["stop_id"] for s in stops}
        short_names = collections.defaultdict(list)
        for route in routes:
            short_names[route["route_short_name"]].append(route["route_id"])
        return {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "counts": {name: len(rows(name)) for name in (
                "agency", "routes", "trips", "stops", "stop_times", "shapes",
                "frequencies", "calendar", "calendar_dates")},
            "route_types": dict(sorted(collections.Counter(r["route_type"] for r in routes).items())),
            "routes_by_agency": dict(sorted(collections.Counter(r["agency_id"] for r in routes).items())),
            "route_ids": sorted(route_ids),
            "ambiguous_short_names": {k: sorted(v) for k, v in sorted(short_names.items()) if len(v) > 1},
            "agency_timezones": sorted({a["agency_timezone"] for a in agencies}),
            "frequency_exact_times": dict(sorted(collections.Counter(f.get("exact_times", "") for f in frequencies).items())),
            "unmatched_trip_route_ids": sorted({t["route_id"] for t in trips} - route_ids),
            "unmatched_frequency_trip_ids": sorted({f["trip_id"] for f in frequencies} - trip_ids),
            "unmatched_stop_time_trip_ids": sorted({s["trip_id"] for s in times} - trip_ids),
            "unmatched_stop_time_stop_ids": sorted({s["stop_id"] for s in times} - stop_ids),
            "feed_info": rows("feed_info"),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.zip), ensure_ascii=False, indent=2))
