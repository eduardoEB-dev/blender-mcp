import sys
sys.path.insert(0,'scratch')
from green_sections import *
ts=np.load('scratch/green__TMP_HatFS3.npy')
fig,axs=plt.subplots(2,5,figsize=(16,7),sharex=True,sharey=True)
for y,ax in zip([-39.5,-40.55,-41.55,-42.2,-48,-50.8,-51.25,-51.75,-52,-52.25],axs.flat):
    seg=section(ts,y)
    ax.add_collection(LineCollection(seg,colors='tab:blue',linewidths=1.25))
    ax.axhline(270.5,c='gray',lw=.5)
    if y1<=y<=y0: ax.axhline(curve(y0-y),c='green',lw=.8)
    ax.set_title(str(y)); ax.set_xlim(406,427); ax.set_ylim(258,274); ax.grid(alpha=.2)
fig.tight_layout()
fig.savefig('scratch/green_sections2.png')
