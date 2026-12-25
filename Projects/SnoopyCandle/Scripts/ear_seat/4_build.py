"""Seal both ear pockets, give each ear a clean straight plug, cut the pockets with it (+clearance).
Run in the folder holding ear/shape.npz + ear/smp.npz:  blender -b step6.blend --python 4_build.py -- --save-as X.blend"""
import bpy,bmesh,sys,numpy as np
out=sys.argv[sys.argv.index("--save-as")+1]; CLR=.15; M=7.
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
f=np.load("ear/smp.npz"); s=np.load("ear/shape.npz"); U,V=s["U"],s["V"]; H=bpy.data.objects["V5_Head"]; sc=bpy.context.scene.collection; tmp=[]
def mk(co,F,nm="_ES"):
    m=bpy.data.meshes.new(nm); m.from_pydata(np.asarray(co).tolist(),[],[list(map(int,x)) for x in F]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces,ngon_method="EAR_CLIP")
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    assert all(e.is_manifold for e in b.edges); b.to_mesh(m); b.free(); o=bpy.data.objects.new(nm,m); sc.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons),op; o.data=me; return o
def dup(o): q=o.copy(); q.data=o.data.copy(); sc.objects.link(q); tmp.append(q); return q
def info(o,t,drop=60):
    b=bmesh.new(); b.from_mesh(o.data); seen=set(); sh=[]; kill=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        sh.append(len(g))
        if len(g)<drop: kill+=g; print("[   drop crumb",len(g),"size",np.ptp(np.array([x.co for x in g]),axis=0).round(3),"at",[round(x,1) for x in g[0].co])
    if kill: bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(o.data)
    print("[",t,o.name,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"shells",sorted(sh)[::-1][:5],"vol",round(b.calc_volume(),1)); b.free()
info(H,"old")
for k,nm,ZC,ZE in(("EL","_TMP_PREVIEW_EarL_Seated",259.,259.93),("ER","V5_PlushEarR",264.3,265.43)):
    fr=f[k+"_fr"]; N,cen,ex,ey=fr[:3],fr[4:7],fr[7:10],fr[10:13]; W=lambda a: cen+np.outer(a[:,0],ex)+np.outer(a[:,1],ey)+np.outer(a[:,2],N); O=s[k+"_O"]; Hn,sd=s[k+"_Hn"],s[k+"_sd"]
    n=np.roll(O,-1,0)-np.roll(O,1,0); n/=np.linalg.norm(n,axis=1)[:,None]; nn=np.stack([n[:,1],-n[:,0]],1)   # O is counter-clockwise -> outward
    def prism(d,h0,h1):
        P=O+nn*d; K=len(P); a=np.vstack([np.c_[P,np.full(K,h0)],np.c_[P,np.full(K,h1)]]); i=np.arange(K); j=(i+1)%K; return mk(W(a),[i[::-1],i+K]+[(x,y,y+K,x+K) for x,y in zip(i,j)])
    UU,VV=np.meshgrid(U,V,indexing="ij"); nu,nv=UU.shape; Q=nu*nv; I=np.arange(Q).reshape(nu,nv)
    def field(top,bot):
        a=np.vstack([np.c_[UU.ravel(),VV.ravel(),np.broadcast_to(top,UU.shape).ravel()],np.c_[UU.ravel(),VV.ravel(),np.broadcast_to(bot,UU.shape).ravel()]]); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); F=[*q,*(q[:,::-1]+Q)]
        for b in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): F+=list(np.stack([b[:-1],b[:-1]+Q,b[1:]+Q,b[1:]],-1))
        return mk(W(a),F)
    def below(z):
        a=[(x,y,w) for w in(100,z) for x in(300,620) for y in(-150,150)]; return mk(a,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    zz=cen[2]+ex[2]*UU+ey[2]*VV+N[2]*Hn; dl=np.where((sd>M+.55)|(zz>ZC+.3),-.05,.003)
    # 1 seal
    F=field(Hn+dl,np.where(sd<1.3,-1.,Hn-2.2)); boo(F,prism(M+1.,-60,60),"INTERSECT"); boo(F,below(ZC+.7),"INTERSECT")
    C=field(Hn+1.5,Hn-1.6); boo(C,prism(M,-60,60),"INTERSECT"); boo(C,below(ZC),"INTERSECT")
    boo(H,C,"DIFFERENCE"); boo(H,F,"UNION"); info(H,k+" sealed")
    # 2 ear: trim old plug + dome edge to the new skin, add clean plug
    E=bpy.data.objects[nm]; mw=E.matrix_world.copy(); E0=E.data; w=dup(E); w.data.transform(mw); w.matrix_world.identity(); info(w,k+" ear old",0)
    R=field(Hn,-6.); boo(R,prism(M,-60,60),"INTERSECT"); boo(R,prism(-.3,-60,60),"DIFFERENCE"); boo(R,below(ZE+.02),"INTERSECT"); boo(w,R,"DIFFERENCE")
    b=prism(M,-8.,.1); boo(b,below(ZE+.02),"INTERSECT"); boo(w,b,"DIFFERENCE")
    P=field(Hn+.35,-3.); boo(P,prism(0.,0.,60.),"INTERSECT"); boo(P,below(ZE),"INTERSECT"); boo(w,P,"UNION"); info(w,k+" ear new")
    # 3 pocket
    boo(H,prism(CLR,-CLR,60.),"DIFFERENCE"); info(H,k+" cut")
    me=w.data.copy(); me.transform(mw.inverted()); me.name=E0.name; E.data=me
for o in tmp: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE",out)
