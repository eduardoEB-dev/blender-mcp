import numpy as np, dlib, json
from mathutils import Vector
NS = dlib.NS
res = NS.setdefault('caps', {})

def order_loops(E):
    """E: (k,2) boundary edges -> list of vertex loops (greedy walk)."""
    from collections import defaultdict
    adj = defaultdict(list)
    for a, b in E: adj[a].append(b); adj[b].append(a)
    used = set(); loops = []
    for a, b in E:
        if (min(a,b),max(a,b)) in used: continue
        loop = [a, b]; used.add((min(a,b),max(a,b))); cur, prev = b, a
        while True:
            nxt = None
            for c in adj[cur]:
                if (min(cur,c),max(cur,c)) not in used: nxt = c; break
            if nxt is None: break
            used.add((min(cur,nxt),max(cur,nxt))); prev, cur = cur, nxt
            if cur == loop[0]: break
            loop.append(cur)
        loops.append(loop)
    return loops

def jag(P, win=15):
    """perimeter vs moving-avg smoothed perimeter; max lateral deviation."""
    n = len(P)
    if n < 3*win: win = max(1, n//6)
    idx = (np.arange(n)[:,None] + np.arange(-win, win+1)[None,:]) % n
    S = P[idx].mean(1)
    L = np.linalg.norm(np.roll(P,-1,0)-P, axis=1).sum()
    Ls = np.linalg.norm(np.roll(S,-1,0)-S, axis=1).sum()
    dev = np.linalg.norm(P-S, axis=1)
    return L, Ls, L/max(Ls,1e-9), dev.max(), np.percentile(dev,90)

def run(p, others):
    V, F = dlib.arrays(p); d = NS['fd'][p]
    cen, nn, area = dlib.tri_geo(V, F)
    cap = d < -0.5
    ext = np.abs(d) < 0.1
    a, b, E = dlib.face_adjacency(F)
    lab = dlib.components(len(F), a, b, cap)
    out = []
    ids, cnt = np.unique(lab[cap], return_counts=True)
    trees = {o: dlib.bvh(o) for o in others}
    ma = dlib.min_angle(V, F)
    for cid in ids[np.argsort(-cnt)]:
        m = cap & (lab == cid)
        A = area[m].sum()
        if A < 50: continue  # < 0.5 mm^2 specks
        C = cen[m]; w = area[m]
        c0 = (C*w[:,None]).sum(0)/w.sum()
        U, S, Vt = np.linalg.svd((C-c0)*np.sqrt(w)[:,None], full_matrices=False)
        nrm = Vt[2]; h = (C-c0)@nrm
        rms = np.sqrt((w*h*h).sum()/w.sum())
        # nearest other part to cap centroid
        best = min(others, key=lambda o: trees[o].find_nearest(Vector(c0))[3])
        # perimeter: edges between this cap and non-cap faces
        mb = (m[a] & ~cap[b]) | (m[b] & ~cap[a])
        loops = order_loops(E[mb])
        loops = [l for l in loops if len(l) > 10]
        jstats = [jag(V[np.array(l)]) for l in loops]
        # tri quality on cap
        sliv = int(((ma < 5) & m).sum()); degen = int(((area < 1e-3) & m).sum())
        # folds: adjacent cap faces w/ normal angle > 60
        mm = m[a] & m[b]
        cosang = (nn[a[mm]]*nn[b[mm]]).sum(1)
        folds = int((cosang < 0.5).sum())
        # depth of cap inside original
        depth = -d[m].min()
        # transition band = non-ext, non-cap faces adjacent region; rim lip: band faces outside (d>0.1)
        out.append(dict(part=p, neighbor=best, faces=int(m.sum()), area_mm2=round(A/100,1),
            center=[round(x,1) for x in c0], normal=[round(x,3) for x in nrm],
            plane_rms_mm=round(rms/10,3), plane_maxdev_mm=round(np.abs(h).max()/10,2),
            span_mm=[round(2*np.sqrt(S[0]**2/w.sum())*2/10,1), round(2*np.sqrt(S[1]**2/w.sum())*2/10,1)],
            depth_in_orig_mm=round(depth/10,2), slivers_lt5deg=sliv, degen=degen, folds_gt60=folds,
            loops=[dict(n=len(l), perim_mm=round(j[0]/10,1), smooth_perim_mm=round(j[1]/10,1),
                        jag_ratio=round(j[2],3), maxdev_mm=round(j[3]/10,2), p90dev_mm=round(j[4]/10,2)) for l, j in zip(loops, jstats)]))
    # band stats for the part
    band = ~cap & ~ext
    res[p] = dict(caps=out, band_faces=int(band.sum()), band_area_mm2=round(area[band].sum()/100,1),
                  band_out_max_mm=round(d[band].max()/10,3) if band.any() else 0,
                  ext_frac=round(float(ext.mean()),3))
    return res[p]
