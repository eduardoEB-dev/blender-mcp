# Offline (blender -b -P file -- <dir>): Brow_R off head_in.npz (x 0, Original_DogKnight live dump). Same scheme as Brow_L in knight_orig_face.py,
# no bridge: eye socket stays 0.27+ away from brow socket, head fin kept. Out: head.npz + p_Brow_R.npz.
import bpy, bmesh, json, math, sys, numpy as np
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index('--') + 1:]; SP = ARGS[0] + '/'
A = "D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"; sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
src = open(A + "knight_orig_face.py", encoding="utf-8").read()
exec(src[src.index("def load("):src.index("H = load('upper.npz'")], globals())
H = load('head_in.npz', 'Head'); report(H, False)
SIDE, JSON, NAME = 'r', 'knight_brow_r.json', 'Brow_R'; DRY = True
exec(open(A + "knight_eye_cut.py", encoding="utf-8").read().split('kw = bpy.data.objects["Knight_Work"]')[0], globals())
print('floor', FLOOR, 'top', TOP)
P0 = prism("_p0", [tuple(p) for p in J["inset_outline"]], FLOOR, TOP); P1 = prism("_p1", [tuple(p) for p in OL], FLOOR, TOP); LT = letter("_let")
e = bpy.data.objects.new(NAME, H.data.copy()); sc.collection.objects.link(e)
print(NAME, 'plug', bo(e, 'INTERSECT', P0), 'letter', bo(e, 'DIFFERENCE', LT)); report(e)
print(' socket', bo(H, 'DIFFERENCE', P1)); report(H, False)
bm = bmesh.new(); bm.from_mesh(H.data); seen = set(); n = 0    # loose skin sliver left at the ring, only inside brow box
for w in bm.verts:
    if w in seen:
        continue
    g = [w]; seen.add(w); q = [w]
    while q:
        for ed in q.pop().link_edges:
            x = ed.other_vert(q_v) if False else None
        break
    q = [w]
    while q:
        a_ = q.pop()
        for ed in a_.link_edges:
            x = ed.other_vert(a_)
            if x not in seen:
                seen.add(x); q.append(x); g.append(x)
    if len(g) < 100 and all(((np.array(v.co) - c0) @ ax) > FLOOR - .3 and np.linalg.norm(np.array(v.co) - c0) < 9 for v in g):
        print(' drop sliver', len(g)); bmesh.ops.delete(bm, geom=g, context='VERTS'); n += 1
m_ = bpy.data.meshes.new('Head'); bm.to_mesh(m_); H.data = m_; bm.free(); assert n == 1, n
report(H, False)
save(e, 'p_Brow_R.npz'); save(H, 'head.npz'); print('dims', [round(x, 2) for x in e.dimensions])
