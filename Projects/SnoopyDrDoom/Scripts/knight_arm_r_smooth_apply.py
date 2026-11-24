# Live: put knight_arm_r_smooth (+ capevox + cape) results on Clean_Arm_R + Original_DogKnight. Globals SP. Object locations kept (arm may be moved out).
import bpy, bmesh, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
A = bpy.data.objects['Clean_Arm_R']; O = bpy.data.objects['Original_DogKnight']
assert A.mode == 'OBJECT' and O.mode == 'OBJECT'
assert len(A.data.vertices) == 21801 and len(O.data.vertices) == 86243, (len(A.data.vertices), len(O.data.vertices))
def swap(o, f, k):
    d = np.load(SP + f); m = bpy.data.meshes.new(o.data.name); m.from_pydata((d['V'] / k).tolist(), [], d['T'].tolist()); m.update()
    for mt in o.data.materials: m.materials.append(mt)
    old = o.data; o.data = m; assert o.data == m and len(o.data.vertices) == len(d['V']), 'swap failed ' + o.name
    bpy.data.meshes.remove(old)
    bm = bmesh.new(); bm.from_mesh(o.data); bad = sum(len(e.link_faces) != 2 for e in bm.edges); bm.free()
    print(o.name, len(o.data.vertices), 'bad', bad, 'loc', tuple(round(x, 2) for x in o.location))
swap(A, 'armr_new.npz', 1.0); swap(O, 'orig_new.npz', O.scale[0])
bpy.ops.wm.save_mainfile(); print('saved', bpy.data.filepath, len(bpy.data.objects['Clean_Arm_R'].data.vertices), len(bpy.data.objects['Original_DogKnight'].data.vertices))
