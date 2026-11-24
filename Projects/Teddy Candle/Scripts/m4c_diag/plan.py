# Proposed repair overlay: planes (planar joints) + smoothed seam loops (curved joints). Display only.
import bpy, numpy as np, dlib, caps, review
from mathutils import Vector
NS = dlib.NS
PLANAR = [('Tail','Body'),('Ear.L','Head'),('Ear.R','Head'),('Head','Body'),('Nose','Head'),('Eyes','Head')]
SEAM = [('Arm.L','Body'),('Arm.R','Body'),('Leg.L','Body'),('Leg.R','Body')]

def rim_loops(p):
    V, F = dlib.arrays(p); cap = NS['maincap'][p]
    a, b, E = dlib.face_adjacency(F)
    mb = (cap[a] & ~cap[b]) | (cap[b] & ~cap[a])
    return [V[np.array(l)] for l in caps.order_loops(E[mb]) if len(l) > 30]

def smooth(P, win):
    n = len(P); idx = (np.arange(n)[:,None] + np.arange(-win, win+1)[None,:]) % n
    return P[idx].mean(1)

def build():
    sc = bpy.data.scenes['M4c_Review']
    c = review.coll(sc, 'R_ProposedPlan')
    for o in list(c.objects): bpy.data.objects.remove(o)
    info = {}
    for A, B in PLANAR:
        for k, L in enumerate(rim_loops(A)):
            c0 = L.mean(0); U, S, Vt = np.linalg.svd(L-c0); n = Vt[2]
            h = (L-c0)@n
            r = np.abs((L-c0)@Vt[0]).max()*1.35; r2 = np.abs((L-c0)@Vt[1]).max()*1.35
            corners = [c0 + Vt[0]*sx*r + Vt[1]*sy*r2 for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
            me = bpy.data.meshes.new(f'PP_{A}_{k}'); me.from_pydata([list(x) for x in corners], [], [(0,1,2,3)])
            o = bpy.data.objects.new(me.name, me); o.color = (0.1,0.6,1.0,1); c.objects.link(o)
            info[f'{A}_{k}'] = dict(center_mm=(c0/10).round(2).tolist(), normal=n.round(3).tolist(),
                                    rim_offplane_rms_mm=round(float(np.sqrt((h*h).mean())/10),3),
                                    rim_offplane_max_mm=round(float(np.abs(h).max()/10),2))
    for A, B in SEAM:
        for k, L in enumerate(rim_loops(A)):
            Ls = smooth(L, 25)
            o = review.curve_from_loops(f'PS_{A}_{k}', [Ls], (0.0,0.9,0.9,1), (0,0,0), r=2.0); c.objects.link(o)
            dev = np.linalg.norm(L-Ls, axis=1)
            info[f'{A}_{k}'] = dict(seam_len_mm=round(float(np.linalg.norm(np.roll(Ls,-1,0)-Ls,axis=1).sum()/10),1),
                                    raw_vs_smoothed_max_mm=round(float(dev.max()/10),2))
    NS['plan'] = info
    return info
