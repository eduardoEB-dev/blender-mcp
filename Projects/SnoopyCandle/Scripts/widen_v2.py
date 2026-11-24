# V2 experiment: widen body (Remix) ~7% in X, lower torso + rear weighted; feet, tail, collar joint masked.
# Run headless on Blender/SnoopyCandle_V2.blend:  blender -b SnoopyCandle_V2.blend -P widen_v2.py
import bpy, numpy as np

SCALE = 0.07                        # max extra width
Z_FULL, Z_FADE0, Z_FADE1 = 35, 35, 84   # full below 35, fades to 0 at 84 (collar seat 87.4 untouched)
FRONT_W = 0.55                      # front (chest side) weight vs rear 1.0
FOOT_Y0, FOOT_Y1 = -44, -34         # feet (y < -44) untouched, blend to -34
TAIL_Y = 38                         # tail (y > 38, |x| < 10) untouched, blend |x| 10..18

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def field(co):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    w = 1 - ss(Z_FADE0, Z_FADE1, z)
    w *= FRONT_W + (1 - FRONT_W) * ss(-30, 10, y)          # rear priority
    w *= ss(FOOT_Y0, FOOT_Y1, y)                           # feet mask
    w *= 1 - ss(TAIL_Y - 4, TAIL_Y + 4, y) * (1 - ss(10, 18, np.abs(x)))  # tail mask
    return SCALE * w * x                                   # dx

def get(o):
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); return c.reshape(-1, 3)

body = bpy.data.objects["Remix"]
assert body.mode == 'OBJECT'
bk = body.copy(); bk.data = body.data.copy(); bk.name = "Remix_V1"; bk.data.name = "Remix_V1"
for c in body.users_collection: c.objects.link(bk)
bk.hide_set(True); bk.hide_render = True; bk.hide_viewport = True

co = get(body); w0 = np.ptp(co[:, 0])
dx = field(co); co[:, 0] += dx
body.data.vertices.foreach_set("co", co.ravel()); body.data.update()
print("body width", round(w0, 2), "->", round(np.ptp(co[:, 0]), 2), "max dx", round(np.abs(dx).max(), 2),
      "z range", co[:, 2].min().round(3), co[:, 2].max().round(3))
for z0 in (5, 20, 35, 50, 65, 80, 86):
    s = co[np.abs(co[:, 2] - z0) < 1]; b = get(bk); b = b[np.abs(b[:, 2] - z0) < 1]
    print(f"z{z0} halfwidth (y>-34) {np.abs(b[b[:,1]>-34][:,0]).max():.1f} -> {np.abs(s[s[:,1]>-34][:,0]).max():.1f}")

# arms: rigid shift by mean body displacement under them (shape unchanged)
for a in ("ArmL", "ArmR"):
    o = bpy.data.objects[a]; ac = get(o); sh = field(ac).mean()
    ac[:, 0] += sh; o.data.vertices.foreach_set("co", ac.ravel()); o.data.update()
    print(a, "shift x", round(sh, 2))

bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
