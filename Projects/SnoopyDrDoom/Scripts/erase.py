# Erase Snoopy1 happy eyes, brow arcs, smile (user 2026-11-02; new angry eyes/brows come later from user SVGs).
# Per feature box: raised verts found by detail = vertex - graph-smoothed (along normal) > THR. Height field along the
# feature's mean normal on grid H; mask = feature cells dilated DIL mm; dense biharmonic fill of mask from surrounding
# heights; verts moved along normal onto solution (bilinear mask weight = soft edge). Grid method, not mesh Laplacian
# (irregular Snoopy1 tris -> speckles). Rerun-safe from hidden Head_prefeat.
import numpy as np
H, DIL, THR = globals().get("ER_H", 0.4), globals().get("ER_DIL", 3.0), globals().get("ER_THR", 0.2)
FALL = globals().get("ER_FALL", 2.5)   # smoothstep blend band outside DIL (solved region = DIL + FALL)
PASSES = globals().get("ER_PASSES", 2)   # rerun detection on the filled surface (catches leftover rims)
FEAT = {   # name: (box min, box max) in head coords (probe 2026-11-02)
    "eyeL": ((-38, -38, 169), (-17, -24, 190)), "eyeR": ((17, -38, 169), (38, -24, 190)),
    "browL": ((-36, -5, 198), (-16, 7, 214)), "browR": ((16, -5, 198), (36, 7, 214)),
    "smileL": ((-48, -44, 103), (-18, -18, 141)), "smileC": ((-24, -45, 103), (24, -18, 125)),
    "smileR": ((18, -44, 103), (48, -18, 141)),
}
BLOCK = globals().get("ER_BLOCK", {"blkEyeL": ((-27.5, -31.0, 179.0), 8.0), "blkEyeR": ((27.5, -31.0, 179.0), 8.0)})   # center, radius (+DIL+FALL)
ob = bpy.data.objects["Head"]
if ob.mode == 'EDIT': bpy.ops.object.mode_set(mode='OBJECT')
bk = bpy.data.objects.get("Head_prefeat")
if bk is None:
    bk = bpy.data.objects.new("Head_prefeat", ob.data.copy()); link(bk, "Old_v1"); bk.hide_render = True
VOX = globals().get("ER_VOX", 0.4)     # voxel remesh first: even mesh (Snoopy1 tiny/irregular tris fold when moved -> scratches)
old = ob.data; ob.data = bk.data.copy(); ob.data.name = "Head"; bpy.data.meshes.remove(old)
if VOX:
    rm = ob.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = VOX; rm.adaptivity = 0
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=rm.name)
me = ob.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co0 = co.copy()
print("verts", n)
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
deg = np.bincount(ed.ravel(), minlength=n).astype(float)


def normals():
    me.vertices.foreach_set("co", co.ravel()); me.update()
    r = np.empty(n * 3); me.vertices.foreach_get("normal", r); return r.reshape(-1, 3)


def detail(nr):
    sm = co.copy()
    for _ in range(80):
        s = np.zeros_like(sm); np.add.at(s, ed[:, 0], sm[ed[:, 1]]); np.add.at(s, ed[:, 1], sm[ed[:, 0]])
        sm += 0.6 * (s / np.maximum(deg, 1)[:, None] - sm)
    return ((co - sm) * nr).sum(1)


def sh(M, a, b):
    P = np.pad(M, 1, constant_values=False); return P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b]


