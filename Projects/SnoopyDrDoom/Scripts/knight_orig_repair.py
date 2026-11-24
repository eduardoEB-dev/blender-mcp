# Live: close tiny bad spots on the listed objects. Weld first (boolean output has near-duplicate verts), then refill.
# Nothing is written to an object unless it ends with 0 bad edges; saves only if all are clean.
import bpy, bmesh, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
NAMES = ('Clean_Arm_L', 'Clean_Arm_R', 'Original_DogKnight'); RES = {}


def bad(bm):
    return [e for e in bm.edges if len(e.link_faces) != 2]


for n in NAMES:
    o = bpy.data.objects[n]; s = o.scale[0]; bm = bmesh.new(); bm.from_mesh(o.data); v0 = len(bm.verts); b0 = bad(bm)
    P = np.array([list(e.verts[0].co) for e in b0]) * s if b0 else np.zeros((0, 3))
    print(n, 'bad', len(b0), 'links', sorted({len(e.link_faces) for e in b0}), 'bbox', P.min(0).round(1) if len(P) else '', P.max(0).round(1) if len(P) else '')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002 / s)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5 / s, edges=bm.edges[:])
    print(' after weld', len(bad(bm)))
    for it in range(14):
        b = bad(bm)
        if not b:
            break
        fs = {f for e in b for v in e.verts for f in v.link_faces}
        for _ in range(it // 3):
            fs |= {g for f in fs for v in f.verts for g in v.link_faces}
        bmesh.ops.delete(bm, geom=list(fs), context='FACES')
        for e in [e for e in bm.edges if not e.link_faces]:
            bm.edges.remove(e)
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    left = len(bad(bm)); print(' after refill', left, 'verts', v0, len(bm.verts), 'passes', it); RES[n] = (bm, left)
if all(l == 0 for _, l in RES.values()):
    for n, (bm, _) in RES.items():
        bm.to_mesh(bpy.data.objects[n].data); bpy.data.objects[n].data.update()
    bpy.ops.wm.save_mainfile(); print('saved')
else:
    print('NOT applied', {n: l for n, (_, l) in RES.items()})
for bm, _ in RES.values():
    bm.free()
for n in sorted(o.name for o in bpy.data.collections['RefOriginal'].objects):
    o = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data)
    print(n, len(bm.verts), 'bad', len(bad(bm))); bm.free()
