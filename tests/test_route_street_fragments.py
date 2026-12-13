import unittest
from scripts.route_street_fragments import choose, distance, norm, route

class Response:
    status_code=200
    def __init__(self, path): self.path=path
    def json(self): return {"paths":[self.path]}
class Session:
    def __init__(self, path): self.path=path
    def post(self,*a,**kw): return Response(self.path)

class RoutingTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(norm("Cra. 7B"),norm("Carrera 7B"))
        self.assertEqual(norm("Calle 71 Norte"),norm("Calle 71N"))
    def test_empty_and_ambiguous(self):
        self.assertIsNone(choose({"candidates":[]}))
        self.assertIsNone(choose({"candidates":[{"coordinates":[-76.6,2.4],"osm_node_id":1},{"coordinates":[-76.6,2.41],"osm_node_id":2}]}))
    def test_local_cluster(self):
        self.assertIsNotNone(choose({"candidates":[{"coordinates":[-76.6,2.4],"osm_node_id":1},{"coordinates":[-76.6,2.4001],"osm_node_id":2}]}))
    def test_route_accept_reject(self):
        a,b=[-76.6,2.4],[-76.6,2.401]
        p={"points":{"coordinates":[a,b]},"time":12000,"details":{"street_name":[[0,1,"Carrera 7"]]}}
        self.assertEqual(route(Session(p),"https://example.invalid/route","bus",a,b,norm("Cra 7"))["status"],"routed_fragment_candidate")
        self.assertEqual(route(Session(p),"https://example.invalid/route","bus",a,b,norm("Cra 8"))["status"],"street_mismatch")
        p["details"]={}
        self.assertEqual(route(Session(p),"https://example.invalid/route","bus",a,b,norm("Cra 7"))["status"],"street_details_missing")
    def test_snap_guard(self):
        a,b=[-76.6,2.4],[-76.6,2.401]
        p={"points":{"coordinates":[[-76.601,2.4],b]},"time":12000,"details":{"street_name":[[0,1,"Carrera 7"]]}}
        self.assertEqual(route(Session(p),"https://example.invalid/route","bus",a,b,norm("Cra 7"))["status"],"snap_too_far")

if __name__=="__main__": unittest.main()
