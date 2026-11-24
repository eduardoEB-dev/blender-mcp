from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
root=Path(__file__).resolve().parents[1]
d=np.load(root/'scratch/coupons.npz')
source=np.load(root/'scratch/source_patches.npz')
report=json.loads((root/'logs/validation.json').read_text())
navy='#234a68'; rust='#a85d3c'; gray='#595e65'
def assembly(name):
    v=d[name+'_v'].astype(float).copy()
    socket=name.endswith('Socket')
    v[:,2]-=6.15 if socket else 4.4
    if socket: v[:,[0,2]]*=-1
    return v,d[name+'_f']
def section(v,f):
    t=v[f]
    vals=t[:,:,1]-.049
    active=(vals.min(1)<0)&(vals.max(1)>0)
    t,vals=t[active],vals[active]
    i,j=np.where(vals*np.roll(vals,-1,axis=1)<0)
    k=(j+1)%3
    u=vals[i,j]/(vals[i,j]-vals[i,k])
    points=t[i,j]+u[:,None]*(t[i,k]-t[i,j])
    return points[:,[0,2]].reshape(-1,2,2)
def dim(ax,a,b,text,shift=(0,0)):
    ax.annotate('',xy=a,xytext=b,arrowprops={'arrowstyle':'<->','linewidth':.85,'color':gray})
    x,y=(np.array(a)+b)*.5+shift
    ax.text(x,y,text,fontsize=9,ha='center',va='center',color=gray)
fig=plt.figure(figsize=(12,7),layout='constrained')
gs=fig.add_gridspec(2,3,height_ratios=(1.5,1))
ax=fig.add_subplot(gs[0,:])
for role,col in [('Plug',rust),('Socket',navy)]:
    ax.add_collection(LineCollection(section(*assembly('A_'+role)),colors=col,linewidths=1.5,label=role))
ax.set(xlim=(-14.5,14.5),ylim=(8,-6.3),xlabel='Transverse position (mm)',ylabel='Insertion axis (mm, inward positive)',
       title='A seated · cut through actual meshes')
ax.set_aspect('equal');ax.legend(loc='lower right');ax.grid(alpha=.17)
dim(ax,(-11,-5.1),(11,-5.1),'22.00 mm',shift=(0,-.47))
dim(ax,(-12.1,4.15),(-12.1,6.15),'',shift=(0,0))
ax.text(-12.65,5.15,'2.00 mm floor stock',rotation=90,fontsize=8,ha='center',va='center',color=gray)
ax.text(-5,5.5,'16.50 mm footprint depth',fontsize=9,ha='center',color=gray)
ax.annotate('0.300 mm floor gap',xy=(0,4),xytext=(4.4,4.8),fontsize=9,
            arrowprops=dict(arrowstyle='-',color=gray))
ax.annotate('2.850 mm straight engagement',xy=(1.65,1.9),xytext=(4.3,2.6),fontsize=9,
            arrowprops=dict(arrowstyle='-',color=gray))
ax.annotate('Original collar seat',xy=(-8.5,.36),xytext=(-8.5,-2.6),fontsize=9,ha='center',
            arrowprops=dict(arrowstyle='-',color=gray))
for k,tag in enumerate('ABC'):
    a=fig.add_subplot(gs[1,k])
    for role,key,col in [('Plug','e',rust),('Socket','h',navy)]:
        v,_=assembly(tag+'_'+role)
        poly=v[source[key+'profiles'][0],:2]
        poly=np.vstack((poly,poly[0]))
        a.plot(*poly.T,color=col,lw=1.5)
    a.set(xlim=(-3,3),ylim=(-3,3),title=f"{tag} · {report[tag]['side_clearance_mm']:.3f} mm minimum side gap")
    a.set_aspect('equal');a.grid(alpha=.17)
    a.set_xlabel('Polygon profiles at socket mouth (mm)',fontsize=9)
fig.suptitle('Teddy Ear.L · PETG fit coupon dimensions',fontsize=16)
fig.savefig(root/'out/coupon_dimensions.png',dpi=190)


