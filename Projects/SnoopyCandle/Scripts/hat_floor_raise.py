"""Raise candle recess floor of hat: hat ∪ cylinder(r R, z Z0..Z1) about candle center.
args: <dir> Z1 [R] ; in hat_good.npz (world), m3/ ; out hat_floor.npz
recess = r53 cylinder, floor z280.4; Z1 = lowest rim (312.1) - bowl depth 26.5 = 285.6"""
import sys, numpy as np
D=sys.argv[1]; Z1=float(sys.argv[2]); R=float(sys.argv[3]) if len(sys.argv)>3 else 53.3
sys.path.insert(0,D+"/m3"); import manifold3d as m3
d=np.load(D+"/hat_good.npz"); v=d["v"]; f=d["f"]
H=m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32),tri_verts=f.astype(np.uint32)))
Z0=279.8
cyl=m3.Manifold.cylinder(Z1-Z0,R,R,512).translate([234.30,2.69,Z0])
out=H+cyl
parts=sorted(out.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),1) for p in parts[:3]])
out=parts[0]; mo=out.to_mesh()
print("hat vol %.0f -> %.0f (+%.0f mm3) genus %d -> %d"%(H.volume(),out.volume(),out.volume()-H.volume(),H.genus(),out.genus()))
np.savez(D+"/hat_floor.npz",v=np.array(mo.vert_properties)[:,:3],f=np.array(mo.tri_verts))
