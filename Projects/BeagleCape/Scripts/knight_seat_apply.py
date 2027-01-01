# Apply knight_medal_seat.py output to Knight_Work, works in Edit mode too (keeps selection). Globals: BAND, COUNT, BACKUP.
import bpy, bmesh, numpy as np
o = bpy.data.objects['Knight_Work']; unit = o.matrix_world[0][0]
edit = o.mode == 'EDIT'
if edit: o.update_from_editmode()
assert len(o.data.vertices) == COUNT, ('count', len(o.data.vertices))
if bpy.data.objects.get(BACKUP) is None:
    k = bpy.data.objects.new(BACKUP, o.data.copy()); k.matrix_world = o.matrix_world.copy()
    for c_ in o.users_collection: c_.objects.link(k)
    k.hide_set(True); k.hide_render = True
d = np.load(BAND)
bm = bmesh.from_edit_mesh(o.data) if edit else bmesh.new()
if not edit: bm.from_mesh(o.data)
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
bm.normal_update()
print('dup', bad, 'loose', len(loose), 'open', op0, '->', sum(e.is_boundary for e in bm.edges), 'over2', ov0, '->', sum(1 for e in bm.edges if len(e.link_faces) > 2), 'verts', len(bm.verts))
if edit: bmesh.update_edit_mesh(o.data)
else: bm.to_mesh(o.data); o.data.update(); bm.free()
