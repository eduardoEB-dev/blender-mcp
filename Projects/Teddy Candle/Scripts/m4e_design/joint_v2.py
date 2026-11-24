# M4e v2 tail joint: land + relief design, checks over 24 half-sections, figures. Read-only on model data (JSON exports).
import json, os, sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy import ndimage
W = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
PR = json.load(open(os.path.join(W, 'profiles.json'))); SEC = json.load(open(os.path.join(W, 'sections.json')))
LAND, CONE_DR, CONE_MAXDV, DRAFT, VFLOOR = 0.5, 1.5, 1.5, 2.0, -4.0
CL = dict(land=0.0, cone=0.10, wall=0.15, floor=0.30)
FLAT_DEG, FLAT_IN = 180, 1.0           # keyed flat on upper side (-e1), wall moved 1.0 mm inward there

def pts(segs): return np.array([p for s in segs for p in s])

def fold(P, S):
    d = np.linalg.norm(P - S, axis=1); ring = P[(d > 0.6) & (d < 1.2)]
    tb = ring[np.argmax((ring - S)[:, 0] - 0.3 * (ring - S)[:, 1])] - S
    tt = ring[np.argmax((ring - S)[:, 1] - 0.3 * (ring - S)[:, 0])] - S
    tb /= np.linalg.norm(tb); tt /= np.linalg.norm(tt)
    w = -(tb + tt); w /= np.linalg.norm(w)
    if w[0] > 0: w = np.array([0.0, -1.0])
    if w[1] > -np.sin(np.radians(5)): w = np.array([w[0], -np.sin(np.radians(5))]); w /= np.linalg.norm(w)
    ang = lambda a, b: float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))
    return w, tb, tt, ang(tb, w), ang(tt, w)

def plug_profile(S, w, flat_shift=0.0):
    """tail plug surface in (r,h): seam -> land -> cone -> wall -> floor (to axis)."""
    A = S + w * LAND
    t = min(CONE_DR / max(abs(w[0]), 1e-6), CONE_MAXDV / max(-w[1], 1e-6)); C = S + w * max(t, LAND + 0.05)
    rw_top = C[0] - flat_shift; rw_bot = rw_top - np.tan(np.radians(DRAFT)) * (C[1] - VFLOOR)
    prof = [S, A, C, np.array([rw_top, C[1]]), np.array([rw_bot, VFLOOR]), np.array([0.0, VFLOOR])]
    zones = ['land', 'cone', 'flatstep', 'wall', 'floor']
    return np.array(prof), zones

def offset(prof, zones):
    """socket surface = plug surface offset away from the tail (outward/down) per zone clearance."""
    out = []
    for (a, b), z in zip(zip(prof[:-1], prof[1:]), zones):
        c = CL['wall'] if z == 'flatstep' else CL[z]
        t = b - a; L = np.linalg.norm(t)
        if L < 1e-9: continue
        nrm = np.array([t[1], -t[0]]) / L                  # right-hand normal: for this walk it points into the body
        if nrm @ np.array([1.0, -1.0]) < 0: nrm = -nrm
        out.append((a + nrm * c, b + nrm * c))
    return out

rows = []; glue = 0.0; bond = 0.0; dth = np.radians(15)
for H in PR['halves']:
    P = pts(H['segs']); P = P[P[:, 0] > -0.5]; S = np.array(H['S'])
    w, tb, tt, eb, et = fold(P, S)
    fs = FLAT_IN if abs(((H['deg'] - FLAT_DEG + 180) % 360) - 180) <= 30 else 0.0
    prof, zones = plug_profile(S, w, fs)
    sock = offset(prof, zones)
    # body outline (exterior, not ball) and ball outline
    ball = P[(P[:, 1] > S[1] + 0.05) & (P[:, 0] < S[0] + 1.2)]
    body = P[~((P[:, 1] > S[1] + 0.05) & (P[:, 0] < S[0] + 1.2))]
    # sample socket surface beyond 0.6 mm from seam
    smp = np.array([a + (b - a) * t for a, b in sock for t in np.linspace(0, 1, 30)])
    smp = smp[np.linalg.norm(smp - S, axis=1) > 0.6]
    body_wall = float(np.min(np.linalg.norm(smp[:, None] - body[None], axis=2))) if len(body) else np.nan
    plg = np.array([a + (b - a) * t for a, b in zip(prof[:-2], prof[1:-1]) for t in np.linspace(0, 1, 30)])
    plg = plg[np.linalg.norm(plg - S, axis=1) > 0.3]
    tail_lip = float(np.min(np.linalg.norm(plg[:, None] - ball[None], axis=2))) if len(ball) else np.nan
    overhang = float(ball[:, 0].max() - S[0]) if len(ball) else np.nan
    # glue volume (Pappus): gap area between plug and socket ~ sum(len*clearance), centroid radius
    for (a, b), z in zip(zip(prof[:-1], prof[1:]), zones):
        c = CL['wall'] if z == 'flatstep' else CL[z]; L = np.linalg.norm(b - a); rbar = (a[0] + b[0]) / 2
        glue += L * c * rbar * dth; bond += L * rbar * dth
    seat_proud = 0.1 / max(np.sin(np.arccos(abs(w @ np.array([0, -1.0])))), 0.2)   # axial stand-off from 0.1 mm land error
    rows.append(dict(deg=H['deg'], seam_r=round(S[0], 2), seam_h=round(S[1], 2), overhang_mm=round(overhang, 2),
                     edge_body_deg=round(eb), edge_tail_deg=round(et), insertion_mm=round(S[1] - VFLOOR, 2),
                     body_wall_min_mm=round(body_wall, 2), tail_lip_min_mm=round(tail_lip, 2),
                     proud_if_land_0p1_oversize_mm=round(float(seat_proud), 2), flat=bool(fs)))
