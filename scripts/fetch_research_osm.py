"""Independent OSM data snapshot, not an official stop inventory."""
import json, os, urllib.parse, urllib.request
from pathlib import Path

BBOX="(2.32,-76.78,2.70,-76.47)"
def fetch(query):
    endpoint=os.environ["OVERPASS_URL"].rstrip("/")
    if not endpoint.endswith("/interpreter"):
        endpoint+="/interpreter"
    req=urllib.request.Request(endpoint,data=urllib.parse.urlencode({"data":query}).encode(),headers={"User-Agent":"ColombiaTransit Popayan research","Accept":"application/json","Content-Type":"application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req,timeout=240) as r:
        data=json.load(r)
    if "remark" in data or "error" in data:
        raise RuntimeError(str(data.get("remark",data.get("error"))))
    return data

def main():
    out=Path("build/osm");out.mkdir(parents=True,exist_ok=True)
    roads=fetch('[out:json][timeout:180];way["highway"]'+BBOX+';out geom;')
    places=fetch('[out:json][timeout:120];(nwr["name"]["place"]'+BBOX+';nwr["name"]["amenity"]'+BBOX+';nwr["name"]["shop"]'+BBOX+';nwr["name"]["office"]'+BBOX+';nwr["name"]["leisure"]'+BBOX+';nwr["name"]["landuse"]'+BBOX+';nwr["name"]["building"]'+BBOX+';nwr["name"]["tourism"]'+BBOX+';);out center;')
    stops=fetch('[out:json][timeout:90];(nwr["highway"="bus_stop"]'+BBOX+';nwr["public_transport"="platform"]["bus"="yes"]'+BBOX+';nwr["public_transport"="stop_position"]["bus"="yes"]'+BBOX+';);out center;')
    for name,obj in [("roads",roads),("places",places),("stops",stops)]:
        print("OSM",name,len(obj["elements"]),flush=True)
        (out/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False))
if __name__=="__main__":main()
