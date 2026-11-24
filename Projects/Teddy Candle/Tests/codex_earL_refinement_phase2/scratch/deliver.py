import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from preview import *
prior=root.parent/'codex_earL_benchmark_2026-11-22'/'scratch'
base=np.load(prior/'joint_trial2.npz')
s=dict(np.load(prior/'shells_trial2.npz'))
j=dict(np.load(root/'scratch/refined_relief.npz'))
v=s['v']; c=s['c']; axis=s['axes'][2]
assert bpy.app.version[:3]==(5,1,2)
assert Path(bpy.data.filepath).name=='engineering_trial2.blend'
observed={}
for key,name in [('e','Ear.L keyed plug'),('h','Teddy remainder with socket')]:
    coords,faces=arrays(bpy.data.objects[name])
    observed[key]={'exact_float32_coordinates':bool(np.array_equal(coords,base[key].astype(np.float32))),
                   'same_face_indices':bool(np.array_equal(faces,base[key+'f']))}
    assert all(observed[key].values()),observed
camera=setup()
ear=mesh('Ear.L keyed plug',j['e'],j['ef'],(.51,.62,.70))
head=mesh('Teddy remainder with socket',j['h'],j['hf'],(.51,.62,.70))
def tree(v,f):
    u,i=np.unique(f,return_inverse=True)
    return BVHTree.FromPolygons(v[u].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)
def subdivide(t):
    a,b,c=t.transpose(1,0,2)
    p,q,r=(a+b)/2,(b+c)/2,(c+a)/2
    return np.concatenate([np.stack((x,y,z),axis=1) for x,y,z in [(a,p,r),(p,b,q),(r,q,c),(p,q,r)]])
def defect_edges(f):
    e,n=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0,return_counts=True)
    return e[n!=2],n[n!=2]
report={'read_saved_blend':observed,'blender_version':bpy.app.version_string,'unit_scale_mm_per_coordinate':1}
for side,k in [('ear','e'),('head','h')]:
    st=stats(j[k],j[k+'f'])
    x,f=j[k+'v'],j[k+'c']
    sf=s[side]
    assert np.array_equal(x[:len(v)],v)
    baseline_edges,baseline_counts=defect_edges(np.vstack((sf,base[k+'c'])))
    ed,n=defect_edges(np.vstack((sf,f)))
    assert np.array_equal(ed,baseline_edges) and np.array_equal(n,baseline_counts)
    xyz=x[f]; cap_bvh=tree(x,f)
    sk=sf[np.any(np.linalg.norm(v[sf]-c,axis=2)<22,axis=1)]
    skin_bvh=tree(v,sk)
    bm_pairs=[(i,b) for i,b in cap_bvh.overlap(skin_bvh) if not set(f[i])&set(sk[b])]
    tri=xyz
    for _ in range(2): tri=subdivide(tri)
    points=tri.mean(1)
    radii=np.linalg.norm(tri-points[:,None],axis=2).max(1)
    ds=np.array([skin_bvh.find_nearest(Vector(p))[3] for p in points])
    from mathutils.kdtree import KDTree
    ring=v[s['ring']]
    kd=KDTree(len(ring))
    for i,p in enumerate(ring): kd.insert(Vector(p),i)
    kd.balance()
    seam_dist=np.array([kd.find(Vector(p))[2] for p in points])
    core=np.all(np.linalg.norm(((tri-c)@s['axes'].T)[:,:,:2],axis=2)<2.56,axis=1)
    dmin=min((cap_bvh.find_nearest(Vector(p))[3] for p in v[ed].mean(1)),default=None)
    st.update(cap_to_skin_nonshared_bvh_hits=len(bm_pairs),
              original_exterior_coordinates_unchanged=True,baseline_defect_edges_exact_match=True,
              nearest_inherited_defective_edge_midpoint_to_cap_mm=dmin,
              core_sampled_min_mm=float(ds[core].min()),
              core_conservative_triangle_bound_mm=float((ds-radii)[core].min()),
              thickness_band_sample_min_mm={f'{a}-{b}':float(ds[(seam_dist>=a)&(seam_dist<b)].min())
                                            for a,b in [(0,.5),(.5,1),(1,1.5),(1.5,2),(2,100)]})
    report[side]=st
report['assembly_offsets_mm']=[list(ear.location),list(head.location)]
(root/'logs/mesh_validation.json').write_text(json.dumps(report,indent=2))
sys.path.insert(0,r'C:/Users/eduar/.agents/skills/blender-asset-qa/scripts')
sys.dont_write_bytecode=True
import qa_check,review_shots
qa=qa_check.run(objects=[ear.name,head.name],profile='print',eps=.001,tol=.002)
(root/'logs/asset_qa.json').write_text(json.dumps(qa,indent=2,default=str))
for i,direction in enumerate([(1,-1,.3),(1,1,.3)]):
    shot(camera,(27,9,91),direction,f'refined_assembled_{i+1}')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'out'/'EarL_refined_prototype.blend'))
ear.color=(.76,.43,.24,1)
ear.location=Vector(-axis)*17
for i,direction in enumerate([(1,-1,1),(1,.8,.5)]):
    shot(camera,(34,10,93),direction,f'refined_exploded_{i+1}',49)
ear.location=(0,0,0)
review_shots.run(objects=[ear.name],out=str(root/'scratch/ear_wire.png'),mode='wire',res=320)

