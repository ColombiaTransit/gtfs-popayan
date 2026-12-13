"""Route contiguous, locally unambiguous OSM intersection pairs.

Research fragments only: never join across missing transitions or publish GTFS.
"""
import argparse
import collections
import hashlib
import json
import math
import os
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
import requests

def distance(a,b):
    lat=math.radians((a[1]+b[1])/2)
    return 111195*math.hypot((a[0]-b[0])*math.cos(lat),a[1]-b[1])

def norm(s):
    s="".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))
    s=re.sub(r"\b(cra|kr|cr)\.?\s*", "carrera ", s)
    s=re.sub(r"\b(cll|cl)\.?\s*(?=\d)", "calle ", s)
    s=re.sub(r"\b(transv|tv)\.?\s*", "transversal ", s)
    s=re.sub(r"\bnorte\b","n",s)
    return re.sub(r"[^a-z0-9]","",s)

def choose(transition):
    candidates=transition["candidates"]
    if not candidates:
        return None
    pts=[c["coordinates"] for c in candidates]
    if max(distance(a,b) for a in pts for b in pts)>35:
        return None
    return min(candidates,key=lambda c:(sum(distance(c["coordinates"],p) for p in pts),c["osm_node_id"]))

def endpoint(raw):
    u=urlsplit(raw)
    if u.scheme not in ("https","http") or not u.netloc or u.username or u.password:
        raise ValueError("Invalid GRAPHHOPPER_URL")
    path=u.path.rstrip("/")
    if path.endswith(("/route","/info")):
        path=path.rsplit("/",1)[0]
    return urlunsplit((u.scheme,u.netloc,path+"/route",u.query,""))

def route(session,url,profile,a,b,street):
    direct=distance(a,b)
    if direct<5:
        return {"status":"coincident_anchors"}
    if direct>4000:
        return {"status":"long_anchor_gap","direct_m":round(direct)}
    payload={"profile":profile,"points":[a,b],"points_encoded":False,"instructions":False,"calc_points":True,"details":["street_name"]}
    try:
        r=session.post(url,json=payload,timeout=(8,25),allow_redirects=False)
        if r.status_code!=200:
            return {"status":"router_http_"+str(r.status_code)}
        p=r.json()["paths"][0]
        pts=p["points"]["coordinates"]
        if len(pts)<2 or any(len(x)!=2 or not all(math.isfinite(v) for v in x) for x in pts):
            return {"status":"invalid_geometry"}
        length=sum(distance(a,b) for a,b in zip(pts,pts[1:]))
        if not math.isfinite(length) or length<=0:
            return {"status":"invalid_length"}
        seconds=float(p["time"])/1000
        if not math.isfinite(seconds) or seconds<=0:
            return {"status":"invalid_time"}
        snap=max(distance(a,pts[0]),distance(b,pts[-1]))
        detail=p.get("details",{}).get("street_name",[])
        matched=0
        for start,end,name in detail:
            if not (0<=start<=end<len(pts)):
                return {"status":"invalid_street_detail"}
            if isinstance(name,str) and norm(name)==street:
                matched+=sum(distance(x,y) for x,y in zip(pts[start:end],pts[start+1:end+1]))
        share=matched/length
        diag={"direct_m":round(direct,1),"length_m":round(length,1),"seconds":round(seconds,1),"max_snap_m":round(snap,1),"street_match_share":round(share,3)}
        if snap>30:
            return {"status":"snap_too_far",**diag}
        if length>max(direct*2.5,direct+150):
            return {"status":"detour",**diag}
        if not detail:
            return {"status":"street_details_missing",**diag}
        if share<0.7:
            return {"status":"street_mismatch",**diag}
        return {"status":"routed_fragment_candidate","coordinates":pts,**diag}
    except (requests.RequestException,ValueError,TypeError,KeyError,IndexError,OverflowError):
        return {"status":"router_or_response_error"}

def run(args):
    raw=args.input.read_bytes()
    data=json.loads(raw)
    if data["directions"]!=42 or len(data["routes"])!=42:
        raise ValueError("Unexpected baseline direction count")
    url=endpoint(os.environ.get("GRAPHHOPPER_URL",""))
    profile=os.environ.get("GRAPHHOPPER_PROFILE","bus")
    session=requests.Session()
    session.headers.update({"Accept":"application/json","User-Agent":"ColombiaTransit Popayan research"})
    cid=os.getenv("CF_ACCESS_CLIENT_ID","")
    secret=os.getenv("CF_ACCESS_CLIENT_SECRET","")
    if bool(cid)!=bool(secret):
        raise ValueError("Incomplete configured router access")
    if cid:
        session.headers.update({"CF-Access-Client-Id":cid,"CF-Access-Client-Secret":secret})
    counts=collections.Counter()
    cache={}
    features=[]
    reports=[]
    fatal=False
    for d in data["routes"]:
        anchors=[choose(t) for t in d["transitions"]]
        segments=[]
        for i,(a,b) in enumerate(zip(anchors,anchors[1:])):
            street=d["waypoints"][i+1]["normalized"]
            if not a or not b:
                result={"status":"unresolved_anchor"}
            elif fatal:
                result={"status":"router_stopped"}
            else:
                key=(tuple(a["coordinates"]),tuple(b["coordinates"]),street)
                if key not in cache:
                    cache[key]=route(session,url,profile,a["coordinates"],b["coordinates"],street)
                result=cache[key]
                if result["status"] in ("router_http_401","router_http_403","router_http_429","router_http_404"):
                    fatal=True
            row={"index":i+1,"street":d["waypoints"][i+1]["source"],
                 **{k:v for k,v in result.items() if k!="coordinates"}}
            counts[row["status"]]+=1
            if row["status"]=="routed_fragment_candidate":
                features.append({"type":"Feature","properties":{"route_id":d["route_id"],"direction_id":d["direction_id"],**row,"approved":False},"geometry":{"type":"LineString","coordinates":result["coordinates"]}})
            segments.append(row)
        local=collections.Counter(s["status"] for s in segments)
        print("DIRECTION",d["route_id"],d["direction_id"],json.dumps(dict(local)),flush=True)
        reports.append({"route_id":d["route_id"],"direction_id":d["direction_id"],"transitions":len(anchors),"local_anchors":sum(a is not None for a in anchors),"segments":segments,"counts":dict(local),"complete_shape":False})
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"fragments.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False))
    result={"input_sha256":hashlib.sha256(raw).hexdigest(),"source":"OpenStreetMap contributors (ODbL), private GraphHopper; historical 2022 street descriptions","profile":profile,"counts":dict(counts),"unique_router_requests":len(cache),"complete_shapes":0,"publishable_gtfs":False,"directions":reports}
    (args.out/"routing-report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print("TOTALS",json.dumps(dict(counts)),"unique requests",len(cache),flush=True)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f:
            f.write("# Historical route fragments\n\n"+json.dumps(dict(counts),indent=2)+"\n\nNo complete shapes or GTFS approved.\n")
    if fatal or not features:
        raise SystemExit("No usable fragments or router access failure; see report")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    run(p.parse_args())
