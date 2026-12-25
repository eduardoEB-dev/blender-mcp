"""Resurface the back of head + body skin (ear to ear, neck to just under the hat) as one surface.
Form = broad base fit + low-passed residual of the current skin (ripples/facets out, volume kept). Fades into the
current skin on all four sides, so ear pockets, hat seat and neck crease are not touched. Split on the joint plane.
blender -b step4.blend --python resurf.py -- --save-as X.blend [--sigma 5] [--dump f.npz]"""
import bpy,bmesh,sys,argparse,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import radians
ap=argparse.ArgumentParser(); ap.add_argument("--save-as"); ap.add_argument("--dump"); ap.add_argument("--sigma",type=float,default=5.); ap.add_argument("--zlo",type=float,default=178.)
ap.add_argument("--depth",type=float,default=2.4); ap.add_argument("--margin",type=float,default=.8); ap.add_argument("--fade",type=float,default=3.); ap.add_argument("--expect",default="1058558,275866")
A=ap.parse_args(sys.argv[sys.argv.index("--")+1:]); CX=460.
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
H,Bd=bpy.data.objects["V5_Head"],bpy.data.objects["V5_Body"]; assert [len(H.data.polygons),len(Bd.data.polygons)]==[int(x) for x in A.expect.split(",")]
hid=Bd.hide_get(),Bd.hide_viewport; Bd.hide_set(False); Bd.hide_viewport=False
def arr(nm):
    o=bpy.data.objects[nm]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); return co,t.reshape(-1,3)
def bvh(L,z0=165,y0=-30):
    V=[];F=[];n=0
    for c,t in L:
        q=c[t].mean(1); t=t[(q[:,2]>z0)&(q[:,1]>y0)]; u,i=np.unique(t,return_inverse=True); V.append(c[u]); F.append(i.reshape(-1,3)+n); n+=len(u)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist())
ah,ab=arr("V5_Head"),arr("V5_Body"); SK=bvh([ah,ab]); G=bvh([arr("_TMP_Hat_GreenCurve")],250); EAR=bvh([arr("_TMP_PREVIEW_EarL_Seated"),arr("V5_PlushEarR")],150,-80)
# joint plane = the body's flat back face
c,t=ab; T3=c[t]; n=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-12)[:,None]; k=(np.abs(n[:,1]+np.sin(radians(32.5)))<.02)&(np.abs(n[:,0])<.02)&(n[:,2]>.8)&(T3[:,:,1].min(1)>10)&(T3[:,:,2].min(1)>174)
P=T3[k].reshape(-1,3); PL=np.linalg.lstsq(np.c_[P[:,0]-CX,P[:,1],np.ones(len(P))],P[:,2],rcond=None)[0]; print("[ joint plane tris",k.sum(),"slope deg",np.degrees(np.arctan(PL[1])).round(3),"coef",PL.round(5),"max resid",np.abs(np.c_[P[:,0]-CX,P[:,1],np.ones(len(P))]@PL-P[:,2]).max().round(5))
def ray(a,z):
    p=SK.ray_cast(Vector((CX+85*np.cos(a),85*np.sin(a),z)),Vector((-np.cos(a),-np.sin(a),0)))[0]; return np.hypot(p.x-CX,p.y) if p else np.nan
dt=.35; TH=np.radians(np.arange(5,195.01,dt)); Z=np.arange(A.zlo-3,265.01,.35); nt,nz=len(TH),len(Z)
R=np.array([[ray(a,z) for z in Z] for a in TH])
hz=lambda a,r: (lambda p: p.z if p and p.z<265.3 else np.nan)(G.ray_cast(Vector((CX+r*np.cos(a),r*np.sin(a),252)),Vector((0,0,1)))[0])
zt=np.array([hz(a,58.5) for a in TH]); g=np.isfinite(zt); zt=np.interp(TH,TH[g],zt[g])-.1; ZT=np.convolve(np.pad(zt,20,"edge"),np.ones(41)/41,"valid")-1.2
# skin ends per height: jump in r, or ear closer than margin
def end(i0,sd):
    e=np.zeros(nz)
    for j,z in enumerate(Z):
        i=i0
        while 0<i+sd<nt-1 and i+sd>0:
            r0,r1=R[i,j],R[i+sd,j]
            if not np.isfinite(r1) or abs(r1-r0)>.55: break
            d=EAR.find_nearest(Vector((CX+r1*np.cos(TH[i+sd]),r1*np.sin(TH[i+sd]),z)))[3]
            if d<A.margin: break
            i+=sd
        e[j]=TH[i]
    j0=int(np.searchsorted(Z,ZT.min()-2)); e[j0:]=e[j0-1]   # rows above the lowest hat edge: keep the pocket line
    return e
