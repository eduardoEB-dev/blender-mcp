# M4f fit-test build library. Units: Blender U (0.1 mm). Works only on disposable objects in scene M4f_FitTest.
import bpy, bmesh, numpy as np, math
from collections import defaultdict
from mathutils import Vector
import dlib
NS = dlib.NS

P = dict(LAND=5.0, CONE_DR=15.0, CONE_MAXDV=15.0, DRAFT_DEG=2.0, VFLOOR=-40.0,
         FLAT_DEG=180.0, FLAT_IN=10.0, AIR_OUT=30.0, TOP=140.0,
         CL_CONE=1.0, CL_WALL=1.5, CL_FLOOR=3.0)        # U (x0.1 mm)

def frame():
    d = NS['tailS']; return d['c0'], d['n'], d['e1'], d['e2']

def ordered_section(V, Fm, th, r0, v0, c0, n, e1, e2, L=40):
    u = np.cos(th) * e1 + np.sin(th) * e2; pn = np.cross(n, u); s = (V - c0) @ pn
    ss = s[Fm]; cr = (ss.min(1) < 0) & (ss.max(1) > 0); pos = {}; adj = defaultdict(list)
    for tri, st in zip(Fm[cr], ss[cr]):
        ks = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, b = tri[i], tri[j]
            if (s[a] < 0) != (s[b] < 0):
                k = (min(a, b), max(a, b))
                if k not in pos:
                    t = s[k[0]] / (s[k[0]] - s[k[1]]); Q = V[k[0]] + t * (V[k[1]] - V[k[0]]) - c0; pos[k] = np.array([Q @ u, Q @ n])
                ks.append(k)
        if len(ks) == 2: adj[ks[0]].append(ks[1]); adj[ks[1]].append(ks[0])
    keys = [k for k in pos if pos[k][0] > 0]
    k0 = min(keys, key=lambda k: np.hypot(*(pos[k] - [r0, v0])))
    def walk(start, prev):
        out = []; cur = start; p = prev; acc = 0
        while acc < L:
            nx = [q for q in adj[cur] if q != p]
            if not nx: break
            p, cur = cur, nx[0]; acc += np.linalg.norm(pos[cur] - pos[p]); out.append(pos[cur])
        return out
    nb = adj[k0]
    A = walk(k0, nb[1] if len(nb) > 1 else None); B = walk(k0, nb[0]) if len(nb) > 1 else []
    return np.array(B[::-1] + [pos[k0]] + A)

def profiles():
    """per-theta: seam S, interface direction w (into material, bisector), air direction a (bisector into air)."""
    c0, n, e1, e2 = frame()
    V, F = dlib.arrays('TeddyOrig_Ref'); near = np.linalg.norm(V - c0, axis=1) < 200; Fm = F[near[F].all(1)]
    Rs = NS['seam_final']['Rs']; out = []
    for th, r0, v0 in Rs:
        poly = ordered_section(V, Fm, th, r0, v0, c0, n, e1, e2)
        S = np.array([r0, v0]); d = np.linalg.norm(poly - S, axis=1); ring = poly[(d > 6) & (d < 12)]
        tb = ring[np.argmax((ring - S)[:, 0] - 0.3 * (ring - S)[:, 1])] - S
        tt = ring[np.argmax((ring - S)[:, 1] - 0.3 * (ring - S)[:, 0])] - S
        tb /= np.linalg.norm(tb); tt /= np.linalg.norm(tt)
        a = tb + tt; a /= np.linalg.norm(a)                       # air bisector
        out.append(dict(th=th, S=S, tb=tb, tt=tt, a=a, poly=poly))
    # smooth w/a over theta (+-3 samples)
    A = np.array([o['a'] for o in out]); k = 3; As = A.copy()
    for i in range(len(A)):
        idx = [(i + j) % len(A) for j in range(-k, k + 1)]; m = A[idx].mean(0); As[i] = m / np.linalg.norm(m)
    for o, a in zip(out, As):
        o['a'] = a; w = -a
        if w[0] > 0: w = np.array([0.0, -1.0])
        if w[1] > -math.sin(math.radians(5)): w = np.array([w[0], -math.sin(math.radians(5))]); w /= np.linalg.norm(w)
        o['w'] = w
    NS['ft_prof'] = out
    return out

def plug_profile(o, flat_r=None):
    """interface polyline from seam down to floor (tail plug surface). returns points + zone per segment."""
    S, w = o['S'], o['w']
    A = S + w * P['LAND']
    t = min(P['CONE_DR'] / max(abs(w[0]), 1e-6), P['CONE_MAXDV'] / max(-w[1], 1e-6)); C = S + w * max(t, P['LAND'] + 0.5)
    rw_top = C[0] if flat_r is None else min(C[0], flat_r)
    rw_bot = rw_top - math.tan(math.radians(P['DRAFT_DEG'])) * (C[1] - P['VFLOOR'])
    pts = [S, A, C, np.array([rw_top, C[1]]), np.array([rw_bot, P['VFLOOR']])]
    zones = ['land', 'cone', 'step', 'wall']
    return pts, zones

