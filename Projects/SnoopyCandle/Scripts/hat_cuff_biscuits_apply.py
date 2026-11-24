# Write biscuit result (hat_cuff_biscuits.py, seated world) into _SC_Rest / HatCuff (both at hat matrix) + GlueKey14/15 boxes.
import bpy, bmesh, os, numpy as np
from pathlib import Path
W=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\hat_cuff_work"
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
H=bpy.data.objects['_SC_Rest']; C=bpy.data.objects['HatCuff']
assert np.allclose(np.array(H.matrix_world),np.array(C.matrix_world),atol=1e-4), 'cuff not seated'
bk=path.with_name('SnoopyCandle_V4_pre_cuff_biscuits.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
M=np.array(H.matrix_world); Mi=np.linalg.inv(M[:3,:3])
def put(o,f):
    d=np.load(os.path.join(W,f)); L=(d['V']-M[:3,3])@Mi.T
    me=bpy.data.meshes.new(o.name); me.from_pydata(L.tolist(),[],d['F'].tolist()); me.update()
    old=o.data; o.data=me; assert o.data==me; bpy.data.meshes.remove(old)
    bm=bmesh.new(); bm.from_mesh(me); r=(len(me.vertices),sum(not e.is_manifold for e in bm.edges),round(abs(bm.calc_volume())*o.scale[0]**3,1)); bm.free(); return r
r={'hat':put(H,'bisc_hat.npz'),'cuff':put(C,'bisc_cuff.npz')}
K=np.load(W+r"\bisc_keys.npy"); col=bpy.data.objects['GlueKey12'].users_collection[0]
FQ=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
for i,kc in enumerate(K):
    n=f'GlueKey{14+i}'; old=bpy.data.objects.get(n)
    if old: m_=old.data; bpy.data.objects.remove(old,do_unlink=True); bpy.data.meshes.remove(m_)
    me=bpy.data.meshes.new(n); me.from_pydata(kc.tolist(),[],FQ); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); r[n]=round(bm.calc_volume(),2); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(n,me); col.objects.link(o); o['joins']='HatCuff (glue in first, closed pocket) -> _SC_Rest slot (open at hat bottom)'
H['cuff_biscuits']='GlueKey14 @70deg, GlueKey15 @190deg, 2.4x4x12 mm, 0.15 clr; hat slots open down; lip trimmed for slide-up'
bpy.ops.wm.save_mainfile(); print(r, 'GlueKey12 scale', list(bpy.data.objects['GlueKey12'].scale))