iR,iL=int(np.searchsorted(TH,radians(45))),int(np.searchsorted(TH,radians(150)))
def env(e,sd):  # stay inside: running extreme, then smooth
    m=int(3/.35); q=np.pad(e,m,"edge"); w=np.array([(q[j:j+2*m+1].max() if sd<0 else q[j:j+2*m+1].min()) for j in range(nz)]); K=np.exp(-.5*(np.arange(-m,m+1)/(m/2.5))**2); K/=K.sum(); return np.convolve(np.pad(w,m,"edge"),K,"valid")-sd*radians(A.margin/65*57.3)
lo_,hi_=radians(12),radians(188); eR=env(np.maximum(end(iR,-1),lo_),-1); eL=env(np.minimum(end(iL,1),hi_),1)
for nme,e in(("R",eR),("L",eL)): print("[ end",nme,[(int(z),round(float(np.degrees(v)),1)) for z,v in list(zip(Z,e))[::20]])
TT,ZZ=np.meshgrid(TH,Z,indexing="ij"); ok=np.isfinite(R)&(TT>eR[None]-radians(.7))&(TT<eL[None]+radians(.7))&(ZZ<ZT[:,None]+.8)
x=(TT-radians(100))/radians(95); y=(ZZ-220)/45; from numpy.polynomial import chebyshev as Ch
VB=Ch.chebvander2d(x.ravel(),y.ravel(),[8,9]); oo=ok.ravel(); cf=np.linalg.lstsq(VB[oo],R.ravel()[oo],rcond=None)[0]; Bs=(VB@cf).reshape(nt,nz); res=np.where(ok,R-Bs,0.); print("[ base residual p50/95/max",np.percentile(np.abs(res[ok]),[50,95,100]).round(3))
def gc(F,s,ax):
    m=int(4*s)+1; K=np.exp(-.5*(np.arange(-m,m+1)/s)**2); return np.apply_along_axis(lambda v: np.convolve(np.pad(v,m),K,"valid"),ax,F)
gg=lambda F: gc(gc(F,A.sigma/(62*radians(dt)),0),A.sigma/.35,1); T=Bs+gg(res)/np.maximum(gg(ok.astype(float)),1e-6)
# weight: 1 inside, 0 at the four borders
ss=lambda u: (lambda v: v*v*(3-2*v))(np.clip(u,0,1))
def bil(F,a,z):
    u=np.clip((a-TH[0])/(TH[1]-TH[0]),0,nt-1.001); v=np.clip((z-Z[0])/(Z[1]-Z[0]),0,nz-1.001); i=u.astype(int); j=v.astype(int); u=u-i; v=v-j; return (F[i,j]*(1-u)+F[i+1,j]*u)*(1-v)+(F[i,j+1]*(1-u)+F[i+1,j+1]*u)*v
