"""Build the 2022 editor-only GTFS from pinned, geometrically checked candidates.

No current-service claims. Reference points are not passenger stops; all
pickup/drop_off values are 1. Do not refresh dates or use this as a journey feed.
"""
import csv, datetime as dt, hashlib, io, json, math, zipfile
from pathlib import Path
import holidays
from shapely.geometry import LineString, Point
from reconstruct_route_candidate import project, unproject

ROOT=Path("build")
REPO="https://github.com/ColombiaTransit/gtfs-popayan"
AGENCIES={"TL":"Translibertad","TP":"Transpubenza","SC":"Sotracauca Mettro","TT":"Rápido Tambo"}
def hms(seconds):
    seconds=int(seconds);return f"{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02}"
def load_csv(path,key):
    with open(path,encoding="utf-8-sig",newline="") as f:return {r[key]:r for r in csv.DictReader(f)}
def main():
    conf=json.loads(Path("research/editor-preview-sources.json").read_text())
    ops=load_csv("research/field-studies-2022.csv","route_id")
    old=load_csv("research/operations-2015.csv","source_route_code")
    stop_objects=json.loads((ROOT/"osm/stops.json").read_text())["elements"]
    rows={name:[] for name in ("agency","stops","routes","trips","stop_times","calendar","calendar_dates","shapes","frequencies","feed_info")}
    start=conf["service_period"]["start"];end=conf["service_period"]["end"]
    service="historical_weekday_example"
    rows["calendar"].append(dict(service_id=service,monday=1,tuesday=1,wednesday=1,thursday=1,friday=1,saturday=0,sunday=0,start_date=start,end_date=end))
    lo=dt.datetime.strptime(start,"%Y%m%d").date();hi=dt.datetime.strptime(end,"%Y%m%d").date()
    for date in sorted(holidays.country_holidays("CO",years=range(lo.year,hi.year+1))):
        if lo<=date<=hi and date.weekday()<5:
            rows["calendar_dates"].append(dict(service_id=service,date=date.strftime("%Y%m%d"),exception_type=2))
    stop_index={};attribution=[];qa=[]
    def register(sid,name,p,desc):
        if sid not in stop_index:
            row=dict(stop_id=sid,stop_name=name,stop_lat=f"{p[1]:.7f}",stop_lon=f"{p[0]:.7f}",stop_desc=desc,location_type=0)
            stop_index[sid]=row
            rows["stops"].append(row)
        return sid
    for a in conf["route_artifacts"]:
        rid=a["route_id"];agency=rid[:2]
        d=ROOT/"reviewed"/rid
        report=json.loads((d/"report.json").read_text())
        obj=json.loads((d/"graphhopper-candidates.geojson").read_text())
        assert report["route_id"]==rid and report["complete_directions"]==2
        features={f["properties"]["direction_id"]:f for f in obj["features"]}
        assert set(features)=={0,1}
        if agency not in {x["agency_id"] for x in rows["agency"]}:
            rows["agency"].append(dict(agency_id=agency,agency_name=AGENCIES[agency]+" (referencia histórica)",agency_url=REPO,agency_timezone="America/Bogota",agency_lang="es"))
        rows["routes"].append(dict(route_id=rid,agency_id=agency,route_short_name=rid,route_long_name=a.get("origin","Occidente")+" – "+a["headsigns"][0],route_type=3,route_desc="Reconstrucción histórica 2022 para edición. Trazado candidato; horarios estimados; sin paradas ni servicio vigente verificados. No usar para viajar.",route_url=REPO))
        refs={x["direction_id"]:x for x in report["directions"]}
        cycle=float(ops[rid]["cycle_min"])*60
        headway=round(float(ops[rid]["interval_min_summary"])*60)
        old_id=rid.replace("BT","B")
        old_id=old_id.replace("SC","ST",1) if old_id.startswith("SC") else old_id
        window=old[old_id]
        qa_row={"route_id":rid,"artifact_id":a["artifact_id"],"historical_cycle_min":cycle/60,"headway_secs":headway,"window_source":"2015 historical dispatch window; illustrative reuse only","directions":[]}
        for di,f in sorted(features.items()):
            assert f["properties"]["route_id"]==rid and refs[di]["complete"]
            pts=f["geometry"]["coordinates"]
            assert len(pts)>=2 and all(len(p)==2 and -77<p[0]<-76 and 2<p[1]<3 for p in pts)
            line=LineString([project(p) for p in pts])
            shape_id=f"{rid}-{di}"
            trip_id=shape_id+"-example"
            rows["trips"].append(dict(route_id=rid,service_id=service,trip_id=trip_id,trip_headsign=a["headsigns"][di]+" (histórico)",direction_id=di,shape_id=shape_id))
            chain=0.0
            for i,p in enumerate(pts):
                if i:chain+=math.dist(project(pts[i-1]),project(p))
                rows["shapes"].append(dict(shape_id=shape_id,shape_pt_lat=f"{p[1]:.7f}",shape_pt_lon=f"{p[0]:.7f}",shape_pt_sequence=i+1,shape_dist_traveled=f"{chain:.3f}"))
            dur=round(cycle*refs[di]["drive_seconds"]/sum(v["drive_seconds"] for v in refs.values()))
            seq=[]
            for tag,p,dist in [("inicio",pts[0],0.0),("fin",pts[-1],line.length)]:
                sid=f"ref-{shape_id}-{tag}"
                register(sid,f"Referencia {rid} {di} {tag} (no parada)",p,"Punto de referencia geométrica. No se ha comprobado que sea una parada. Sin ascenso ni descenso.")
                seq.append((dist,sid))
            for e in stop_objects:
                t=e.get("tags",{})
                p=e if e.get("type")=="node" else e.get("center",{})
                if "lon" not in p or "lat" not in p:continue
                ll=(p["lon"],p["lat"]);point=Point(project(ll))
                if line.distance(point)>35:continue
                s=line.project(point)
                if s<60 or line.length-s<60:continue
                sid=f"osm-{e['type']}-{e['id']}"
                name=t.get("name") or t.get("ref") or f"Paradero OSM {e['id']}"
                register(sid,name+" (asociación no verificada)",ll,"Elemento de parada OSM cercano al trazado; no se ha verificado que esta ruta lo atienda. Sin ascenso ni descenso.")
                seq.append((s,sid));attribution.append({"stop_id":sid,"osm_type":e["type"],"osm_id":e["id"],"route_id":rid,"direction_id":di,"distance_m":round(line.distance(point),1)})
            # Avoid duplicate/near-identical projected chainages in the same trip.
            retained=[]
            for s,sid in sorted(seq):
                if retained and s-retained[-1][0]<5:continue
                retained.append((s,sid))
            assert retained[0][0]==0 and retained[-1][0]==line.length
            for i,(s,sid) in enumerate(retained):
                t=hms(round(dur*s/line.length))
                rows["stop_times"].append(dict(trip_id=trip_id,arrival_time=t,departure_time=t,stop_id=sid,stop_sequence=i+1,pickup_type=1,drop_off_type=1,shape_dist_traveled=f"{s:.3f}",timepoint=0 if 0<i<len(retained)-1 else 1))
            rows["frequencies"].append(dict(trip_id=trip_id,start_time=window["dispatch_start"]+":00",end_time=window["dispatch_end"]+":00",headway_secs=headway,exact_times=0))
            qa_row["directions"].append({"direction_id":di,"shape_length_m":round(line.length,1),"estimated_trip_secs":dur,"reference_points":2,"osm_stop_candidates":len(retained)-2})
        qa.append(qa_row)
    rows["feed_info"].append(dict(feed_publisher_name="ColombiaTransit — histórico, solo edición",feed_publisher_url=REPO,feed_lang="es",feed_start_date=start,feed_end_date=end,feed_version=conf.get("feed_version","historical-2022-v0.1.0")))
    counts={k:len(v) for k,v in rows.items()}
    n=len(conf["route_artifacts"])
    assert counts["routes"]==n and counts["trips"]==2*n and counts["stop_times"]>=4*n
    assert all(x["pickup_type"]==1 and x["drop_off_type"]==1 for x in rows["stop_times"])
    out=ROOT/"gtfs-popayan-historical-editor.zip"
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in rows.items():
            if not data:continue
            f=io.StringIO(newline="");w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n");w.writeheader();w.writerows(data)
            z.writestr(name+".txt",f.getvalue().encode("utf-8"))
    report={"scope":"historical editor-only preview; incomplete network; not an operational passenger feed","service_period":[start,end],"counts":counts,"routes":qa,"osm_stop_associations":attribution,"actual_boarding_assignments_verified":0,"sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"license":"OSM-derived data © OpenStreetMap contributors, ODbL 1.0: https://www.openstreetmap.org/copyright","source_notes":conf}
    (ROOT/"editor-feed-report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print("EDITOR_GTFS",json.dumps(counts),out.stat().st_size,"bytes",flush=True)
if __name__=="__main__":main()