summ = dict(edge_min_deg=min(min(r['edge_body_deg'], r['edge_tail_deg']) for r in rows),
            overhang_min_mm=min(r['overhang_mm'] for r in rows), body_wall_min_mm=min(r['body_wall_min_mm'] for r in rows),
            tail_lip_min_mm=min(r['tail_lip_min_mm'] for r in rows), insertion_range_mm=[min(r['insertion_mm'] for r in rows), max(r['insertion_mm'] for r in rows)],
            glue_volume_mm3=round(glue, 1), bond_area_mm2=round(bond, 1),
            proud_max_mm=max(r['proud_if_land_0p1_oversize_mm'] for r in rows), floor_gap_mm=CL['floor'])
json.dump(dict(rows=rows, summary=summ, clearances=CL, land=LAND), open(os.path.join(OUT, 'joint_v2_checks.json'), 'w'), indent=1)
print(json.dumps(summ, indent=1))
for r in rows: print(r)

# ---------- section figures (sagittal = deg 0/180, transverse = 90/270)
def half(deg): return next(H for H in PR['halves'] if H['deg'] == deg)
for name, (dp, dn) in (('sagittal', (0, 180)), ('transverse', (90, 270))):
    M = np.load(os.path.join(W, f'mask_{name}.npy')); us0, h, nu = SEC[name]['us']; vs0, _, nv = SEC[name]['vs']
    fig = plt.figure(figsize=(15, 9), dpi=120); ax = fig.add_axes([0.04, 0.07, 0.56, 0.86]); axz = fig.add_axes([0.64, 0.40, 0.34, 0.53])
    profs = {}
    for deg, sgn in ((dp, 1), (dn, -1)):
        H = half(deg); P = pts(H['segs']); P = P[P[:, 0] > -0.5]; S = np.array(H['S'])
        w, *_ = fold(P, S); fs = FLAT_IN if abs(((deg - FLAT_DEG + 180) % 360) - 180) <= 30 else 0.0
        prof, zones = plug_profile(S, w, fs); sock = offset(prof, zones)
        profs[sgn] = (prof * [sgn, 1], [(a * [sgn, 1], b * [sgn, 1]) for a, b in sock], S * [sgn, 1], zones, fs)
    plug = np.vstack([profs[-1][0][:-1], profs[1][0][:-1][::-1]])
    # raster colouring: barrier = plug line
    Mb = M.copy()
    for a, b in zip(plug[:-1], plug[1:]):
        for t in np.linspace(0, 1, int(np.linalg.norm(b - a) / 0.03) + 2):
            p = a + (b - a) * t; iu = int(round((p[0] - us0) / h)); iv = int(round((p[1] - vs0) / h)); Mb[iv, iu] = False
    lab, _ = ndimage.label(Mb); tail = lab == lab[int((8 - vs0) / h), int((0 - us0) / h)]
    U, Vv = np.meshgrid(us0 + np.arange(nu) * h, vs0 + np.arange(nv) * h)
    chord = np.interp(U, [plug[0][0], plug[-1][0]], [plug[0][1], plug[-1][1]])
    img = np.ones((nv, nu, 3)); body = M & ~tail
    img[body] = (0.74, 0.74, 0.76); img[tail] = (0.80, 0.62, 0.42); img[tail & (Vv < chord)] = (0.62, 0.42, 0.24); img[M & ~Mb] = (0.80, 0.62, 0.42)
    ax.imshow(img, origin='lower', extent=[us0, us0 + nu * h, vs0, vs0 + nv * h], interpolation='nearest')
    for s in SEC[name]['segs']: s = np.array(s); ax.plot(s[:, 0], s[:, 1], 'k', lw=0.7)
    ax.plot(plug[:, 0], plug[:, 1], color='#5a2d0c', lw=1.6, label='tail plug surface')
    for sgn in (-1, 1):
        for a, b in profs[sgn][1]: ax.plot([a[0], b[0]], [a[1], b[1]], color='#0050b0', lw=1.2)
        ax.plot(*profs[sgn][2], 'o', ms=8, mfc='none', mec='red', mew=2)
    ax.plot([], [], color='#0050b0', lw=1.2, label='body socket surface (offset by clearance)')
    ax.plot([], [], 'o', mfc='none', mec='red', label='visible seam (crease floor)')
    ax.add_patch(Rectangle((-14, VFLOOR - 0.3), 0.01, 0.01, alpha=0))
    S1 = profs[1][2]; ax.annotate('', xy=(S1[0] + 2.6, VFLOOR), xytext=(S1[0] + 2.6, S1[1]), arrowprops=dict(arrowstyle='<->'))
    ax.text(S1[0] + 2.8, (S1[1] + VFLOOR) / 2, f'insertion {S1[1] - VFLOOR:.1f} mm', fontsize=9)
    if any(profs[s][4] for s in (-1, 1)):
        sF = -1 if profs[-1][4] else 1; x = profs[sF][0][3][0]
        ax.annotate('keyed flat\n(rotation lock)', xy=(x, -2.4), xytext=(x - 4.5 * sF * -1 if sF > 0 else x - 1, -6.6),
                    arrowprops=dict(arrowstyle='->'), fontsize=9)
    ax.text(-13.6, 12.6, 'tan = tail (separate colour) · dark tan = tail plug\ngrey = body (original exterior unchanged)\nblack = original exterior surface\nno flat body cap · no ring · no ledge', fontsize=9, va='top', bbox=dict(fc='white', ec='0.6'))
    ax.set_xlim(-14, 14); ax.set_ylim(-8, 13); ax.set_aspect('equal'); ax.legend(loc='lower left', fontsize=8)
    ax.set_xlabel('mm across tail'); ax.set_ylabel('mm along insertion axis'); ax.set_title(f'{name} section — tail + body, proposed concealed joint (true scale)')
    ax.add_patch(Rectangle((S1[0] - 1.6, S1[1] - 2.2), 3.2, 3.4, fill=False, ec='m', lw=1.2, ls='--'))
    # zoom inset at right seam: true geometry, 10x
    prof, sock, S, zones, fs = profs[1]
    P = pts(SEC[name]['segs'])
    win = (np.abs(P[:, 0] - S[0]) < 1.6) & (P[:, 1] > S[1] - 2.2) & (P[:, 1] < S[1] + 1.2)
    axz.plot(P[win, 0], P[win, 1], 'k.', ms=1.5)
    for s in SEC[name]['segs']:
        s = np.array(s)
        if (np.abs(s[:, 0] - S[0]) < 1.8).all() and (s[:, 1] > S[1] - 2.5).all() and (s[:, 1] < S[1] + 1.5).all(): axz.plot(s[:, 0], s[:, 1], 'k', lw=1)
    axz.plot(prof[:4, 0], prof[:4, 1], color='#5a2d0c', lw=2.5, label='tail plug (land, cone, wall)')
    for (a, b), z in zip(sock, zones):
        axz.plot([a[0], b[0]], [a[1], b[1]], color='#0050b0', lw=2.0)
    axz.plot(*S, 'o', ms=10, mfc='none', mec='red', mew=2)
    A = prof[1]; axz.annotate(f'LAND {LAND} mm: 0 clearance\n(seats + closes the seam)', xy=(S + A) / 2, xytext=(S[0] + 0.3, S[1] + 0.9), arrowprops=dict(arrowstyle='->'), fontsize=8)
    Cm = (prof[1] + prof[2]) / 2; axz.annotate(f'cone relief {CL["cone"]} mm', xy=Cm, xytext=(Cm[0] + 0.5, Cm[1] - 0.25), arrowprops=dict(arrowstyle='->'), fontsize=8)
    Wm = (prof[3] + prof[4]) / 2; axz.annotate(f'wall clearance {CL["wall"]} mm\n(glue)', xy=(prof[3][0], prof[3][1] - 0.4), xytext=(prof[3][0] + 0.7, prof[3][1] - 1.0), arrowprops=dict(arrowstyle='->'), fontsize=8)
    ov = P[(P[:, 1] > S[1] + 0.05) & (P[:, 0] < S[0] + 1.2) & (P[:, 1] < S[1] + 1.2)]
    if len(ov):
        pmax = ov[np.argmax(ov[:, 0])]; axz.annotate('', xy=(pmax[0], S[1] + 0.95), xytext=(S[0], S[1] + 0.95), arrowprops=dict(arrowstyle='<->', color='g'))
        axz.text(S[0] - 0.1, S[1] + 1.05, f'ball overhang {pmax[0] - S[0]:.2f} mm', color='g', fontsize=8)
    axz.set_xlim(S[0] - 1.6, S[0] + 1.6); axz.set_ylim(S[1] - 2.2, S[1] + 1.2); axz.set_aspect('equal')
    axz.set_title('seam detail (true geometry, ~10x)', fontsize=10); axz.grid(alpha=0.3)
    fig.text(0.64, 0.33, f"floor glue gap {CL['floor']} mm  (> worst land stand-off {summ['proud_max_mm']} mm → floor never bottoms first)\n"
             f"glue space ≈ {summ['glue_volume_mm3']} mm³ · bond area ≈ {summ['bond_area_mm2']} mm²\n"
             f"min body wall around socket {summ['body_wall_min_mm']} mm · min tail lip {summ['tail_lip_min_mm']} mm\n"
             f"edge angles ≥ {summ['edge_min_deg']}° · overhang ≥ {summ['overhang_min_mm']} mm (24 sections)", fontsize=9, va='top')
    fig.savefig(os.path.join(OUT, f'52_section_{name}_v2.png')); plt.close(fig)

