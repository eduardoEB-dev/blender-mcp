import bpy,numpy as np
from mathutils import Matrix
W=bpy.data.scenes[0]
import sys; D=sys.argv[-1]
def mk(k):
    z=np.load(f"{D}/{k}.npz"); m=bpy.data.meshes.new(k); m.from_pydata(z["v"].tolist(),[],z["t"].tolist()); o=bpy.data.objects.new(k,m); W.collection.objects.link(o); return o
O={k:mk(k) for k in("Head","EarL","EarR","Hat","Brim","Cuff","ArmL","ArmR","Body","BiscuitL1","BiscuitL2","BiscuitR1","BiscuitR2")}
def ov(a,b,d=(0,0,0)):
    a.location=d; m=a.modifiers.new("b","BOOLEAN"); m.operation='INTERSECT'; m.object=b; m.solver='MANIFOLD'; bpy.context.view_layer.update(); x=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); a.modifiers.clear(); a.location=(0,0,0); x.calc_loop_triangles()
    if not len(x.vertices): return 0.
    v=np.array([p.co for p in x.vertices]); p=v[np.array([t.vertices for t in x.loop_triangles])]; w=round(abs(float(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6)),3)
    if w>.15:      # where: volume by 10 mm cell
        c=p.mean(1); q=np.einsum('ij,ij->i',p[:,0]-c.mean(0),np.cross(p[:,1]-c.mean(0),p[:,2]-c.mean(0)))/6; ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2; k,i=np.unique(np.round(c/10).astype(int)*10,axis=0,return_inverse=True); a_=np.bincount(i.ravel(),ar); o_=np.argsort(-a_)[:3]; print("[    ",a.name,b.name,d,w,"mm3, biggest at",[(k[j].tolist(),round(float(a_[j]),1)) for j in o_])
    return w
for a,b in(("Hat","Cuff"),("Hat","Brim"),("Cuff","Brim"),("Head","EarL"),("Head","EarR")): print("[ seated",a,b,ov(O[a],O[b]))
print("[ band pushed up onto hat, overlap at distance below:",{d:ov(O["Cuff"],O["Hat"],(0,0,-d)) for d in(.5,1,2,4,8,16,30)})
print("[ hat assembly above head by mm:",{d:{(u,l):x for u in("Hat","Brim","Cuff") for l in("Head","EarL","EarR") if (x:=ov(O[u],O[l],(0,0,d)))>.01} for d in(0,.3,1,2,3,5,7)})
for s,q in(("L",(-.9185,-.0968,.3833)),("R",(.8168,-.2647,.5126))):
    print("[ arm",s,"in body/head at pull-out mm",{d:(ov(O["Arm"+s],O["Body"],tuple(d*x for x in q)),ov(O["Arm"+s],O["Head"],tuple(d*x for x in q))) for d in(0,2,6,12,20)})
    for i in(1,2): k=O[f"Biscuit{s}{i}"]; print("[  biscuit",i,"bite in arm / body (ribs)",ov(k,O["Arm"+s]),ov(k,O["Body"]))
