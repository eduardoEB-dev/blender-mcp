"""Read-only: for each fitted part (as saved in hybrid_feasibility/source_triangles.npz, local frame),
measure core surface intruding into the part and how much of the part surface has a core wall nearby."""
import json, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
root = Path(__file__).resolve().parent.parent
src = np.load(root/"hybrid_feasibility/source_triangles.npz")
core = src["core"]
m = json.loads((root/"hybrid_feasibility/metrics.json").read_text())["A"]["attachments"]
def samp(t, n, seed=0):
    w = np.random.default_rng(seed).dirichlet([1,1,1], size=(len(t), n)); return np.einsum('tnk,tkd->tnd', w, t).reshape(-1,3)
out = {}
for k in ["nose","ear_l","ear_r","eye_l","eye_r","arm_l","arm_r","tongue"]:
    T = src[k]; tv = T.reshape(-1,3); lo, hi = tv.min(0)-6, tv.max(0)+6
    cm = ((core.reshape(-1,3) > lo) & (core.reshape(-1,3) < hi)).all(1).reshape(-1,3).all(1)
    cs = samp(core[cm], 4); ts = samp(T, 4, 1)
    tn = np.cross(T[:,1]-T[:,0], T[:,2]-T[:,0]); tn /= np.linalg.norm(tn,axis=1)[:,None]; tc = T.mean(1)
    dd, ii = cKDTree(tc).query(cs); sg = np.einsum('ij,ij->i', cs-tc[ii], tn[ii])
    ins = (sg < 0) & (dd < 6)
    g, _ = cKDTree(cs).query(ts)
    out[k] = dict(bbox_local=[tv.min(0).round(1).tolist(), tv.max(0).round(1).tolist()],
        core_samples_inside=int(ins.sum()), core_samples_near=int((dd<6).sum()),
        intrusion_depth_p50_p90_max=(np.percentile(-sg[ins],[50,90,100]).round(2).tolist() if ins.any() else [0,0,0]),
        part_surface_with_core_within={str(l): round(float((g<=l).mean()*100),1) for l in (0.15,0.3,1,3)},
        min_height_above_optionA_interface=round(m[k]["minimum_seam_height"],1) if k in m else None)
(Path(__file__).parent/"pockets.json").write_text(json.dumps(out, indent=1))
for k,v in out.items(): print(k, v["intrusion_depth_p50_p90_max"], v["core_samples_inside"], v["part_surface_with_core_within"], v["min_height_above_optionA_interface"])
