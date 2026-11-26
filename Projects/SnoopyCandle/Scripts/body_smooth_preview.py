# PlushDog_Smooth preview from body_smooth_work/<OUT> (world verts, same topology as PlushDog). Replaces stale preview. +DX X.
import bpy, numpy as np
from mathutils import Matrix, Vector
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\body_smooth_work"
OUT=globals().get('OUT','out_s25.npz'); DX=223.0
D=bpy.data.objects['PlushDog']; X=np.load(__import__('os').path.join(W,OUT))['v']; assert len(X)==len(D.data.vertices)
old=bpy.data.objects.get('PlushDog_Smooth')
if old: m=old.data; bpy.data.objects.remove(old,do_unlink=True); bpy.data.meshes.remove(m) if m.users==0 else None
me=D.data.copy(); me.name='PlushDog_Smooth'; Mi=np.array(D.matrix_world.inverted())
L=X@Mi[:3,:3].T+Mi[:3,3]; me.vertices.foreach_set('co',L.ravel()); me.update()
o=bpy.data.objects.new('PlushDog_Smooth',me)
for c in D.users_collection: c.objects.link(o)
o.matrix_world=Matrix.Translation(Vector((DX,0,0)))@D.matrix_world
print('ok',OUT)
