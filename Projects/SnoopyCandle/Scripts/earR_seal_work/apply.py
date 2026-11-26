# Live Blender: EarR sealed preview dup from f1.npz. Source head, ear, hat, brim, EarR untouched. NEVER saves.
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
SRC = '_TMP_Head_V5_EarLSealed'; DUP = '_TMP_Head_V5_EarRSealed'
WATCH = ['V5_PlushEarL', 'V5_PlushEarR', '_TMP_PREVIEW_EarR_Seated', '_TMP_PREVIEW_EarL_Seated', '_TMP_CUT_EarL_v8r', 'V5_HatRest', '_TMP_Hat_GreenCurve', 'V5_Brim', '_TMP_V5_PlushNose_BackSmooth', '_TMP_V5_EyeL_SmoothJoin', '_TMP_V5_EyeR_SmoothJoin']
src = bpy.data.objects[SRC]
def h(o): return (len(o.data.vertices), round(sum(v.co.x + 2 * v.co.y + 3 * v.co.z for v in o.data.vertices), 4), tuple(round(x, 5) for r in o.matrix_world for x in r))
h0 = {n: h(bpy.data.objects[n]) for n in [SRC] + WATCH}
S = np.load(SD + 'f1.npz'); V = S['V']; lv = S['lv']; F = [lv[s:s + t].tolist() for s, t in zip(S['ls'], S['lt'])]
Mi = np.array(src.matrix_world.inverted()); Vl = V @ Mi[:3, :3].T + Mi[:3, 3]
me = bpy.data.meshes.new(DUP); me.from_pydata(Vl.tolist(), [], F); me.update(); bad = me.validate(verbose=False)
sm = src.data.polygons[0].use_smooth if len(src.data.polygons) else False
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
for mat in src.data.materials: me.materials.append(mat)
if DUP in bpy.data.objects:
    dup = bpy.data.objects[DUP]; o = dup.data; dup.data = me
    if o.users == 0: bpy.data.meshes.remove(o)
else:
    dup = bpy.data.objects.new(DUP, me)
    for c in src.users_collection: c.objects.link(dup)
me.name = DUP; dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
dup.hide_set(False); src.hide_set(True)
print('DUP', DUP, 'mesh users', me.users, 'verts', len(me.vertices), 'faces', len(me.polygons), 'validate changed', bad)
bm = bmesh.new(); bm.from_mesh(me)
print('MESH nonmanifold %d open %d inconsistent-winding %d loose verts %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), sum(1 for v in bm.verts if not v.link_faces)))
seen = set(); nc = 0
for v in bm.verts:
    if v.index in seen: continue
    nc += 1; st = [v]; seen.add(v.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
print('components', nc); bm.free()
print('UNCHANGED:', {n: h(bpy.data.objects[n]) == v for n, v in h0.items()})
print('NOT SAVED')
