from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
a=np.load(root/'scratch/source.npz')
b=np.load(root/'scratch/seeds.npz')['boundary']
v=a['v']*100
f=a['f']
c=b.mean(0)
_,_,axes=np.linalg.svd(b-c,full_matrices=False)
axes[1]=np.cross(axes[2],axes[0])
q=(v-c)@axes.T
seeds=(b-c)@axes.T
tris=q[f[np.any((v[f,0]>19)&(v[f,2]>79),axis=1)]]
angles=np.arange(180)*2*np.pi/180
ts=np.linspace(-3.5,3.5,141)
profiles=[]; refs=[]
for angle in angles:
    radial=np.array([np.cos(angle),np.sin(angle),0])
    lateral=np.array([-np.sin(angle),np.cos(angle),0])
    d=tris@lateral
    mask=(d.min(1)<0)&(d.max(1)>0)
    tr=tris[mask]; d=d[mask]
    left,right=np.where((d*np.roll(d,-1,axis=1))<0)
    j=(right+1)%3
    cut=tr[left,right]+((d[left,right]/(d[left,right]-d[left,j]))[:,None])*(tr[left,j]-tr[left,right])
    r=(cut@radial).reshape(-1,2)
    t=cut[:,2].reshape(-1,2)
    relative=ts[None,:]-t[:,0,None]
    dt=t[:,1]-t[:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        u=relative/dt[:,None]
    radii=np.where((u>=0)&(u<=1),r[:,0,None]+u*(r[:,1]-r[:,0])[:,None],-np.inf)
    phi=np.arctan2(seeds[:,1],seeds[:,0])
    nearest=np.argsort(abs(np.angle(np.exp(1j*(phi-angle)))))[:20]
    ref=np.median(seeds[nearest],axis=0)
    ref_r=ref@radial
    # Select the intersection branch near the Tripo interface.
    cost=abs(radii-ref_r)
    ix=cost.argmin(0)
    rr=radii[ix,np.arange(len(ts))]
    profiles.append(rr)
    refs.append([ref_r,ref[2]])
profiles=np.array(profiles); refs=np.array(refs)
np.savez(root/'scratch/profiles.npz',profiles=profiles,refs=refs,c=c,axes=axes,ts=ts,angles=angles)
fig,axs=plt.subplots(3,4,figsize=(12,8))
for ax,i in zip(axs.flat,range(0,180,15)):
    ax.plot(ts,profiles[i]); ax.scatter(refs[i,1],refs[i,0],c='red'); ax.set_title(str(i*2)+' degrees'); ax.set_ylim(refs[i,0]-4,refs[i,0]+4)
fig.tight_layout(); fig.savefig(root/'scratch/radial_profiles.png')

