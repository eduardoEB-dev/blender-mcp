import json, numpy as np, os, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy import ndimage
W = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
D = json.load(open(os.path.join(W, 'sections.json')))
S3 = np.array(D['S'])            # (e1, e2, n) mm
CONE_DR, CONE_MAXDV, DRAFT, VFLOOR = 1.5, 1.5, 2.0, -4.0
report = {}

def chain(segs):
    """approximate outline points (unordered) as array"""
    return np.array([p for s in segs for p in s])

def valley_points(name):
    if name == 'sagittal': u, o = S3[:, 0], S3[:, 1]
    else: u, o = S3[:, 1], S3[:, 0]
    res = []
    for side in (-1, 1):
        m = (np.sign(u) == side)
        k = np.argmin(np.abs(o[m]) - 0)       # nearest to this plane
        idx = np.where(m)[0][k]
        res.append(np.array([u[idx], S3[idx, 2]]))
    return res

def wall_dir(P, Sp, side):
    # outline points 0.6-1.2 mm away from S: body side (|u| larger, v near), tail side (v larger)
    d = np.linalg.norm(P - Sp, axis=1); ring = P[(d > 0.6) & (d < 1.2)]
    radial = np.array([side, 0.0])
    tb = ring[np.argmax((ring - Sp) @ radial - 0.3 * (ring - Sp)[:, 1])] - Sp   # outward along body
    tt = ring[np.argmax((ring - Sp)[:, 1] - 0.3 * ((ring - Sp) @ radial))] - Sp  # up the ball
    tb /= np.linalg.norm(tb); tt /= np.linalg.norm(tt)
    opening = np.degrees(np.arccos(np.clip(tb @ tt, -1, 1)))            # air angle
    w = -(tb + tt); w /= np.linalg.norm(w)                                # bisector into material
    raw = w.copy()
    # clamp: never undercut (radial component <= 0 => inward), at least 5 deg downward
    if w @ radial > 0: w = np.array([0.0, -1.0])
    if w[1] > -np.sin(np.radians(5)): w = np.array([w[0], -np.sin(np.radians(5))]); w /= np.linalg.norm(w)
    ang = lambda a, b: np.degrees(np.arccos(np.clip(a @ b, -1, 1)))
    return w, dict(valley_opening_deg=round(opening, 0), body_edge_deg=round(ang(tb, w), 0),
                   tail_edge_deg=round(ang(tt, w), 0), clamped=bool(np.linalg.norm(w - raw) > 1e-6))

def profile(Sp, w, side):
    pts = [Sp]
    # cone until radial reduction CONE_DR or drop CONE_MAXDV
    t_r = CONE_DR / max(abs(w[0]), 1e-6); t_v = CONE_MAXDV / max(-w[1], 1e-6); t = min(t_r, t_v)
    C = Sp + w * t; pts.append(C)
    dr = np.tan(np.radians(DRAFT)) * (C[1] - VFLOOR)
    pts.append(np.array([C[0] - side * dr, VFLOOR]))
    return np.array(pts)

def burn(mask, poly, us0, vs0, h, width=1):
    for a, b in zip(poly[:-1], poly[1:]):
        n = int(np.linalg.norm(b - a) / (h / 3)) + 2
        for t in np.linspace(0, 1, n):
            p = a + (b - a) * t; iu = int(round((p[0] - us0) / h)); iv = int(round((p[1] - vs0) / h))
            mask[max(iv - width, 0):iv + width + 1, max(iu - width, 0):iu + width + 1] = False

