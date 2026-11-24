# Rounded bevel on candle-recess rim of hat: boolean-subtract a revolved fillet ring whose profile follows
# the rim top height per angle. usage: python rim_fillet_cut.py Lw Lt  (wall drop, top run, mm)
import sys, numpy as np
sys.path.insert(0, sys.argv[3]); import manifold3d as m3
Lw, Lt = float(sys.argv[1]), float(sys.argv[2])
c = np.array([234.296, 2.686]); R0 = 53.0237
D = np.load('hat_orig.npz'); V, F = D['V'], D['F']
d = V[:, :2] - c; r = np.hypot(*d.T); a = np.arctan2(d[:, 1], d[:, 0])
AB, RB = 720, 0.25; NRB = int((Lt + 2) / RB)
sel = (V[:, 2] > 300) & (r > R0 - 0.1) & (r < R0 + Lt + 2)
ai = ((a[sel] + np.pi) / (2 * np.pi) * AB).astype(int) % AB
ri = np.clip(((r[sel] - R0) / RB).astype(int), 0, NRB - 1)
Z = np.full((AB, NRB), -np.inf); np.maximum.at(Z, (ai, ri), V[sel, 2]); Z[np.isinf(Z)] = np.nan
x = np.arange(AB); print("cols", (~np.isnan(Z)).sum(0))
for j in range(NRB):
    ok = ~np.isnan(Z[:, j]); Z[:, j] = np.interp(x, x[ok], Z[ok, j], period=AB)
# upper envelope over +-2 deg, then smooth +-2 deg
E = np.max([np.roll(Z, k, 0) for k in range(-4, 5)], 0)
E = np.mean([np.roll(E, k, 0) for k in range(-4, 5)], 0)
H = E[:, 0]; Ht = E[:, min(int(Lt / RB), NRB - 1)] + 0.2
print('H range', H.min().round(2), H.max().round(2), 'Htan', Ht.min().round(2), Ht.max().round(2))
NS = 20; t = np.linspace(0, 1, NS)
th = (x + 0.5) / AB * 2 * np.pi - np.pi
rings = []
for k in range(AB):
    P1 = np.array([R0 - 0.25, H[k] - Lw]); C = np.array([R0, H[k]]); P2 = np.array([R0 + Lt, Ht[k]])
    arc = ((1 - t) ** 2)[:, None] * P1 + (2 * t * (1 - t))[:, None] * C + (t ** 2)[:, None] * P2
    prof = np.vstack([[R0 - 3, H[k] - Lw - 1], arc, [R0 + Lt, H[k] + 8], [R0 - 3, H[k] + 8]])
    rings.append(np.c_[c[0] + prof[:, 0] * np.cos(th[k]), c[1] + prof[:, 0] * np.sin(th[k]), prof[:, 1]])
CV = np.vstack(rings); m = len(prof); CF = []
for k in range(AB):
    k2 = (k + 1) % AB
    for i in range(m):
        i2 = (i + 1) % m
        a0, a1, b0, b1 = k * m + i, k * m + i2, k2 * m + i, k2 * m + i2
        CF += [[a0, b0, b1], [a0, b1, a1]]
CF = np.array(CF)
man = lambda V_, F_: m3.Manifold(m3.Mesh(np.asarray(V_, np.float32), np.asarray(F_, np.uint32)))
cut = man(CV, CF)
if cut.volume() <= 0 or cut.status() != m3.Error.NoError:
    cut = man(CV, CF[:, ::-1])
print('cutter', cut.status(), round(cut.volume(), 1))
hat = man(V, F); print('hat', hat.status(), round(hat.volume(), 1))
out = hat - cut; mo = out.to_mesh()
print('out', out.status(), round(out.volume(), 1), 'removed', round(hat.volume() - out.volume(), 1), 'genus', out.genus(), 'parts', len(out.decompose()))
np.savez('hat_fillet.npz', V=np.asarray(mo.vert_properties[:, :3], np.float64), F=np.asarray(mo.tri_verts))
np.savez('cutter.npz', V=CV, F=CF)
