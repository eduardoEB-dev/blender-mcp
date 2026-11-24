# Run inside knight_orig_lower.py. Hand is fused to the skirt: loft the real skirt surface across the contact patch from both sides,
# everything outside that surface stays on the body, so the fist stays whole and the skirt is smooth there.
THA, THB, ZLO, ZHI = 154.0, 182.0, 28.0, 50.5
Vl = np.array([list(v.co) for v in L.data.vertices]); thl = np.degrees(np.arctan2(Vl[:, 1] - c[1], Vl[:, 0] - c[0])) % 360; rl = np.hypot(Vl[:, 0] - c[0], Vl[:, 1] - c[1])
Zg = np.arange(ZLO, ZHI + .01, .5)


def side(th0):
    out = []
    for z in Zg:
        m = (np.abs(thl - th0) < 2.5) & (np.abs(Vl[:, 2] - z) < .8)
        out.append(rl[m].max() if m.any() else np.nan)
    out = np.array(out); ok = ~np.isnan(out); out = np.interp(Zg, Zg[ok], out[ok])
    for _ in range(3):
        out[1:-1] = .25 * out[:-2] + .5 * out[1:-1] + .25 * out[2:]
    return out


TS = [THA - 14, THA - 7, THA, THB, THB + 7, THB + 14]; RS_ = np.array([side(t) for t in TS]); X0 = (THA + THB) / 2
# skirt bottom edge is about z 35, below it the slices read the underside: hold the hem radius there
k36 = int(np.argmin(np.abs(Zg - 36.5)))
for k in range(len(TS)):
    RS_[k, :k36] = RS_[k, k36:k36 + 3].max()
print('skirt r', RS_[:, ::8].round(1))
Tg = np.linspace(THA, THB, 57); bm = bmesh.new(); ROUTER = 48.0
PF = [np.polyfit(np.array(TS) - X0, RS_[:, k], 3) for k in range(len(Zg))]
Rfit = np.array([[np.polyval(PF[k], t - X0) + .03 for k in range(len(Zg))] for t in Tg])
for i_ in range(4):
    Rfit[:, 1:-1] = .25 * Rfit[:, :-2] + .5 * Rfit[:, 1:-1] + .25 * Rfit[:, 2:]
G = [[bm.verts.new((c[0] + rr * math.cos(math.radians(t)), c[1] + rr * math.sin(math.radians(t)), float(z))) for z, rr in zip(Zg, Rfit[i])] for i, t in enumerate(Tg)]
H_ = [[bm.verts.new((c[0] + ROUTER * math.cos(math.radians(t)), c[1] + ROUTER * math.sin(math.radians(t)), float(z))) for z in Zg] for t in Tg]
nt_, nz_ = len(Tg), len(Zg)
for i in range(nt_ - 1):
    for j in range(nz_ - 1):
        bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1])); bm.faces.new((H_[i][j], H_[i][j + 1], H_[i + 1][j + 1], H_[i + 1][j]))
    bm.faces.new((G[i][0], H_[i][0], H_[i + 1][0], G[i + 1][0])); bm.faces.new((G[i][-1], G[i + 1][-1], H_[i + 1][-1], H_[i][-1]))
for j in range(nz_ - 1):
    bm.faces.new((G[0][j], G[0][j + 1], H_[0][j + 1], H_[0][j])); bm.faces.new((G[-1][j], H_[-1][j], H_[-1][j + 1], G[-1][j + 1]))
Zn = mesh('Zn', bm); print('L trim', bo(L, 'DIFFERENCE', Zn)); keep_main(L); islands(L)
# bits of fist under the hem: sector below the skirt's bottom edge, clear of the leg seat
bm = bmesh.new(); Tq = np.linspace(THA + 2, THB, 41); RI, RO, Z0, Z1 = 24.0, 48.0, 28.0, 34.6
Q = [[bm.verts.new((c[0] + r_ * math.cos(math.radians(t)), c[1] + r_ * math.sin(math.radians(t)), z_)) for r_, z_ in ((RI, Z0), (RO, Z0), (RO, Z1), (RI, Z1))] for t in Tq]
for i in range(len(Tq) - 1):
    for j in range(4):
        k_ = (j + 1) % 4; bm.faces.new((Q[i][j], Q[i + 1][j], Q[i + 1][k_], Q[i][k_]))
bm.faces.new(Q[0][::-1]); bm.faces.new(Q[-1])
Sq = mesh('Sq', bm); print('L under hem', bo(L, 'DIFFERENCE', Sq)); keep_main(L); islands(L)
