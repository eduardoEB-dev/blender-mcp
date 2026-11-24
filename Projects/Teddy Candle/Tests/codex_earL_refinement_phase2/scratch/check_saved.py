import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from preview import *
b=root.parent/'codex_earL_benchmark_2026-11-22'/'scratch'
base=dict(np.load(b/'joint_trial2.npz'))
s=dict(np.load(b/'shells_trial2.npz'))
new=dict(np.load(root/'scratch/refined_relief.npz'))
def tree(v,f):
    u,i=np.unique(f,return_inverse=True)
    return BVHTree.FromPolygons(v[u].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)
def old_pairs():
    f=base['ec']; skin=s['ear']; x=base['ev']
    return [dict(cap_face=i,cap_ids=f[i].tolist(),skin_face=k,skin_ids=skin[k].tolist(),
                 cap_center_mm=x[f[i]].mean(0).tolist())
            for i,k in tree(x,f).overlap(tree(s['v'],skin))
            if not set(f[i])&set(skin[k])]
(root/'logs'/'benchmark_seven_reproduced.json').write_text(json.dumps(old_pairs(),indent=2))
bpy.ops.wm.open_mainfile(filepath=str(root/'out'/'EarL_refined_prototype.blend'),load_ui=False)
for k,name in [('e','Ear.L keyed plug'),('h','Teddy remainder with socket')]:
    o=bpy.data.objects[name]
    v,f=arrays(o)
    assert np.array_equal(v,new[k].astype(np.float32))
    assert np.array_equal(f,new[k+'f'])
    assert o.location.length==0
    x=new[k+'v']
    vertices=np.unique(np.vstack((s['ear' if k=='e' else 'head'],new[k+'c'])))
    x[vertices]=v
np.savez_compressed(root/'scratch/refined_saved_float32.npz',**new)

