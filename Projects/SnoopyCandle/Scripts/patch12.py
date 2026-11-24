# Uniform collar rim: copy the back rim's rounding profile (user: smoothest part, x -7..7, y ~18) all the way round.
# Folded angle phi = atan2(y,|x|) (mirror). Side line r_side(phi,z) = R0 + S*(z - Z0) from body just below band.
# inset(z) = r_side - r measured at back (phi 70..90). Band verts Z0<z<top -> r = r_side - inset(z) (blend in over Z0..Z0+0.6).
# Low-pass outline (Fourier harmonics <= LPK, full circle) from Z0 up; below Z0 blended in from z 80.
# Top-face verts near edge radially remapped so top outline = r_side(top) - inset(top). Run on prerim state (restore_rim.py).
import numpy as np
o = bpy.data.objects["Remix"]; assert o.mode == 'OBJECT'
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co0 = co.copy()
ZT = co[:, 2].max(); Z0 = 84.5; Z1 = 83.5
x, y, z = co[:, 0], co[:, 1], co[:, 2]
r = np.hypot(x, y); phi = np.degrees(np.arctan2(y, np.abs(x)))
G = np.arange(-90, 90.01, 1.0)


def kavg(val, ph, sig=3.0):  # gaussian kernel average over phi (reflect at +-90)
    out = np.zeros_like(G); wt = np.zeros_like(G)
    for p in (ph, 180 - ph, -180 - ph):
        k = np.exp(-0.5 * ((G[:, None] - p[None]) / sig) ** 2); out += k @ val; wt += k.sum(1)
    return out / wt


def ring(zk):
    m = (np.abs(z - zk) < 0.2) & (r > 14); return kavg(r[m], phi[m])


TH = np.arange(-180, 180, 1.0); PF = np.where(np.abs(TH) <= 90, TH, np.where(TH > 90, 180 - TH, -180 - TH))


def lp(R):  # folded ring -> full circle -> keep Fourier harmonics <= LPK -> folded
    F = np.fft.rfft(np.interp(PF, G, R)); F[LPK + 1:] = 0; L = np.fft.irfft(F, 360); return np.interp(G, TH, L)


# smooth (low-pass) outline: below Z0 shift r by D(phi,z) = lp(ring)-ring, blended in from ZB
ZB = 80.0; LV = np.arange(ZB, Z0 + 1e-6, 0.5); DL = np.array([lp(ring(zk)) - ring(zk) for zk in LV])
bm0 = (z > ZB) & (z <= Z0) & (r > 14)
iz = np.clip((z[bm0] - ZB) / 0.5, 0, len(LV) - 1.001); i0 = iz.astype(int); f = iz - i0
D = (1 - f) * np.array([np.interp(phi[bm0], G, DL[k]) for k in range(len(LV))])[i0, np.arange(bm0.sum())]     + f * np.array([np.interp(phi[bm0], G, DL[k]) for k in range(len(LV))])[np.minimum(i0 + 1, len(LV) - 1), np.arange(bm0.sum())]
t0 = np.clip((z[bm0] - ZB) / (Z0 - ZB), 0, 1); b0 = t0 * t0 * (3 - 2 * t0)
rn0 = r[bm0] + b0 * D
R0, R1 = lp(ring(Z0)), lp(ring(Z1)); S = R0 - R1  # dr per mm z (low-passed)
rs = lambda ph, zz: np.interp(ph, G, R0) + np.interp(ph, G, S) * (zz - Z0)
R0r, R1r = ring(Z0), ring(Z1); Sr = R0r - R1r
rsr = lambda ph, zz: np.interp(ph, G, R0r) + np.interp(ph, G, Sr) * (zz - Z0)  # raw, for back inset
top = np.abs(z - ZT) < 1e-3
# back inset profile
back = (phi > 70) & (r > 14)
zg = np.arange(Z0, ZT + 1e-6, 0.05); ins = np.zeros_like(zg)
for i, zz in enumerate(zg[:-1]):
    m = back & (np.abs(z - zz) < 0.06) & ~top
    ins[i] = np.mean(rsr(phi[m], z[m]) - r[m]) if m.any() else np.nan
# top edge: per 2deg bin outermost top vert, back avg
def top_edge():
    m = top & (r > 13); b = np.floor(phi[m] / 2).astype(int); mx = {}
    for bi, rv in zip(b, r[m]): mx[bi] = max(mx.get(bi, 0), rv)
    ks = np.array(sorted(mx)); return ks * 2 + 1.0, np.array([mx[k] for k in ks])
tp, tr = top_edge()
tr_s = kavg(tr, tp, 2.0)
mb = tp > 70; ins[-1] = np.mean(rsr(tp[mb], ZT) - tr[mb])
ok = ~np.isnan(ins); ins = np.interp(zg, zg[ok], ins[ok]); ins[0] = 0
ins = np.maximum.accumulate(ins)
print("inset profile", [(round(a, 2), round(b, 2)) for a, b in zip(zg[::6], ins[::6])], "top", round(ins[-1], 2))
# band verts
bm = (z > Z0) & ~top & (r > 14)
tgt = rs(phi[bm], z[bm]) - np.interp(z[bm], zg, ins)
bl = 1.0  # continuity at Z0 comes from low-pass shift below
rn = r[bm] + bl * (tgt - r[bm])
co[bm, 0] *= rn / r[bm]; co[bm, 1] *= rn / r[bm]
co[bm0, 0] *= rn0 / r[bm0]; co[bm0, 1] *= rn0 / r[bm0]
# top verts: remap r in [rin, Rc] -> [rin, Rt]
Rc = np.interp(phi[top], G, tr_s); Rt = rs(phi[top], ZT) - ins[-1]; rin = np.maximum(np.minimum(Rc, Rt) - 3.0, 13.5)
rt = r[top]; mm = rt > rin
rn2 = rt.copy(); rn2[mm] = rin[mm] + (rt[mm] - rin[mm]) * (Rt[mm] - rin[mm]) / np.maximum(Rc[mm] - rin[mm], 0.1)
ti = np.nonzero(top)[0]; co[ti, 0] *= rn2 / rt; co[ti, 1] *= rn2 / rt
# light Laplacian on band to blend
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
w = ((z > Z0 - 1.5) & (r > 14)).astype(float) * np.clip((z - (Z0 - 1.5)) / 1.0, 0, 1)
act = np.nonzero(w > 0)[0]; e2 = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(LAP):
    s = np.zeros_like(co); np.add.at(s, e2[:, 0], co[e2[:, 1]]); np.add.at(s, e2[:, 1], co[e2[:, 0]])
    d = (0.5 * w[act])[:, None] * (s[act] / np.maximum(deg[act], 1)[:, None] - co[act]); d[top[act], 2] = 0; co[act] += d
me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1); print("moved", (mv > 0.01).sum(), "max", round(mv.max(), 2), "at", co[mv.argmax()].round(1))
