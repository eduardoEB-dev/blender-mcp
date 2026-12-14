"""Stance comparison for OD 40 (Claude). Same clearance metric as c1_arch.py (Codex), two configs:
 A = body as source, axles at z=20 (C1 proposal: sockets relocated, body unmoved)
 B = body pitched nose-down + lowered so the ORIGINAL source wheel centres become the new axles at z=20
     (new tires concentric with the source wheel openings).
Gaps evaluated in the body frame (B = wheel centre at the source centre). Writes Data/b2_stance.json.
Usage: python -I b2_stance.py"""
import sys, pathlib, json, numpy as np
from scipy.ndimage import maximum_filter1d
P = pathlib.Path(__file__).resolve().parents[1]
sys.argv = [__file__, str(P)]
exec((P / 'Scripts/s01_measure.py').read_text().split('def r3')[0])
v, f, h = load(); assert h.startswith('ca763dc1206122f3')
base = json.load(open(P / 'Data/baseline_measurements.json'))['wheels']
src = {k: base[n]['center_xyz'] for k, n in [('FL', 'front_left'), ('FR', 'front_right'), ('RL', 'rear_left'), ('RR', 'rear_right')]}
tri = v[f]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-12)
p = tri.mean(axis=1); R = 20.0; HT = 38.2305
def gaps(s, yc, zc):
    x, u, z = p.T; x = x * s; u = u - yc; z = z - zc; r = np.hypot(u, z)
    m = (abs(x - HT) < 7) & (r > 18) & (r < 27) & (z > -14) & (n[:, 1] * u + n[:, 2] * z < -.45 * r)
    x = x[m]; r = r[m]; t = (np.degrees(np.arctan2(z[m], u[m])) + 80) % 360 - 80
    idx = np.floor(t + 80).astype(int); mx = np.zeros(360); np.maximum.at(mx, idx, x)
    lip = x >= maximum_filter1d(mx, 3)[idx] - 2
    ang = np.arange(14) * np.pi / 48; xx = 1 + 6 * np.sin(ang); drop = 5 * (1 - np.cos(ang))
    dr = r - R + np.interp(abs(x - HT), np.r_[xx, 7], np.r_[drop, drop[-1] + 7 - xx[-1]])
    out = {}
    for name, k in (('lip', lip), ('well', ~lip)):
        i = np.argmin(np.where(k, dr, np.inf)); out[name + '_min'] = [round(float(dr[i]), 2), round(float(t[i]), 1)]
    top = lip & (t > 45) & (t < 135)
    out['lip_top_gap(45-135deg)'] = round(float(np.median(dr[top])), 2) if top.any() else None
    return out
res = {"OD": 40, "metric": "c1_arch.py radial gap (mm), [gap, deg from +Y toward roof]; top = median lip gap 45-135 deg"}
for cfg in ('A', 'B'):
    res[cfg] = {}
    for k, (s, yc) in zip(['FL', 'FR', 'RL', 'RR'], [(1, -68.96), (-1, -68.96), (1, 60.96), (-1, 60.96)]):
        zc = 20.0 if cfg == 'A' else src[k][2]
        res[cfg][k] = gaps(s, yc, zc)
# body transform for B: source wheel centres (mean front/rear) -> z = 20
zf = (src['FL'][2] + src['FR'][2]) / 2; zr = (src['RL'][2] + src['RR'][2]) / 2; yf, yr = -68.96, 60.96
ang = np.arctan2(zf - zr, yr - yf)
def tf(pts):  # rotate about rear axle line then drop rear axle to 20
    y, z = pts[:, 1] - yr, pts[:, 2] - zr
    c, s_ = np.cos(ang), np.sin(ang)
    return np.column_stack([pts[:, 0], y * c - z * s_ + yr, y * s_ + z * c + 20.0])
vb = tf(v)
for cfg, vv in (('A', v), ('B', vb)):
    nonwheel = np.ones(len(vv), bool)
    for yc in (-68.96, 60.96): nonwheel &= ~((abs(vv[:, 1] - yc) < 24) & (abs(vv[:, 0]) > 27))
    b = vv[nonwheel]
    res[cfg]['body'] = {"pitch_deg_vs_source": 0.0 if cfg == 'A' else round(float(np.degrees(ang)), 3),
                        "ground_clearance_min_z": round(float(b[:, 2].min()), 2),
                        "sill_edge_z_at_y0_x40": round(float(vv[(abs(vv[:, 1]) < 1) & (abs(vv[:, 0] - 40) < 1.5), 2].min()), 2),
                        "dims_LxWxH": [round(float(np.ptp(vv[:, 1])), 2), round(float(np.ptp(vv[:, 0])), 2), round(float(vv[:, 2].max() - 0), 2)],
                        "front_bumper_low_z": round(float(vv[vv[:, 1] < -110, 2].min()), 2), "rear_low_z(y>100)": round(float(vv[vv[:, 1] > 100, 2].min()), 2)}
(P / 'Data/b2_stance.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
