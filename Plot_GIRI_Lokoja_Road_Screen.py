"""Display scenario-only and shared positive product support, not dry ground."""
import json,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import rasterio
import numpy as np
p=Path(sys.argv[1])
roads=json.loads(Path(sys.argv[2]).read_text())['features']
receipt=json.loads(Path(sys.argv[3]).read_text())
out=Path(sys.argv[4])
S=[]
for a in ('pc','rcp26','rcp85'):
    with rasterio.open(p/f'{a}.tif') as f:
        S.append(f.read(1)>0); b=f.bounds
fig,axs=plt.subplots(1,3,figsize=(11,4.2),layout='constrained')
colors=['#f6f6f4','#21758a','#e7882f','#80478f']
for ax,j,t in zip(axs,range(3),('A  Baseline','B  SSP1-2.6','C  SSP5-8.5')):
    classes=np.zeros(S[0].shape,int)
    classes[S[0]&S[j]]=1
    classes[~S[0]&S[j]]=2
    classes[S[0]&~S[j]]=3
    ax.imshow(classes,origin='upper',extent=[b.left,b.right,b.bottom,b.top],
              interpolation='nearest',cmap=ListedColormap(colors),vmin=0,vmax=3)
    for f in roads:
        g=f.get("geometry")
        if not g or f['properties'].get('highway') not in receipt['road_classes']:continue
        paths=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
        for coords in paths:
            x,y=np.asarray(coords)[:,:2].T
            ax.plot(x,y,color='#212b2f',lw=.34,alpha=.75)
    ax.set(xlim=(6.721,6.819),ylim=(7.721,7.819),title=t,xlabel='Longitude (°E)',aspect='equal')
    ax.tick_params(labelsize=8)
axs[0].set_ylabel('Latitude (°N)')
l=[Patch(facecolor=colors[0],edgecolor='#ddd',label='No positive value in either layer'),
   Patch(facecolor=colors[1],label='Positive in baseline and panel'),Patch(facecolor=colors[2],label='Positive in panel only')]
fig.legend(handles=l,loc='outside lower center',ncol=3,frameon=False,fontsize=9)
fig.suptitle('Lokoja: 100-year GIRI hazard support over a fixed road network',fontsize=13)
fig.savefig(out.with_suffix('.png'),dpi=300)
fig.savefig(out.with_suffix('.pdf'))
