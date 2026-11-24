# Make/replace PlushDog_Smooth preview from solved world verts (NPZ), same topology, placed at PlushDog matrix + OFFX.
import bpy,numpy as np
from mathutils import Matrix
X=np.load(NPZ)['v']; D=bpy.data.objects['PlushDog']; M=D.matrix_world; Mi=np.array(M.inverted())
loc=X@Mi[:3,:3].T+Mi[:3,3]
P=bpy.data.objects.get('PlushDog_Smooth')
if P: me=P.data; bpy.data.objects.remove(P,do_unlink=True); bpy.data.meshes.remove(me)
me=D.data.copy(); me.name='PlushDog_Smooth'
assert len(me.vertices)==len(loc); me.vertices.foreach_set('co',loc.ravel()); me.update()
P=bpy.data.objects.new('PlushDog_Smooth',me); D.users_collection[0].objects.link(P)
P.matrix_world=Matrix.Translation((OFFX,0,0))@M
print('preview ok',len(me.vertices))
