"""Build and validate route-specific research geometry; no GTFS publication."""
import argparse, json, math, os, hashlib
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import networkx as nx
import requests
from shapely.geometry import LineString, Point
from shapely.ops import substring

SCALE=111195
def project(p): return (p[0]*SCALE,p[1]*SCALE)
def unproject(p): return [p[0]/SCALE,p[1]/SCALE]
def distance(a,b): return math.dist(project(a),project(b))
def endpoint(raw):
    u=urlsplit(raw)
    if u.scheme not in ("http","https") or not u.netloc or u.username or u.password:
        raise ValueError("Invalid GraphHopper endpoint")
    path=u.path.rstrip("/")
    if path.endswith(("/route","/info")): path=path.rsplit("/",1)[0]
    return urlunsplit((u.scheme,u.netloc,path+"/route",u.query,""))

def build_graph(osm):
    graph=nx.DiGraph()
    coords={}
    for w in osm["elements"]:
        t=w["tags"]
        if t.get("highway") not in {"primary","secondary","tertiary","unclassified","residential","service","trunk","primary_link","secondary_link","tertiary_link","trunk_link","living_street","road","track"}:
            continue
        if t.get("motor_vehicle") in {"no","private"} or (t.get("access") in {"no","private"} and t.get("bus") not in {"yes","designated"}):
            continue
        ns=w["nodes"]; geo=w["geometry"]
        if len(ns)!=len(geo): raise ValueError("OSM geometry mismatch")
        for n,p in zip(ns,geo): coords[n]=(p["lon"],p["lat"])
        for a,b in zip(ns,ns[1:]):
            edge={"weight":distance(coords[a],coords[b]),"name":t.get("name","(unnamed)"),"way":w["id"]}
            if t.get("oneway")!="-1": graph.add_edge(a,b,**edge)
            if t.get("oneway") not in {"yes","1","true","-1"} and (t.get("junction")!="roundabout" or t.get("oneway")=="no"):
                graph.add_edge(b,a,**edge)
            elif t.get("oneway")=="-1": graph.add_edge(b,a,**edge)
    return graph,coords

def ordered_passage(line, points, tolerance=25):
    """Check earliest feasible passage through each tolerance disc, in order.
    Unlike global nearest projection this supports repeated road sections.
    """
    coords=list(line.coords)
    cursor=0.0
    segments=[]
    for a,b in zip(coords,coords[1:]):
        length=math.dist(a,b)
        if length>0:
            segments.append((cursor,cursor+length,a,b))
            cursor+=length
    cursor=0.0
    for p in points:
        found=None
        for start,end,a,b in segments:
            if end<cursor: continue
            length=end-start
            dx,dy=b[0]-a[0],b[1]-a[1]
            x,y=p.x-a[0],p.y-a[1]
            along=(x*dx+y*dy)/length
            perp2=max(0.0,x*x+y*y-along*along)
            if perp2>tolerance*tolerance: continue
            delta=math.sqrt(max(0.0,tolerance*tolerance-perp2))
            lo=max(cursor,start,start+along-delta)
            hi=min(end,start+along+delta)
            if lo<=hi+1e-8:
                found=lo
                break
        if found is None: return False
        cursor=found
    return True