def fill(ps, name, fv, nr):
    global co
    nw = nr[fv].mean(0); nw /= np.linalg.norm(nw); c = co[fv].mean(0)
    u = np.cross(nw, [0, 0, 1.0]) if abs(nw[2]) < 0.9 else np.cross(nw, [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(nw, u)
    d = co - c; du, dv, dh = d @ u, d @ v, d @ nw
    fu, fvv = du[fv], dv[fv]; m = DIL + 6
    Ug = np.arange(fu.min() - m - FALL, fu.max() + m + FALL + 1e-6, H); Vg = np.arange(fvv.min() - m - FALL, fvv.max() + m + FALL + 1e-6, H)
    win = np.nonzero((du > Ug[0] - 1) & (du < Ug[-1] + 1) & (dv > Vg[0] - 1) & (dv < Vg[-1] + 1) & (np.abs(dh) < 10) & (nr @ nw > 0.2))[0]
    iu = np.clip(np.round((du[win] - Ug[0]) / H).astype(int), 0, len(Ug) - 1); iv = np.clip(np.round((dv[win] - Vg[0]) / H).astype(int), 0, len(Vg) - 1)
    S_ = np.zeros((len(Ug), len(Vg))); C = np.zeros_like(S_); np.add.at(S_, (iu, iv), dh[win]); np.add.at(C, (iu, iv), 1)
    X = np.where(C > 0, S_ / np.maximum(C, 1), np.nan)
    for _ in range(300):
        mk = np.isnan(X)
        if not mk.any(): break
        P = np.pad(X, 1, constant_values=np.nan); X[mk] = np.nanmean(np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]), 0)[mk]
    U = np.zeros(X.shape, bool)
    U[np.clip(np.round((fu - Ug[0]) / H).astype(int), 0, len(Ug) - 1), np.clip(np.round((fvv - Vg[0]) / H).astype(int), 0, len(Vg) - 1)] = True
    Dg = np.where(U, 0.0, 99.0)
    for k in range(1, int(round((DIL + FALL) / H)) + 1):
        U = U | sh(U, 1, 0) | sh(U, -1, 0) | sh(U, 0, 1) | sh(U, 0, -1); Dg[U & (Dg > 98)] = k * H
    Wg = np.clip(1 - (Dg - DIL) / FALL, 0, 1); Wg = Wg * Wg * (3 - 2 * Wg)
    U[:2, :] = U[-2:, :] = False; U[:, :2] = U[:, -2:] = False; Wg[~U] = 0
    idx = -np.ones(U.shape, int); idx[U] = np.arange(U.sum()); N = int(U.sum()); A = np.zeros((N, N)); b = np.zeros(N)
    lr = lambda i, j: [((i, j), -4.0), ((i + 1, j), 1.0), ((i - 1, j), 1.0), ((i, j + 1), 1.0), ((i, j - 1), 1.0)]
    for (i, j) in zip(*np.nonzero(U)):
        acc = {}
        for (p, w1) in lr(i, j):
            for (q, w2) in lr(*p): acc[q] = acc.get(q, 0) + w1 * w2
        for (q, w) in acc.items():
            if idx[q] >= 0: A[idx[i, j], idx[q]] += w
            else: b[idx[i, j]] -= w * X[q]
    Xn = X.copy(); Xn[U] = np.linalg.solve(A, b)
    gu = (du[win] - Ug[0]) / H; gv = (dv[win] - Vg[0]) / H
    i0 = np.clip(np.floor(gu).astype(int), 0, len(Ug) - 2); j0 = np.clip(np.floor(gv).astype(int), 0, len(Vg) - 2); a_ = gu - i0; b_ = gv - j0
    bil = lambda G: G[i0, j0] * (1 - a_) * (1 - b_) + G[i0 + 1, j0] * a_ * (1 - b_) + G[i0, j0 + 1] * (1 - a_) * b_ + G[i0 + 1, j0 + 1] * a_ * b_
    w = np.clip(bil(Wg), 0, 1)
    co[win] += (w * (bil(Xn) - dh[win]))[:, None] * nw
    print(ps, name, "feat verts", len(fv), "cells", N, "normal", nw.round(2), "max cut", round(float((dh[win] - bil(Xn))[w > 0.5].max()), 2))


FV0 = {}
for ps in range(PASSES):
    nr = normals(); det = detail(nr)
    for name, (lo, hi) in FEAT.items():
        inb = np.all((co >= np.array(lo, float)) & (co <= np.array(hi, float)), axis=1)
        fv = np.nonzero(inb & (det > THR))[0]
        if ps == 0: FV0[name] = fv
        if len(fv) < 5: print(ps, name, "clean"); continue
        fill(ps, name, fv, nr)
# wide band refill along original smile/brow paths (faint wavy ghost at old mask edge)
DIL0, DIL = DIL, globals().get("ER_DIL_BAND", 5.0)
nr = normals()
for name, fv in FV0.items():
    if not name.startswith("eye"): fill("band", name, fv, nr)
DIL = DIL0
# final big-block refill over whole eye areas (user 2026-11-02: faint ~0.1 mm eye ghosts below THR still visible)
nr = normals()
for name, (c, r) in BLOCK.items():
    fv = np.nonzero((np.linalg.norm(co - np.array(c), axis=1) < r) & (nr @ nr[np.argmin(np.linalg.norm(co - np.array(c), axis=1))] > 0.5))[0]
    fill("blk", name, fv, nr)
assert np.isfinite(co).all()
nr = normals(); det2 = detail(nr)
# mirror (user 2026-11-02): keep master half (SIDE -1 = -X, weaker ghosts), mirror across x=0 -> symmetric, fix once
SIDE = globals().get("ER_SIDE", -1)
if SIDE:
    me.vertices.foreach_set("co", co.ravel()); me.update()
    mm = ob.modifiers.new("mir", 'MIRROR'); mm.use_axis = (True, False, False); mm.use_bisect_axis = (True, False, False)
    mm.use_bisect_flip_axis = (SIDE < 0, False, False); mm.use_clip = True; mm.use_mirror_merge = True; mm.merge_threshold = 0.01
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=mm.name)
    me = ob.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=n).astype(float)
    print("mirrored, side", SIDE, "verts", n, "nonman/boundary", health(ob))
    co0 = co.copy()   # displacement stats below meaningless after mirror
    nr = normals(); det2 = detail(nr)
mv = np.linalg.norm(co - co0, axis=1); print("moved", int((mv > 0.02).sum()), "max", round(float(mv.max()), 2))
for name, (lo, hi) in FEAT.items():
    inb = np.all((co >= np.array(lo)) & (co <= np.array(hi)), axis=1); print(name, "detail max after", round(float(det2[inb].max()), 2))
