if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

"""Compare product-positive road overlap across preregistered return levels."""
from pathlib import Path
import hashlib,json,subprocess,sys,xml.etree.ElementTree as ET
import numpy as np
import rasterio

root=Path(sys.argv[1]); base=Path(sys.argv[2]); overlay=Path(sys.argv[3])
modes=('pc','rcp26','rcp85')
period_dirs={25:root/'25',100:base,500:root/'500'}
cap=root/'capabilities.xml'
titles={}
for e in ET.parse(cap).getroot().iter():
    if e.tag.split('}')[-1]!='Layer':continue
    kv={x.tag.split('}')[-1]: x.text for x in e}
    if 'Name' in kv:titles[kv['Name']]=kv.get('Title')
rasters={};net={};rows={}
for rp,d in period_dirs.items():
    road=base/'roads_230101.geojson'
    r=json.loads(subprocess.check_output([sys.executable,str(overlay),str(d),str(road)]))
    assert r['hashes']['road_source']=='51a2ed876c4c2979aafcc8513c9068a279ff812aa82eb406b7c1380d8c53a988'
    rows[rp]={"layer_titles":{c:titles[f'unepgrid:global_{c}_h{rp}glob'] for c in modes},
              "overlay_receipt":r}
    for spec,v in r['screen'].items():
        net.setdefault(spec,[]).append(v['unique_network_km'])
    for c in modes:
        with rasterio.open(d/(c+'.tif')) as f:
            assert f.shape==(120,120) and f.crs.to_epsg()==4326 and f.nodata==0
            assert np.allclose(list(f.transform)[:6],[1/1200,0,6.72,0,-1/1200,7.82],rtol=0,atol=1e-10)
            rasters[rp,c]=f.read(1)>0
assert all(np.ptp(x)<1e-8 for x in net.values())
def pair(x,y):
    return {"lower_positive":int(x.sum()),"upper_positive":int(y.sum()),
            "lower_positive_not_upper":int((x&~y).sum()),"upper_only_positive":int((y&~x).sum())}
return_levels={c:{f'{a}_to_{b}':pair(rasters[a,c],rasters[b,c])
    for a,b in ((25,100),(100,500),(25,500))} for c in modes}
climate={rp:{f'{a}_to_{b}':pair(rasters[rp,a],rasters[rp,b])
    for a,b in zip(modes,modes[1:])} for rp in rows}
km={spec:{rp:{c:item['overlay_receipt']['screen'][spec]['scenarios'][c]['positive_pixel_overlap_km']
    for c in modes} for rp,item in rows.items()} for spec in net}
print(json.dumps({"network_km":{k:v[0] for k,v in net.items()},"road_overlap_km":km,
    "strict_monotonic_climate_road_overlap":{spec:all(x['pc']<x['rcp26']<x['rcp85'] for x in rr.values()) for spec,rr in km.items()},
    "strict_monotonic_return_road_overlap":{spec:all(rr[25][c]<rr[100][c]<rr[500][c] for c in modes) for spec,rr in km.items()},
    "within_scenario_return_pixel_transitions":return_levels,"within_return_climate_pixel_transitions":climate,
    "catalogue_response_sha256":hashlib.sha256(cap.read_bytes()).hexdigest(),"periods":rows},indent=2))
