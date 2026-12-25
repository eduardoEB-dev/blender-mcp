# cylindrical samples about the insertion axis: r(phi,h) for ear, head pocket, original
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FR={"EL":(np.array([-.91166,-.36182,.19486]),-322.2238),"ER":(np.array([.9749,.00192,.22264]),552.5465)}
D={}
for k in("H","EL","ER","G","BR"): f=np.load(f"ear/{k}.npz"); D[k]=(f["c"],f["t"])
out={}
for k,(N,b0) in FR.items():
    N=N/np.linalg.norm(N); c,t=D[k]; ex=np.cross([0,0,1.],N); ex/=np.linalg.norm(ex); ey=np.cross(N,ex)
    T=c[t]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); m=(n@N/np.maximum(a,1e-12)<-.999)&(np.abs(T.mean(1)@N-b0)<.3); N2=-n[m].sum(0); N2/=np.linalg.norm(N2); N=N2; ex=np.cross([0,0,1.],N); ex/=np.linalg.norm(ex); ey=np.cross(N,ex); hh=T[m].reshape(-1,3)@N; b0=np.median(hh); print("[",k,"N",N,"b0",b0,"base h levels",np.unique((hh-b0).round(3))[:12])
    cen=c.mean(0); cen=cen-N*(cen@N-b0); print("[ cen",cen)
    PH=np.radians(np.arange(0,360,.5)); HH=np.arange(-.5,40,.25); 
    for q in("H",k):
        cc,tt=D[q]; w=np.linalg.norm(cc[tt].mean(1)-cen,axis=1)<75; bv=BVHTree.FromPolygons(cc.tolist(),tt[w].tolist()); R=np.full((len(PH),len(HH)),np.nan)
        for i,p in enumerate(PH):
            d=np.cos(p)*ex+np.sin(p)*ey
            for j,h in enumerate(HH):
                o=cen+N*h
                if q=="H": x=bv.ray_cast(Vector(o),Vector(d),60)[0]; R[i,j]=(np.array(x)-o)@d if x else np.nan
                else: x=bv.ray_cast(Vector(o+d*70),Vector(-d),70)[0]; R[i,j]=(np.array(x)-o)@d if x else np.nan
        out[k+"_"+("H" if q=="H" else "E")]=R
    out[k+"_fr"]=np.concatenate([N,[b0],cen,ex,ey])
out["PH"]=PH; out["HH"]=HH; np.savez("ear/smp.npz",**out)
