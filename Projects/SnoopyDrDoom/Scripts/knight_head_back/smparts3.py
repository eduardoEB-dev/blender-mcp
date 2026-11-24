import numpy as np, manifold3d as m3, sys
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
exec(open('vox.py').read())
SIG=float(sys.argv[1]); hh=0.025
mk=lambda v,t: m3.Manifold(m3.Mesh(vert_properties=np.ascontiguousarray(v,np.float32),tri_verts=np.ascontiguousarray(t,np.uint32)))
def fix(v,t):
    m=mk(v,t); 
    if m.status()!=m3.Error.NoError or m.volume()<0: m=mk(v,t[:,::-1])
    return m
def tomesh(m): o=m.to_mesh(); return np.array(o.vert_properties)[:,:3],np.array(o.tri_verts)
keys=[fix(*[np.load(f'cut_GlueKey_Clean_Nose{i}.npz')[k] for k in 'vt']) for i in (1,2)]
for n,CL in (('Clean_Eye_L',2.0),('Clean_Eye_R',2.0),('Clean_Brow_L',2.0),('Clean_Brow_R',2.0)):
    p=np.load(f'part_{n}.npz'); v,t=p['v'],p['t']
    o=v.min(0)-2.5; shape=tuple(np.ceil((v.max(0)+2.5-o)/hh).astype(int)+1)
    ins=parity_inside(v,t,o,hh,shape)
    if 'Nose' in n:
        for k in keys:
            kv,kt=tomesh(k); ins|=parity_inside(kv,kt,o,hh,shape)
    clo=(ndi.distance_transform_edt(ndi.distance_transform_edt(~ins)*hh<=CL)*hh>CL)|ins
    groove=clo&~ins
    if 'Nose' not in n:
        lab,nl=ndi.label(groove); sz=np.bincount(lab.ravel())*hh**3; sz[0]=0
        groove=np.isin(lab,np.where(sz>0.2)[0]); groove=(ndi.binary_dilation(groove,iterations=4)&~ins)|groove; print(n,'letter comps',(sz>0.2).sum(),'vol',sz[sz>0.2].round(2))
    sd=(ndi.distance_transform_edt(~clo)-ndi.distance_transform_edt(clo))*hh
    n0=clo.sum(); sm=ndi.gaussian_filter(sd,SIG/hh); c=np.partition(sm.ravel(),n0)[n0]
    vv,tt,_,_=marching_cubes(np.pad(sm,1,constant_values=5),c,spacing=(hh,)*3); vv=vv+o-hh
    S=fix(vv,tt)
    # cutter for head = smoothed filled part grown 0.05
    vc,tc,_,_=marching_cubes(np.pad(sm,1,constant_values=5),c+0.05,spacing=(hh,)*3); vc=vc+o-hh
    np.savez(f'scut_{n}.npz',v=vc,t=tc)
    gs=ndi.gaussian_filter((ndi.distance_transform_edt(~groove)-ndi.distance_transform_edt(groove))*hh,0.7)
    Fp=np.maximum(sm-c,-gs)
    vv,tt,_,_=marching_cubes(np.pad(Fp,1,constant_values=5),0.0,spacing=(hh,)*3); vv=vv+o-hh
    S=fix(vv,tt)
    P=S.decompose(); S=max(P,key=lambda q:q.volume())
    sv,st=tomesh(S)
    dev=np.abs(ndi.map_coordinates(sd,((sv-o)/hh).T,order=1))
    print(n,'vol',round(S.volume(),2),'orig',round(ins.sum()*hh**3,2),'surface move p50/p99/max',np.percentile(dev,[50,99,100]).round(3),'genus',S.genus())
    np.savez(f'spart_{n}.npz',v=sv,t=st)
