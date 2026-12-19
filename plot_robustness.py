import csv,sys
from pathlib import Path
from matplotlib import pyplot as plt
rows=list(csv.DictReader(open(sys.argv[1],newline='')))
fig,axes=plt.subplots(2,3,figsize=(11,6.6),sharex=True,sharey=True,layout='constrained')
for i,(subset,label) in enumerate([('all','All selected roads'),('major','Motorway through tertiary + links')]):
    for j,rp in enumerate(('25','100','500')):
        a=axes[i,j]
        for layer,caption,color in [('pc','Historical (W5E5)','#233047'),('rcp26','SSP1–2.6','#007f73'),('rcp85','SSP5–8.5','#b4472d')]:
            r=[r for r in rows if (r['subset'],r['return_period'],r['layer'])==(subset,rp,layer)]
            a.plot([float(x['cutoff']) for x in r],[float(x['overlap_percent']) for x in r],marker='o',lw=2,label=caption,color=color)
        a.set_title(f'{label}\n{rp}-year product',fontsize=10)
        a.grid(alpha=.2)
        if j==0:a.set_ylabel('Selected road length (%)')
        if i==1:a.set_xlabel('Native modeled-value cutoff')
axes[0,0].legend(frameon=False,fontsize=8)
fig.suptitle('Lokoja | Sensitivity of mapped road-centreline overlap')
fig.savefig(Path(sys.argv[2]),dpi=180)
