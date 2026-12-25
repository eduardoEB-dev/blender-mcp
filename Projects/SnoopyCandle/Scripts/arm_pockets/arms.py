"""Step 16: arm pockets. V2.blend -- out.blend
Per arm: flat cut on the hidden side (plane n,d stays >= 1.2 mm under every visible arm point), hidden bits that would catch while pushing in along n removed,
matching pocket in the body: GAP mm on the sides, GAP+.15 at the floor. Right arm kept .1 mm off the head. Visible arm surface untouched."""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
D=bpy.data; C=bpy.context; GAP=.15
PL={"V5_PlushArmL":((-.9185,-.0968,.3833),-315.76),"V5_PlushArmR":((.8168,-.2647,.5126),499.53)}
def new(name,b): me=D.meshes.new(name); b.to_mesh(me); o=D.objects.new(name,me); C.scene.collection.objects.link(o); return o
def wcopy(o,name,grow=0):
    b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world)
    if grow:
        b.normal_update(); mv=[v.normal*grow for v in b.verts]
        for v,x in zip(b.verts,mv): v.co+=x
    c=new(name,b); b.free(); return c
def bo(o,c,op,kill=True):
    for z in(o,c): z.hide_viewport=False; z.hide_set(False)
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=c; m.solver="MANIFOLD"; C.view_layer.update(); me=D.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; D.meshes.remove(old)
    if kill: D.objects.remove(c)
    return o
def st(o):
    b=bmesh.new(); b.from_mesh(o.data); r=round(b.calc_volume(),1),sum(not e.is_manifold for e in b.edges); b.free(); return r
def shells(o,lim=4.):
    b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); seen=set(); G=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        G.append(g)
    G.sort(key=len); info=[]
    for g in G[:-1]: c=np.array([v.co for v in g]); info.append((len(g),c.min(0).round(1).tolist(),np.ptp(c,axis=0).round(2).tolist())); bmesh.ops.delete(b,geom=g,context="VERTS")
    b.to_mesh(o.data); b.free(); return info
def prism(loop2,q,u,w,h0,h1,name):
    b=bmesh.new(); a=[b.verts.new(u*x+w*y+q*h0) for x,y in loop2]; z=[b.verts.new(u*x+w*y+q*h1) for x,y in loop2]; k=len(a); b.faces.new(a); b.faces.new(z)
    for i in range(k): b.faces.new((a[i],a[(i+1)%k],z[(i+1)%k],z[i]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); 
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    o=new(name,b); b.free(); return o
body=D.objects["V5_Body"]; bcut=[]
for name,(q,d) in PL.items():
    arm=D.objects[name]; q=Vector(q); s=q.length; q/=s; d/=s; u=q.orthogonal().normalized(); w=q.cross(u); mw=arm.matrix_world.copy()
    a=wcopy(arm,"_a"); v0=st(a)
    if name.endswith("R"): bo(a,wcopy(D.objects["V5_Head"],"_h",.1),"DIFFERENCE"); print("[",name,"after head clearance",st(a),"dropped",shells(a))
    # mouth of the pocket = silhouette along q of the skin patch inside the arm, as a clean outline on a .1 mm grid
    lid=wcopy(body,"_lid"); bo(lid,a,"INTERSECT",kill=False); b=bmesh.new(); b.from_mesh(lid.data); D.objects.remove(lid)
    from mathutils.bvhtree import BVHTree
    AT=BVHTree.FromPolygons([v.co for v in a.data.vertices],[tuple(p.vertices) for p in a.data.polygons]); tri=[]
    for f in b.faces:
        c=f.calc_center_median(); h=AT.find_nearest(c)
        if h[3]>2e-3 or abs(h[1].dot(f.normal))<.98: tri.append([(v.co.dot(u),v.co.dot(w)) for v in f.verts])
    b.free(); P=np.array([p for t in tri for p in t]); lo=P.min(0)-2; H=.1; sz=((P.max(0)+2-lo)/H).astype(int)+1; M=np.zeros(sz,bool)
    for t in tri:
        t=(np.array(t)-lo)/H
        for i in range(1,len(t)-1):
            p0,p1,p2=t[0],t[i],t[i+1]; x0=np.floor(np.min([p0,p1,p2],0)).astype(int); x1=np.ceil(np.max([p0,p1,p2],0)).astype(int)+1; X,Y=np.meshgrid(np.arange(x0[0],x1[0]),np.arange(x0[1],x1[1]),indexing="ij"); den=(p1[0]-p0[0])*(p2[1]-p0[1])-(p2[0]-p0[0])*(p1[1]-p0[1])
            if abs(den)<1e-9: continue
            l1=((X-p0[0])*(p2[1]-p0[1])-(p2[0]-p0[0])*(Y-p0[1]))/den; l2=((p1[0]-p0[0])*(Y-p0[1])-(X-p0[0])*(p1[1]-p0[1]))/den; M[X[g],Y[g]]=True if (g:=(l1>=-1e-6)&(l2>=-1e-6)&(l1+l2<=1+1e-6)).any() else M[X[g],Y[g]]
    np.savez("mask_"+name+".npz",M=M,lo=lo,H=H); print("[",name,"mouth area",round(M.sum()*H*H),"mm2")
    # outline by radial/contour tracing outside Blender's lack of cv: marching along boundary cells
    def outline(M):
        E={}
        A=np.argwhere(M); S=M
        for i,j in A:
            for (di,dj),(p,r) in {(0,-1):((i,j),(i+1,j)),(1,0):((i+1,j),(i+1,j+1)),(0,1):((i+1,j+1),(i,j+1)),(-1,0):((i,j+1),(i,j))}.items():
                if not S[i+di,j+dj]: E.setdefault(p,[]).append(r)
        L=[]
        while E:
            p=next(iter(E)); l=[p]
            while True:
                r=E[l[-1]].pop(); 
                if not E[l[-1]]: del E[l[-1]]
                if r==l[0]: break
                l.append(r)
            L.append(l)
        return max(L,key=len)
    O=np.array(outline(M),float); n_=len(O); F=np.exp(-.5*(np.arange(-12,13)/4.)**2); F/=F.sum(); O=np.stack([np.convolve(np.r_[O[-12:,i],O[:,i],O[:12,i]],F,"valid") for i in(0,1)],1)[::4]; O=(O-.5)*H+lo
    tn=np.roll(O,-1,0)-np.roll(O,1,0); tn/=np.linalg.norm(tn,axis=1)[:,None]; no=np.stack([tn[:,1],-tn[:,0]],1)   # outward
    if ((O+no*.01-O.mean(0))**2).sum()<((O-O.mean(0))**2).sum(): no=-no
    pr0=prism(O+no*.02,q,u,w,d,d+200,"_p0"); pr1=prism(O+no*(GAP+.02),q,u,w,d-.15,d+200,"_p1")
    cut=wcopy(a,"_cut",GAP); bo(cut,pr1,"INTERSECT"); bcut.append((name,cut))
    keep=wcopy(body,"_keep"); bo(keep,pr0,"DIFFERENCE"); 
    b=bmesh.new(); b.from_mesh(a.data); cmn=np.array([v.co for v in b.verts]); b.free()
    bo(a,keep,"DIFFERENCE"); print("[",name,"start",v0,"now",st(a),"dropped",shells(a)); a.data.transform(mw.inverted()); old=arm.data; nm=old.name; arm.data=a.data; D.objects.remove(a); D.meshes.remove(old); arm.data.name=nm
v0=st(body)
for name,c in bcut: bo(body,c,"DIFFERENCE"); print("[ body after",name,st(body),"was",v0,"dropped",shells(body))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