def route_piece(session,url,profile,reference,required_chainages=()):
    steps=max(1,math.ceil(reference.length/75))
    positions=sorted({0.0,reference.length,*[reference.length*i/steps for i in range(1,steps)],*required_chainages})
    filtered=[]
    for pos in positions:
        if not filtered or pos-filtered[-1]>0.01: filtered.append(pos)
    checks=[reference.interpolate(pos) for pos in filtered]
    body={"profile":profile,"points":[unproject((p.x,p.y)) for p in checks],"points_encoded":False,"instructions":False,"calc_points":True,"ch.disable":True,"pass_through":True}
    try:
        r=session.post(url,json=body,timeout=(10,60),allow_redirects=False)
        if r.status_code==400:
            for k in ("ch.disable","pass_through"): body.pop(k)
            r=session.post(url,json=body,timeout=(10,60),allow_redirects=False)
        if r.status_code!=200: return None,{"status":"HTTP_"+str(r.status_code)}
        p=r.json()["paths"][0]
        line=LineString([project(x) for x in p["points"]["coordinates"]])
        ratio=line.length/reference.length
        snap=max(Point(line.coords[0]).distance(checks[0]),Point(line.coords[-1]).distance(checks[-1]))
        haus=reference.hausdorff_distance(line)
        ordered=ordered_passage(line,checks)
        via=max(p.distance(line) for p in checks)
        seconds=float(p["time"])/1000
        ok=0.85<=ratio<=1.18 and snap<=20 and haus<=35 and via<=25 and ordered and math.isfinite(seconds) and seconds>0
        report={"status":"accepted" if ok else "geometry_mismatch","reference_m":round(reference.length,1),"routed_m":round(line.length,1),"ratio":round(ratio,3),"max_snap_m":round(snap,1),"hausdorff_m":round(haus,1),"via_m":round(via,1),"ordered":ordered,"seconds":round(seconds,1)}
        return (line if ok else None),report
    except (requests.RequestException,ValueError,TypeError,KeyError,IndexError):
        return None,{"status":"router_or_response_error"}

