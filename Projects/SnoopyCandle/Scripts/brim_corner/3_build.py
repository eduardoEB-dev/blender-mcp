"""Rebuild corner: blender -b step9.blend --python cr/3_build.py -- out.blend   (cwd has cr/shape.npz)"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
out=sys.argv[-1]; s=np.load("cr/shape.npz"); P,E,X,Y,U,V=(s[k] for k in "PEXYUV"); sc=bpy.context.scene.collection; tmp=[]
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
W=lambda u,v,d: P+np.multiply.outer(u,X)+np.multiply.outer(v,Y)+np.multiply.outer(d,E)
def mk(co,F):
    m=bpy.data.meshes.new("_b"); m.from_pydata(np.asarray(co).tolist(),[],[list(map(int,x)) for x in F]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces,ngon_method="EAR_CLIP"); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    assert all(e.is_manifold for e in b.edges); b.to_mesh(m); b.free(); o=bpy.data.objects.new("_b",m); sc.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    hv=x.hide_viewport; x.hide_viewport=False; m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); x.hide_viewport=hv; assert len(me.polygons),op; o.data=me; return o
def cp(o,off=(0,0,0)): c=bpy.data.objects.new("_b",o.data.copy()); c.matrix_world=o.matrix_world.copy(); c.location=c.location+Vector(off); sc.objects.link(c); tmp.append(c); return c
def prism(q,lo,hi): q=np.asarray(q); K=len(q); i=np.arange(K); j=(i+1)%K; return mk(np.vstack([W(q[:,0],q[:,1],np.full(K,lo)),W(q[:,0],q[:,1],np.full(K,hi))]),[i[::-1],i+K]+[(x,y,y+K,x+K) for x,y in zip(i,j)])
def slab(S,lo,hi,q):   # S+lo..S+hi over the polygon's box; nan -> nearest
    q=np.asarray(q); a=max(np.searchsorted(U,q[:,0].min()-.6),0); b=np.searchsorted(U,q[:,0].max()+.6); c=max(np.searchsorted(V,q[:,1].min()-.6),0); d=np.searchsorted(V,q[:,1].max()+.6); R=S[a:b,c:d].copy()
    while np.isnan(R).any():
        T=np.pad(R,1,constant_values=np.nan); st=np.stack([T[:-2,1:-1],T[2:,1:-1],T[1:-1,:-2],T[1:-1,2:]]); k=np.isfinite(st); mean=np.where(k,st,0).sum(0)/np.maximum(k.sum(0),1); g=np.isnan(R)&k.any(0); R[g]=mean[g]
    A,B=np.meshgrid(U[a:b],V[c:d],indexing="ij"); nu,nv=R.shape; f=lambda D:(P+A[...,None]*X+B[...,None]*Y+D[...,None]*E).reshape(-1,3); I=np.arange(nu*nv).reshape(nu,nv); K=nu*nv; t=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
    F=[*(t+K),*t[:,::-1]]
    for e in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): F+=list(np.stack([e[:-1],e[1:],e[1:]+K,e[:-1]+K],-1))
    return mk(np.vstack([f(R+lo),f(R+hi)]),F)
def piece(S,lo,hi,q): return boo(slab(S,lo,hi,q),prism(q,-60,60),"INTERSECT")
def grow(q,r):  # offset polygon outward
    q=np.asarray(q); a=np.roll(q,-1,0)-q; ar=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); n=np.stack([a[:,1],-a[:,0]],1)*np.sign(ar); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; v=n+np.roll(n,1,0); v/=np.linalg.norm(v,axis=1)[:,None]+1e-9; return q+v*r
def clean(o,t,drop=400):
    b=bmesh.new(); b.from_mesh(o.data); seen=set(); sh=[]; kill=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        sh.append(g)
    sh.sort(key=len)
    print("[    dropping",len(sh)-1,"loose shells")
    for g in sh[:-1]:
        x=np.array([o.matrix_world@y.co for y in g]); kill+=g
        if np.ptp(x,axis=0).min()>.4: print("[    drop shell",len(g),"size",np.ptp(x,axis=0).round(2).tolist(),"at",x.mean(0).round(1).tolist())
    bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(o.data); print("[",t,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1)); b.free()
O=bpy.data.objects; Hd,Bm,Ht,Cu,Er=(O[n] for n in("V5_Head","V5_Brim","_TMP_Hat_GreenCurve","V5_HatCuff","_TMP_PREVIEW_EarL_Seated"))
mats={o:list(o.data.materials) for o in(Hd,Bm,Ht)}; nm={o:o.data.name for o in(Hd,Bm,Ht)}
for o in(Hd,Bm,Ht): b=bmesh.new(); b.from_mesh(o.data); print("[ before",o.name,round(b.calc_volume(),1)); b.free()
B1,B2,H,Ps,Ph,Pw=(s[k] for k in("B1","B2","H","Ps","Ph","Pw"))
def grid(top,bot):   # closed solid between two (nu,nv,3) sheets
    nu,nv=top.shape[:2]; I=np.arange(nu*nv).reshape(nu,nv); K=nu*nv; q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); F=[*q,*(q[:,::-1]+K)]
    for e in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): F+=list(np.stack([e[:-1],e[:-1]+K,e[1:]+K,e[1:]],-1))
    return mk(np.vstack([top.reshape(-1,3),bot.reshape(-1,3)]),F)
TH,PH,rc,RB=(s[k] for k in("TH","PH","rc","RB")); a=np.radians(TH)[:,None]; ph=np.radians(PH)[None]
def pol(R): r=rc[:,None]+R*np.cos(ph); return np.stack([460+r*np.cos(a),r*np.sin(a),269+R*np.sin(ph)],-1)
right=np.vstack([B2[::-1],B1[::-1][1:20],[(40,30),(40,-14),(-4,-14)]]); left=np.vstack([B2,[(-9,-6),(-16,4),(-9,13.1)]])
# head edge up to the crease, flat on top
S=s["head"]; q=np.vstack([[(-12.6,-7.1)],H[::-1],[(-3.6,-1.45),(-2,-.75),(1,.1)]]); q=q[np.argsort(q[:,0])]; zc=[]
for u,v in q: i,j_=np.searchsorted(U,u),np.searchsorted(V,v); zc.append(W(np.array(u),np.array(v),np.array(S[i,j_]))[2])
zc=np.minimum(np.array(zc),265.9)+.15; print("[ head crease z",np.round(zc,1)[::5]); Eh=np.array([E[0],E[1],0]); Eh/=np.linalg.norm(Eh); base=np.outer(q[:,0],X)+P; t=np.array([-20.,20.]); g=lambda z: np.stack([base+Eh*x for x in t],1)*[1,1,0]+np.stack([np.broadcast_to(z,len(q))]*2,1)[...,None]*[0,0,1]
hp=piece(S,-3.5,0,Ph); boo(hp,grid(g(zc),g(235.)),"INTERSECT"); boo(hp,Er,"DIFFERENCE"); boo(Hd,piece(S,.004,3,Ph),"DIFFERENCE"); boo(Hd,hp,"UNION"); clean(Hd,"head")
# brim end
boo(Bm,prism(left,-25,25),"DIFFERENCE"); cen=np.repeat((np.stack([460+rc*np.cos(a[:,0]),rc*np.sin(a[:,0]),0*rc+269],-1))[:,None],len(PH),1)
pb=grid(pol(RB),cen*.98+pol(RB)*.02); boo(pb,prism(right,-60,60),"INTERSECT")
nb=np.array([-.55187,.83393,0]); nb/=np.linalg.norm(nb); tb=np.array([nb[1],-nb[0],0]); p0=nb*(-264.4406-.002)+tb*(tb@[424.,-36.23,0])   # brim back = FLAT PRINT FACE (exact plane of steps 1-9): nothing of the brim may pass it
bk=np.array([p0+tb*x+nb*y+np.array([0,0,z]) for z in(240.,300.) for x,y in((-60,-90),(60,-90),(60,0),(-60,0))]); th_=np.arange(219.6,231.1,.5); at=np.radians(th_); zb=np.interp(th_,[218,221,223,225,226.5,228.5,231.2],[265.0,265.2,265.3,265.1,265.1,265.5,266.9]); sec=lambda z: np.stack([np.stack([460+q_*np.cos(at),q_*np.sin(at),np.broadcast_to(z,at.shape)],-1) for q_ in(R0,60.)],1)
R0=51.3; tip=boo(grid(sec(268.5),sec(zb)),prism(right,-60,60),"INTERSECT"); boo(tip,Hd,"DIFFERENCE"); boo(tip,mk(bk,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),"INTERSECT"); hb=boo(grid(sec(268.5),sec(zb+.02)),prism(right+[-.2,.06],-60,60),"INTERSECT")   # same tip behind the plane belongs to the hat (0.1 gap)
bh=np.array([p0+tb*x+nb*y+np.array([0,0,z]) for z in(240.,300.) for x,y in((-60,.1),(60,.1),(60,60),(-60,60))]); boo(hb,mk(bh,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),"INTERSECT")
boo(pb,mk(bk,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),"INTERSECT"); loc0=Bm.matrix_world.copy(); boo(pb,Hd,"DIFFERENCE"); boo(Bm,pb,"UNION"); boo(Bm,tip,"UNION"); clean(Bm,"brim")
# hat
boo(Ht,piece(s["strip"],.004,14,Ps),"DIFFERENCE")
TW,ZW,RW=s["TW"],s["ZW"],s["RW"]; k=(TW>=222)&(TW<=240.4); k2=(ZW>=270.4)&(ZW<=285.6); aw=np.radians(TW[k])[:,None]; Zz=np.broadcast_to(ZW[k2],(k.sum(),k2.sum())); cy=lambda r: np.stack([460+r*np.cos(aw),r*np.sin(aw),Zz],-1); r0=RW[k][:,k2]; rp=prism(Pw,-60,60)
wc=boo(grid(cy(r0+6),cy(r0+.004)),rp,"INTERSECT"); wf=boo(grid(cy(r0),cy(r0-3.5)),rp,"INTERSECT"); boo(Ht,wc,"DIFFERENCE")
f=piece(s["strip"],-5,0,Ps); f2=boo(piece(s["strip"],-11,-1,Ps),prism([(-10.5,-9),(1.5,-9),(1.5,11),(-10.5,11)],-60,60),"INTERSECT")
for x in(f,f2,wf): boo(x,Cu,"DIFFERENCE"); boo(x,Bm,"DIFFERENCE"); boo(x,Hd,"DIFFERENCE"); boo(x,Er,"DIFFERENCE"); boo(Ht,x,"UNION")
# nothing of the hat may stand in front of the brim end or the head edge
k=(TH>=224.2)&(TH<=239); k2=(PH<=75)&(PH>=-112); fr=grid(pol(RB+9)[k][:,k2],pol(RB-.3)[k][:,k2]); boo(fr,prism(right+[-.06,.03],-60,60),"INTERSECT")
bz=np.array([(x,y,z) for z in(240.,270.3) for x,y in((380,-90),(480,-90),(480,20),(380,20))]); boo(fr,mk(bz,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),"INTERSECT"); boo(Ht,fr,"DIFFERENCE"); R0=53.2; lw=boo(grid(sec(zb+.02),sec(255.)),prism(right+[-.06,.03],-60,60),"INTERSECT"); boo(Ht,lw,"DIFFERENCE"); Pc=Ph+[-.03,.06];  boo(Ht,piece(S,-.05,14,Pc),"DIFFERENCE")
ed=s["EDGE"]; ed=ed[(ed[:,0]>-19.5)&(ed[:,0]<-10.55)]; ed=ed[np.argsort(ed[:,0])]; print("[ ear edge used",ed.round(1)[::3].tolist()); kk=np.exp(-.5*(np.arange(-9,10)/3.)**2); kk/=kk.sum(); uu=np.linspace(ed[0,0],ed[-1,0],60); vv=np.interp(uu,ed[:,0],ed[:,1]); pp=np.r_[2*vv[0]-vv[9:0:-1],vv,2*vv[-1]-vv[-2:-11:-1]]; ed=np.stack([uu,np.convolve(pp,kk,"valid")],1)
B_=P+np.outer(ed[:,0],X)+np.outer(ed[:,1],Y); xy=(B_+np.outer((259.85-B_[:,2])/E[2],E))[:,:2]
nrm=np.gradient(xy,axis=0); nrm=np.stack([-nrm[:,1],nrm[:,0]],1); nrm/=np.linalg.norm(nrm,axis=1)[:,None]; nrm*=np.sign((nrm*([425,-15]-xy)).sum(1))[:,None]; xy=xy+nrm*.12   # stay a hair inside the ear edge
ring=np.vstack([xy,[(xy[-1,0]+1.5,xy[-1,1]+6),(xy[0,0]+4,xy[0,1]+9)]]); K=len(ring); i_=np.arange(K); j_=(i_+1)%K
blk=mk(np.vstack([np.c_[ring,np.full(K,259.93)],np.c_[ring,np.full(K,266.)]]),[i_[::-1],i_+K]+[(x,y,y+K,x+K) for x,y in zip(i_,j_)])
up=np.interp(ed[:,0],[-19.5,-17.5,-15,-10.5],[.1,.5,1.3,1.3]); q=np.vstack([ed+np.c_[0*up,up],[(ed[-1,0]+.8,ed[-1,1]+.6),(ed[-1,0]+.8,-14),(ed[0,0],-14)]]); sk=boo(blk,prism(q,-6,60),"INTERSECT")
for x in(Er,Hd,Cu,Bm): boo(sk,x,"DIFFERENCE")
print("[ skirt verts",len(sk.data.vertices),[round(v,1) for v in np.array([x.co for x in sk.data.vertices]).min(0)],[round(v,1) for v in np.array([x.co for x in sk.data.vertices]).max(0)]); boo(Ht,sk,"UNION")
mo=np.array([-.5547,.832,0]); loc=[(-13,-12),(5.5,-12),(5.5,18.),(-13,18.)]
wide=[(-13,-12),(22,-12),(22,34),(-13,34)]; c=cp(Bm); boo(c,prism(wide,-25,25),"INTERSECT"); boo(Ht,c,"DIFFERENCE")
for o,d in((Bm,mo*.1),(Bm,-X*.08),(Hd,(0,0,0)),(Hd,(0,0,.05))):
    c=cp(o); boo(c,prism(loc,-14,14),"INTERSECT"); c.location=c.location+Vector(d); boo(Ht,c,"DIFFERENCE")
for x in(Hd,Er,Cu): boo(hb,x,"DIFFERENCE")
print("[ hat tip fill verts",len(hb.data.vertices)); boo(Ht,hb,"UNION")
# groove behind the cuff (z ~265.3): fill flush with the wall
from mathutils.bvhtree import BVHTree
def tree(o): b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); t=BVHTree.FromBMesh(b); b.free(); return t
T,TC=tree(Ht),tree(Cu); ta=np.arange(80,216.01,.5)
def rad(t,a,z,far=80):
    u=Vector((np.cos(a),np.sin(a),0)); h=t.ray_cast(Vector((460,0,z))+u*far,-u,far-40)[0]; return np.hypot(h.x-460,h.y) if h else np.nan
def cin(a,z): u=Vector((np.cos(a),np.sin(a),0)); h=TC.ray_cast(Vector((460,0,z))+u*50,u,40)[0]; return np.hypot(h.x-460,h.y) if h else np.nan
Rg=np.array([[rad(T,np.radians(x),z) for z in(265.15,265.36,265.45,266.4)] for x in ta]); gr=(Rg[:,0]-np.nanmin(Rg[:,1:3],1)>.12)&(Rg[:,3]-np.nanmin(Rg[:,1:3],1)>.12); w=np.where(gr)[0]; print("[ groove deg",ta[w[0]],ta[w[-1]],"count",len(w),"of",w[-1]-w[0]+1)
i0,i1=max(w[0]-18,0),w[-1]; Rg[:,0]=np.nanmax([[rad(T,np.radians(x),z) for z in(265.15,265.2,265.25,265.3)] for x in ta],1); tt=np.radians(ta[i0:i1+1])[:,None]; med=lambda v: np.array([np.nanmedian(v[max(0,i-3):i+4]) for i in range(len(v))]); lo_,hi_=med(Rg[:,0])[i0:i1+1],med(Rg[:,3])[i0:i1+1]; zz=np.linspace(265.12,266.42,9); fz=(zz-zz[0])/(zz[-1]-zz[0]); ro=lo_[:,None]*(1-fz)+hi_[:,None]*fz-.01
ro=np.fmin(ro,np.array([[cin(x,z) for z in zz] for x in tt[:,0]])-.01); ZG=np.broadcast_to(zz,ro.shape); cg=lambda r: np.stack([460+r*np.cos(tt),r*np.sin(tt),ZG],-1); fg=grid(cg(ro),cg(ro-1.6)); boo(fg,Er,"DIFFERENCE"); boo(Ht,fg,"UNION")
# film of hat lying on the ear tab
bz=np.array([(x,y,z) for z in(259.3,260.7) for x,y in((380,-60),(425,-60),(425,20),(380,20))]); BF=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
for dz in(-.07,-.03,.05): c=cp(Er); boo(c,mk(bz-np.array([0,0,dz]),BF),"INTERSECT"); c.location=c.location+Vector((0,0,dz)); boo(Ht,c,"DIFFERENCE")
clean(Ht,"hat")
for o in(Hd,Bm,Ht):
    o.data.name=nm[o]
    if not [m for m in o.data.materials if m]:
        o.data.materials.clear(); [o.data.materials.append(m) for m in mats[o]]
for o in tmp: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
