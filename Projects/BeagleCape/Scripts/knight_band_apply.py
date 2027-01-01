# Apply knight_band_mirror.py output to Knight_Work. Global BAND = npz path. Restores from premirror backup first.
import bpy, bmesh, numpy as np
o = bpy.data.objects['Knight_Work']
assert o.mode == 'OBJECT', 'exit edit mode'
k = bpy.data.objects.get('Knight_Work_premirror')
if k is None:
    assert len(o.data.vertices) == 81611
    k = bpy.data.objects.new('Knight_Work_premirror', o.data.copy()); k.matrix_world = o.matrix_world.copy()
    for c_ in o.users_collection: c_.objects.link(k)
    k.hide_set(True); k.hide_render = True
d = np.load(BAND); unit = o.matrix_world[0][0]
bm = bmesh.new(); bm.from_mesh(k.data)
op0 = sum(e.is_boundary for e in bm.edges); ov0 = sum(1 for e in bm.edges if len(e.link_faces) > 2)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
old = list(bm.verts)
bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in d['polys']], context='FACES_ONLY')
new = [bm.verts.new((p / unit).tolist()) for p in d['V']]
g = lambda i: new[-i - 1] if i < 0 else old[i]
bad = 0
for f in d['F'].tolist():
    try: bm.faces.new([g(i) for i in f])
    except ValueError: bad += 1
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
# fair seam on chest + above band: uniform smoothing near seam only, band itself kept
if SMOOTH:
    c_, a_, b_ = d['c'] / unit, d['a'], d['b']
    seam = np.array([list(old[i].co) for i in d['hole'].tolist()])
    # new verts + old neighbours near seam, chest side (v low) and top side (v high)
    cand = [v for v in bm.verts if v.link_faces and np.linalg.norm(np.array(list(v.co)) - c_) * unit < 14]
    mask = []
    for v in cand:
        p = np.array(list(v.co))
        vv = (p - c_) @ b_ * unit; uu = (p - c_) @ a_ * unit
        if (vv < -1.6 or vv > 3.4 or uu < -3.2 or (uu < -1 and -1.3 < vv < 0.5)) and np.min(np.linalg.norm(seam - p, axis=1)) * unit < 1.3:
            mask.append(v)
    for _ in range(SMOOTH):
        nw = [np.mean([list(e.other_vert(v).co) for e in v.link_edges], axis=0) for v in mask]
        for v, q in zip(mask, nw):
            v.co = (0.5 * np.array(list(v.co)) + 0.5 * q).tolist()
    print('smoothed', len(mask))
bm.normal_update()
op1 = sum(e.is_boundary for e in bm.edges); ov1 = sum(1 for e in bm.edges if len(e.link_faces) > 2)
print('dup faces', bad, 'loose', len(loose), 'open', op0, '->', op1, 'over2', ov0, '->', ov1)
bm.to_mesh(o.data); o.data.update(); bm.free()
print(len(o.data.vertices), len(o.data.polygons))
