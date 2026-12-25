"""Step 15 (between seat_tip.py and tail.py): facets on the body skin right at the tail seat's edge. in.blend -- out.blend
Skin points within ~2 mm of the edge are put on a local quadratic fitted to the clean skin 0.9-5.5 mm outside it (moved along the seat axis only)."""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
n=np.array([0,1,-.2]); n/=np.linalg.norm(n); X=np.array([1.,0,0]); V=np.cross(X,n); V*=np.sign(V[2]); C0=np.array([461.1,68.92,62.1]); K=np.arange(360)/360*2*np.pi-np.pi
def polar(p): d=p-C0; return np.arctan2(d@V,d@X),np.hypot(d@V,d@X),d@n
o=D.objects["V5_PlushTail"]; off=np.array(o.matrix_world.translation); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],dist=1e-5,plane_co=Vector(C0-5*n-off),plane_no=Vector(n),clear_outer=True); a,r,_=polar(np.array([v.co for v in b.verts if any(e.is_boundary for e in v.link_edges)])+off); b.free(); k=np.argsort(a); r0=np.interp(K,a[k],r[k],period=2*np.pi)+.1
bd=D.objects["V5_Body"]; T=BVHTree.FromPolygons([v.co for v in bd.data.vertices],[tuple(p.vertices) for p in bd.data.polygons])
b=bmesh.new(); b.from_mesh(bd.data); b.normal_update(); b.verts.ensure_lookup_table(); p=np.array([v.co for v in b.verts]); a,r,h=polar(p); q=r-np.interp(a,K,r0,period=2*np.pi); I=np.where((q>-.8)&(q<2.2)&(abs(h)<9)&(p[:,1]>50)&(p[:,2]>45.2))[0]; mv=[]
from mathutils.kdtree import KDTree
nn=np.array([v.normal for v in b.verts]); J=np.where((q>.9)&(q<5.5)&(abs(h)<12)&(nn@n>.3)&(p[:,1]>45))[0]; Q=np.stack([(p-C0)@X,(p-C0)@V],1); SG=1.7
for i in I:
    v=b.verts[i]
    if not any(f.normal.dot(Vector(n))>.3 for f in v.link_faces): continue
    e=(Q[J]-Q[i])/SG; w=np.exp(-.5*(e**2).sum(1)); g=w>.01; e=e[g]; w=w[g]; y=h[J][g]; F=np.stack([np.ones(len(e)),e[:,0],e[:,1],e[:,0]**2,e[:,0]*e[:,1],e[:,1]**2],1); W=w.copy()
    for _ in range(4): s_=np.sqrt(W); c=np.linalg.lstsq(np.r_[F*s_[:,None],np.diag([0,0,0,.3,.3,.3])],np.r_[y*s_,np.zeros(6)],rcond=None)[0]; W=w/(1+((y-F@c)/.05)**2)
    d=c[0]-h[i]
    if abs(d)>.8: continue
    d*=1-ss((q[i]-1.)/1.2); v.co+=Vector(n*d); mv.append((abs(d),p[i][2]))
mv=np.array(mv); print("[ rim points",len(mv),"move p50/95/max",np.percentile(mv[:,0],[50,95,100]).round(3),"z of biggest",mv[np.argsort(-mv[:,0])[:5],1].round(1)); print("[ nm",sum(not e.is_manifold for e in b.edges)); b.to_mesh(bd.data); b.free()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
