"""Brim flat print bottom: cut underside with plane D mm above lowest point, tilt (ax,ay) deg.
args: <dir> D ax ay ; in brim_s.npz (world, brim at -167 Y), m3/ ; out brim_flat.npz"""
import sys, numpy as np
D_,Dd,ax,ay=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
sys.path.insert(0,D_+"/m3"); import manifold3d as m3
d=np.load(D_+"/brim_s.npz"); v=d["v"]; f=d["f"]
rx,ry=np.radians(ax),np.radians(ay); N=np.array([np.sin(ry),-np.sin(rx),-np.cos(rx)*np.cos(ry)]); N/=np.linalg.norm(N)
plane=(v@N).max()-Dd
B=m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32),tri_verts=f.astype(np.uint32)))
R=B.trim_by_plane((-N).tolist(), float(-plane))
parts=sorted(R.decompose(),key=lambda p:-p.volume()); print("shells",[round(p.volume(),2) for p in parts[:4]])
R=parts[0]; mo=R.to_mesh(); rv=np.array(mo.vert_properties)[:,:3]; rf=np.array(mo.tri_verts)
a=rv[rf[:,1]]-rv[rf[:,0]]; b=rv[rf[:,2]]-rv[rf[:,0]]; n=np.cross(a,b); A=np.linalg.norm(n,axis=1)/2; n/=2*A[:,None]+1e-12
flat=A[(n@N>0.999)&(np.abs(rv[rf].mean(1)@N-plane)<0.01)].sum()
c=rv[rf].mean(1); h=c@N
ov=A[(n@N>np.cos(np.radians(45)))&(h<plane-0.05)].sum()
print("vol %.0f -> %.0f (removed %.0f mm3), flat bed face %.0f mm2, overhang>45 left %.0f mm2, genus %d"%(B.volume(),R.volume(),B.volume()-R.volume(),flat,ov,R.genus()))
np.savez(D_+"/brim_flat.npz",v=rv,f=rf,N=N,plane=plane)
