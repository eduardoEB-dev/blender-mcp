import bpy
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root.parent/'codex_earL_refinement_phase2'
bpy.ops.wm.open_mainfile(filepath=str(p/'out/EarL_refined_prototype.blend'),load_ui=False)
assert bpy.app.version[:3]==(5,1,2)
assert abs(bpy.context.scene.unit_settings.scale_length-.001)<1e-8
d=np.load(p/'scratch/refined_saved_float32.npz')
s=np.load(root.parent/'codex_earL_benchmark_2026-11-22'/'scratch/shells_trial2.npz')
A=s['axes'].astype(float)
A[2]/=np.linalg.norm(A[2])
A[0]-=A[2]*(A[0]@A[2]); A[0]/=np.linalg.norm(A[0])
A[1]=np.cross(A[2],A[0])
payload={}
n=len(s['v']); interface=n+len(s['ring'])+72
for key,side,name in [('e','ear','Ear.L keyed plug'),('h','head','Teddy remainder with socket')]:
    o=bpy.data.objects[name]
    assert o.location.length==0 and tuple(o.scale)==(1,1,1)
    xyz=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',xyz)
    xyz=xyz.reshape(-1,3)
    assert np.array_equal(xyz,d[key].astype(np.float32))
    o.data.calc_loop_triangles()
    f=np.empty(len(o.data.loop_triangles)*3,np.int32)
    o.data.loop_triangles.foreach_get('vertices',f)
    f=f.reshape(-1,3)
    assert np.array_equal(f,d[key+'f'])
    source=np.unique(np.vstack((s[side],d[key+'c'])))
    rows=f[len(s[side]):]
    selected,face=np.unique(rows,return_inverse=True)
    native=source[selected]
    assert np.array_equal(native[face.reshape(-1,3)],d[key+'c'])
    payload[key+'v']=(xyz[selected].astype(float)-s['c'])@A.T
    payload[key+'f']=face.reshape(-1,3)
    payload[key+'rim']=np.searchsorted(native,s['ring'])
    payload[key+'profiles']=np.searchsorted(native,np.arange(interface,interface+216)).reshape(3,72)
    assert np.all(native[payload[key+'rim']]==s['ring'])
    assert np.all(native[payload[key+'profiles']].ravel()==np.arange(interface,interface+216))
np.savez_compressed(root/'scratch/source_patches.npz',**payload)
print('Verified source cap surfaces from saved Phase 2 blend')


