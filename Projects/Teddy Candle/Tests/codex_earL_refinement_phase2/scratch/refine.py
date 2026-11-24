from pathlib import Path
import json
import numpy as np
from shapely.geometry import Polygon
from shapely.strtree import STRtree
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

root=Path(__file__).resolve().parents[1]
prior=root.parent/'codex_earL_benchmark_2026-11-22'/'scratch'
s=np.load(prior/'shells_trial2.npz')
j=dict(np.load(prior/'joint_trial2.npz'))
v=s['v']; c=s['c']; A=s['axes'].astype(float)
# Use a common axial transform so the translation maps exactly to the section axis.
axis=A[2]/np.linalg.norm(A[2])
A[2]=axis
A[0]-=axis*(A[0]@axis); A[0]/=np.linalg.norm(A[0])
A[1]=np.cross(axis,A[0])
def local(v): return (v-c)@A.T
def project(v,f): return [Polygon(t) for t in local(v)[f,:2]]
def coeff(tri,xy):
    uv=(xy-tri[0,:2])@np.linalg.inv(tri[1:,:2]-tri[0,:2])
    return np.column_stack((1-uv.sum(1),uv))
def samples(g):
    if g.geom_type=='Polygon': return np.array(g.exterior.coords)[:-1]
    if g.geom_type in ('Point','LineString'): return np.array(g.coords)
    if hasattr(g,'geoms'): return np.concatenate([samples(x) for x in g.geoms])
    raise ValueError(g.geom_type)
def overlaps(p,q):
    tree=STRtree(q)
    for i,b in tree.query(p,predicate='intersects').T:
        g=p[i].intersection(q[b])
        if not g.is_empty and g.area>1e-13:
            yield i,b,samples(g)
def collar(f):
    return np.flatnonzero(np.all((f<len(v)+363+72)|(f>=len(v)+363+72+72*3+1),axis=1))
def skin_near(k):
    f=s[k]
    q=local(v)[f]
    return f[np.all((q[:,:,2].min(1)<2.5,q[:,:,2].max(1)>-2.5,
                     np.linalg.norm(q[:,:,:2].mean(1),axis=1)<11),axis=0)]
def envelope(capv,capf,skin, side):
    cp=project(capv,capf); sp=project(v,skin)
    cl=local(capv); sl=local(v)
    for i,b,xy in overlaps(cp,sp):
        w=coeff(cl[capf[i]],xy)
        h=coeff(sl[skin[b]],xy)@sl[skin[b],2]
        d=w@cl[capf[i],2]-h
        # Surface pair diagnostics are independent of winding.
        if d.min()<-1e-6 and d.max()>1e-6:
            yield i,b,w,h,d
def compact(x,f):
    u,ind=np.unique(f,return_inverse=True)
    return x[u],ind.reshape(f.shape)

if __name__=='__main__':
    ec=j['ec']; hc=j['hc']
    es=skin_near('ear'); hs=skin_near('head')
    ear_ids=collar(ec); head_ids=collar(hc)
    e=j['ev']; h=j['hv']
    before=list(envelope(e,ec[ear_ids],es,1))
    print('collar counts',len(ear_ids),len(head_ids),'crossings',len(before))
    details=[]
    for i,b,w,z,d in before:
        details.append(dict(cap_face=int(ear_ids[i]),cap_ids=ec[ear_ids[i]].tolist(),
            skin_ids=es[b].tolist(),axial_difference_mm=[float(d.min()),float(d.max())]))
    (root/'logs/exact_before.json').write_text(json.dumps(details,indent=2))
    print(details)

