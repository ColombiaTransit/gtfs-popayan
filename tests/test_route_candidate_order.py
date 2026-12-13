import unittest
from shapely.geometry import LineString, Point
from scripts.reconstruct_route_candidate import ordered_passage

class PassageTests(unittest.TestCase):
    def test_repeated_road(self):
        line=LineString([(0,0),(100,0),(0,0),(-100,0)])
        self.assertTrue(ordered_passage(line,[Point(0,0),Point(90,0),Point(20,0),Point(-90,0)],1))
    def test_reverse_order(self):
        line=LineString([(0,0),(100,0)])
        self.assertFalse(ordered_passage(line,[Point(90,0),Point(20,0)],1))
    def test_off_route(self):
        self.assertFalse(ordered_passage(LineString([(0,0),(100,0)]),[Point(50,26)],25))
    def test_boundary(self):
        self.assertTrue(ordered_passage(LineString([(0,0),(100,0)]),[Point(50,25)],25))
    def test_duplicate_vertices(self):
        self.assertTrue(ordered_passage(LineString([(0,0),(0,0),(100,0)]),[Point(0,0),Point(100,0)],1))

if __name__=="__main__":
    unittest.main()