# ---------- plan section at mid-plug depth
fig, axs = plt.subplots(1, 2, figsize=(15, 7.5), dpi=120)
seam = np.array(PR['seam']); th = seam[:, 0]
for ax, hk in zip(axs, ('-1.0', '-2.5')):
    for s in PR['plan'][hk]: s = np.array(s); ax.plot(s[:, 0], s[:, 1], 'k', lw=0.8)
    hh = float(hk)
    # plug/socket radius at this depth per angle (from half-sections, interpolated)
    degs = np.array([H['deg'] for H in PR['halves']]); rp = []; rsk = []
    for H in PR['halves']:
        P = pts(H['segs']); P = P[P[:, 0] > -0.5]; S = np.array(H['S']); w, *_ = fold(P, S)
        prof, zones = plug_profile(S, w, 0.0)
        seg = [(a, b, z) for (a, b), z in zip(zip(prof[:-1], prof[1:]), zones) if min(a[1], b[1]) <= hh <= max(a[1], b[1]) and abs(a[1] - b[1]) > 1e-6]
        a, b, z = seg[0]; t = (hh - a[1]) / (b[1] - a[1]); r = a[0] + t * (b[0] - a[0]); rp.append(r); rsk.append(r + CL['wall' if z in ('wall', 'flatstep') else z])
    ang = np.radians(np.r_[degs, 360]); rp = np.r_[rp, rp[0]]; rsk = np.r_[rsk, rsk[0]]
    A2 = np.linspace(0, 2 * np.pi, 361); rpi = np.interp(A2, ang, rp); rski = np.interp(A2, ang, rsk)
    xf = -rpi[180] + FLAT_IN                       # D-flat chord on the -e1 side
    px, py = rpi * np.cos(A2), rpi * np.sin(A2); sx, sy = rski * np.cos(A2), rski * np.sin(A2)
    px = np.maximum(px, xf); sx = np.maximum(sx, xf - CL['wall'])
    ax.fill(sx, sy, color=(0.0, 0.31, 0.69, 0.25), label=f'socket (body) at {hh} mm, +clearance')
    ax.fill(px, py, color=(0.62, 0.42, 0.24, 0.9), label='tail plug (D-flat key)')
    ax.plot(seam[:, 1] * np.cos(th), seam[:, 1] * np.sin(th), 'r--', lw=1, label='visible seam (projected)')
    ax.set_aspect('equal'); ax.set_xlim(-14, 14); ax.set_ylim(-14, 14); ax.grid(alpha=0.3)
    ax.set_title(f'plan section {hh} mm below Tripo seam plane (looking along insertion axis)'); ax.set_xlabel('e1 mm (− = up the back)'); ax.set_ylabel('e2 mm')
    ax.legend(loc='lower right', fontsize=8)
axs[1].annotate('keyed flat (D-chord)', xy=(-3.4, 1.5), xytext=(-11, 6), arrowprops=dict(arrowstyle='->'), fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(OUT, '53_plan_sections_v2.png')); plt.close(fig)