NU,NV,X=470,205,2
def ring(ext,depth,cut):
    u=np.arange(-ext,NU+ext+1)/NU; v=np.arange(-ext,NV+ext+1)/NV; U,V=np.meshgrid(u,v,indexing="ij"); a=radians(19)+(radians(181)-radians(19))*U
    for _ in range(12): zt_=np.interp(a,TH,ZT); z=A.zlo+(zt_-A.zlo)*V; ea,eb=np.interp(z,Z,eR),np.interp(z,Z,eL); a=ea+(eb-ea)*U
    rt=bil(T,a,z); w=ss((a-ea)*62/A.fade)*ss((eb-a)*62/A.fade)*ss((z-A.zlo)/8)*ss((zt_-z)/4); rc=np.vectorize(ray)(a,z); rc=np.where(np.abs(rc-rt)<1.5,rc,rt); r=rt*w+rc*(1-w)
    I,J=np.meshgrid(np.arange(-ext,NU+ext+1),np.arange(-ext,NV+ext+1),indexing="ij"); dd=np.minimum(np.minimum(I,NU-I),np.minimum(J,NV-J))
    if cut: ro=r+1.0
    else: r=r+np.where(dd<0,-.05,.003*np.clip(1-dd/10,0,1)); ro=r
    c,s=np.cos(a),np.sin(a); q1,q2=ss((a-ea)/radians(10)),ss((eb-a)/radians(10)); m=np.minimum(q1,q2); dx=-c*m-(1-q1)+(1-q2); dy=-s*m-.055*(1-q1)+.34*(1-q2); l=np.hypot(dx,dy); dx/=l; dy/=l
    O=np.stack([CX+ro*c,ro*s,z],-1); N_=np.stack([CX+r*c+dx*depth,r*s+dy*depth,z],-1); n0,n1=a.shape; V3=np.concatenate([O.reshape(-1,3),N_.reshape(-1,3)]); Q=n0*n1; id_=np.arange(Q).reshape(n0,n1)
    q=lambda p0,p1,p2,p3: np.stack([p0,p1,p2,p3],-1).reshape(-1,4); a0,a1,a2,a3=id_[:-1,:-1],id_[1:,:-1],id_[1:,1:],id_[:-1,1:]; F=[q(a0,a1,a2,a3),q(a0+Q,a3+Q,a2+Q,a1+Q)]
    for b in(id_[:,0],id_[::-1,-1],id_[-1,:],id_[0,::-1]): F.append(q(b[:-1],b[:-1]+Q,b[1:]+Q,b[1:]))
    return V3,np.concatenate(F),(r,rc,w)
def mk(nm,V,F):
    m=bpy.data.meshes.new(nm); m.from_pydata(V.tolist(),[],F.tolist()); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    print("[",nm,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(signed=True),1)); b.to_mesh(m); b.free(); o=bpy.data.objects.new(nm,m); bpy.context.scene.collection.objects.link(o); return o
VT,FT,(r,rc,w)=ring(X,A.depth+.4,False); k=w>.99; print("[ change vs current mm (core) p50/95/max",np.percentile(np.abs(r-rc)[k],[50,95,100]).round(3)); VC,FC,_=ring(0,A.depth,True)
Tn=mk("_RS_T",VT,FT); Cu=mk("_RS_C",VC,FC); f=lambda x,y: PL[0]*(x-CX)+PL[1]*y+PL[2]
vh=[(x,y,f(x,y) if s==0 else 300) for s in(0,1) for x in(370,550) for y in(-120,100)]; HS=mk("_RS_H",np.array(vh,float),np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]))
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons),op; o.data=me
def dup(o): q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); return q
Th,Tb=dup(Tn),dup(Tn); boo(Th,HS,"INTERSECT"); boo(Tb,HS,"DIFFERENCE")
for o,p in((H,Th),(Bd,Tb)):
    v0=bmesh.new(); v0.from_mesh(o.data); vv=v0.calc_volume(); v0.free(); boo(o,Cu,"DIFFERENCE"); boo(o,p,"UNION"); b=bmesh.new(); b.from_mesh(o.data); seen=set(); kill=[]; sh=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        sh.append(len(g))
        if len(g)<200: kill+=g; Q=np.array([x.co for x in g]); print("[ drop crumb",len(g),"size",np.ptp(Q,axis=0).round(3),"at",Q[0].round(1))
    bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(o.data); print("[ RESULT",o.name,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"shells",sorted(sh)[::-1][:5],"vol",round(vv,1),"->",round(b.calc_volume(),1)); b.free()
for o in(Tn,Cu,HS,Th,Tb): bpy.data.objects.remove(o)
Bd.hide_set(hid[0]); Bd.hide_viewport=hid[1]
if A.dump: np.savez(A.dump,TH=TH,Z=Z,R=R,T=T,eR=eR,eL=eL,ZT=ZT)
if A.save_as: bpy.ops.wm.save_as_mainfile(filepath=A.save_as,compress=False,copy=True); print("[ WROTE",A.save_as)
