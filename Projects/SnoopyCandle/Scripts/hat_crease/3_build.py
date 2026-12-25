"""blender -b step10b.blend --python 3_build.py -- out.blend   (cwd has c5/f.npz, cr/shape.npz)  hat only"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
out=sys.argv[-1]; d=np.load("c5/f.npz"); X,Z,F,P=(d[k] for k in("X","Z","F","P")); XW=d["XW"]; sc=bpy.context.scene.collection; tmp=[]
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
def mk(co,f):
    m=bpy.data.meshes.new("_b"); m.from_pydata(np.asarray(co).tolist(),[],[list(map(int,x)) for x in f]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces,ngon_method="EAR_CLIP"); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    assert all(e.is_manifold for e in b.edges); b.to_mesh(m); b.free(); o=bpy.data.objects.new("_b",m); sc.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    hv=x.hide_viewport; x.hide_viewport=False; m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); x.hide_viewport=hv; assert len(me.polygons),op; o.data=me; return o
def prism(q,lo=-75,hi=-30):
    K=len(q); i=np.arange(K); j=(i+1)%K; return mk(np.vstack([np.c_[q[:,0],np.full(K,y),q[:,1]] for y in(lo,hi)]),[i[::-1],i+K]+[(a,b,b+K,a+K) for a,b in zip(i,j)])
A,B=np.meshgrid(X,Z,indexing="ij"); k=(slice(np.searchsorted(X,418.5),np.searchsorted(X,434.5)),slice(np.searchsorted(Z,266.5),np.searchsorted(Z,297.5)))
def slab(Y0,Y1):
    x,z=XW[k],B[k]; nu,nv=x.shape; I=np.arange(nu*nv).reshape(nu,nv); K=nu*nv; q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); f=[*q,*(q[:,::-1]+K)]
    for e in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): f+=list(np.stack([e[:-1],e[:-1]+K,e[1:]+K,e[1:]],-1))
    return mk(np.vstack([np.stack([x,Y[k],z],-1).reshape(-1,3) for Y in(Y0,Y1)]),f)
a=np.roll(P,-1,0)-P; n=np.stack([a[:,1],-a[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; v=n+np.roll(n,1,0); v/=(1+(n*np.roll(n,1,0)).sum(1))[:,None]; Pg=P+v*.1
def dist(q):   # inside distance to polygon P
    r=np.full(A.shape,1e9)
    for s,e in zip(P,np.roll(P,-1,0)): u=e-s; t=np.clip(((A-s[0])*u[0]+(B-s[1])*u[1])/(u@u),0,1); r=np.minimum(r,np.hypot(A-s[0]-t*u[0],B-s[1]-t*u[1]))
    return r
O=bpy.data.objects; Bm,Ht,Cu,Hd=(O[n] for n in("V5_Brim","_TMP_Hat_GreenCurve","V5_HatCuff","V5_Head")); mats=list(Ht.data.materials); nm=Ht.data.name
D=2.5; cut=boo(slab(0*F-72,F+D),prism(P),"INTERSECT"); fill=boo(slab(F+.008*np.clip(1-dist(P)/.25,0,1),F+D+.12),prism(Pg),"INTERSECT")
boo(Ht,cut,"DIFFERENCE")
X_=np.load("cr/shape.npz")["X"]; mo=np.array([-.5547,.832,0])
boo(fill,Cu,"DIFFERENCE"); boo(fill,Hd,"DIFFERENCE")
q=np.array([(x,y,z) for z in(262.,280.) for x,y in((410,-62),(440,-62),(440,-34),(410,-34))]); bx=mk(q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
c=O.new("_b",Bm.data.copy()); c.matrix_world=Bm.matrix_world.copy(); sc.objects.link(c); tmp.append(c); boo(c,bx,"INTERSECT"); l0=c.location.copy()
for v in((0,0,0),mo*.1,-X_*.08): c.location=l0+Vector(v); boo(fill,c,"DIFFERENCE")
boo(Ht,fill,"UNION")
b=bmesh.new(); b.from_mesh(Ht.data); seen=set(); sh=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g.append(y)
    sh.append(g)
sh.sort(key=len)
for g in sh[:-1]: x=np.array([y.co for y in g]); print("[ drop shell",len(g),np.ptp(x,axis=0).round(2).tolist(),x.mean(0).round(1).tolist())
bmesh.ops.delete(b,geom=[v for g in sh[:-1] for v in g],context="VERTS"); b.to_mesh(Ht.data); print("[ hat faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1)); b.free()
Ht.data.name=nm
if not [m for m in Ht.data.materials if m]: Ht.data.materials.clear(); [Ht.data.materials.append(m) for m in mats]
for o in tmp: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
