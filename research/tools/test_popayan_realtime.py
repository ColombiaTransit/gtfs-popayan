import os
import unittest
from audit_popayan_realtime import audit


@unittest.skipUnless(os.environ.get("POPAYAN_GTFS_ZIP"), "set POPAYAN_GTFS_ZIP to the pinned release ZIP")
class ReleaseAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit(os.environ["POPAYAN_GTFS_ZIP"])

    def test_release_identity(self):
        self.assertEqual(self.result["sha256"], "5adcff4660c1564bb4d3ee16e4ac8c12cec18d9cbcf50993a93a4f543e456993")

    def test_route_inventory(self):
        self.assertEqual(self.result["route_types"], {"3": 24})
        self.assertEqual(self.result["routes_by_agency"], {"sotracauca": 5, "translibertad": 8, "transpubenza": 8, "transtambo": 3})
        self.assertEqual(len(self.result["route_ids"]), 24)

    def test_ambiguous_route_names(self):
        self.assertEqual(self.result["ambiguous_short_names"]["1"], ["sc1m", "tl1bt", "tp1bt", "tt1m"])
        self.assertEqual(len(self.result["ambiguous_short_names"]), 7)

    def test_references(self):
        for key in ("unmatched_trip_route_ids", "unmatched_frequency_trip_ids",
                    "unmatched_stop_time_trip_ids", "unmatched_stop_time_stop_ids"):
            self.assertEqual(self.result[key], [])

    def test_frequency_service(self):
        self.assertEqual(self.result["frequency_exact_times"], {"0": 144})
        self.assertEqual(self.result["counts"]["stops"], 753)
        self.assertEqual(self.result["agency_timezones"], ["America/Bogota"])
        self.assertEqual(self.result["feed_info"][0]["feed_end_date"], "20270321")
