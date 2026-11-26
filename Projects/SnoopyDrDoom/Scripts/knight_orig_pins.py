# Filament pin holes (1.75 filament, hole dia 1.9) between parts and Original_DogKnight, same axis in part + body.
# Medals: along medal axis a from back t -7 (frames knight_orig_medal_frames.json), spots (r, deg) in e1/e2, only where
# medal solid >= 6.5 + body >= 28 (scan). Chain: along chest normal n from back (fit + 0.25, knight_orig_chain.json), spots (u, w).
import bpy, bmesh, json, math
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
D = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\\"
P = json.load(open(D + 'knight_orig_pins.json')); MF = json.load(open(D + 'knight_orig_medal_frames.json')); CJ = json.load(open(D + 'knight_orig_chain.json'))
O = bpy.data.objects['Original_DogKnight']; assert len(O.data.vertices) == NV0, len(O.data.vertices)

def cyl(p0, p1):
    bm = bmesh.new(); ax = (p1 - p0)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=P['seg'], radius1=P['dia'] / 2, radius2=P['dia'] / 2, depth=ax.length)
    M = ax.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = (p0 + p1) / 2; bm.transform(M)
    return bm

def cutter(name, bms):
    bm = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new('_t'); b.to_mesh(me); bm.from_mesh(me); bpy.data.meshes.remove(me); b.free()
    return mesh_obj(name, bm, 'RefOriginal')

def sub(o, cut):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cut; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)

def bad(o):
    bm = bmesh.new(); bm.from_mesh(o.data); k = sum(1 for e in bm.edges if len(e.link_faces) != 2); bm.free(); return k

jobs = []
for k, s in P['medal'].items():
    c, a, e1, e2 = (Vector(MF[k][x]) for x in ('c', 'a', 'e1', 'e2')); bms = []
    for r, ang in s['spots']:
        q = c + e1 * r * math.cos(math.radians(ang)) + e2 * r * math.sin(math.radians(ang))
        bms.append(cyl(q + a * (s['back_t'] - P['body_depth']), q + a * (s['back_t'] + s['depth'])))
    jobs.append((s['obj'], cutter('_pin' + k, bms)))
c, n, e1, e2 = (Vector(CJ[x]) for x in ('c', 'n', 'e1', 'e2')); co = CJ['co']; bms = []
for u, w in P['chain']['spots']:
    h = sum(x * y for x, y in zip([1, u, w, u*u, u*w, w*w, u**3, u*u*w], co)) + CJ['back_off']; q = c + e1 * u + e2 * w + n * h
    bms.append(cyl(q - n * P['body_depth'], q + n * P['chain']['depth']))
jobs.append((P['chain']['obj'], cutter('_pinC', bms)))
for nm, cut in jobs:
    o = bpy.data.objects[nm]; v0 = len(o.data.vertices)
    sub(o, cut); sub(O, cut); bpy.data.objects.remove(cut, do_unlink=True)
    print(nm, v0, '->', len(o.data.vertices), 'bad', bad(o))
print('Original', len(O.data.vertices), 'bad', bad(O))
bpy.ops.wm.save_mainfile(); print('saved', bpy.data.filepath)
