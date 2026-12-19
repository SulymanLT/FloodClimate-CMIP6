if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

"""Replay directly retrieved GIRI native grid and a fixed public OSM extract.
Only positive native product support is interpreted; zero/nodata is not observed dryness.
"""
import hashlib, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.features import shapes
from shapely.geometry import LineString, box, shape
from shapely import transform
from shapely.ops import unary_union

data=Path(sys.argv[1])
osm=Path(sys.argv[2])
levels=["pc","rcp26","rcp85"]
roads={"motorway","trunk","primary","secondary","tertiary","unclassified","residential","living_street","service","motorway_link","trunk_link","primary_link","secondary_link","tertiary_link"}
def osm_ways(path):
    if path.suffix==".geojson":
        a=json.loads(path.read_text())
        out=[]
        for f in a["features"]:
            g=f.get("geometry")
            if not g: continue
            tags=dict(f["properties"])
            for k,value in re.findall(r'"(bridge|tunnel)"=>"([^"]+)"',tags.get("other_tags") or ""):
                tags[k]=value
            paths=[g["coordinates"]] if g["type"]=="LineString" else g["coordinates"]
            assert g["type"] in ("LineString","MultiLineString")
            out.extend((tags.get("osm_id"),tags,c) for c in paths)
        return out
    if path.suffix==".json":
        a=json.loads(path.read_text())
        if "remark" in a: raise ValueError(a["remark"])
        return [(e["id"],e.get("tags",{}),[(p["lon"],p["lat"]) for p in e["geometry"]]) for e in a["elements"] if e["type"]=="way"]
    r=ET.parse(path).getroot()
    assert r.tag=="osm"
    coords={n.attrib["id"]:(float(n.attrib["lon"]),float(n.attrib["lat"])) for n in r.findall("node")}
    return [(w.attrib["id"],{x.attrib["k"]:x.attrib["v"] for x in w.findall("tag")},[coords[n.attrib["ref"]] for n in w.findall("nd")]) for w in r.findall("way")]
def hash_file(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=[rasterio.open(data/(x+".tif")) for x in levels]
grid={(s.crs.to_epsg(),s.shape,s.transform,s.nodata) for s in src}
assert len(grid)==1 and src[0].crs.to_epsg()==4326 and src[0].nodata==0
v=[s.read(1) for s in src]
assert all((x>=0).all() for x in v)
crop=box(6.721,7.721,6.819,7.819)
project=Transformer.from_crs(4326,32632,always_xy=True).transform
def km(g):return transform(g,project,interleaved=False).length/1000
def area(mask):
    return unary_union([shape(g) for g,z in shapes(mask.astype("uint8"),mask=mask,transform=src[0].transform) if z])
positive=[a>0 for a in v]
summary={"native_pixels_positive":dict(zip(levels,[int(p.sum()) for p in positive])),"raster_pixels":int(v[0].size),"crs":"EPSG:4326","road_length_crs":"EPSG:32632","hashes":{**{x:hash_file(data/(x+".tif")) for x in levels},"road_source":hash_file(osm)},"roi_wsen":[6.721,7.721,6.819,7.819],"road_classes":sorted(roads),"positive_value_only":True,"screen":{}}
lines=[]; nonbridge=[]
for _,tags,coords in osm_ways(osm):
    if tags.get("highway") not in roads or len(coords)<2: continue
    l=LineString(coords).intersection(crop)
    if l.is_empty or l.length==0: continue
    lines.append(l)
    if (tags.get("bridge") or "no") in ("no","false","0") and (tags.get("tunnel") or "no") in ("no","false","0"):nonbridge.append(l)
assert len(lines)>0
for spec,xx in [("all_selected",lines),("exclude_tagged_bridge_tunnel",nonbridge)]:
    network=unary_union(xx)
    total=km(network)
    assert total>1
    res={"unique_network_km":total,"ways_intersecting":len(xx),"scenarios":{}}
    for i,name in enumerate(levels):
      m=positive[i]
      info={"positive_pixel_overlap_km":km(network.intersection(area(m)))}
      if i>0:
        base=positive[0]
        info.update({"positive_in_both_km":km(network.intersection(area(base&m))),
          "positive_only_scenario_km":km(network.intersection(area(m&~base))),
          "positive_only_baseline_km":km(network.intersection(area(base&~m)))})
        assert abs(info["positive_in_both_km"]+info["positive_only_scenario_km"]-info["positive_pixel_overlap_km"])<0.01
      res["scenarios"][name]=info
    summary["screen"][spec]=res
print(json.dumps(summary,indent=2,sort_keys=True))
