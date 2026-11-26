import numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = dict(np.load('loc.npz'))
def section(V, T, p0, n, c, half):
    P = V[T]; d = (P - p0) @ n
    m = (d.min(1) < 0) & (d.max(1) > 0)
    c3 = P[m].mean(1); m2 = np.nonzero(m)[0][np.linalg.norm(c3 - c, axis=1) < half * 1.8]
    segs = []
    for i in m2:
        p = P[i]; dd = d[i]; pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (dd[a] < 0) != (dd[b] < 0): t = dd[a] / (dd[a] - dd[b]); pts.append(p[a] + (p[b] - p[a]) * t)
        if len(pts) == 2: segs.append(pts)
    return np.array(segs)
STY = {'ear': ('k', 2.2, 'ear (V5_PlushEarR seated)'), 'cutter': ('tab:green', 1.2, 'cutter _TMP_CUT_EarR_v1'), 'sealed': ('tab:blue', 1.0, 'sealed head (preview)'),
       'orig': ('tab:orange', 1.2, 'original socket (EarLSealed head)'), 'R1G': ('tab:red', 0.9, 'rejected recut R1G'), 'brim': ('tab:purple', 1.0, 'V5_Brim'), 'hatRest': ('tab:brown', 1.0, 'V5_HatRest')}
def plot(fn, title, p0, n, ax1, half, peak=None, notes=(), keys=None, ls=None):
    n = np.array(n, float); n /= np.linalg.norm(n); ax1 = np.array(ax1, float); ax1 -= n * ax1.dot(n); ax1 /= np.linalg.norm(ax1); ax2 = np.cross(n, ax1)
    p0 = np.array(p0, float); fig, ax = plt.subplots(figsize=(9, 9))
    for k in (keys or STY):
        if k + '_V' not in D: continue
        S = section(D[k + '_V'], D[k + '_T'], p0, n, p0, half)
        if not len(S): continue
        u = (S - p0) @ ax1; v = (S - p0) @ ax2; col, lw, lab = STY[k]
        for j in range(len(S)): ax.plot(u[j], v[j], color=col, lw=lw, ls=(ls or {}).get(k, '-'), label=lab if j == 0 else None, solid_capstyle='round')
    if peak is not None:
        pk = np.array(peak); ax.plot([(pk - p0) @ ax1], [(pk - p0) @ ax2], 'x', color='m', ms=14, mew=3, label='peak')
    for (pt, txt) in notes:
        pt = np.array(pt); ax.annotate(txt, ((pt - p0) @ ax1, (pt - p0) @ ax2), fontsize=9, color='m')
    ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_aspect('equal'); ax.grid(alpha=.3)
    ax.set_title(title, fontsize=10); ax.legend(fontsize=8, loc='lower left'); ax.set_xlabel('u (mm) along %s' % np.round(ax1, 3)); ax.set_ylabel('v (mm) along %s' % np.round(ax2, 3))
    fig.tight_layout(); fig.savefig(fn, dpi=110); plt.close(fig)
if __name__ == '__main__':
    exec(open(sys.argv[1]).read())
