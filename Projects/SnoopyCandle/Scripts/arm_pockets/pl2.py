import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
def tris(n,off=(0,0,0)):
    o=D.objects[n];m=o.data;m.calc_loop_triangles();c=np.zeros(len(m.vertices)*3);m.vertices.foreach_get("co",c);M=np.array(o.matrix_world);c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]+off;t=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get("vertices",t);return c,t.reshape(-1,3)
def fn(c,t):
    v=c[t];f=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);a=np.linalg.norm(f,axis=1)/2;return v.mean(1),f/np.maximum(2*a,1e-12)[:,None],a
def tree(c,t):return BVHTree.FromPolygons(c.tolist(),t.tolist())
bc,bt=tris("V5_Body");BT=tree(bc,bt);bcen,bn,ba=fn(bc,bt)
#_FULL_ORIGINAL_Scaled",np.array([254.88,-240.58,112.48]))
def sd(T,p):
    h=T.find_nearest(Vector(p));return (Vector(p)-h[0]).dot(h[1])
for n in("V5_PlushArmL","V5_PlushArmR"):
    c,t=tris(n);AT=tree(c,t);cen,nn,ar=fn(c,t);lo,hi=c.min(0)-1,c.max(0)+1
    s=np.array([sd(BT,x) for x in cen[::3]]);C3,N3,A3=cen[::3],nn[::3],ar[::3]*3
    ex=s>=-.2; un=s<-.2; m=(N3[un]*A3[un,None]).sum(0); m=-m/np.linalg.norm(m); u=np.cross(m,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(m,u)
    def cand(rg,st): 
        for A in np.radians(np.arange(-rg,rg+.1,st)):
            for C in np.radians(np.arange(-rg,rg+.1,st)):
                q=m+np.tan(A)*u+np.tan(C)*w; yield q/np.linalg.norm(q)
    R=[]
    for q in cand(44,4):
        off=(C3[ex]@q).min()-1.2; b=(C3@q)<off; R.append((abs((N3[b]@q*A3[b]).sum()),q,off,off-(c@q).min()))
    R.sort(key=lambda x:-x[0]); print("[",n,"mean buried dir",m.round(3))
    for r in R[:4]: print("[  flat %.0f mm2, trimmed %.1f mm, n %s d %.2f"%(r[0],r[3],r[1].round(4).tolist(),r[2]))
    q0,off=R[0][1],R[0][2]; pk=un&((C3@q0)>off); V=[]
    for q in cand(48,4):
        x=N3[pk]@q; bad=x>.03; V.append(((x[bad]*A3[pk][bad]*np.minimum(-s[pk][bad],20)).sum(),x[bad].max() if bad.any() else 0,bad.mean(),q))
    V.sort(key=lambda x:x[0])
    for v in V[:3]:
        bad=(N3[pk]@v[3])>.03; g=C3[pk][bad]; print("[  push-in dir",v[3].round(3).tolist(),"trap score %.1f frac %.3f"%(v[0],v[2]),"where",g.min(0).round(0).tolist() if len(g) else "",g.max(0).round(0).tolist() if len(g) else "","deepest",round(-s[pk][bad].min(),1) if len(g) else 0)
    bad=(N3[pk]@q0)>.03; print("[  along flat normal: trapped frac",round(bad.mean(),3),"deepest",round(-s[pk][bad].min(),1) if bad.any() else 0)
    hc,ht=tris("V5_Head"); HT=tree(hc,ht); near=C3[C3[:,2]>160]; hs=np.array([sd(HT,x) for x in near]); print("[  head: arm pts inside",(hs<0).sum(),"deepest",hs.min().round(2),near[hs<.0].min(0).round(1) if (hs<0).any() else "",near[hs<0].max(0).round(1) if (hs<0).any() else "")