def feature(rid,d,coords,**kw):
    return {"type":"Feature","properties":{"route_id":rid,"direction_id":d,"approved":False,**kw},"geometry":{"type":"LineString","coordinates":[unproject(p) for p in coords]}}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--osm",type=Path,required=True)
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    raw=args.osm.read_bytes()
    config=json.loads(args.config.read_text())
    graph,coords=build_graph(json.loads(raw))
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    session=requests.Session()
    session.headers.update({"Accept":"application/json","User-Agent":"ColombiaTransit route research"})
    cid=os.getenv("CF_ACCESS_CLIENT_ID","");secret=os.getenv("CF_ACCESS_CLIENT_SECRET","")
    if bool(cid)!=bool(secret):raise ValueError("Incomplete router credentials")
    if cid:session.headers.update({"CF-Access-Client-Id":cid,"CF-Access-Client-Secret":secret})
    url=endpoint(os.environ["GRAPHHOPPER_URL"]);profile=os.getenv("GRAPHHOPPER_PROFILE","bus")
    refs=[];routed=[];fragments=[];results=[]
    for d in config["directions"]:
        di=d["direction_id"];anchors=d["anchors"]
        nodes=[];legs=[];anchor_chainages=[0.0];chainage=0.0
        for a,b in zip(anchors,anchors[1:]):
            path=nx.shortest_path(graph,a,b,weight="weight")
            edges=[graph[x][y] for x,y in zip(path,path[1:])]
            names=[]
            for e in edges:
                if names and names[-1][0]==e["name"]:names[-1][1]+=e["weight"]
                else:names.append([e["name"],e["weight"]])
            legs.append({"from_node":a,"to_node":b,"length_m":round(sum(e["weight"] for e in edges),1),"streets":[[n,round(v,1)] for n,v in names]})
            nodes.extend(path if not nodes else path[1:])
            chainage+=sum(e['weight'] for e in edges)
            anchor_chainages.append(chainage)
        ref=LineString([project(coords[n]) for n in nodes])
        refs.append(feature(config["route_id"],di,list(ref.coords),status="osm_reference_hypothesis",length_m=round(ref.length,1)))
        # Every reference chunk is checked. Keep individual valid fragments even when a full direction fails.
        count=math.ceil(ref.length/1000); pieces=[];qa=[]
        boundaries=[ref.length*i/count for i in range(count+1)]
        overrides=d.get('chunk_boundary_anchor_nodes',{})
        for key,node in overrides.items():
            idx=int(key)
            if not 0<idx<count or anchors.count(node)!=1:
                raise ValueError('Invalid chunk boundary anchor override')
            boundaries[idx]=anchor_chainages[anchors.index(node)]
        if any(b<=a or b-a>1250 for a,b in zip(boundaries,boundaries[1:])):
            raise ValueError('Invalid chunk boundaries or excessive chunk length')
        for i in range(count):
            lo,hi=boundaries[i],boundaries[i+1]
            part=substring(ref,lo,hi)
            required=[v-lo for v in anchor_chainages if lo+0.01<v<hi-0.01]
            line,result=route_piece(session,url,profile,part,required)
            qa.append({"chunk":i,**result})
            if line is not None:
                pieces.append((i,line))
                fragments.append(feature(config["route_id"],di,list(line.coords),status="checked_chunk",chunk=i))
            if result["status"] in {"HTTP_401","HTTP_403","HTTP_429","HTTP_404"}:break
        merged=[];complete=len(pieces)==count
        if complete:
            for _,line in pieces:
                c=list(line.coords)
                if merged and math.dist(merged[-1],c[0])>5:complete=False;break
                merged.extend(c if not merged or merged[-1]!=c[0] else c[1:])
        row={"direction_id":di,"reference_m":round(ref.length,1),"chunks":count,"chunk_boundary_anchor_nodes":overrides,"accepted_chunks":len(pieces),"complete":False,"legs":legs,"qa":qa}
        if complete:
            actual=LineString(merged)
            # Check all original anchor points in traversal order on the whole candidate.
            anchor_points=[Point(project(coords[n])) for n in anchors]
            anchor_distance=max(p.distance(actual) for p in anchor_points)
            # Loops may repeat a location; use reference chunk order instead of nearest global projection.
            whole_haus=actual.hausdorff_distance(ref)
            row.update(max_anchor_m=round(anchor_distance,1),hausdorff_m=round(whole_haus,1),whole_candidate_m=round(actual.length,1))
            ordered_anchors=ordered_passage(actual,anchor_points)
            row['ordered_anchors']=ordered_anchors
            if anchor_distance<=25 and whole_haus<=35 and .85<=actual.length/ref.length<=1.18 and ordered_anchors:
                row.update(complete=True,routed_m=round(actual.length,1),drive_seconds=round(sum(x["seconds"] for x in qa)),max_anchor_m=round(anchor_distance,1),hausdorff_m=round(whole_haus,1))
                routed.append(feature(config["route_id"],di,merged,status="graphhopper_historical_candidate",length_m=row["routed_m"],drive_seconds=row["drive_seconds"]))
        results.append(row)
        print("ROUTE_DIRECTION",json.dumps({k:v for k,v in row.items() if k not in {"legs","qa"}}),flush=True)
        for q in qa:
            if q["status"]!="accepted":print("REJECTED_CHUNK",di,json.dumps(q),flush=True)
    for name,features in [("osm-reference",refs),("graphhopper-candidates",routed),("graphhopper-fragments",fragments)]:
        (out/(name+".geojson")).write_text(json.dumps({"type":"FeatureCollection","features":features}))
    total=sum(x["routed_m"] for x in results if x["complete"])
    report={"route_id":config["route_id"],"profile":profile,"osm_sha256":hashlib.sha256(raw).hexdigest(),"status":"historical_research_only","publishable_gtfs":False,"directions":results,"complete_directions":len(routed),"reference_roundtrip_m":round(sum(x["reference_m"] for x in results),1),"routed_roundtrip_m":round(total,1) if len(routed)==2 else None,"source_roundtrip_m":round(config["expected_roundtrip_km"]*1000,1),"unresolved":config["unresolved"]}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    report["source_length_delta_pct"]=round(100*(report["reference_roundtrip_m"]/report["source_roundtrip_m"]-1),2)
    report["source_length_review_required"]=abs(report["source_length_delta_pct"])>5
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print("ROUTE_TOTAL",json.dumps({k:v for k,v in report.items() if k not in {"directions","unresolved"}}),flush=True)

if __name__=="__main__":main()
