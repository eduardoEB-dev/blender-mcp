# Snakes: 2 smooth serpents from user-traced Left_Snake.svg (front view, true scale: spine, outline, eye).
# Body = tube swept along a 3D path: SVG spine heights/rhythm kept, x/y wrapped as helix touching the dowel (glued to it),
# radius = SVG half-width. Right = left rotated 180° (helices never touch). Heads in side plane (y 0) facing each other
# beside connector bottom ring, small gap (not attached to connector). Head = SVG silhouette pillow (rounded, mouth slit,
# eye bumps). Prints upright (tail down), supports needed.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
exec(open(os.path.join(r"D:\Blender\blender-mcp\Projects\Staff\Scripts", "staff_lib.py")).read())
exec(open(os.path.join(r"D:\Blender\blender-mcp\Projects\Staff\Scripts", "svg_wing.py")).read())

c = coll("Staff")
SVG = load(r"D:\gimp-mcp\Projects\SVG\Staff\Final\Left_Snake.svg")   # u = left of axis, v = height rel CONN_Z
GAP = 0.3                                   # body <-> dowel: near-touching, constant (smooth); glue at tail
HEAD_Y = 0.0                                # head mid-plane (side plane, wings above)
HEAD_GAP = 0.8                              # snout tip <-> connector bottom ring
DZ = 8.4                                    # whole snake raised: mouth level with bottom ring
HEAD_HW0, HEAD_HW1 = 3.5, 5.5               # head half-width snout -> back
HEAD_RR = 7.0                               # head edge rounding radius (≈ half head height -> oval section)
EYE_DV = 0.0                                # eye offset from SVG
TH_TOT = 517.5                              # twist below neck peak (deg): ~1.4 turns/snake, 3 crossings
EASE, DECAY = 35.0, 45.0                    # (SVG mm) twist ease-in / neck-loop radius decay after neck peak
R_MIN = 1.6                                 # tail tip radius (rounded, kid-safe)
DEBUG = globals().get("DEBUG", False)

spine = np.array(SVG["snake_spine"][0]); outline = np.array(SVG["snake"][0])

def seg_dist(P, poly):
    """min distance from points P (n,2) to closed polyline poly (m,2)."""
    A = poly; B = np.roll(poly, -1, axis=0); AB = B - A
    AP = P[:, None, :] - A[None]; t = np.clip((AP * AB).sum(-1) / np.maximum((AB * AB).sum(-1), 1e-12), 0, 1)
    return np.linalg.norm(AP - t[..., None] * AB, axis=-1).min(1)

# --- 3D spine (left snake) ---
s_arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spine, axis=0), axis=1))])
r_body = np.maximum(seg_dist(spine, outline), R_MIN)
u = spine[:, 0]
U_TIP = outline[outline[:, 1] > -60][:, 0].min()                        # SVG snout tip (u)
DU = LOW_NECK_R + 0.8 + HEAD_GAP - U_TIP                                # head + upper neck pushed out: snout clears ring
ext = [i for i in range(1, len(u) - 1) if (u[i] - u[i - 1]) * (u[i + 1] - u[i]) < 0]
crs = [i for i in range(1, len(u)) if u[i - 1] * u[i] < 0]
r_body = np.minimum.accumulate(r_body)                                  # taper only (no lumps going down)
r_body = np.convolve(np.pad(r_body, 20, mode='edge'), np.ones(41) / 41, mode='valid')   # smooth SVG width noise
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def cumint(f): return np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(s_arc))])
# above neck peak (head + upper neck): planar y 0, x from SVG pushed out by DU, easing to 0.7·DU at the peak
# (zero slope at both ends -> no kink where the helix takes over)
i_pk = ext[0]
us = u + DU * (1 - 0.3 * ss(s_arc / s_arc[i_pk]))
s_pk = s_arc[i_pk]; below = s_arc > s_pk; t = s_arc - s_pk
# below: constant-rate helix (eased in from the neck), smooth radius decay neck loop -> helix, steady drop in z
w = ss(t / EASE) * below
theta = np.radians(180 - TH_TOT * cumint(w) / cumint(w)[-1])
rho_h = DOWEL_D / 2 + GAP + r_body
decay = 1 - ss(t / DECAY)
rho = np.where(below, rho_h + (us[i_pk] - rho_h[i_pk]) * decay, us)
dec_b, rest_b = decay * below, (1 - decay) * below                     # dz/ds: SVG -1 (vertical at peak) -> constant a_
a_ = ((spine[i_pk, 1] - spine[-1, 1]) - cumint(dec_b)[-1]) / cumint(rest_b)[-1]
dz = dec_b + a_ * rest_b
v = np.where(below, spine[i_pk, 1] - (cumint(dz) - cumint(dz)[i_pk]), spine[:, 1])
def gsmooth(f, sig=8):                                                  # gaussian (in samples), edge-padded
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum()
    return np.convolve(np.pad(f, 3 * sig, mode='edge'), k, mode='valid')
