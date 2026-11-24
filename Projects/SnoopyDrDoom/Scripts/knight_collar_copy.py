# Copy collar, hood round it, chain + fused medals from Original_DogKnight as separate object Collar_Copy, in place on Knight_Work.
# Overlaps on purpose, user fixes crossings after. Knight_Work not touched. Faces = knight_collar_faces.npy (knight_collar_mask.py).
import bpy, numpy as np
HERE = r"D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Knight_Work']; nk = len(K.data.vertices)
assert 'Collar_Copy' not in bpy.data.objects, 'already there'
assert len(O.data.vertices) == 98589, len(O.data.vertices)
F = np.load(HERE + 'knight_collar_faces.npy')
me = O.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
W = np.array(O.matrix_world); V = V @ W[:3, :3].T + W[:3, 3] - np.array([200., 0, 0])
u, inv = np.unique(F, return_inverse=True)
m = bpy.data.meshes.new('Collar_Copy'); m.from_pydata(V[u].tolist(), [], inv.reshape(-1, 3).tolist()); m.update()
c = bpy.data.objects.new('Collar_Copy', m)
for col in K.users_collection: col.objects.link(c)
c.color = (0.95, 0.75, 0.25, 1)
bpy.ops.wm.save_mainfile()
c2 = bpy.data.objects['Collar_Copy']
print('Collar_Copy', len(c2.data.vertices), len(c2.data.polygons), 'Knight_Work', nk, len(K.data.vertices), 'dirty', bpy.data.is_dirty, 'mode', bpy.context.mode, 'medals hidden', bpy.data.objects['Medal_L'].hide_get(), bpy.data.objects['Medal_R'].hide_get())
