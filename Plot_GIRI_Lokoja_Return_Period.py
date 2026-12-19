import json,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
receipt=json.loads(Path(sys.argv[1]).read_text())
r=receipt["road_overlap_km"]["all_selected"]
q=receipt["road_overlap_km"]["exclude_tagged_bridge_tunnel"]
p=[25,100,500]; s=[str(x) for x in p]
fig,(a,b)=plt.subplots(1,2,figsize=(9,3.55),layout='constrained')
for k,name,color,marker in [('pc','Baseline','#49545a','s'),('rcp26','SSP1-2.6','#1d718b','o'),('rcp85','SSP5-8.5','#b45d22','^')]:
    a.plot(p,[r[x][k] for x in s],color=color,marker=marker,label=name)
a.set(title='A  Road overlap by product',ylabel='Positive-pixel road overlap (km)')
a.legend(frameon=False,fontsize=8)
b.plot(p,[r[x]['rcp26']-r[x]['pc'] for x in s],color='#1d718b',marker='o',label='SSP1-2.6 minus baseline')
b.plot(p,[r[x]['rcp85']-r[x]['rcp26'] for x in s],color='#b45d22',marker='^',label='SSP5-8.5 minus SSP1-2.6')
b.set(title='B  Matched differences',ylabel='Difference (km)')
b.legend(frameon=False,fontsize=8)
for ax in (a,b):
    ax.spines[['top','right']].set_visible(False)
    ax.set(xlabel='Nominal return period (years)',xscale='log',xticks=p)
    ax.set_xticklabels(s);ax.grid(axis='y',alpha=.2)
fig.suptitle('Lokoja: GIRI comparison on the same 362.27 km road network',fontsize=12)
fig.savefig(Path(sys.argv[2]),dpi=300)
