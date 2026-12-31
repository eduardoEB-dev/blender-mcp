import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def bv(n):
    o=bpy.data.objects[n]; b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); bmesh.ops.triangulate(b,faces=b.faces[:]); return b,BVHTree.FromBMesh(b)
Bo=bv("V5_Body"); Hd=bv("V5_Head")
for k,q,d in(("V5_PlushArmL",(-.9185,-.0968,.3833),-315.76),("V5_PlushArmR",(.8168,-.2647,.5126),499.53)):
    A=bv(k); q=Vector(q); s=q.length; q/=s; d/=s; n=-q
    F=[f for f in A[0].faces if f.normal.dot(n)>.999 and abs(f.calc_center_median().dot(q)-d)<.05]; a=sum(f.calc_area() for f in F); c=sum((f.calc_center_median()*f.calc_area() for f in F),Vector())/a
    P=np.array([v.co[:] for f in F for v in f.verts])-np.array(c); u0=n.cross(Vector((0,0,1))).normalized(); w0=u0.cross(n); X=np.c_[P@np.array(u0),P@np.array(w0)]; ev,E=np.linalg.eigh(np.cov(X.T)); L=u0*E[0,1]+w0*E[1,1]; S=n.cross(L)
    print("[",k,"face area",round(a),"ctr",[round(x,1) for x in c],"long axis",[round(x,2) for x in L],"len",round(np.ptp(P@np.array(L)),1),"wid",round(np.ptp(P@np.array(S)),1))
    print("[  cell = arm depth / body depth behind face (mm), normal to face; rows along arm, cols across")
    for l in range(-42,43,6):
        r=[]
        for m in range(-24,25,6):
            p=c+L*l+S*m
            if A[1].ray_cast(p+n*.3,-n,.6)[0] is None: r.append("   .   "); continue
            i=A[1].ray_cast(p-n*.2,-n,200); j=Bo[1].ray_cast(p+n*1.0,n,200); r.append("%3.0f/%3.0f"%(i[3] if i[0] else -1,j[3] if j[0] else -1))
        if any('/' in x for x in r): print("[ ",l,r)
