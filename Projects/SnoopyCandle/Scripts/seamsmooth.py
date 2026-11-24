# Smooth tail-root seam on joined Remix (user 2026-11-01: faceted / stepped patches where tail meets body = leftovers of
# split plane, rejoin union, underside fills). Taubin (lambda/mu, no shrink) on verts within BAND mm of old joint plane
# (Tail cap plane) and inside the tail-root box; weight fades to 0 at band edge. Run after tailflat.py.
# Rerun-safe from hidden Remix_preseam. Globals: BAND, ITERS
import bpy, bmesh, numpy as np
from mathutils import Vector
BAND = globals().get("BAND", 3.0); ITERS = globals().get("ITERS", 30); LAM, MU = 0.5, -0.53
BOX = ((-12.5, 12.5), (26.0, 50.0), (-0.1, 27.0))
ob = bpy.data.objects["Remix"]; assert ob.mode == 'OBJECT'; bk = bpy.data.objects.get("Remix_preseam")
if bk is None:
    bk = bpy.data.objects.new("Remix_preseam", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
    bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
else:
    old = ob.data; ob.data = bk.data.copy(); ob.data.name = "Remix"; bpy.data.meshes.remove(old)
tail = bpy.data.objects["Tail"]; n = Vector(tail["print_up"])
d0 = min(v.co.dot(n) for v in tail.data.vertices)                   # old joint plane: v.n = d0
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
b = bmesh.new(); b.from_mesh(ob.data); b.verts.ensure_lookup_table()
co = np.array([v.co[:] for v in b.verts]); N = np.array(n[:])
inbox = np.all([(co[:, i] > BOX[i][0]) & (co[:, i] < BOX[i][1]) for i in range(3)], axis=0)
dist = np.abs(co @ N - d0)
w = np.where(inbox, 1 - ss(BAND * 0.5, BAND, dist), 0.0)
w[co[:, 2] < 0.02] = 0.0                                          # keep bed contact flat
idx = np.nonzero(w > 0)[0]
nb = {i: [e.other_vert(b.verts[i]).index for e in b.verts[i].link_edges] for i in idx}
for it in range(ITERS):
    for f in (LAM, MU):
        new = co.copy()
        for i in idx:
            nn = nb[i]; new[i] = co[i] + f * w[i] * (co[nn].mean(0) - co[i])
        co = new
for i in idx: b.verts[i].co = co[i]
nm = sum(1 for e in b.edges if not e.is_manifold)
mv = np.linalg.norm(co[idx] - np.array([bk.data.vertices[i].co[:] for i in idx]), axis=1).max() if len(idx) else 0
b.to_mesh(ob.data); b.free(); ob.data.update()
print(f"seam smooth: {len(idx)} verts, {ITERS} Taubin iters, max move {mv:.2f} mm, nonmanifold {nm}")
