from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from scipy.spatial import ConvexHull
from matplotlib.patches import Patch

p=Path(__file__).parent
arr=np.load(p/'head_proxy.npz')
tri=arr['triangles']; cap=arr['is_cap']
data=np.load(p/'support_maps.npz')
roof=np.load(p/'roof_samples.npz')
report=json.loads((p/'support_metrics.json').read_text())
xy=roof['xy']; rz=roof['roof']; outline=xy[rz>=259.60]
foot=np.column_stack([outline,np.full(len(outline),259.60)])
region=np.column_stack([xy,rz])
extra={}
for key in ('B','C+8','C-8','C+15','C-15'):
    m=data[key+'_matrix']; bed=float(data[key+'_bed'])
    gap=(foot@m)[:,2]-bed
    exposed=gap>.24
    extra[key]={'analytic_plane_raised_cm2':float(exposed.sum()*.65**2/100),
        'analytic_plane_air_columns_cm3':float((gap[exposed]*.65**2*abs(m[2,2])).sum()/1000)}
extra['build_up_to_upper_seat_cm3']=float(np.maximum(264.981-rz[rz>=259.60],0).sum()*.65**2/1000)
(p/'additional_metrics.json').write_text(json.dumps(extra,indent=2))

INK='#223744'
BG='#f7fafb'
BASE=np.array([.36,.58,.65])
RED=np.array([.90,.20,.12])
GOLD=np.array([.98,.62,.17])
PURPLE=np.array([.58,.37,.64])

def view(d):
    n=np.asarray(d,dtype=float); n/=np.linalg.norm(n)
    e=np.cross([0,0,1],n); e/=np.linalg.norm(e)
    return np.column_stack([e,np.cross(n,e),n])

def mesh(ax,xyz,col,v):
    q=xyz@v
    normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-16)
    light=.74+.24*np.maximum(normal@np.array([.2,-.40,.86]),0)
    rgba=np.clip(col*light[:,None]+.03,0,1)
    order=np.argsort(q[:,:,2].mean(axis=1))
    ax.add_collection(PolyCollection(q[order,:,:2],facecolors=rgba[order],edgecolors='face',linewidths=.06))
    ax.autoscale()
    ax.set_aspect('equal')
    ax.axis('off')
    return q

def title(fig,a,b):
    fig.text(.045,.96,a,color=INK,fontsize=22,fontweight='bold',va='top')
    fig.text(.045,.904,b,color=INK,fontsize=11,va='top')

keys=('A','B','C-8')
names=('A · Upright','B · Flat top down','C · Flat top tilted 8°')
fig,axes=plt.subplots(2,3,figsize=(14,9.3),facecolor=BG)
title(fig,'ChubbyBeagle head | likely support-contact zones',
    'Source-surface geometry screen. The top plane is simulated for review. Hat, nose, and ear pieces print separately.')
for i,key in enumerate(keys):
    mask=data[key+'_keep'] & ~cap
    if key!='A':
        mask &= tri[:,:,2].mean(axis=1)<=259.60
    a=data[key+'_angle']
    flag=data[key+'_flag']
    for j,cam in enumerate(((.06,-1,.02),(.84,-.75,-.29))):
        ax=axes[j,i]
        color=np.tile(BASE,(len(tri),1))
        color[flag&(a<30)]=RED
        color[flag&(a>=30)]=GOLD
        mesh(ax,tri[mask],color[mask],view(cam))
        if j==0: ax.set_title(names[i],loc='left',fontsize=14,fontweight='bold',color=INK)
        if i==0: ax.text(.01,.01,('Front','Under-cheek view')[j],transform=ax.transAxes,color=INK)
fig.legend(handles=[Patch(color=RED,label='Below 30° from horizontal · highest risk'),
                    Patch(color=GOLD,label='30–45° · overhang to test'),
                    Patch(color=BASE,label='Outside those bands')],
           loc='lower center',ncol=3,frameon=False)
fig.subplots_adjust(left=.035,right=.98,top=.83,bottom=.09,hspace=.13,wspace=.07)
fig.savefig(p/'support_contact.png',dpi=150)
plt.close(fig)

fig,axes=plt.subplots(1,3,figsize=(15,6.5),facecolor=BG)
title(fig,'ChubbyBeagle head | print poses',
    'Head core shown on an indicative bed. B and C are analytical previews of the Z 259.60 mm plane.')
for i,(key,ax) in enumerate(zip(keys,axes)):
    m=data[key+'_matrix']; bed=data[key+'_bed']; v=view((.87,-1,.8))
    keep=data[key+'_keep'] & ((tri.mean(axis=1)[:,2]<=259.60) if key!='A' else True)
    xyz=tri[keep]@m-[0,0,bed]
    # Place each part relative to its own center using the XY bounds.
    midd=(xyz[:,:,:2].max(axis=(0,1))+xyz[:,:,:2].min(axis=(0,1)))*.5
    xyz[:,:,:2]-=midd
    plat=np.array([[-89,-89,0],[89,-89,0],[89,89,0],[-89,89,0]])@v
    ax.add_collection(PolyCollection([plat[:,:2]],facecolors='#dbe5ea',edgecolors='#a7b8bf',zorder=0))
    color=np.tile(BASE,(keep.sum(),1)); color[data[key+'_flag'][keep]]=GOLD
    color[cap[keep]]=PURPLE
    mesh(ax,xyz,color,v)
    ax.set_title(names[i],loc='left',fontsize=14,fontweight='bold',color=INK)
    dim=' × '.join(f'{s:.1f}' for s in report['poses'][key]['envelope'])
    ax.text(.03,-.03,dim+' mm',transform=ax.transAxes,color=INK)
fig.subplots_adjust(left=.04,right=.97,top=.82,bottom=.09,wspace=.09)
fig.savefig(p/'head_print_poses.png',dpi=150)
plt.close(fig)

fig,axes=plt.subplots(1,3,figsize=(15,6.05),facecolor=BG)
title(fig,'ChubbyBeagle head | proposed flat-top plane','Existing upper geometry and estimated trim. The proposal intersects the stepped hat and brim mating surfaces.')
cam=view((1,-.1,.3))
for ax,trial in zip(axes[:2],(False,True)):
    keep=~cap
    if trial: keep &= tri.mean(axis=1)[:,2]<=259.6
    q=mesh(ax,tri[keep],np.tile(BASE,(keep.sum(),1)),cam)
    if trial:
        flat=foot@cam
        # Use sampled contact points for the upper-plane preview.
        ax.scatter(flat[:,0],flat[:,1],s=.45,c='#ba86c0',alpha=.46,zorder=4)
    else:
        line=np.array([[0,-77,259.6],[0,76,259.6]])@cam
        ax.plot(line[:,0],line[:,1],'--',c='#a63e7a',lw=1.8)
    ax.set_title(('Proposed trim' if trial else 'Existing stepped top'),loc='left',fontsize=14,fontweight='bold',color=INK)
ax=axes[2]
take=rz>=259.60
im=ax.scatter(*xy[take].T,c=rz[take]-259.60,s=2,cmap='magma',vmin=0,vmax=5.4)
ax.set_title('Depth removed at Z 259.60 mm',loc='left',fontsize=13,fontweight='bold',color=INK)
ax.set_aspect('equal')
ax.set_xlabel('X (mm)'); ax.set_ylabel('Y (mm), front at bottom')
fig.colorbar(im,ax=ax,fraction=.042,label='Depth (mm)')
fig.subplots_adjust(left=.04,right=.97,top=.80,bottom=.13,wspace=.19)
fig.savefig(p/'flat_top_comparison.png',dpi=150)
