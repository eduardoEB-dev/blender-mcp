"""Resurface the skin under both ear lobes (after resurf.py). Same method; the top border follows the U-shaped ear pocket
edge minus --margin (pockets not touched); the bottom border stays 1.5 mm above the head/body joint (body not touched).
blender -b step5.blend --python under_ears.py -- --save-as X.blend"""
import bpy,bmesh,sys,argparse,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import radians
ap=argparse.ArgumentParser(); ap.add_argument("--save-as"); ap.add_argument("--dump"); ap.add_argument("--sigma",type=float,default=4.); ap.add_argument("--zlo",type=float,default=175.5)
ap.add_argument("--depth",type=float,default=1.6); ap.add_argument("--margin",type=float,default=1.); ap.add_argument("--fade",type=float,default=3.); ap.add_argument("--expect",default="1165565,314533")
A=ap.parse_args(sys.argv[sys.argv.index("--")+1:]); CX=460.
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
H,Bd=bpy.data.objects["V5_Head"],bpy.data.objects["V5_Body"]; assert [len(H.data.polygons),len(Bd.data.polygons)]==[int(x) for x in A.expect.split(",")]
hid=Bd.hide_get(),Bd.hide_viewport; Bd.hide_set(False); Bd.hide_viewport=False
def arr(nm):
    o=bpy.data.objects[nm]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); return co,t.reshape(-1,3)
def bvh(L,z0=165,y0=-90):
    V=[];F=[];n=0
    for c,t in L:
        q=c[t].mean(1); t=t[(q[:,2]>z0)&(q[:,1]>y0)]; u,i=np.unique(t,return_inverse=True); V.append(c[u]); F.append(i.reshape(-1,3)+n); n+=len(u)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist())
ah,ab=arr("V5_Head"),arr("V5_Body"); SK=bvh([ah,ab]); G=bvh([arr("_TMP_Hat_GreenCurve")],250); 
# joint plane = the body's flat back face
c,t=ab; T3=c[t]; n=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-12)[:,None]; k=(np.abs(n[:,1]+np.sin(radians(32.5)))<.02)&(np.abs(n[:,0])<.02)&(n[:,2]>.8)&(T3[:,:,1].min(1)>10)&(T3[:,:,2].min(1)>174)
P=T3[k].reshape(-1,3); PL=np.linalg.lstsq(np.c_[P[:,0]-CX,P[:,1],np.ones(len(P))],P[:,2],rcond=None)[0]; print("[ joint plane tris",k.sum(),"slope deg",np.degrees(np.arctan(PL[1])).round(3),"coef",PL.round(5),"max resid",np.abs(np.c_[P[:,0]-CX,P[:,1],np.ones(len(P))]@PL-P[:,2]).max().round(5))
def ray(a,z):
    p=SK.ray_cast(Vector((CX+110*np.cos(a),110*np.sin(a),z)),Vector((-np.cos(a),-np.sin(a),0)))[0]; return np.hypot(p.x-CX,p.y) if p else np.nan
dt=.35; Z=np.arange(171,216,.35); nz=len(Z)
def gc(F,s,ax):
    m=int(4*s)+1; K=np.exp(-.5*(np.arange(-m,m+1)/s)**2); return np.apply_along_axis(lambda v: np.convolve(np.pad(v,m),K,"valid"),ax,F)
from numpy.polynomial import chebyshev as Ch
def setup(lo,hi,ta,tb):
    global TH,nt,R,T,ZT,TA,TB,ZL
    TA,TB=radians(ta),radians(tb); TH=np.radians(np.arange(lo,hi,dt)); nt=len(TH); R=np.array([[ray(a,z) for z in Z] for a in TH])
    j0=int(np.searchsorted(Z,182)); zu=np.full(nt,Z[-1])   # pocket edge = first jump going up
    for i in range(nt):
        for j in range(j0,nz-1):
            if not np.isfinite(R[i,j+1]) or abs(R[i,j+1]-R[i,j])>.85: zu[i]=Z[j]; break
    m=int(1.4/dt); q=np.pad(zu,m,"edge"); q=np.array([q[k:k+2*m+1].min() for k in range(nt)]); K=np.ones(5)/5; ZT=np.minimum(np.convolve(np.pad(q,2,"edge"),K,"valid")-A.margin,203.)
    jp=np.array([max([z for j,z in enumerate(Z) if np.isfinite(R[i,j]) and z<PL[1]*R[i,j]*np.sin(TH[i])+PL[0]*R[i,j]*np.cos(TH[i])+PL[2]] or [0]) for i in range(nt)]); ZL=np.maximum(A.zlo,jp+1.5); ZL=np.convolve(np.pad(ZL,6,"edge"),np.ones(13)/13,"valid"); print("[ bottom border",ZL.min().round(1),ZL.max().round(1))
    print("[ top border",[(int(np.degrees(TH[k])),round(float(ZT[k]),1)) for k in range(0,nt,16)])
    TT,ZZ=np.meshgrid(TH,Z,indexing="ij"); ok=np.isfinite(R)&(ZZ<np.minimum(q,212)[:,None]-.4)&(ZZ>174.5); x=(TT-TH[0])/(TH[-1]-TH[0])*2-1; y=(ZZ-193)/23; VB=Ch.chebvander2d(x.ravel(),y.ravel(),[7,8]); oo=ok.ravel(); cf=np.linalg.lstsq(VB[oo],R.ravel()[oo],rcond=None)[0]; Bs=(VB@cf).reshape(nt,nz); res=np.where(ok,R-Bs,0.); print("[ base residual p50/95/max",np.percentile(np.abs(res[ok]),[50,95,100]).round(3))
    gg=lambda F: gc(gc(F,A.sigma/(68*radians(dt)),0),A.sigma/.35,1); T=Bs+gg(res)/np.maximum(gg(ok.astype(float)),1e-6)
