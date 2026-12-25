import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import bmesh
o=bpy.context.active_object; print('active',o.name,o.mode)
P=np.array(eval(bpy.context.window_manager.clipboard)); print('clip pts',P.shape)
for n in ('PlushFootL_Smooth','PlushFootR_Smooth','PlushFootL','PlushFootR','PlushDog'):
    ob=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); t=BVHTree.FromBMesh(bm); bm.free()
    d=[t.find_nearest(tuple(p))[3] for p in P]; print(n,'max dist',round(max(d),3))
