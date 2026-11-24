from pathlib import Path
import json
import numpy as np
from shapely.geometry import Polygon
from sweep import events
root=Path(__file__).resolve().parents[1]
d=np.load(root/'scratch/coupons.npz')
p=np.load(root/'scratch/source_patches.npz')
scales=json.loads((root/'logs/scales.json').read_text())
result={}
for tag in 'ABC':
    summary={}
    variants=[]
    for side,key,base in [('Plug','e',4.4),('Socket','h',6.15)]:
        v=d[f'{tag}_{side}_v'].astype(float)
        f=d[f'{tag}_{side}_f']
        expected=p[key+'v'].copy()
        if key=='h':
            expected[p['hprofiles'].ravel(),:2]*=scales[tag]['factor']
            expected[:,[0,2]]*=-1
        expected[:,2]+=base
        assert np.array_equal(v[:len(expected)],expected.astype(np.float32))
        directed=f[:,[0,1,1,2,2,0]].reshape(-1,2)
        edges,ix,n=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
        orient=np.bincount(ix,weights=np.where(directed[:,0]<directed[:,1],1,-1))
        assert np.all(n==2) and np.all(orient==0)
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        graph=coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(v),len(v))).tocsr()
        assert connected_components(graph,directed=False)[0]==1
        t=v[f]
        normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        area2=np.linalg.norm(normal,axis=1)
        assert area2.min()>1e-10
        assert np.einsum('ij,ij->i',t[:,0],normal).sum()>0
        nonadj=[(i,k) for i,k,_,_ in events(v,f,v,f,0) if i<k and not set(f[i])&set(f[k])]
        assert not nonadj, (tag,side,nonadj[:20])
        cap=t[:len(p[key+'f'])]
        cn=np.cross(cap[:,1]-cap[:,0],cap[:,2]-cap[:,0])
        ca=np.linalg.norm(cn,axis=1)
        nearbase=np.isclose(v[:,2],0)
        assert sum(nearbase)==4
        summary[side]=dict(dimensions_mm=np.ptp(v,axis=0).tolist(),triangles=len(f),vertices=len(v),
                           nonadjacent_intersections=len(nonadj),watertight=True,components=1,
                           downward_support_area_over_45_on_mating_surface_mm2=float(ca[cn[:,2]<-.70710678*ca].sum()/2),
                           downward_support_area_over_45_all_mm2=float(area2[normal[:,2]<-.70710678*area2].sum()/2))
        v[:,2]-=base
        if side=='Socket': v[:,[0,2]]*=-1
        variants.append((v,f,p[key+'profiles']))
    e,ef,ep=variants[0]; h,hf,hp=variants[1]
    pp=Polygon(e[ep[0],:2]); sp=Polygon(h[hp[0],:2])
    assert sp.contains(pp)
    gap=sp.boundary.distance(pp.boundary)
    assert abs(gap-scales[tag]['target'])<.0005
    hits=events(e,ef,h,hf,10)
    crossings=[row for row in hits if row[3]>4e-6 and row[3]-row[2]>4e-6]
    positive_pose=[o for o in [.0001,.001,.005,.01,.02,.05,.1,.5,1,2,3,4,5,10]
                   if any(start<=o<=end for _,_,start,end in hits)]
    assert not crossings and not positive_pose,(tag,crossings[:8],positive_pose)
    floor_gap=float(np.mean(h[hp[2],2])-np.mean(e[ep[2],2]))
    floor_stock=float(h[:,2].max()-h[hp[2],2].max())
    assert floor_stock>.8
    lateral_stock=float(min(11-np.abs(h[hp[0],0]).max(),7.62+h[hp[0],1].min(),8.5-h[hp[0],1].max()))
    plug_backing=float(e[np.unique(p['erim']),2].min()-e[:,2].min())
    assert min(lateral_stock,plug_backing)>.8
    summary.update(side_clearance_mm=gap,floor_clearance_mm=floor_gap,
                   straight_engagement_mm=float(np.mean(e[ep[1],2])-np.mean(h[hp[0],2])),
                   socket_floor_stock_mm=floor_stock,socket_min_perimeter_stock_mm=lateral_stock,
                   plug_min_backing_below_rim_mm=plug_backing,
                   sustained_positive_offset_intersections=len(crossings),continuous_sweep_mm=10,
                   tested_positive_pose_intersections=positive_pose,
                   positive_contact_tolerance_mm=4e-6,
                   seated_contact_pair_count=sum(start<=1e-7 and end>=-1e-7 for _,_,start,end in hits))
    result[tag]=summary
(root/'logs/validation.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))

