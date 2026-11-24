# Rigging (decorative): brass bracket (load ring) + filament "strings" (Ø1.75, cut by hand, glued in).
# No load: clouds carry the hat. Holes Ø2.4 drilled along each string line in couch (4), bracket (4 + 6)
# and brim underside (6, blind, stop under top skin). String_* = preview only (Ref, not exported).
# Run after hat.py: modifies Couch_Red + Brim_White. Re-runnable only after re-running couch/hat.
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

exec(open(r"D:\Blender\blender-mcp\Projects\Cat In Hat\Scripts\cloud_lib.py", encoding="utf-8").read())
BR_Z0, BR_H = 72.0 + 0.45 * HAT_RAISE, 6.0   # bracket bottom z (shares hat raise w/ lower + upper strings), bar height
BR_HX, BR_HY, BR_BAR = 14.0, 8.0, 7.0   # bar centerline half-sizes, bar width
HOLE_R, HOLE_D = 1.2, 4.5          # string holes Ø2.4 (fits Ø1.75 filament + glue), depth (couch, bracket)
STRING_R = 0.875                   # Ø1.75 filament (preview)
BRIM_R = 43.8                      # brim attach radius: flat seat just outside center opening (edge r 41.4; tilted hole mouth keeps ~0.9 wall)
BRIM_SKIN = 1.4 if BRIM_FLAT else 1.0   # brim holes stop this far under the brim top (flat: clear of Ring5 bead groove, 0.8 deep)
UP_ANG = (-30.0, 0.0, 30.0)        # brim attach angles per side (deg from +X / -X)
rig_c = coll("Rigging"); ref = coll("Ref")
k_lean = math.tan(math.radians(HAT_LEAN_DEG))

def axis_mat(p0, p1):
    u = (p1 - p0).normalized()
    return Matrix.Translation(p0) @ u.to_track_quat('Z', 'Y').to_matrix().to_4x4()

def place(o, m):
    for v in o.data.vertices: v.co = m @ v.co
    o.data.update(); return o

def rod(name, p0, p1, r, c=ref):
    o = cyl(name, r, r, (p1 - p0).length, 0, c, seg=24)
    return place(o, axis_mat(p0, p1))

def hole(target, name, surf, u, depth):
    """Ø2.4 hole at surface point `surf`, drilled along u (into target) `depth` deep; starts 3 mm outside."""
    h = rod(name, surf - u * 3.0, surf + u * depth, HOLE_R)
    boolean(target, h, 'DIFFERENCE'); wipe(name)

def bvh(o):
    return BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())

for o in [o for o in bpy.data.objects if o.name.startswith(("Stick_", "Bracket", "_stk", "Dowel", "String_"))]: wipe(o.name)
couch = bpy.data.objects["Couch_Red"]; brim = bpy.data.objects["Brim_White"]

# ---- bracket (rectangular frame, one piece) ----
br = box("Bracket_Brass", (2 * BR_HX + BR_BAR, 2 * BR_HY + BR_BAR, BR_H), (0, 0, BR_Z0 + BR_H / 2), rig_c)
inner = box("_brIn", (2 * BR_HX - BR_BAR, 2 * BR_HY - BR_BAR, BR_H + 2), (0, 0, BR_Z0 + BR_H / 2), ref)
boolean(br, inner, 'DIFFERENCE'); wipe("_brIn")

# ---- string lines ----
S = COUCH_SCALE
cb = bvh(couch)
lower = []   # (bracket bottom point, couch surface point)
for sx in (-1, 1):
    # front: top of rolled arm near front; back: top of backrest near corner
    for (bx, by), (cx, cy) in (((9 * sx, -BR_HY), (22.5 * S * sx, -11.5 * S)),
                               ((9 * sx, BR_HY), (17.5 * S * sx, 10.5 * S))):
        lower.append((Vector((bx, by, BR_Z0)), cb.ray_cast(Vector((cx, cy, 200)), Vector((0, 0, -1)))[0]))
bb = bvh(brim)
upper = []   # (bracket top point, brim underside point, brim normal there)
z_under = brim_top_z(BRIM_R) - BRIM_T
for sx in (-1, 1):
    for i, ang in enumerate(UP_ANG):
        a = math.radians(ang if sx > 0 else 180 - ang)          # same y order both sides -> no crossing
        px, py = BRIM_R * math.cos(a), BRIM_R * math.sin(a)
        tgt = Vector((px - k_lean * (z_under - BRIM_TOP) + wobble_dx(z_under), py, z_under))   # leaned w/ hat
        bp = Vector((BR_HX * sx, (-6.0, 0.0, 6.0)[i], BR_Z0 + BR_H))
        u = (tgt - bp).normalized()
        hit, nrm, _, _ = bb.ray_cast(bp, u, 200)
        upper.append((bp, hit, nrm))

# ---- holes ----
for i, (bp, cp) in enumerate(lower):
    u = (bp - cp).normalized()                                  # couch -> bracket
    hole(couch, f"_hc{i}", cp, -u, HOLE_D)
    hole(br, f"_hbl{i}", bp, u, HOLE_D)
    rod(f"String_Lower{i+1}", cp - u * (HOLE_D - 0.5), bp + u * (HOLE_D - 0.5), STRING_R)
for i, (bp, tp, n) in enumerate(upper):
    u = (tp - bp).normalized()                                  # bracket -> brim
    hole(br, f"_hbu{i}", bp, -u, HOLE_D)
    c = abs(u.dot(n)); s_ = math.sqrt(max(0.0, 1 - c * c))     # brim: plate is BRIM_T thick along its normal
    d = (BRIM_T - BRIM_SKIN - HOLE_R * s_) / max(c, 0.2)        # deepest hole point stays BRIM_SKIN under top
    hole(brim, f"_hb{i}", tp, u, d)
    rod(f"String_Upper{i+1}", bp - u * (HOLE_D - 0.5), tp + u * (d - 0.3), STRING_R)
    print(f"brim hole {i+1}: depth along string {d:.2f} mm")

for o in [couch, brim, br]:
    split_pinches(o)
check(br); check(couch); check(brim)
for i, (bp, cp) in enumerate(lower): print(f"String_Lower{i+1} visible {(bp - cp).length:.1f} mm")
for i, (bp, tp, _) in enumerate(upper): print(f"String_Upper{i+1} visible {(tp - bp).length:.1f} mm")
