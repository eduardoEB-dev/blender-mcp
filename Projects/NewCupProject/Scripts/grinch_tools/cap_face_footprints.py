import re, numpy as np, struct, pickle, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
def stl(p):
    b=open(p,"rb").read(); n=struct.unpack("<I",b[80:84])[0]
    a=np.frombuffer(b[84:84+n*50],dtype=[("n","<f4",3),("v","<f4",(3,3)),("a","<u2")]); return a["v"].astype(float)
def footprint(tris, z, tol=2e-3):
    sel=tris[np.all(np.abs(tris[:,:,2]-z)<tol,axis=1)]
    return unary_union([Polygon(t[:,:2]).buffer(1e-4) for t in sel if Polygon(t[:,:2]).area>1e-9]).buffer(-1e-4)
new=stl(r"d:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cap.stl")
print("new cap bounds",new.reshape(-1,3).min(0).round(3),new.reshape(-1,3).max(0).round(3),"tris",len(new))
newf=footprint(new,new[:,:,2].min())
res={"new_face":newf}
for n in ("17","18"):
    t=open(f"3D/Objects/object_{n}.model").read()
    V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',t),float)
    tl=re.findall(r'<triangle ([^/]*)/>',t)
    T=np.array([[int(x) for x in re.findall(r'v[123]="(\d+)"',s)] for s in tl]); P=[(re.search(r'paint_color="([^"]*)"',s) or [0,""])[1] for s in tl]
    tri=V[T]; P=np.array(P)
    capz=-11.5 + {"17":-0.011842250823974609,"18":-0.098952770233154297}[n]*0  # local frame
    for col in set(P)-{""}:
        g=unary_union([Polygon(x[:,:2]).buffer(1e-4) for x in tri[P==col]]).buffer(-1e-4)
        res[(n,col)]=g; print(n,col,"area %.1f"%g.area,"pieces",len(getattr(g,'geoms',[g])),"bounds",np.round(g.bounds,2))
    # face of cap itself (unpainted at the bed face)
    zmin=tri[:,:,2].min(); print(n,"zmin",zmin, "unpainted tris at zmin",np.sum(np.all(np.abs(tri[:,:,2]-zmin)<2e-3,axis=1)&(P=="")))
    # cap face plane: unpainted tris at z -11.5ish
    zs=np.round(tri[P==""][:,:,2].min(),3); print(n,"lowest unpainted z",zs)
    res[(n,"oldface")]=footprint(tri[P==""], zs)
print("new face area %.1f"%newf.area)
for n in ("17","18"):
    o=res[(n,"oldface")]; on=unary_union([o]+[res[k] for k in res if k[0]==n and k[1] not in("oldface",)])
    print(n,"old face+text area %.1f"%on.area,"sym diff vs new %.2f"%on.symmetric_difference(newf).area)
pickle.dump(res,open("faces.pkl","wb"))
