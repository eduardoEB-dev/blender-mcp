# Hat balloon parts: brim + 4 stripe rings + top cap (run inside Blender after cloud scripts).
# Each part = revolved cross-section. Joints: 4mm spigot on lower part slides inside upper part
# (+CLR), 45deg collar under spigot (no support), key rib/notch at back (+Y) so nubs face clouds.
# Print: rings upright, top cap + flat brim upside down (flat top on bed). Flat brim: Ring5 bead in brim groove.
import bpy, bmesh, math
from mathutils import Vector, Matrix

exec(open(r"G:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
W = 1.2                  # wall thickness (horizontal): 3 lines @ 0.4 nozzle (ref balloon is 0.4 vase)
LIP = 4.0                # spigot height
SPIG_T = 1.2             # spigot thickness
KEY_W = 3.0              # key rib width (notch = KEY_W + 2*CLR)
CAP_ARC = 60.0           # shoulder arc end (deg from vertical = max overhang printed upside down)
SEG = 192

Ri = lambda z: hat_R(z) - W              # outer profile hat_R (per-stripe bulge) + CAP_SH in cloud_lib
so = lambda z: Ri(z) - CLR                # spigot outer
si = lambda z: so(z) - SPIG_T             # spigot inner
hat_c = coll("Hat"); ref = coll("Ref")

def spigot_prof(zb):
    """Top of a lower part: wall top face -> spigot up LIP -> 45deg collar back to inner wall."""
    d = Ri(zb) - si(zb)
    return [(hat_R(zb), zb), (so(zb), zb), (so(zb + LIP), zb + LIP), (si(zb + LIP), zb + LIP),
            (si(zb), zb), (Ri(zb - d), zb - d)]

def key_notch(o, zb):
    y0, y1 = si(zb) - 1, so(zb + LIP) + 0.5       # spigot tapers out; only spigot sits above zb
    b = box("_notch", (KEY_W + 2 * CLR, y1 - y0, LIP + 1), (0, (y0 + y1) / 2, zb + (LIP + 1) / 2), hat_c)
    boolean(o, b, 'DIFFERENCE'); wipe("_notch")

def key_rib(o, za):
    y0, y1 = si(za) + 0.3, Ri(za) + 1.0           # into wall 1mm, stops short of spigot inner face
    h = LIP - 0.4
    b = box("_rib", (KEY_W, y1 - y0, h), (0, (y0 + y1) / 2, za + h / 2), hat_c)
    boolean(o, b, 'UNION'); wipe("_rib")

parts = []
# ---- brim (#6, white): thin upside-down plate (brim_prof in cloud_lib), open center, spigot on top ----
# prints upright w/ tree supports under plate (hidden underside)
zb = BRIM_Z + BRIM_H
BEAD_H, PF = 1.5, 0.08   # flat brim: Ring5 bottom bead (W - 2*PF wide, press fit) into brim top groove (BEAD_H + 0.1 deep)
if BRIM_FLAT:            # prints upside down (top on bed): groove = channel on bed side; solid key block at back (+Y)
    brim = revolve("Brim_White", brim_prof(0, r_in=si(zb)), hat_c)
    g = revolve("_bgroove", [(Ri(zb), zb - BEAD_H - 0.1), (hat_R(zb), zb - BEAD_H - 0.1), (hat_R(zb), zb + 1), (Ri(zb), zb + 1)], ref)
    k = box("_bkey", (KEY_W, 10, 5), (0, hat_R(zb), zb), ref)
    boolean(g, k, 'DIFFERENCE'); wipe("_bkey")
    boolean(brim, g, 'DIFFERENCE'); wipe("_bgroove")
else:
    brim = revolve("Brim_White", [(si(zb), zb - BRIM_T), (si(zb + LIP), zb + LIP), (so(zb + LIP), zb + LIP),
                                  (so(zb), zb)] + brim_prof(0, r_in=si(zb))[1:-1], hat_c)
    key_notch(brim, zb)
lean(brim)
parts.append(brim)

# ---- stripe rings (bottom -> top): #5 red, #4 white, #3 red, #2 white ----
names = ["Ring5_Red", "Ring4_White", "Ring3_Red", "Ring2_White"]
z = zb
for i, name in enumerate(names):
    za, zt = z, z + STRIPES[i]
    d = Ri(zt) - si(zt)                           # collar height
    prof = [(hat_R(z_), z_) for z_ in zsamples(za, zt)] + spigot_prof(zt)[1:] \
           + [(Ri(z_), z_) for z_ in zsamples(zt - d, za)][1:]
    ring = revolve(name, prof, hat_c)
    if i == 0 and BRIM_FLAT:                      # bead under Ring5 (PF overhang each side), gap at back for brim key
        bd = revolve("_bead", [(Ri(za) + PF, za - BEAD_H), (hat_R(za) - PF, za - BEAD_H),
                               (hat_R(za) - PF, za + 0.5), (Ri(za) + PF, za + 0.5)], ref)
        k = box("_bdgap", (KEY_W + 2 * PF, 10, 5), (0, hat_R(za), za), ref)
        boolean(bd, k, 'DIFFERENCE'); wipe("_bdgap")
        boolean(ring, bd, 'UNION'); wipe("_bead")
        key_notch(ring, zt); lean(ring)
    else:
        key_notch(ring, zt); key_rib(ring, za); lean(ring)
    if name == "Ring4_White":
        boolean(ring, bpy.data.objects["RingNubProxy"], 'UNION')   # proxy already leaned
    parts.append(ring); z = zt

# ---- top cap (#1, red): flat top + round shoulder, arc stops at CAP_ARC overhang (prints upside down) ----
za, zt = z, z + STRIPES[-1]
zs = zt - CAP_SH                                  # shoulder start on wall
rs = hat_R(zs)
R = CAP_SH / math.sin(math.radians(CAP_ARC))      # outer arc: vertical wall -> CAP_ARC, ends on flat top
cx = rs - R
zc = zt - W                                       # ceiling underside
ti = math.asin((zc - zs) / (R - W))               # inner arc (offset W) ends at ceiling
arc = lambda rad, t0, t1, n: [(cx + rad * math.cos(t), zs + rad * math.sin(t))
                              for t in (t0 + (t1 - t0) * k / n for k in range(n + 1))]
# open profile axis -> axis: ceiling -> inner arc down -> inner wall -> outer wall -> outer arc -> flat top
prof = [(0, zc)] + arc(R - W, ti, 0, 24) + [(Ri(z_), z_) for z_ in zsamples(zs, za)][1:] \
       + [(hat_R(z_), z_) for z_ in zsamples(za, zs)][:-1] + arc(R, 0, math.radians(CAP_ARC), 24) + [(0, zt)]
cap = revolve("Ring1_TopCap_Red", prof, hat_c, closed=False)
key_rib(cap, za); lean(cap)
parts.append(cap)

for o in bpy.data.objects:
    if o.name.endswith("Proxy") and ("Stripe" in o.name or "Brim" == o.name[:4]):
        o.hide_viewport = True; o.hide_render = True
for p in parts:
    split_pinches(p); check(p)
    for f in p.data.polygons: f.use_smooth = False   # flat faces + 192-seg revolve read fine; avoids smooth artifacts
