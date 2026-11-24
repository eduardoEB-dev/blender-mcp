import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from source import *
a=np.load(root/'scratch/source.npz')
s=np.load(root/'scratch/shells.npz')
j=np.load(root/'scratch/joint_trial2.npz')
ref=a['tripo_part_8_v']*100
ref_f=a['tripo_part_8_f']
v=s['v']; f=s['ear']
def mesh_tree(v,f):
    u,i=np.unique(f,return_inverse=True)
    return BVHTree.FromPolygons(v[u].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)
src=mesh_tree(v,a['f'])
skin=mesh_tree(v,f)
t=mesh_tree(ref,ref_f)
def distances(tree,pts):
    return np.array([tree.find_nearest(Vector(p))[3] for p in pts])
def q(d):
    return np.quantile(d,[0,.5,.9,.95,1]).tolist()
ref_src=distances(src,ref)
ear_ref=distances(t,v[np.unique(f)])
rel=(ref-s['c'])@s['axes'].T
report=dict(tripo_vertices=len(ref),tripo_triangles=len(ref_f),distance_quantiles_percent=[0,50,90,95,100],
    tripo_vertices_to_archived_exterior_mm=q(ref_src),
    archive_ear_skin_vertices_to_tripo_mm=q(ear_ref),
    tripo_vertices_farther_than_0_10_mm_from_archive=int(sum(ref_src>.10)),
    tripo_farther_than_0_10_mm_axial_range_mm=[float(rel[ref_src>.10,2].min()),float(rel[ref_src>.10,2].max())],
    tripo_bounds_mm=[ref.min(0).tolist(),ref.max(0).tolist()])
(root/'logs/tripo_comparison.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))

