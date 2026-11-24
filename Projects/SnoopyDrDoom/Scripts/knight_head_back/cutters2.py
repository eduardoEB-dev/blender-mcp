import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
exec(open('vox.py').read())
hh=0.025; GROW=0.05; CLOSE=1.0
out={}
for n in ('Clean_Eye_L','Clean_Eye_R','Clean_Brow_L','Clean_Brow_R','Clean_Nose'):
    p=np.load(f'part_{n}.npz'); v,t=p['v'],p['t']
    o=v.min(0)-1.0; shape=tuple(np.ceil((v.max(0)+1.0-o)/hh).astype(int)+1)
    ins=parity_inside(v,t,o,hh,shape)
    r=int(round(CLOSE/hh)); ball=np.add.outer(np.add.outer(np.arange(-r,r+1)**2,np.arange(-r,r+1)**2),np.arange(-r,r+1)**2)<=r*r
    # closing via EDT (fast): dilate then erode
    dil=ndi.distance_transform_edt(~ins)*hh<=CLOSE
    clo=ndi.distance_transform_edt(dil)*hh>CLOSE
    clo|=ins
    sd=(ndi.distance_transform_edt(~clo)-ndi.distance_transform_edt(clo))*hh
    sd=ndi.gaussian_filter(sd,3.0)
    vv,tt,_,_=marching_cubes(np.pad(sd,1,constant_values=5),GROW,spacing=(hh,)*3); vv=vv+o-hh
    vol=np.einsum('ij,ij->i',vv[tt[:,0]],np.cross(vv[tt[:,1]],vv[tt[:,2]])).sum()/6
    if vol<0: tt=tt[:,::-1]
    print(n,'filled voxels',(clo&~ins).sum()*hh**3,'mm3 added by closing; cutter vol',round(abs(vol),2))
    np.savez(f'cut_{n}.npz',v=vv,t=tt)
for n in ('GlueKey_Clean_Nose1','GlueKey_Clean_Nose2'):
    p=np.load(f'part_{n}.npz'); v=p['v']; c=v.mean(0)
    # local axes from box edges
    X=v-c; U,Sv,Vt=np.linalg.svd(X,full_matrices=False)
    loc=X@Vt.T; ext=np.ptp(loc,0); print(n,'box dims',ext.round(2))
    sc=np.where(ext>6.0,(ext+0.2)/ext,(ext+0.3)/ext)  # 5.7->6.0 width, 6.2->6.4 length
    vv=c+(loc*sc)@Vt
    np.savez(f'cut_{n}.npz',v=vv,t=p['t'])
