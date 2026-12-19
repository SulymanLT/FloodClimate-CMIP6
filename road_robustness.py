if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

import argparse,csv,hashlib,json,re
from pathlib import Path
import rasterio,numpy as np
from rasterio.features import shapes
from pyproj import Transformer
from shapely import transform
from shapely.geometry import LineString,box,shape
from shapely.ops import unary_union
a=argparse.ArgumentParser()
a.add_argument('replay',type=Path);a.add_argument('output',type=Path)
a.add_argument('--base',type=Path);a.add_argument('--outer',type=Path)
p=a.parse_args(); root=p.replay
base=p.base or root/'data'; outer=p.outer or root/'return_period'
for sub,man in [(base,'RETURN_BASE_SHA256.txt'),(outer,'RETURN_OUTER_SHA256.txt')]:
    for line in (root/man).read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((sub/name).read_bytes()).hexdigest()==digest,name
major={'motorway','trunk','primary','secondary','tertiary'}
major|={v+'_link' for v in major}
all_roads=major|{'unclassified','residential','living_street','service'}
crop=box(6.721,7.721,6.819,7.819);proj=Transformer.from_crs(4326,32632,always_xy=True).transform
def km(g):return transform(g,proj,interleaved=False).length/1000
specs={'all':[],'major':[],'all_no_tagged':[],'major_no_tagged':[]}
for f in json.loads((base/'roads_230101.geojson').read_text())['features']:
    g=f['geometry']; z=f['properties']; h=z.get('highway')
    if not g or h not in all_roads:continue
    tagged=any(v not in ('no','false','0') for k,v in re.findall(r'"(bridge|tunnel)"=>"([^"]+)"',z.get('other_tags') or ''))
    geom=shape(g).intersection(crop)
    if geom.is_empty or not geom.length:continue
    specs['all'].append(geom)
    if h in major:specs['major'].append(geom)
    if not tagged:specs['all_no_tagged'].append(geom)
    if h in major and not tagged:specs['major_no_tagged'].append(geom)
nets={x:unary_union(v) for x,v in specs.items()}; totals={x:km(g) for x,g in nets.items()}
rows=[]
for rp in (25,100,500):
 for label in ('pc','rcp26','rcp85'):
    with rasterio.open((base if rp==100 else outer/str(rp))/(label+'.tif')) as r:
        data=r.read(1,masked=True); old=totals.copy()
        assert r.crs.to_epsg()==4326 and r.nodata==0
        for th in (0,.1,.3,1.):
            m=(data>th).filled(False)
            area=unary_union([shape(g) for g,v in shapes(m.astype('uint8'),mask=m,transform=r.transform)])
            for spec,geom in nets.items():
                dist=km(geom.intersection(area)); assert 0<=dist<=old[spec]+.001
                old[spec]=dist
                rows.append(dict(return_period=rp,layer=label,cutoff=th,subset=spec,road_km=totals[spec],overlap_km=dist,overlap_percent=100*dist/totals[spec]))
ref=json.loads((root/'GIRI_Lokoja_Road_Screen_Receipt.json').read_text())['screen']
for lab in ('pc','rcp26','rcp85'):
 for subset,refspec in [('all','all_selected'),('all_no_tagged','exclude_tagged_bridge_tunnel')]:
    x=next(r for r in rows if (r['return_period'],r['layer'],r['cutoff'],r['subset'])==(100,lab,0,subset))
    assert abs(x['overlap_km']-ref[refspec]['scenarios'][lab]['positive_pixel_overlap_km'])<1e-7
with p.output.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f'{len(rows)} rows; RP100 baseline rechecked. Networks {totals}')
