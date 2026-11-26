import bpy,numpy as np
o=bpy.data.objects['TMP_W2'];Y=np.load(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/w2_Y.npy')
assert len(Y)==len(o.data.vertices);o.data.vertices.foreach_set('co',Y.ravel());o.data.update()
for p in o.data.polygons:p.use_smooth=False
print('set')
