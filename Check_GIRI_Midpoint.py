if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

"""Alternative grid assignment: dense length-weighted midpoint raster lookup."""
import json,sys
from pathlib import Path
import numpy as np
from pyproj import Transformer
import rasterio
from shapely import get_coordinates,segmentize
from shapely.geometry import LineString,box
from shapely.ops import unary_union

p=Path(sys.argv[1])
j=json.loads(Path(sys.argv[2]).read_text())
sel=set(j['road_classes']); crop=box(*j['roi_wsen'])
features=json.loads((p/'roads_230101.geojson').read_text())['features']
lines=[]
for f in features:
    g=f['geometry']
    if f['properties']['highway'] not in sel or not g:continue
    for c in ([g['coordinates']] if g['type']=='LineString' else g['coordinates']):
        a=LineString(c).intersection(crop)
        if a.length:lines.append(a)
u=unary_union(lines)
dx=[];dy=[];w=[]
t=Transformer.from_crs(4326,32632,always_xy=True)
for line in u.geoms if u.geom_type=='MultiLineString' else [u]:
    xy=get_coordinates(segmentize(line,0.0000125))
    x,y=t.transform(*xy.T)
    mid=(xy[1:]+xy[:-1])/2
    dx.extend(mid[:,0]);dy.extend(mid[:,1]);w.extend(np.hypot(np.diff(x),np.diff(y))/1000)
w=np.asarray(w)
q={}
for k in ('pc','rcp26','rcp85'):
    with rasterio.open(p/(k+'.tif')) as ds:
        col,row=~ds.transform*(np.array(dx),np.array(dy))
        assert ((row>=0)&(col>=0)&(row<ds.height)&(col<ds.width)).all()
        a=ds.read(1)[row.astype(int),col.astype(int)]>0
        exact=j['screen']['all_selected']['scenarios'][k]['positive_pixel_overlap_km']
        q[k]={'midpoint_km':float(w[a].sum()),'intersection_km':exact,'abs_difference_km':float(abs(w[a].sum()-exact))}
assert max(v['abs_difference_km'] for v in q.values())<.15
print(json.dumps({'approximation_max_step_degrees':.0000125,'projected_subsegments':len(w),'scenarios':q},indent=2))
