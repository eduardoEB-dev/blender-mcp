import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from preview import *
import struct
a=np.load(root/'scratch/shells_trial2.npz')
j=np.load(root/'scratch/joint_trial2.npz')
v=a['v']; center=a['c']; axis=a['axes'][2]
def tree(v,f):
    u,ix=np.unique(f,return_inverse=True)
    return BVHTree.FromPolygons(v[u].tolist(),ix.reshape(-1,3).tolist(),all_triangles=True,epsilon=0)
def summary(x):
    return np.quantile(x,[0,.05,.5,.95,1]).tolist() if len(x) else []
def edges(f):
    u,n=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0,return_counts=True)
    return {tuple(key):int(k) for key,k in zip(u.tolist(),n.tolist()) if k!=2}
def area_samples(tri):
    return np.concatenate([tri.mean(1),*(tri[:,i]*.75+tri[:,(i+1)%3]*.15+tri[:,(i+2)%3]*.10 for i in range(3))])
f0=np.load(root/'scratch/source.npz')['f']
original_edges=edges(f0)
defect_sets=[edges(np.vstack((a[k],j[z]))) for k,z in (('ear','ec'),('head','hc'))]
new_open=set(defect_sets[1])-set(original_edges)
report={'redistributed_edge_keys':len(new_open),'head_new_open_pre_cut_incidence':{}}
for key in new_open:
    # The other piece retained two original faces on each split 3-face edge.
    ij=np.sort(f0[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
    k=int(np.count_nonzero((ij==key).all(1)))
    hist=report['head_new_open_pre_cut_incidence']
    hist[k]=hist.get(k,0)+1
rim=v[a['ring']]
rim_bv=None
from mathutils.kdtree import KDTree
rim_kd=KDTree(len(rim))
for i,x in enumerate(rim):rim_kd.insert(Vector(x),i)
rim_kd.balance()
checks={}
for name,s,k in [('ear','ear','e'),('head','head','h')]:
    cap=j[k+'c']; coords=j[k+'v']
    shell=a[s]
    mask=np.any(np.linalg.norm(v[shell]-center,axis=2)<22,axis=1)
    shell=shell[mask]
    skin=tree(v,shell)
    internal=tree(coords,cap)
    overlaps=[(i,b) for i,b in internal.overlap(skin) if not set(cap[i]).intersection(shell[b])]
    self_pairs=[(i,b) for i,b in internal.overlap(internal) if i<b and not set(cap[i]).intersection(cap[b])]
    pts=area_samples(coords[cap])
    near=np.array([skin.find_nearest(Vector(x))[3] for x in pts])
    dist=np.array([rim_kd.find(Vector(x))[2] for x in pts])
    primary=np.linalg.norm(((pts-center)@a['axes'].T)[:,:2],axis=1)<=2.56
    checks[name]=dict(exterior_intersection_pairs=len(overlaps),cap_self_intersection_pairs=len(self_pairs),
          nearest_skin_mm_by_seam_distance={f'{lo}-{hi}':summary(near[(dist>=lo)&(dist<hi)]) for lo,hi in zip([0,.5,1,1.5,2],[.5,1,1.5,2,100])},
          joint_core_skin_distance_mm=summary(near[primary]),no_shared_intersection_examples=[coords[cap[i]].mean(0).tolist() for i,b in overlaps[:8]])
report.update(checks)
head_mask=np.any(np.linalg.norm(v[a['head']]-center,axis=2)<24,axis=1)
head_skin=a['head'][head_mask]
htree=tree(j['hv'],np.vstack((head_skin,j['hc'])))
faces=np.vstack((a['ear'],j['ec']))
displacements=np.r_[0,.001,.005,.010,.020,.025,.03,.04,np.linspace(.05,1,20),np.linspace(1.1,6,50),8,12,17]
sweep={}
for d in displacements:
    et=tree(j['ev']-axis*d,faces)
    overlap=et.overlap(htree)
    sweep[round(float(d),5)]=int(len(overlap))
report['sampled_insertion_intersections']=sweep
report['exact_source_face_partition']=bool(np.array_equal(np.asarray(sorted(map(tuple,np.vstack((a['ear'],a['head'])).tolist()))),np.asarray(sorted(map(tuple,f0.tolist())))))
report['axial_direction_into_head']=axis.tolist()
report['placement_offset_mm']=0
(root/'logs/stage_D_trial2.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
setup()
ear=mesh('Ear.L keyed plug',j['e'],j['ef'],(.75,.46,.24))
head=mesh('Teddy remainder with socket',j['h'],j['hf'],(.48,.61,.70))
sys.path.insert(0,r'C:/Users/eduar/.agents/skills/blender-asset-qa/scripts')
import qa_check, review_shots
qa=qa_check.run(objects=[ear.name,head.name],profile='print',eps=.001,tol=.002)
(root/'logs/asset_qa_trial2.json').write_text(json.dumps(qa,indent=2,default=str))
review_shots.run(objects=[ear.name],out=str(root/'scratch/ear_trial2_wire.png'),mode='wire',res=330)


