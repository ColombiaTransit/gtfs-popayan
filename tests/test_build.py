import csv
import math
import sys
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_gtfs as b


def dist(a, c):
    return math.hypot((a[0] - c[0]) * 110575, (a[1] - c[1]) * 111220)

LINES, PATTERNS = 24, 48


class FeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = b.build(date(2026, 12, 22))
        cls.stops = {s["stop_id"]: (float(s["stop_lat"]), float(s["stop_lon"])) for s in cls.t["stops"]}
        cls.lines, cls.patterns = defaultdict(list), defaultdict(list)
        for p in cls.t["shapes"]:
            cls.lines[p["shape_id"]].append((float(p["shape_dist_traveled"]), float(p["shape_pt_lat"]), float(p["shape_pt_lon"])))
        for r in b.read("patterns"):
            cls.patterns[r["pattern_id"]].append((r["stop_id"], float(r["shape_dist_traveled"])))

    def test_counts(self):
        self.assertEqual((len(self.t["routes"]), len(self.patterns), len(self.lines)), (LINES, PATTERNS, PATTERNS))
        self.assertEqual({s["stop_id"] for s in self.t["stop_times"]}, set(self.stops))
        for pid, stops in self.patterns.items():
            self.assertGreaterEqual(len(stops), 25, pid)

    def test_stops_lie_on_their_line(self):
        for pid, stops in self.patterns.items():
            line = self.lines[pid]
            for sid, s in stops:
                i = max(1, next((i for i, p in enumerate(line) if p[0] >= s), len(line) - 1))
                p, q = line[i - 1], line[i]
                f = (s - p[0]) / ((q[0] - p[0]) or 1)
                self.assertLess(dist((p[1] + f * (q[1] - p[1]), p[2] + f * (q[2] - p[2])), self.stops[sid]), 61, (pid, sid))

    def test_distances_match_the_line(self):
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                self.assertLess(abs(dist(p[1:], q[1:]) - (q[0] - p[0])), 3, pid)
            for (_, x), (_, y) in zip(self.patterns[pid], self.patterns[pid][1:]):
                self.assertGreater(y, x, pid)

    def test_every_route_has_two_directions(self):
        directions = defaultdict(set)
        for r in b.read("patterns"):
            directions[r["route_id"]].add((r["pattern_id"], r["direction_id"]))
        for rid, found in directions.items():
            self.assertEqual({d for _, d in found}, {"0", "1"}, rid)
            ends = [self.patterns[p] for p, _ in sorted(found)]
            for x, y in (ends, ends[::-1]):
                self.assertLess(dist(self.stops[x[-1][0]], self.stops[y[0][0]]), 900, rid)
        for pid, stops in self.patterns.items():
            self.assertTrue(all(x[0] != y[0] for x, y in zip(stops, stops[1:])), pid)

    def test_buses_follow_the_one_way_streets_in_the_centre(self):
        # Calle 4 runs west, Calle 5 and 7 east, Carrera 3 north, Carreras 4 and 9 south.
        streets = [((2.44532, -76.61474), (2.44764, -76.61964)), ((2.44486, -76.61485), (2.44159, -76.60692)),
                   ((2.44257, -76.61510), (2.43825, -76.60263)), ((2.43386, -76.60581), (2.44434, -76.60207)),
                   ((2.44550, -76.60258), (2.43224, -76.60731)),
                   ((2.44612, -76.60726), (2.43525, -76.61132))]
        seen = 0
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                m = ((p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
                for a, c in streets:
                    d = ((c[0] - a[0]) / dist(a, c), (c[1] - a[1]) / dist(a, c))
                    along = (m[0] - a[0]) * 110575 * d[0] * 110575 + (m[1] - a[1]) * 111220 * d[1] * 111220
                    across = abs((m[0] - a[0]) * 110575 * d[1] * 111220 - (m[1] - a[1]) * 111220 * d[0] * 110575)
                    move = (q[1] - p[1]) * 110575 * d[0] * 110575 + (q[2] - p[2]) * 111220 * d[1] * 111220
                    if 30 < along < dist(a, c) - 30 and across < 15 and abs(move) > max(25, 0.9 * dist(p[1:], q[1:])):
                        seen += 1
                        self.assertGreater(move, 0, (pid, m))
        self.assertGreater(seen, 40)

    def test_stops_are_on_the_right_hand_side(self):
        right = total = 0
        for pid, stops in self.patterns.items():
            line = self.lines[pid]
            for sid, s in stops[1:-1]:
                i = max(1, next((i for i, p in enumerate(line) if p[0] >= s), len(line) - 1))
                p, q, x = line[i - 1], line[i], self.stops[sid]
                cross = ((q[2] - p[2]) * (x[0] - p[1]) - (q[1] - p[1]) * (x[1] - p[2]))
                right += cross < 0
                total += 1
        self.assertGreater(right / total, 0.9)

    def test_every_route_carries_a_warning(self):
        self.assertTrue(all("2022" in r["route_desc"] for r in self.t["routes"]))

    def test_headways_of_the_field_study(self):
        with open(b.ROOT / "research/field-studies-2022.csv", encoding="utf-8") as f:
            study = {r["route_id"].lower(): float(r["interval_min_summary"]) for r in csv.DictReader(f)}
        for r in b.read("service"):
            rid = r["pattern_id"].rsplit("-", 1)[0]
            self.assertAlmostEqual(int(r["headway_secs"]) / 60 / (2 if r["service_id"] == "sunday" else 1), study[rid], delta=0.2, msg=rid)

    def test_route_9_ends_at_rio_blanco(self):
        # Since April 2026 it does not go on to La Venta.
        self.assertLess(max(p[1] for pid in ("tp9m-0", "tp9m-1") for p in self.lines[pid]), 2.51)

    def test_public_names(self):
        for s in self.t["stops"]:
            self.assertNotRegex(s["stop_name"].lower(), r"^$|paradero|estimada|rural$|t[eé]cnico")

    def test_no_gaps_or_detours_between_stops(self):
        for pid, stops in self.patterns.items():
            for (a, x), (c, y) in zip(stops, stops[1:]):
                self.assertLess(y - x, 1200, (pid, a, c))

    def test_speeds_are_plausible(self):
        last = {}
        for r in b.read("patterns"):
            last[r["pattern_id"]] = float(r["shape_dist_traveled"]) / max(1, int(r["run_seconds"])) * 3.6
        for pid, speed in last.items():
            self.assertTrue(11 < speed < 25, (pid, speed))

    def test_frequencies_and_calendar(self):
        last = {}
        for f in self.t["frequencies"]:
            self.assertLess(f["start_time"], f["end_time"])
            self.assertGreaterEqual(f["start_time"], last.get(f["trip_id"], ""))
            last[f["trip_id"]] = f["end_time"]
        added = {r["date"] for r in self.t["calendar_dates"] if r["exception_type"] == 1}
        self.assertEqual(added, {"20261225", "20270101", "20270111"})


if __name__ == "__main__":
    unittest.main()
