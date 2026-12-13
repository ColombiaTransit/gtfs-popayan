"""Conservative batch candidate generation; unresolved streets stay explicit.

Produces reference geometry and suggested anchor chains for review. Only the
manually reviewed configurations are admitted to the initial editor GTFS.
"""
import collections, csv, json, math, re, unicodedata
from pathlib import Path
import networkx as nx
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
import numpy as np
from reconstruct_route_candidate import build_graph, distance, project

def norm(s):
    s="".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+"," ",s).split())

def road(s):
    s=norm(re.sub(r"\([^)]*\)","",s))
    s=re.sub(r"^(avenida|av)\s+","",s)
    s=re.sub(r"^(cra|kr|cr)\s*","carrera ",s)
    s=re.sub(r"^(cll|cl)\s*(?=\d)","calle ",s)
    s=re.sub(r"^(transv|tv)\s*","transversal ",s)
    s=re.sub(r"\bnorte\b","n",s)
    s=re.sub(r"\b(oriente|este)\b","e",s)
    if s in ("variante","panamericana","carretera panamericana"):
        return "carreterapanamericana"
    if re.fullmatch(r"(carrera|calle|transversal|diagonal)\s*\d+[a-z0-9 ]*",s):
        return s.replace(" ","")
    return None

def main():
    out=Path("build/batch");out.mkdir(parents=True,exist_ok=True)
    osm=json.loads(Path("build/osm/roads.json").read_text())
    places=json.loads(Path("build/osm/places.json").read_text())["elements"]
    graph,coords=build_graph(osm)
    nodes=list(graph.nodes); tree=cKDTree([project(coords[n]) for n in nodes])
    named=collections.defaultdict(set)
    way_names={}
    for w in osm["elements"]:
        tags=w.get("tags",{})
        keys=set()
        for field in ("name","alt_name","official_name","loc_name"):
            keys.update(road(n) for n in tags.get(field,"").split(";"))
        keys.discard(None);way_names[w["id"]]=keys
        for key in keys:named[key].update(n for n in w["nodes"] if n in graph)
    node_index={n:i for i,n in enumerate(nodes)}
    edge_list=list(graph.edges(data=True))
    edge_from=np.array([node_index[a] for a,b,e in edge_list])
    edge_to=np.array([node_index[b] for a,b,e in edge_list])
    edge_m=np.array([e["weight"] for a,b,e in edge_list])
    edge_names=[way_names[e["way"]] for a,b,e in edge_list]
    matrices={}
    def cost_matrix(keys):
        k=tuple(sorted(keys))
        if k not in matrices:
            weights=edge_m.copy()
            if keys:
                factor=1.5 if len(keys)==1 else .2
                off=np.array([not bool(names&keys) for names in edge_names])
                weights+=edge_m*off*factor
            # Explicit directed edges; do not infer reverse access.
            matrices[k]=csr_matrix((weights,(edge_from,edge_to)),shape=(len(nodes),len(nodes)))
            if len(matrices)>64:
                first=next(iter(matrices))
                if first!=k:del matrices[first]
        return matrices[k]
    # Road-side reference hypotheses previously reviewed for the same corridors.
    fixed={
      "despacho principal translibertad":[3009458679,3009458640],
      "despacho sede operativa occidente transpubenza":[9295408419],
      "sede operativa occidente transpubenza":[9295408419],
      "sena":[4818092049,5000272822],
      "terminal de transporte":[9323229323,5952401649,6384026518],
      "terminal de transportes":[9323229323,5952401649,6384026518],
      "parque carlos alban":[4814641292,5371054537],
      "glorieta chirimia":[5948961448],
      "glorieta la chirimia":[5948961448],
      "glorieta de la chirimia":[5948961448],
      "e s e maria occidente":[1285572689],
      "cementerio":[655411450,3558893016],
      "terraplaza":[5339953744],
    }
    # Exclude misleading matches identified in the earlier landmark audit.
    blocked={"glorieta el paso","los naranjos","glorieta bella vista","complejo deportivo","secretaria de transito","unicauca sede las guacas","unicauca sede las guacas","puente seco"}
    def closest(pt,limit=250,k=3):
        ds,idx=tree.query(project(pt),k=k)
        return [nodes[int(i)] for d,i in zip(ds,idx) if d<=limit]
    def place(s):
        key=norm(s)
        if key in fixed:return [n for n in fixed[key] if n in graph],"reviewed_corridor_proxy"
        if key in blocked:return [],"ambiguous_landmark"
        key=re.sub(r"^(vereda|parcelacion)\s+","",key)
        if len(key)<4:return [],"unresolved_landmark"
        matches=[]
        for e in places:
            t=e.get("tags",{}); name=norm(t.get("name",""))
            if not name:continue
            if name==key or name=="vereda "+key or name=="parcelacion "+key:
                p=e if e.get("type")=="node" else e.get("center",{})
                if "lon" in p and "lat" in p:matches.append((p["lon"],p["lat"]))
        if not matches:return [],"unresolved_landmark"
        if any(distance(a,b)>400 for a in matches for b in matches):
            return [],"ambiguous_landmark"
        result=set()
        for p in matches:result.update(closest(p))
        return sorted(result),"locality_road_proxy"
    def explicit(s):
        parts=re.split(r"\s+con\s+",s,flags=re.I)
        if len(parts)==2:
            a,b=map(road,parts)
            if a and b:return sorted(named[a]&named[b])
        return []
    def groups(seq):
        rows=[];missing=[]
        for i,s in enumerate(seq):
            a=road(s); exp=explicit(s)
            if exp:rows.append((float(i),s,exp,"explicit_intersection"))
            elif not a:
                ns,kind=place(s)
                if ns:rows.append((float(i),s,ns,kind))
                else:missing.append({"index":i,"label":s,"reason":kind})
            if i+1<len(seq):
                b=road(seq[i+1])
                if a and b:
                    if a==b:continue
                    ns=sorted(named[a]&named[b])
                    if ns:rows.append((i+.5,s+" / "+seq[i+1],ns,"street_intersection"))
                    else:missing.append({"index":i+.5,"label":s+" / "+seq[i+1],"reason":"no_shared_node"})
        return rows,missing
    def select(seq):
        rows,missing=groups(seq)
        if len(rows)<3 or rows[0][0]>1.5 or rows[-1][0]<len(seq)-2.5:
            return None,{"reason":"unresolved_endpoint_or_too_few_anchors","unresolved":missing,"groups":len(rows)}
        # Keep ambiguity explicit; cap combinatorial cases instead of selecting
        # arbitrary points from a city-wide road-name match.
        if any(len(r[2])>30 for r in rows):
            return None,{"reason":"excessive_intersection_ambiguity","unresolved":missing,"groups":len(rows)}
        states={n:(0,[n],[]) for n in rows[0][2]}
        for prev,cur in zip(rows,rows[1:]):
            next_states={}
            keys={road(s) for i,s in enumerate(seq) if prev[0]<i<cur[0]}-{None}
            starts=list(states)
            matrix=cost_matrix(keys)
            dist,pred=dijkstra(matrix,directed=True,indices=[node_index[n] for n in starts],limit=35000,return_predecessors=True)
            for dest in cur[2]:
                di=node_index[dest]
                best=None
                for j,start in enumerate(starts):
                    val=states[start][0]+dist[j,di]
                    if not math.isfinite(val) or (best is not None and val>=best[0]):continue
                    p=[di];cursor=di
                    while cursor!=node_index[start]:
                        cursor=int(pred[j,cursor])
                        if cursor<0 or len(p)>len(nodes):break
                        p.append(cursor)
                    if cursor!=node_index[start]:continue
                    path=[nodes[i] for i in reversed(p)]
                    length=sum(graph[a][b]["weight"] for a,b in zip(path,path[1:]))
                    if length>14000:continue
                    cost,chain,paths=states[start]
                    best=(float(val),chain+[dest],paths+[path])
                if best is not None:next_states[dest]=best
            if not next_states:return None,{"reason":"disconnected_candidate_groups","unresolved":missing,"groups":len(rows),"failed_group":cur[1]}
            states=next_states
        _,chain,paths=min(states.values(),key=lambda x:x[0])
        path=[]
        for p in paths:path.extend(p if not path else p[1:])
        if len(path)<2:return None,{"reason":"empty_path","unresolved":missing}
        edges=[graph[a][b] for a,b in zip(path,path[1:])]
        length=sum(e["weight"] for e in edges)
        road_seq=[road(s) for s in seq if road(s)]
        actual=[way_names[e["way"]] for e in edges]
        # LCS with edge-level alias sets, preserving order (not a proof of
        # exact historical alignment, even when every name occurs).
        prev=[0]*(len(actual)+1)
        for key in road_seq:
            cur=[0]
            for i,keys in enumerate(actual,1):
                cur.append(max(cur[-1],prev[i],prev[i-1]+int(key in keys)))
            prev=cur
        coverage=prev[-1]/max(1,len(road_seq))
        edge_pairs=set(zip(path,path[1:]))
        repeats=sum(graph[a][b]["weight"] for a,b in zip(path,path[1:]) if (b,a) in edge_pairs)
        return {"anchors":chain,"coordinates":[coords[n] for n in path]}, {"length_m":round(length,1),"named_street_order_coverage":round(coverage,3),"reversed_edge_m":round(repeats,1),"groups":len(rows),"unresolved":missing,"group_selection":[{"label":r[1],"kind":r[3],"candidates":len(r[2]),"node":n} for r,n in zip(rows,chain)]}
    manual={p.stem.split("-")[0].upper() for p in Path("research").glob("*-anchors.json")}
    ops={r["route_id"]:r for r in csv.DictReader(open("research/field-studies-2022.csv"))}
    reports=[];features=[]
    for f in sorted(Path("research").glob("itineraries-2022-*.json")):
        for route in json.loads(f.read_text())["routes"]:
            rid=route["route_id"]
            if rid in manual:continue
            rr={"route_id":rid,"status":"automated_hypothesis_unreviewed","directions":[]}
            total=0;ok=0
            for d in route["directions"]:
                selected,diag=select(d["waypoints"])
                di=d["direction_id"]
                rr["directions"].append({"direction_id":di,**diag})
                if selected:
                    ok+=1;total+=diag["length_m"]
                    features.append({"type":"Feature","properties":{"route_id":rid,"direction_id":di,"status":"unreviewed_osm_hypothesis","approved":False,"length_m":diag["length_m"]},"geometry":{"type":"LineString","coordinates":selected["coordinates"]}})
                    rr["directions"][-1]["anchors"]=selected["anchors"]
            rr["complete_directions"]=ok
            if ok==2:
                rr["roundtrip_m"]=round(total,1)
                rr["summary_length_km"]=float(ops[rid]["length_km_summary"])
                rr["summary_length_delta_pct"]=round(100*(total/(1000*rr["summary_length_km"])-1),2)
            reports.append(rr)
            print("BATCH",rid,ok,rr.get("summary_length_delta_pct"),flush=True)
    (out/"batch-candidates.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features}))
    (out/"batch-report.json").write_text(json.dumps({"manual_routes":sorted(manual),"routes":reports,"complete_route_hypotheses":sum(r["complete_directions"]==2 for r in reports),"published":False},indent=2,ensure_ascii=False))
if __name__=="__main__":main()