# weight: 1 inside, 0 at the four borders
ss=lambda u: (lambda v: v*v*(3-2*v))(np.clip(u,0,1))
def bil(F,a,z):
    u=np.clip((a-TH[0])/(TH[1]-TH[0]),0,nt-1.001); v=np.clip((z-Z[0])/(Z[1]-Z[0]),0,nz-1.001); i=u.astype(int); j=v.astype(int); u=u-i; v=v-j; return (F[i,j]*(1-u)+F[i+1,j]*u)*(1-v)+(F[i,j+1]*(1-u)+F[i+1,j+1]*u)*v
NU,NV,X=160,60,2
def ring(ext,depth,cut):
    u=np.arange(-ext,NU+ext+1)/NU; v=np.arange(-ext,NV+ext+1)/NV; U,V=np.meshgrid(u,v,indexing="ij"); a=TA+(TB-TA)*U; zt_=np.interp(a,TH,ZT); zl=np.interp(a,TH,ZL); z=zl+(zt_-zl)*V; ea,eb=TA,TB
    rt=bil(T,a,z); w=ss((a-ea)*62/A.fade)*ss((eb-a)*62/A.fade)*ss((z-zl)/3.5)*ss((zt_-z)/1.5); rc=np.vectorize(ray)(a,z); rc=np.where(np.abs(rc-rt)<1.5,rc,rt); r=rt*w+rc*(1-w)
    I,J=np.meshgrid(np.arange(-ext,NU+ext+1),np.arange(-ext,NV+ext+1),indexing="ij"); dd=np.minimum(np.minimum(I,NU-I),np.minimum(J,NV-J))
    if cut: ro=r+1.0
    else: r=r+np.where(dd<0,-.05,.003*np.clip(1-dd/10,0,1)); ro=r
    c,s=np.cos(a),np.sin(a); dx,dy=-c,-s
    O=np.stack([CX+ro*c,ro*s,z],-1); N_=np.stack([CX+r*c+dx*depth,r*s+dy*depth,z],-1); n0,n1=a.shape; V3=np.concatenate([O.reshape(-1,3),N_.reshape(-1,3)]); Q=n0*n1; id_=np.arange(Q).reshape(n0,n1)
    q=lambda p0,p1,p2,p3: np.stack([p0,p1,p2,p3],-1).reshape(-1,4); a0,a1,a2,a3=id_[:-1,:-1],id_[1:,:-1],id_[1:,1:],id_[:-1,1:]; F=[q(a0,a1,a2,a3),q(a0+Q,a3+Q,a2+Q,a1+Q)]
    for b in(id_[:,0],id_[::-1,-1],id_[-1,:],id_[0,::-1]): F.append(q(b[:-1],b[:-1]+Q,b[1:]+Q,b[1:]))
    return V3,np.concatenate(F),(r,rc,w)
def mk(nm,V,F):
    m=bpy.data.meshes.new(nm); m.from_pydata(V.tolist(),[],F.tolist()); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    print("[",nm,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(signed=True),1)); b.to_mesh(m); b.free(); o=bpy.data.objects.new(nm,m); bpy.context.scene.collection.objects.link(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons),op; o.data=me
def dup(o): q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); return q
for nme,args in(("R",(-50,36,-37,20)),("L",(166,242,180,227))):
    print("[ ==",nme); setup(*args)
    VT,FT,(r,rc,w)=ring(X,A.depth+.4,False); k=w>.99; print("[ change vs current mm (core) p50/95/max",np.percentile(np.abs(r-rc)[k],[50,95,100]).round(3)); VC,FC,_=ring(0,A.depth,True)
    Tn=mk("_RS_T",VT,FT); Cu=mk("_RS_C",VC,FC)
    for o,p in((H,Tn),):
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
    for o in(Tn,Cu): bpy.data.objects.remove(o)
Bd.hide_set(hid[0]); Bd.hide_viewport=hid[1]
if A.save_as: bpy.ops.wm.save_as_mainfile(filepath=A.save_as,compress=False,copy=True); print("[ WROTE",A.save_as)