def offset_poly(pts, zones, cl):
    """offset polyline toward the body (away from the tail) by per-zone clearance, mitred joins."""
    lines = []
    for (a, b), z in zip(zip(pts[:-1], pts[1:]), zones):
        t = b - a; L = np.linalg.norm(t)
        if L < 1e-6: lines.append(None); continue
        t = t / L; nrm = np.array([t[1], -t[0]])
        if nrm @ np.array([1.0, -1.0]) < 0: nrm = -nrm          # toward body = outward/down
        c = cl[z]; lines.append((a + nrm * c, b + nrm * c, t))
    lines = [l for l in lines if l is not None]
    out = [lines[0][0]]
    for (a1, b1, t1), (a2, b2, t2) in zip(lines[:-1], lines[1:]):
        M = np.array([t1, -t2]).T
        if abs(np.linalg.det(M)) < 1e-6 or abs(t1 @ t2) > 0.9999:      # collinear: explicit step to the new offset
            out.append(b1); out.append(a2); continue
        s = np.linalg.solve(M, a2 - a1); out.append(a1 + t1 * s[0])
    out.append(lines[-1][1])
    return out

def flat_radius(th, prof_list):
    """D-flat chord: wall radius limit at angle th (None if outside flat zone)."""
    d = math.radians(P['FLAT_DEG']); dth = (th - d + math.pi) % (2 * math.pi) - math.pi
    if abs(dth) >= math.radians(75): return None
    # chord distance: wall radius at flat centre minus FLAT_IN
    o0 = min(prof_list, key=lambda o: abs(((o['th'] - d + math.pi) % (2 * math.pi)) - math.pi))
    pts, _ = plug_profile(o0); dist = pts[2][0] - P['FLAT_IN']
    return dist / math.cos(dth)

def cutter_profile(o, prof_list, clear=None):
    """closed meridian profile (r,h) from top axis -> air path -> seam -> interface -> floor axis."""
    pts, zones = plug_profile(o, flat_radius(o['th'], prof_list))
    if clear is None:
        iface = pts; floor_h = P['VFLOOR']
    else:
        iface = offset_poly(pts, zones, clear); floor_h = P['VFLOOR'] - clear['floor']
        a_, b_ = iface[-2], iface[-1]; dvec = b_ - a_
        iface[-1] = a_ + dvec * ((floor_h - a_[1]) / dvec[1])          # extend offset wall down to the offset floor
    S0 = iface[0]
    # air path: from (offset) seam along air bisector until r >= seam_r + AIR_OUT, then up
    a = o['a']; tA = (o['S'][0] + P['AIR_OUT'] - S0[0]) / max(a[0], 0.2)
    B = S0 + a * tA
    prof = [np.array([0.0, P['TOP']]), np.array([B[0], P['TOP']]), B] + list(iface) + [np.array([0.0, floor_h])]
    return prof

def revolve(name, profs, thetas):
    c0, n, e1, e2 = frame()
    K = len(profs[0]); T = len(thetas)
    verts = []; faces = []
    top = len(verts); verts.append(tuple(c0 + n * profs[0][0][1]))
    ring_start = len(verts)
    for k in range(1, K - 1):
        for prof, th in zip(profs, thetas):
            r, h = prof[k]; u = math.cos(th) * e1 + math.sin(th) * e2
            verts.append(tuple(c0 + u * r + n * h))
    bot = len(verts); verts.append(tuple(c0 + n * profs[0][-1][1]))
    R = lambda k, i: ring_start + (k - 1) * T + (i % T)
    for i in range(T): faces.append((top, R(1, i + 1), R(1, i)))
    for k in range(1, K - 2):
        for i in range(T): faces.append((R(k, i), R(k, i + 1), R(k + 1, i + 1), R(k + 1, i)))
    for i in range(T): faces.append((bot, R(K - 2, i), R(K - 2, i + 1)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(name, me)

def air_path_clear(o, prof):
    """check air path (B..seam) stays outside material in this slice: no crossing with outline except at seam."""
    poly = o['poly']; S0 = prof[3 - 1 + 1] if False else None
    seg_pts = [prof[1], prof[2], prof[3]]       # (r_out,TOP) -> B -> seam
    def inter(p1, p2, q1, q2):
        d = (p2[0]-p1[0])*(q2[1]-q1[1]) - (p2[1]-p1[1])*(q2[0]-q1[0])
        if abs(d) < 1e-12: return False
        t = ((q1[0]-p1[0])*(q2[1]-q1[1]) - (q1[1]-p1[1])*(q2[0]-q1[0])) / d
        s = ((q1[0]-p1[0])*(p2[1]-p1[1]) - (q1[1]-p1[1])*(p2[0]-p1[0])) / d
        return 0 < t < 1 and 0 < s < 1
    hits = 0
    for p1, p2 in zip(seg_pts[:-1], seg_pts[1:]):
        p2s = p2 + (p1 - p2) * 0.02 if p2 is seg_pts[-1] else p2       # stop just short of the seam
        for q1, q2 in zip(poly[:-1], poly[1:]):
            if inter(p1, p2s, q1, q2): hits += 1
    return hits
