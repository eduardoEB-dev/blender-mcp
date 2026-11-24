from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
root=Path(__file__).resolve().parents[1]
a=np.load(root.parent/'codex_earL_benchmark_2026-11-22'/'scratch/shells_trial2.npz')
j=np.load(root/'scratch/refined_relief.npz')
def section(v,f,dim,offset,shift=0):
    q=(v-a['c'])@a['axes'].T
    q[:,2]+=shift
    q=q[f]
    g=q[:,:,dim]-offset
    mask=(g.min(1)<0)&(g.max(1)>0)
    q,g=q[mask],g[mask]
    i,k=np.where(g*np.roll(g,-1,axis=1)<0)
    l=(k+1)%3
    t=g[i,k]/(g[i,k]-g[i,l])
    s=q[i,k]+t[:,None]*(q[i,l]-q[i,k])
    return s[:,[1-dim,2]].reshape(-1,2,2)
fig,axs=plt.subplots(1,3,figsize=(13,5),layout='constrained')
for ax,dim,offset,shift,title in zip(axs,[1,0,1],[.047,.063,.047],[0,0,-8],
                                         ['Seated, long section','Seated, short section','Exploded, long section']):
    for key,cap,color,darker,d in [('ear','e','#b77e4b','#8c4821',shift),('head','h','#618aa4','#234a68',0)]:
        for v,f,col,width in [(a['v'],a[key],color,1.4),(j[cap+'v'],j[cap+'c'],darker,1.5)]:
            ax.add_collection(LineCollection(section(v,f,dim,offset,d),colors=col,linewidths=width))
    ax.set(xlim=(-11,11),ylim=(8,-20 if shift else -12),xlabel='Transverse position (mm)',ylabel='Axial position (mm, inward positive)',title=title)
    ax.set_aspect('equal'); ax.grid(alpha=.19)
fig.suptitle('Ear.L | Actual mesh sections · brown ear / blue head')
fig.savefig(root/'out/refined_cross_section.png',dpi=180)




