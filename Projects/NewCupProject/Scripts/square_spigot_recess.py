"""Reshape spigot recess outline: round arch -> slanted sides + tighter corners + flat top.

Works in cylinder surface coords (u = arc length at outer radius, z); radius r of each
vertex is kept, so outer surface stays on cylinder and recess floor keeps its depth.
Polar warp around spigot hole center: hole (rho < RHO_IN) fixed, recess interior
stretched to new outline, falloff band outside outline compressed back to identity.
Inner wall (r <= R_IN) never touched.

Run: blender -b <file.blend> --python square_spigot_recess.py   (saves in place)
"""
import bpy, math

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91          # cup axis at (0, CY)
R_OUT = 41.9
R_IN = 33.8         # nothing at/inside this moves
R_RECESS = 35.81    # recess floor radius

# new outline (half, u >= 0). below Z0 the old outline is kept as-is
Z0 = 10.0           # slant starts here (old width at this z)
W1 = 12.5           # half-width where slanted side meets top (before fillet)
RC = 3.5            # top corner fillet radius
FALLOFF = 6.0       # band outside old outline that absorbs the change

o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')
m = o.data


def to_uzr(co):
    dx, dy = co.x, co.y - CY
    return R_OUT * math.atan2(dx, -dy), co.z, math.hypot(dx, dy)


def from_uzr(u, z, r):
    a = u / R_OUT
    return r * math.sin(a), CY - r * math.cos(a), z


# --- old outline: recess rim edge (picked in Blender, x<=0 half, after base reshape)
RIM = [(-3.9705, 0.1972, 31.6882), (-4.5297, 0.2544, 31.6303), (-3.6200, 0.1652, 31.7206),
       (-3.2913, 0.1379, 31.7482), (-2.6126, 0.0897, 31.7970), (-1.9345, 0.0528, 31.8347),
       (-1.2570, 0.0269, 31.8612), (-0.8819, 0.0172, 31.8711), (-0.5800, 0.0120, 31.8766),
       (0.0, 0.0086, 31.8804), (-4.6505, 0.2678, 31.6168), (-14.3012, 3.7395, 1.0253),
       (-14.5110, 3.5030, 1.4973), (-14.7010, 3.2997, 2.0092), (-14.8671, 3.1364, 2.5639),
       (-15.1194, 2.9347, 3.8059), (-15.2022, 2.8970, 4.4955), (-15.1621, 2.8553, 5.2373),
       (-15.2287, 2.8920, 4.7996), (-15.0913, 2.8361, 6.0983), (-15.1010, 2.8422, 6.9893),
       (-15.0948, 2.8404, 7.9167), (-15.0716, 2.8341, 8.8798), (-15.0332, 2.8200, 9.8784),
       (-14.9983, 2.8096, 10.5589), (-14.9319, 2.7838, 11.6535), (-14.8485, 2.7546, 12.7825),
       (-14.8180, 2.7428, 13.1610), (-14.6917, 2.6956, 14.7986), (-14.5597, 2.6471, 16.4364),
       (-14.5376, 2.6184, 18.2533), (-14.4870, 2.5979, 18.7989), (-14.4246, 2.5748, 19.3384),
       (-14.3505, 2.5491, 19.8715), (-14.2660, 2.5173, 20.3981), (-14.1703, 2.4817, 20.9179),
       (-14.0627, 2.4436, 21.4310), (-13.9433, 2.4028, 21.9370), (-13.8134, 2.3552, 22.4359),
       (-13.6714, 2.3052, 22.9274), (-13.5170, 2.2528, 23.4113), (-13.3502, 2.1976, 23.8875),
       (-13.2023, 2.1466, 24.2786), (-13.0347, 2.0905, 24.6894), (-12.8576, 2.0330, 25.0911),
       (-12.6710, 1.9743, 25.4834), (-12.4753, 1.9133, 25.8664), (-12.2708, 1.8486, 26.2398),
       (-12.1381, 1.8036, 26.6550), (-11.9113, 1.7359, 27.0107), (-11.6746, 1.6673, 27.3565),
       (-11.4278, 1.5977, 27.6920), (-11.2087, 1.5351, 27.9713), (-10.9623, 1.4668, 28.2654),
       (-10.7085, 1.3985, 28.5482), (-10.4471, 1.3303, 28.8197), (-10.1781, 1.2625, 29.0799),
       (-9.9016, 1.1950, 29.3286), (-9.6175, 1.1279, 29.5659), (-9.3261, 1.0595, 29.7917),
       (-9.0268, 0.9917, 30.0058), (-8.7148, 0.9236, 30.2112), (-8.3992, 0.8575, 30.4016),
       (-8.0786, 0.7932, 30.5782), (-7.7531, 0.7306, 30.7413), (-7.4223, 0.6699, 30.8912),
       (-7.0862, 0.6112, 31.0279), (-6.7444, 0.5543, 31.1518), (-6.3968, 0.4995, 31.2629),
       (-6.0430, 0.4468, 31.3613), (-5.6829, 0.3963, 31.4469), (-5.1805, 0.3307, 31.5431),
       (-5.4324, 0.3630, 31.4982), (-4.8044, 0.2854, 31.5983), (-15.0576, 3.1011, 2.9108)]
