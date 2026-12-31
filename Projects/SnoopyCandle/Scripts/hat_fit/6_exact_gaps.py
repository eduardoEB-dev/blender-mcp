import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def bv(n):
    o=bpy.data.objects[n]; b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); bmesh.ops.triangulate(b,faces=b.faces[:]); return b,BVHTree.FromBMesh(b)
B={k:bv(n) for k,n in dict(Hat="_TMP_Hat_GreenCurve",Brim="V5_Brim",Cuff="V5_HatCuff",Head="V5_Head",EarL="_TMP_PREVIEW_EarL_Seated",EarR="V5_PlushEarR",ArmL="V5_PlushArmL",ArmR="V5_PlushArmR",Body="V5_Body").items()}
def samp(k,f):
    b,_=B[k]; P=[];N=[];A=[]
    for q in b.faces:
        if f(q): P.append(q.calc_center_median()); N.append(q.normal.copy()); A.append(q.calc_area())
    return P,N,np.array(A)
def rpt(lab,P,N,A,tgt):
    t=B[tgt][1]; d=[]
    for p,n in zip(P,N):
        h=t.ray_cast(p-n*.5,n,6); d.append(h[3]-.5 if h[0] is not None else np.nan)
    d=np.array(d); m=np.isfinite(d); 
    if not m.any(): print("[",lab,"no hit"); return
    o=np.argsort(d[m]); w=np.cumsum(A[m][o])/A[m].sum(); q=lambda x:round(float(d[m][o][min(len(o)-1,np.searchsorted(w,x))]),3)
    print("[",lab,"area",round(A[m].sum()),"gap p1/10/50/90/99",[q(x) for x in(.01,.1,.5,.9,.99)],flush=True)
for e,u in(("EarL","Hat"),("EarR","Brim"),("EarR","Cuff"),("EarR","Hat"),("EarL","Head"),("EarR","Head")):
    lo=259 if u!="Head" else 180
    rpt(f"{e}->{u} walls",*samp(e,lambda f:abs(f.normal.z)<.5 and f.calc_center_median().z>lo),u)
    rpt(f"{e}->{u} top",*samp(e,lambda f:f.normal.z>.7 and f.calc_center_median().z>lo),u)
rpt("Head top->Hat",*samp("Head",lambda f:f.normal.z>.5 and f.calc_center_median().z>245),"Hat")
rpt("Head top->Brim",*samp("Head",lambda f:f.normal.z>.5 and f.calc_center_median().z>245),"Brim")
rpt("Head top->Cuff",*samp("Head",lambda f:f.normal.z>.5 and f.calc_center_median().z>245),"Cuff")
# arms: flat glue face
for k in("ArmL","ArmR"):
    b=B[k][0]; from collections import defaultdict; h=defaultdict(float)
    for f in b.faces: h[tuple(round(x,2) for x in f.normal)]+=f.calc_area()
    n=Vector(max(h,key=h.get)).normalized(); F=[f for f in b.faces if f.normal.dot(n)>.9995]; ds=[f.calc_center_median().dot(n) for f in F]; d0=np.median(ds); F=[f for f in F if abs(f.calc_center_median().dot(n)-d0)<.05]
    a=sum(f.calc_area() for f in F); c=sum((f.calc_center_median()*f.calc_area() for f in F),Vector())/a
    u=n.cross(Vector((0,0,1))).normalized(); w=u.cross(n); V=[v.co-c for f in F for v in f.verts]; U=[v.dot(u) for v in V]; W=[v.dot(w) for v in V]
    print("[",k,"n",[round(x,3) for x in n],"area",round(a),"ctr",[round(x,1) for x in c],"horiz extent",round(min(U),1),round(max(U),1),"up extent",round(min(W),1),round(max(W),1))
    rpt(k+" face->Body",[f.calc_center_median() for f in F],[f.normal.copy() for f in F],np.array([f.calc_area() for f in F]),"Body")
    for dw in range(-30,31,6):
        r=[]
        for du in range(-24,25,6):
            p=c+u*du+w*dw; q=B[k][1].ray_cast(p+n*.3,-n,.6)
            if q[0] is None: r.append("  .  "); continue
            i=B[k][1].ray_cast(p-n*.2,-n,200); j=B["Body"][1].ray_cast(p+n*1.0,n,200); r.append("%2.0f/%2.0f"%(i[3] if i[0] else -1,j[3] if j[0] else -1))
        print("[  up",dw,r)
