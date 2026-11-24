# Remix step 6c: patch5 belly fill still rough (user: seam dent line at top, facets right side, jagged undercut rim at bottom).
# Uneven fill triangulation -> 1) voxel remesh whole body (uniform 0.4 grid)  2) weighted Laplacian over whole lower belly
# (soft box falloff, mittens masked) -> seam + facets ironed, bottom rim rounded off (shrink there = trimmed, wanted).
import bmesh
import numpy as np
o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.4
bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
BOX = ((-27.0, -44.0, 27.0), (27.0, -14.0, 60.0))
FADE, ITER, LAM = 5.0, ITER_ if "ITER_" in globals() else 100, 0.5
MIT_X, MIT_Y, MIT_R, MIT_FADE = 34.0, -5.0, 11.5 * 0.85 + 1.5, 2.0
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lo, hi = np.array(BOX[0]), np.array(BOX[1])
d = np.maximum(np.maximum(lo - co, co - hi), 0).max(1)
w = np.clip(1 - d / FADE, 0, 1)
dm = np.hypot((np.abs(co[:, 0]) - MIT_X) / 0.85, co[:, 1] - MIT_Y)
w *= np.where(co[:, 2] > 36, np.clip((dm - MIT_R) / MIT_FADE, 0, 1), 1.0)
w = w * w * (3 - 2 * w)
act = np.nonzero(w > 0)[0]
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
ed = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]
deg = np.bincount(ed.ravel(), minlength=n).astype(float)
for it in range(ITER):
    s = np.zeros_like(co)
    np.add.at(s, ed[:, 0], co[ed[:, 1]]); np.add.at(s, ed[:, 1], co[ed[:, 0]])
    avg = s / np.maximum(deg, 1)[:, None]
    co[act] += (LAM * w[act])[:, None] * (avg[act] - co[act])
me.vertices.foreach_set("co", co.ravel()); me.update()
bm = bmesh.new(); bm.from_mesh(me)
print("smoothed", len(act), "faces", len(bm.faces), "boundary", sum(1 for e in bm.edges if e.is_boundary),
      "non-manifold", sum(1 for e in bm.edges if not e.is_manifold))
bm.free()