verts = m.vertices
uzr = [to_uzr(v.co) for v in verts]
rim_pts = [(abs(to_uzr(type(verts[0].co)(p))[0]), p[2]) for p in RIM]

# hole center/radius from bore verts (between inner wall and recess floor)
bore = [(u, z) for (u, z, r) in uzr if R_IN + 0.05 < r < R_RECESS - 0.05 and abs(u) < 12 and z < 30]
ZC = (min(z for _, z in bore) + max(z for _, z in bore)) / 2
hole_r = max(math.hypot(u, z - ZC) for u, z in bore)
RHO_IN = hole_r + 1.5
ZTOP = max(z for _, z in rim_pts)
print(f"SQ rim pts {len(rim_pts)} hole center z {ZC:.2f} r {hole_r:.2f} top z {ZTOP:.2f}")


def outline_dist(pts):
    """ray distance from (0, ZC) to outline per polar angle (sampled), u>=0 half.
    outline = rim points sorted by polar angle around center."""
    pp = sorted(pts, key=lambda p: math.atan2(p[1] - ZC, p[0]))
    angs = [math.atan2(p[1] - ZC, p[0]) for p in pp]
    ds = [math.hypot(p[0], p[1] - ZC) for p in pp]
    return angs, ds


def interp(angs, ds, a):
    if a <= angs[0]: return ds[0]
    if a >= angs[-1]: return ds[-1]
    lo, hi = 0, len(angs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if angs[mid] <= a: lo = mid
        else: hi = mid
    t = (a - angs[lo]) / (angs[hi] - angs[lo] + 1e-12)
    return ds[lo] * (1 - t) + ds[hi] * t


old_a, old_d = outline_dist(rim_pts)

# old half-width at Z0
near = sorted(rim_pts, key=lambda p: abs(p[1] - Z0))[:3]
W0 = sum(p[0] for p in near) / len(near)

# --- new outline: old below Z0, straight slant (W0,Z0)->(W1,ZTOP), fillet RC, flat top
new_pts = [p for p in rim_pts if p[1] <= Z0]
# fillet: tangent to slant line and top line z=ZTOP
sx, sz = W1 - W0, ZTOP - Z0
L = math.hypot(sx, sz); sx, sz = sx / L, sz / L          # slant dir (up, inward)
nx, nz = -sz, sx                                          # inward normal (toward u=0)
cz = ZTOP - RC                                            # fillet center z
t_tan = (cz - Z0 - RC * nz) / sz                          # tangent point param on slant
cx = W0 + sx * t_tan + RC * nx
for i in range(1, 41):
    t = t_tan * i / 40
    new_pts.append((W0 + sx * t, Z0 + sz * t))
a0 = math.atan2((Z0 + sz * t_tan) - cz, (W0 + sx * t_tan) - cx)
for i in range(1, 31):
    a = a0 + (math.pi / 2 - a0) * i / 30
    new_pts.append((cx + RC * math.cos(a), cz + RC * math.sin(a)))
for i in range(0, 41):
    new_pts.append((cx * (1 - i / 40), ZTOP))
new_a, new_d = outline_dist(new_pts)
print(f"SQ W0 {W0:.2f} W1 {W1} RC {RC} fillet center ({cx:.2f},{cz:.2f})")

moved = 0
for i, v in enumerate(verts):
    u, z, r = uzr[i]
    if r <= R_IN or abs(u) > 30 or z > ZTOP + FALLOFF + 2:
        continue
    du, dz = abs(u), z - ZC
    rho = math.hypot(du, dz)
    if rho <= RHO_IN:
        continue
    a = math.atan2(dz, du)
    do, dn = interp(old_a, old_d, a), interp(new_a, new_d, a)
    if abs(do - dn) < 1e-4:
        continue
    if rho <= do:
        rho2 = RHO_IN + (rho - RHO_IN) * (dn - RHO_IN) / (do - RHO_IN)
    elif rho <= do + FALLOFF:
        rho2 = dn + (rho - do) * (do + FALLOFF - dn) / FALLOFF
    else:
        continue
    k = rho2 / rho
    nu = math.copysign(du * k, u) if u != 0 else 0.0
    v.co = from_uzr(nu, ZC + dz * k, r)
    moved += 1

m.update()
print(f"SQ moved {moved} verts")
bpy.ops.wm.save_mainfile()
print("SQ saved", bpy.data.filepath)
