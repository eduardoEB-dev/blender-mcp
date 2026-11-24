# V3: stability, hidden underside only. Run headless on Blender/SnoopyCandle_V3.blend (copy of V2):
#   blender -b SnoopyCandle_V3.blend -P stability_v3.py      (rerun-safe: restarts from hidden Remix_V2)
# 1) butt underside pulled to bed -> rear contact extends back (inset |x| < ~24)
# 2) tail underside long gentle sag to bed at its low point (y ~70, gap 2.6) -> tail = rear 3rd support
# Only DOWN-facing verts move (weight x normal downness, diffused over mesh) -> back-facing rear curve,
# side profile and tail top stay put. Move = vertical scale toward bed: z' = z * (1 - W).
import bpy, numpy as np

# butt pad region (xy mask)
PAD_Y = (4, 10, 24, 30)                  # fade in 4..10, full to 24, fade out 24..32
PAD_X = (18, 26)                         # full |x| < 18, fade to 26
PAD_ZMAX = (5, 8)                        # only low underside verts (z < 5 full, 8 none)
# tail sag (elliptical xy mask)
TAIL_C = (0.0, 70.0)
TAIL_RX = (2.0, 8.0)                     # full |x| < 2, fade to 8
TAIL_RY = (3.0, 22.0)                    # full |y-70| < 3, fade to 22 (long, gentle)
TAIL_ZMAX = (4, 9)
DOWN = (0.35, 0.8)                       # -normal.z: 0.35 -> no move, 0.8 -> full
DIFF = 25                                # weight diffusion iterations (smooth transition)
LAP = 12                                 # Laplacian iterations on moved verts

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def get(o, a="co"):
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get(a, c); return c.reshape(-1, 3)

body = bpy.data.objects["Remix"]
assert body.mode == 'OBJECT'
if "Remix_V2" not in bpy.data.objects:
    bk = body.copy(); bk.data = body.data.copy(); bk.name = bk.data.name = "Remix_V2"
    for c in body.users_collection: c.objects.link(bk)
    bk.hide_set(True); bk.hide_render = True; bk.hide_viewport = True
old = get(bpy.data.objects["Remix_V2"])
body.data.vertices.foreach_set("co", old.ravel()); body.data.update()          # start from V2 state
co = old.copy(); x, y, z = co.T.copy()
nz = get(body, "normal")[:, 2]

down = ss(*DOWN, -nz)
w_pad = ss(PAD_Y[0], PAD_Y[1], y) * (1 - ss(PAD_Y[2], PAD_Y[3], y)) * (1 - ss(*PAD_X, np.abs(x))) * (1 - ss(*PAD_ZMAX, z))
dy = np.abs(y - TAIL_C[1]); dx = np.abs(x - TAIL_C[0])
w_tail = (1 - ss(*TAIL_RX, dx)) * (1 - ss(*TAIL_RY, dy)) * (1 - ss(*TAIL_ZMAX, z)) * (y > 45)
W = np.maximum(w_pad, w_tail) * down

# diffuse over mesh edges (verts above z 12 pinned at 0 -> nothing visible moves)
ed = np.empty(len(body.data.edges) * 2, int); body.data.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
deg = np.maximum(np.bincount(ed.ravel(), minlength=len(co)), 1).astype(float)
core = W > 0.98                                                       # keep full-contact core
for _ in range(DIFF):
    s = np.bincount(ed[:, 0], W[ed[:, 1]], len(co)) + np.bincount(ed[:, 1], W[ed[:, 0]], len(co))
    W = 0.5 * W + 0.5 * s / deg
    W[core] = 1.0; W[z > 12] = 0.0
co[:, 2] = z * (1 - W)

# smooth moved zone (terracing from squashed voxel rings); bed verts keep z = 0, only xy relax
act = (W > 0.005) & (z < 12)
for _ in range(LAP):
    s = np.zeros_like(co)
    for k in range(3):
        s[:, k] = np.bincount(ed[:, 0], co[ed[:, 1], k], len(co)) + np.bincount(ed[:, 1], co[ed[:, 0], k], len(co))
    nc = co + 0.5 * (s / deg[:, None] - co)
    bed = co[:, 2] < 0.01
    co[act & ~bed] = nc[act & ~bed]
    co[act & bed, :2] = nc[act & bed, :2]
co[:, 2] = np.maximum(co[:, 2], 0.0)
body.data.vertices.foreach_set("co", co.ravel()); body.data.update()

# report
mv = np.abs(co[:, 2] - z)
print("moved verts", int((mv > 0.01).sum()), "max move", round(mv.max(), 2), "max move z>12:", round(mv[z > 12].max(), 4))
for nm, c in (("V2", old), ("V3", co)):
    g = c[(c[:, 2] < 0.3) & (c[:, 1] < 45)]; t = c[(c[:, 2] < 0.3) & (c[:, 1] > 45)]
    print(f"{nm} body contact y max {g[:,1].max():.1f}  tail contact {'none' if len(t) == 0 else f'y {t[:,1].min():.1f}..{t[:,1].max():.1f} x ±{np.abs(t[:,0]).max():.1f}'}")
me = body.data; me.calc_loop_triangles()
tri = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
nrm = lambda c: np.cross(c[tri[:, 1]] - c[tri[:, 0]], c[tri[:, 2]] - c[tri[:, 0]])
print("flipped tris", int((np.einsum('ij,ij->i', nrm(co), nrm(old)) < 0).sum()))

bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