keep = 1 - ss(s_arc / 8.0)                                              # head junction untouched, rest smoothed
rho = keep * rho + (1 - keep) * gsmooth(rho); v = keep * v + (1 - keep) * gsmooth(v)   # cylindrical -> no coil shrink
xL, yL = rho * np.cos(theta), rho * np.sin(theta)
z = CONN_Z + DZ + v
if DEBUG: print("a", round(float(a_), 3), "z end", round(float(z[-1]), 1), "rho range", round(float(rho[below].min()), 1), round(float(rho[below].max()), 1))

paths = {"L": (xL, yL), "R": (-xL, -yL)}                              # right = left rotated 180°

def resample(P, R, step=0.4):
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.arange(0, L[-1], step)
    return np.stack([np.interp(t, L, P[:, k]) for k in range(3)], 1), np.interp(t, L, R)

def sweep(bm, P, R, seg=48, cap_n=8):
    """tube along P (n,3), radii R, rotation-minimizing frames, hemispherical end caps."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    n0 = np.cross(T[0], [0, 0, 1.0]); n0 = n0 / np.linalg.norm(n0) if np.linalg.norm(n0) > 1e-6 else np.array([1.0, 0, 0])
    N = [n0]
    for i in range(len(P) - 1):                                         # double reflection RMF
        v1 = P[i + 1] - P[i]; c1 = v1 @ v1
        rL = N[-1] - (2 / c1) * (v1 @ N[-1]) * v1; tL = T[i] - (2 / c1) * (v1 @ T[i]) * v1
        v2 = T[i + 1] - tL; c2 = v2 @ v2
        N.append(rL - (2 / c2) * (v2 @ rL) * v2 if c2 > 1e-12 else rL)
    N = np.array(N); B = np.cross(T, N)
    ang = 2 * np.pi * np.arange(seg) / seg; ca, sa = np.cos(ang), np.sin(ang)
    rings = []
    def ring(c_, r_, n_, b_): return [bm.verts.new(tuple(c_ + r_ * (ca[k] * n_ + sa[k] * b_))) for k in range(seg)]
    for k in range(cap_n, 0, -1):                                       # start cap
        a = math.pi / 2 * k / cap_n
        rings.append([bm.verts.new(tuple(P[0] - T[0] * R[0]))] if k == cap_n else ring(P[0] - T[0] * R[0] * math.sin(a), R[0] * math.cos(a), N[0], B[0]))
    for i in range(len(P)): rings.append(ring(P[i], R[i], N[i], B[i]))
    for k in range(1, cap_n + 1):                                       # end cap
        a = math.pi / 2 * k / cap_n
        rings.append([bm.verts.new(tuple(P[-1] + T[-1] * R[-1]))] if k == cap_n else ring(P[-1] + T[-1] * R[-1] * math.sin(a), R[-1] * math.cos(a), N[-1], B[-1]))
    for a_, b_ in zip(rings, rings[1:]):
        if len(a_) == 1: [bm.faces.new((a_[0], b_[(k + 1) % seg], b_[k])) for k in range(seg)]
        elif len(b_) == 1: [bm.faces.new((a_[k], a_[(k + 1) % seg], b_[0])) for k in range(seg)]
        else: [bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k])) for k in range(seg)]

# --- head pillow (SVG silhouette above jaw line) ---
RES = 0.2
hm = (outline[:, 1] > -45 - 13.3) & (outline[:, 0] < 25.2)               # head part of outline (v > jaw, inward of neck)
idx = np.nonzero(hm)[0]
brk = np.nonzero(np.diff(idx) > 1)[0]
if len(brk): idx = np.concatenate([idx[brk[0] + 1:], idx[:brk[0] + 1]])  # contiguous run (outline may wrap)
head_poly = outline[idx]
U0, U1 = head_poly[:, 0].min() - 0.5, head_poly[:, 0].max() + 0.5; V0, V1 = head_poly[:, 1].min() - 0.5, head_poly[:, 1].max() + 0.5
uu, vv = np.meshgrid(np.arange(U0, U1, RES), np.arange(V0, V1, RES), indexing='xy')
UH, VH = uu + DU, vv + DZ                                               # placed head coords
G = np.stack([uu.ravel(), vv.ravel()], 1)
def in_poly(P, poly):                                                   # even-odd ray test
    A = poly; B = np.roll(poly, -1, axis=0); res = np.zeros(len(P), bool)
    for (ax_, ay), (bx, by) in zip(A, B):
        hit = ((ay > P[:, 1]) != (by > P[:, 1])) & (P[:, 0] < ax_ + (P[:, 1] - ay) * (bx - ax_) / (by - ay + 1e-12))
        res ^= hit
    return res
inside = in_poly(G, head_poly).reshape(uu.shape)
dist = seg_dist(G, head_poly).reshape(uu.shape)
HW = HEAD_HW0 + (HEAD_HW1 - HEAD_HW0) * np.clip((uu - head_poly[:, 0].min()) / 12, 0, 1)
q = np.clip(dist / HEAD_RR, 0, 1)
hw = np.where(inside, HW * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) + 0.15, 0)
ex, ey, erx, ery = 44.882 - 29.777, 27.404 - 72.815 + EYE_DV, 1.381, 1.036
qe = ((uu - ex) / erx) ** 2 + ((vv - ey) / ery) ** 2
hw += np.where(inside & (qe < 1), 0.6 * np.sqrt(np.clip(1 - qe, 0, 1)), 0)

def pillow(bm, sx):
    cells = inside[:-1, :-1] & inside[1:, :-1] & inside[:-1, 1:] & inside[1:, 1:]
    used = np.zeros_like(inside); used[:-1, :-1] |= cells; used[1:, :-1] |= cells; used[:-1, 1:] |= cells; used[1:, 1:] |= cells
    V = {}
    for j, i in zip(*np.nonzero(used)):
        V[(0, j, i)] = bm.verts.new((sx * UH[j, i], HEAD_Y - hw[j, i], CONN_Z + VH[j, i]))
        V[(1, j, i)] = bm.verts.new((sx * UH[j, i], HEAD_Y + hw[j, i], CONN_Z + VH[j, i]))
    for j, i in zip(*np.nonzero(cells)):
        a, b, cc, dd = (j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)
        bm.faces.new([V[(0,) + p] for p in (a, b, cc, dd)]); bm.faces.new([V[(1,) + p] for p in (dd, cc, b, a)])
    cp = np.pad(cells, 1)
    for j, i in zip(*np.nonzero(cells)):
        for (dj, di), (k0, k1) in [((-1, 0), ((j, i), (j, i + 1))), ((0, 1), ((j, i + 1), (j + 1, i + 1))),
                                    ((1, 0), ((j + 1, i + 1), (j + 1, i))), ((0, -1), ((j + 1, i), (j, i)))]:
            if not cp[j + dj + 1, i + di + 1]:
                bm.faces.new([V[(0,) + k1], V[(0,) + k0], V[(1,) + k0], V[(1,) + k1]])

def cut_with(o, bm_, op='DIFFERENCE'):
    t = link("_tmp", bm_, c); boolean(o, t, op); wipe("_tmp")

out = []
for side, sx in (("L", -1), ("R", 1)):
    x_, y_ = paths[side]
    P, R = resample(np.stack([x_, y_, z], 1), r_body)
    T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]
    kr = 0.4 / np.maximum(np.linalg.norm(np.gradient(T_, axis=0), axis=1), 1e-9)   # bend radius (step 0.4)
    kb = (kr / R)[int(0.06 * len(P)):]                                  # skip spine start (buried in head)
    kap = 1 / kr; i0 = int(0.06 * len(P)); jmp = np.abs(np.diff(kap[i0:]))
    print(side, "min bend radius / body r:", round(float(kb.min()), 2), "(>1.5 = no folds); max curvature jump/step",
          round(float(jmp.max()), 4), "at z", round(float(P[i0 + jmp.argmax(), 2]), 1))
    bm = bmesh.new(); sweep(bm, P, R); pillow(bm, sx)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = link(f"_snake_{side}", bm, c)
    rm = o.modifiers.new("vox", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.2; rm.adaptivity = 0
    sm = o.modifiers.new("sm", 'SMOOTH'); sm.factor = 0.5; sm.iterations = 3
    bpy.context.view_layer.objects.active = o
    for m in (rm, sm): bpy.ops.object.modifier_apply(modifier=m.name)
    o.data.transform(Matrix.Translation((0.0071, 0.0113, 0.0091)))     # off voxel grid
    name = f"Snake_{'Left' if side == 'L' else 'Right'}"
    wipe(name); o.name = o.data.name = name; o.color = GOLD; out.append(o)
    print(check(o))
