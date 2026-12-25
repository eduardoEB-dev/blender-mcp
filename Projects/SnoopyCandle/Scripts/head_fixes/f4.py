# hat: fill thin slot behind the cuff; brim: fill sliver at left back corner; hat: clear matching fins
import sys; sys.path.insert(0,"insp"); from common import *
part,out=sys.argv[-2],sys.argv[-1]; H=O[part]; tmp=[]
def mk(co,Fc):
    m=bpy.data.meshes.new("_b"); m.from_pydata(np.asarray(co).tolist(),[],[list(map(int,x)) for x in Fc]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    assert all(e.is_manifold for e in b.edges); b.to_mesh(m); b.free(); o=bpy.data.objects.new("_b",m); bpy.context.scene.collection.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons)>1e5; o.data=me
def prism(P,z0,z1):
    K=len(P); i=np.arange(K); j=(i+1)%K; return mk(np.vstack([np.c_[P,np.full(K,z0)],np.c_[P,np.full(K,z1)]]),[i[::-1],i+K]+[(x,y,y+K,x+K) for x,y in zip(i,j)])
off=np.array([0,-.43]) if part=="brim" else np.zeros(2)   # brim object carries y +0.43
d=np.array([.832,.5547]); n=np.array([-.5547,.832]); P0=np.array([424.0,-36.66]); g=lambda a,b:P0+d*a-n*b
if part=="brim":
    T=BVHTree.FromPolygons(*[x.tolist() for x in (np.load("insp/brim.npz")["c"],np.load("insp/brim.npz")["t"])])
    # exact back wall position along n
    q=[T.ray_cast(Vector((*(P0+d*a+n*3),zz)),Vector((*-n,0)),8)[3] for a in(6,7,8) for zz in(266,268)]; w=3-np.median(q); print("[ back wall offset",round(w,3),np.round(q,3)); e=-w+.003
    boo(H,prism(np.array([g(-2.,-1.),g(.5,-1.),g(.5,.9),g(-2.,.9)])+off,264.9,268.25),"DIFFERENCE")
    boo(H,prism(np.array([g(.5,e),g(5.5,e),g(5.5,2.3),g(1.6,1.6),g(.5,.8)])+off,265.03,268.2),"UNION")
else:
    G=np.load("insp/hat.npz") if False else np.load("fix/i/hat.npz"); T=BVHTree.FromPolygons(G["c"].tolist(),G["t"].tolist()); G=np.load("insp/cuff.npz"); TC=BVHTree.FromPolygons(G["c"].tolist(),G["t"].tolist())
    # fins left in the brim pocket
    boo(H,prism(np.array([g(-.2,-.44),g(6,-.44),g(6,2.6),g(1.2,1.9)]),264.9,268.3),"DIFFERENCE")
    a=np.radians(np.arange(38,166.01,.5)); z=np.linspace(263.2,267.2,17); 
    def rr(t,x,zz,far):
        u=Vector((np.cos(x),np.sin(x),0)); p=t.ray_cast(Vector((460,0,zz))+u*far,-u,far-45)[0] if t is T else t.ray_cast(Vector((460,0,zz))+u*50,u,40)[0]; return np.hypot(p.x-460,p.y) if p else np.nan
    R=np.array([[rr(T,x,zz,72) for zz in z] for x in a]); C=np.array([[rr(TC,x,zz,0) for zz in z] for x in a]); lo=R[:,:2].mean(1); hi=np.nanmean(R[:,-3:],1); s=(z-z[0])/(z[-1]-z[0]); s=s*s*(3-2*s)
    from numpy import convolve; k=np.ones(9)/9; sm=lambda v: convolve(np.pad(v,4,mode="edge"),k,"valid"); lo,hi=sm(lo),sm(hi); ro=lo[:,None]*(1-s)+hi[:,None]*s-.02
    ro=np.where(np.isfinite(C),np.minimum(ro,C-.05),ro); wt=np.clip((np.degrees(a)-38)/6,0,1)*np.clip((166-np.degrees(a))/6,0,1); ro=ro-.6*(1-wt[:,None])
    print("[ slot rows r(z) at 100deg",R[124].round(2),"cuff",C[124].round(2),"new",ro[124].round(2)); print("[ fill beyond old surface mm p50/95/max",np.nanpercentile((ro-R),[50,95,100]).round(2)); ri=ro-3.2; ca,sa=np.cos(a)[:,None],np.sin(a)[:,None]; zz=np.broadcast_to(z,ro.shape); f=lambda r: np.stack([460+r*ca,r*sa,zz],-1).reshape(-1,3); nt,nz=ro.shape; I=np.arange(nt*nz).reshape(nt,nz); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); K=nt*nz; Fc=[*q,*(q[:,::-1]+K)]
    for b in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): Fc+=list(np.stack([b[:-1],b[:-1]+K,b[1:]+K,b[1:]],-1))
    cu=ro+.004+1.4*(1-wt[:,None])+.25*np.abs(np.linspace(-1,1,nz))[None]**8
    boo(H,mk(np.vstack([f(cu+4),f(cu)]),Fc),"DIFFERENCE"); boo(H,mk(np.vstack([f(ro),f(ri)]),Fc),"UNION")
b=bmesh.new(); b.from_mesh(H.data); seen=set(); kill=[]; sh=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g_=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g_.append(y)
    x=np.array([y.co for y in g_]); sh.append((len(g_),np.ptp(x,axis=0).round(2).tolist(),x.mean(0).round(1).tolist()))
    if len(g_)<400: kill+=g_
sh.sort(key=lambda x:-x[0]); print("[ shells",len(sh)); [print("[   ",x) for x in sh[:6]]
bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(H.data); print("[",part,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1)); b.free()
bpy.data.libraries.write(out,{H.data}); print("[ WROTE")