for name in ('sagittal', 'transverse'):
    M = np.load(os.path.join(W, f'mask_{name}.npy'))
    us0, h, nu = D[name]['us']; vs0, _, nv = D[name]['vs']
    P = chain(D[name]['segs'])
    SL, SR = valley_points(name)
    wl, il = wall_dir(P, SL, -1); wr, ir = wall_dir(P, SR, 1)
    pl, pr = profile(SL, wl, -1), profile(SR, wr, 1)
    iface = np.vstack([pl, pr[::-1]])
    # check interface stays in material (except at S)
    def inmat(p):
        iu = int(round((p[0] - us0) / h)); iv = int(round((p[1] - vs0) / h)); return M[iv, iu]
    samp = [a + (b - a) * t for a, b in zip(iface[:-1], iface[1:]) for t in np.linspace(0.05, 0.95, 20)]
    out = sum(not inmat(p) for p in samp[3:-3])
    # labels
    Mb = M.copy(); burn(Mb, iface, us0, vs0, h)
    lab, nl = ndimage.label(Mb)
    tail_id = lab[int((8 - vs0) / h), int((0 - us0) / h)]
    U, Vv = np.meshgrid(us0 + np.arange(nu) * h, vs0 + np.arange(nv) * h)
    tail = (lab == tail_id)
    # fill burned barrier pixels back by nearest label
    barrier = M & ~Mb
    chord = np.interp(U, [SL[0], SR[0]], [SL[1], SR[1]])
    inside_walls = (U > min(pl[:, 0].min(), SL[0])) & (U < max(pr[:, 0].max(), SR[0]))
    plug = tail & (Vv < chord)
    body = M & ~tail
    img = np.ones((nv, nu, 3))
    img[body] = (0.72, 0.72, 0.74); img[tail & ~plug] = (0.45, 0.62, 0.9); img[plug] = (1.0, 0.6, 0.2)
    img[barrier] = (0.15, 0.15, 0.15)
    fig, ax = plt.subplots(figsize=(10, 9.5), dpi=130)
    ax.imshow(img, origin='lower', extent=[us0, us0 + nu * h, vs0, vs0 + nv * h], interpolation='nearest')
    for s in D[name]['segs']:
        s = np.array(s); ax.plot(s[:, 0], s[:, 1], color='k', lw=0.8)
    ax.plot(iface[:, 0], iface[:, 1], color='#b00020', lw=2.2, label='hidden joint interface (shared by tail plug + body socket)')
    ax.axhline(D['m4d_plane_v'], color='#7a00a0', lw=1.2, ls='--', label='rejected M4d flat cut (+0.4 mm)')
    ax.add_patch(Rectangle((-2, VFLOOR - 3), 4, 3, fill=False, ls=':', lw=1.4, ec='#b00020'))
    ax.text(2.3, VFLOOR - 2.2, 'later: hidden alignment peg Ø4 × 3 mm\n(after exterior approved)', fontsize=8, color='#b00020')
    for Sp in (SL, SR):
        ax.plot(*Sp, 'o', ms=9, mfc='none', mec='red', mew=2)
    ax.annotate('only visible line after assembly:\nvalley floor of the original crease\n(under the ball overhang)', xy=SR, xytext=(SR[0] + 1.2, SR[1] + 4.5),
                arrowprops=dict(arrowstyle='->', color='red'), fontsize=9, color='red')
    ax.annotate('', xy=(SR[0] + 2.8, VFLOOR), xytext=(SR[0] + 2.8, SR[1]), arrowprops=dict(arrowstyle='<->', color='k'))
    ax.text(SR[0] + 3.0, (SR[1] + VFLOOR) / 2, f'insertion\n{SR[1] - VFLOOR:.1f} mm', fontsize=9)
    ax.annotate('', xy=(SL[0] - 2.8, VFLOOR), xytext=(SL[0] - 2.8, SL[1]), arrowprops=dict(arrowstyle='<->', color='k'))
    ax.text(SL[0] - 5.6, (SL[1] + VFLOOR) / 2, f'insertion\n{SL[1] - VFLOOR:.1f} mm', fontsize=9)
    ax.text(-13.5, 12.8, 'blue = tail exterior (original, unchanged)\norange = body material removed → becomes tail plug\ngrey = body (original, unchanged outside the socket)\nblack line = original exterior surface\nreconstructed exterior: none', fontsize=8.5,
            va='top', bbox=dict(fc='white', ec='0.6'))
    axis_lbl = 'tail axis e1 (up/down in body midplane)' if name == 'sagittal' else 'tail axis e2 (left/right)'
    ax.set_xlabel(f'mm across tail ({axis_lbl})'); ax.set_ylabel('mm along tail axis n (0 = Tripo seam plane; + toward tail)')
    ax.set_title(f'Tail joint proposal — {name} section through the ORIGINAL teddy (TeddyFull_orig 3ed3b721)')
    ax.legend(loc='lower right', fontsize=8); ax.set_aspect('equal'); ax.set_xlim(-14, 14); ax.set_ylim(-9, 13)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, f'40_section_{name}.png')); plt.close(fig)
    report[name] = dict(left=il | dict(S=SL.round(2).tolist()), right=ir | dict(S=SR.round(2).tolist()),
                        interface_samples_outside_material=int(out),
                        plug_area_mm2=round(float(plug.sum() * h * h), 1))
json.dump(report, open(os.path.join(OUT, 'section_report.json'), 'w'), indent=1)
print(json.dumps(report, indent=1))
