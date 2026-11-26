import bpy, numpy as np
o=bpy.data.objects['PlushDog']; me=o.data
co=np.load(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work\face_orig.npz')['co']
assert len(co)==len(me.vertices); me.vertices.foreach_set('co',co.ravel()); me.update(); print('reverted', bpy.data.is_dirty)
