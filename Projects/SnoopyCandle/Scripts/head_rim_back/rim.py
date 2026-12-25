"""Rebuild the outer skin of V5_Head right under the hat, back side, ear pocket to ear pocket.
Shape = low-passed original + (V2 - original) offset taken just below the damage; top = hat underside - clearance.
blender -b <src.blend> --python rim.py -- [--save-as X.blend] [--dump rim.npz]"""
import bpy,bmesh,sys,argparse,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import radians
ap=argparse.ArgumentParser(); ap.add_argument("--save-as"); ap.add_argument("--dump"); ap.add_argument("--expect-head",type=int,default=1027169)
ap.add_argument("--gap",type=float,default=.1); ap.add_argument("--depth",type=float,default=2.4); ap.add_argument("--band",type=float,default=17); ap.add_argument("--dmg",type=float,default=7)
ap.add_argument("--earR",type=float,default=.12); ap.add_argument("--earL",type=float,default=.12); ap.add_argument("--fur",type=float,default=2.0); A=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
CX=460.; OFF=np.array([254.88,-240.58,112.48])
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
def bvh(nm,sh=0):
    o=bpy.data.objects[nm]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]+sh
    m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    q=co[t].mean(1); t=t[(q[:,2]>225)&(q[:,2]<272)&(q[:,1]>-15)]; u,i=np.unique(t,return_inverse=True); return BVHTree.FromPolygons(co[u].tolist(),i.reshape(-1,3).tolist())
Ho=bpy.data.objects["V5_Head"]; assert len(Ho.data.polygons)==A.expect_head,len(Ho.data.polygons)
H=bvh("V5_Head"); O=bvh("ChubbyBeagle_FULL_ORIGINAL_Scaled",OFF); G=bvh("_TMP_Hat_GreenCurve")
TH=np.radians(np.arange(12,190.01,.35)); Z=np.arange(232,266.01,.35); nt,nz=len(TH),len(Z)
def samp(b,r0):
    R=np.full((nt,nz),np.nan)
    for i,a in enumerate(TH):
        c,s=np.cos(a),np.sin(a)
        for j,z in enumerate(Z):
            p=b.ray_cast(Vector((CX+r0*c,r0*s,z)),Vector((-c,-s,0)))[0]
            if p: R[i,j]=np.hypot(p.x-CX,p.y)
    return R
RH=samp(H,80); RO=samp(O,80)
# hat underside height at (theta, r)
def hatz(a,r):
    p=G.ray_cast(Vector((CX+r*np.cos(a),r*np.sin(a),252)),Vector((0,0,1)))[0]; return p.z if p else np.nan
def gs(F,sig,ax,mode=None):
    """nan-aware gaussian"""
    n=int(4*sig)+1; k=np.exp(-.5*(np.arange(-n,n+1)/sig)**2); F=np.moveaxis(F,ax,-1); ok=~np.isnan(F); F0=np.where(ok,F,0.)
    conv=lambda x: np.apply_along_axis(lambda v: np.convolve(np.pad(v,n),k,"valid"),-1,x)
    return np.moveaxis(conv(F0)/np.maximum(conv(ok.astype(float)),1e-9),-1,ax)
# pocket walls: y = quadratic(x,z) fitted to the real walls deeper in, carried out to the skin
def wall(xs,y0,zs,nm):
    P=[]
    for x in xs:
        for z in zs:
            p=H.ray_cast(Vector((x,y0,z)),Vector((0,1,0)))[0]
            if p: P.append((x,p.y,z))
    P=np.array(P); x0,z0=xs[0],250.; B=lambda x,z: np.stack([np.ones_like(x),x-x0,z-z0,(z-z0)**2,(x-x0)*(z-z0),(z-z0)**3],-1); ok=np.ones(len(P),bool)
    for _ in range(12): c=np.linalg.lstsq(B(P[ok,0],P[ok,2]),P[ok,1],rcond=None)[0]; r=np.abs(B(P[:,0],P[:,2])@c-P[:,1]); ok=r<max(.1,2.5*np.median(r))
    print("[ wall",nm,"used",ok.sum(),"of",len(P),"resid p50/p95 mm",np.percentile(r[ok],[50,95]).round(3)); return lambda x,z: float(B(np.array([x]),np.array([z]))@c)if 0 else float((B(np.array([x],float),np.array([z],float))@c)[0])
wR=wall(np.arange(509.5,515,.5),10,np.arange(244,262.5,.4),"R"); wL=wall(np.arange(400.5,404.6,.5),-7,np.arange(240,259,.4),"L")
def rO(a,z):
    p=H.ray_cast(Vector((CX+80*np.cos(a),80*np.sin(a),z)),Vector((-np.cos(a),-np.sin(a),0)))[0]; r=np.hypot(p.x-CX,p.y) if p else 0; return r
def ang(w,a0,side):
    e=[]
    for z in Z:
        a=radians(a0); rr=rO(a+side*radians(1.5),min(z,258)) or 58
        if z>258: rr-=.27*(z-258)
        for _ in range(30): a=np.arcsin(np.clip(w(CX+rr*np.cos(a),z)/rr,-1,1)) if side>0 else np.pi-np.arcsin(np.clip(w(CX+rr*np.cos(a),z)/rr,-1,1))
        e.append(a)
    e=np.array(e); v=(Z>241)&(Z<264); k=np.exp(-.5*((Z[:,None]-Z[None])/1.)**2); return np.array([np.polyval(np.polyfit(Z-z,e,1,w=np.sqrt(k[q]*np.where(v,1,1e-6))),0) for q,z in enumerate(Z)])
eR,eL=ang(wR,19,1)+A.earR/60,ang(wL,181,-1)-A.earL/60
for n,e in(("R",eR),("L",eL)): print("[ end",n,[(round(float(z),1),round(float(np.degrees(v)),2)) for z,v in list(zip(Z,e))[24::8]])
inside=(TH[:,None]>eR+radians(.3))&(TH[:,None]<eL-radians(.3))
# top height
def top(a,r):
    z=hatz(a,r); return z-A.gap if z<265.3 else np.nan
zt=np.array([np.nanmin([top(a,r) for r in(57.5,58.5,59.5)]) if any(np.isfinite(top(a,r)) for r in(57.5,58.5,59.5)) else np.nan for a in TH])
g=np.isfinite(zt); print("[ hat found theta",np.degrees(TH[g]).min(),np.degrees(TH[g]).max()); ztf=np.interp(TH,TH[g],zt[g])
# original low-pass, above last good row continued by slope
RO2=RO.copy()
for i in range(nt):
    d=np.abs(np.diff(RO[i],prepend=RO[i,0])); k=np.where((Z>245)&((d>.8)|np.isnan(RO[i])))[0]; last=(k[0]-2) if len(k) else nz-1
    last=min(last,int(np.searchsorted(Z,ztf[i]))); s=slice(last-14,last); c=np.polyfit(Z[s],RO[i,s],1); RO2[i,last:]=np.polyval(c,Z[last:])
# near the pockets the original turns into the ears: continue the head skin along theta instead
def extend(F,m,w):
    F=F.copy()
    for j in range(nz):
        for e,sd in((eR[j],1),(eL[j],-1)):
            u=(TH-e)*sd; fit=(u>radians(m))&(u<radians(m+w))&np.isfinite(F[:,j]); c=np.polyfit(u[fit],F[fit,j],1); q=(u<=radians(m))&(u>radians(-8)); F[q,j]=np.polyval(c,u[q])
    return F
RO2=extend(RO2,3,8); inside=(TH[:,None]>eR-radians(6))&(TH[:,None]<eL+radians(6)); seen=(TH[:,None]>eR+radians(.4))&(TH[:,None]<eL-radians(.4))
sz=A.fur/.35; st_=A.fur/(60*radians(.35))

# linear-preserving at z ends: smooth residual to per-column line
def lp(F):
    B=np.empty_like(F)
    for i in range(nt): v=np.isfinite(F[i])&inside[i]&(Z>236); B[i]=np.polyval(np.polyfit(Z[v],F[i][v],2),Z) if v.sum()>20 else np.nan
    return B
B=lp(RO2); LO=B+gs(gs(np.where(inside,RO2-B,np.nan),st_,0),sz,1)
rel=ztf[:,None]-Z[None]
ok=seen&(rel>A.dmg)&(rel<A.dmg+8)&np.isfinite(RH)&(RH>53)
d=np.where(ok,RH-LO,np.nan); d0=np.nanmedian(d,1); print("[ V2-original offset mm pct",np.nanpercentile(d0,[0,5,50,95,100]).round(2))
g=np.isfinite(d0); d0=np.interp(TH,TH[g],d0[g]); d0=gs(d0[None],3/(60*radians(.35)),1)[0]
T=LO+d0[:,None]; T=np.where(np.isfinite(T),T,60.)
s=np.clip((rel-(A.dmg+2))/(A.band-1-(A.dmg+2)),0,1); w=s*s*(3-2*s)
RV=np.where(np.isfinite(RH)&(RH>53),RH,T); R=T*(1-w)+RV*w
def bil(F,a,z):
    x=np.clip((a-TH[0])/(TH[1]-TH[0]),0,nt-1.001); y=np.clip((z-Z[0])/(Z[1]-Z[0]),0,nz-1.001); i=int(x); j=int(y); u,v=x-i,y-j
    return (F[i,j]*(1-u)+F[i+1,j]*u)*(1-v)+(F[i,j+1]*(1-u)+F[i+1,j+1]*u)*v
def rv(a,z):
    p=H.ray_cast(Vector((CX+80*np.cos(a),80*np.sin(a),z)),Vector((-np.cos(a),-np.sin(a),0)))[0]; r=np.hypot(p.x-CX,p.y) if p else 0
    t=bil(T,a,z); return r if abs(r-t)<1.2 else t
NU,NV0=440,44
def surf(a,z,zt_):
    s=np.clip((zt_-z-(A.dmg+2))/(A.band-1-(A.dmg+2)),0,1); w=s*s*(3-2*s); return bil(T,a,z)*(1-w)+(rv(a,z)*w if w>0 else 0)
def ring(depth,inset,vlo,over_end,out):
    NV=NV0+vlo
    """closed grid solid. depth: skin thickness; over_end mm past pocket walls; out: cutter (outer face pushed out, top raised)"""
    P=np.zeros((2,NU+1,NV+1,3))
    for i in range(NU+1):
        u=i/NU; a_t=eR[-1]*(1-u)+eL[-1]*u; zt_=np.interp(a_t,TH,ztf); zc=zt_-A.band
        for j in range(NV+1):
            z=zc+(zt_-zc)*(j-vlo)/(NV-vlo); ea,eb=np.interp(z,Z,eR),np.interp(z,Z,eL); x=over_end/60; a=(ea-x)*(1-u)+(eb+x)*u
            aa=np.clip(a,ea+1e-4,eb-1e-4); r=surf(aa,z,zt_)
            # inward direction: pocket wall direction at both ends, radial elsewhere
            rd=np.array([-np.cos(a),-np.sin(a)]); q1=np.clip((a-ea)/radians(10),0,1); q2=np.clip((eb-a)/radians(10),0,1); q1=q1*q1*(3-2*q1); q2=q2*q2*(3-2*q2)
            dr=rd*min(q1,q2)
            if q1<1: dr=dr+np.array([-1,-.055])*(1-q1)
            if q2<1: dr=dr+np.array([1,.34])*(1-q2)
            dr/=np.linalg.norm(dr)
            if out: r2=r+1.5
            else: r2=r=r+(-.05 if j<vlo else .01*max(0,1-(j-vlo)/10))
            c=np.array([np.cos(a),np.sin(a)]); o=c*r; ip=o+dr*depth
            if inset: # keep the buried part off the pocket wall
                if i==0: ip=ip+np.array([0,inset])
                if i==NU: ip=ip+np.array([0,inset])
            o=c*r2; P[0,i,j]=[CX+o[0],o[1],z]; P[1,i,j]=[CX+ip[0],ip[1],z]
            if j==NV:
                for k in(0,1):
                    if out: P[k,i,j,2]=zt_+4
                    else:
                        h=G.ray_cast(Vector((P[k,i,j,0],P[k,i,j,1],252)),Vector((0,0,1)))[0]; zz=h.z-A.gap if h and h.z<265.3 else zt_; P[k,i,j,2]=min(zz,zt_+.3)
    V=P.reshape(-1,3); n1=NV+1; I=lambda k,i,j:(k*(NU+1)+i)*n1+j; F=[]
    for i in range(NU):
        for j in range(NV):
            F+=[(I(0,i,j),I(0,i+1,j),I(0,i+1,j+1),I(0,i,j+1)),(I(1,i,j),I(1,i,j+1),I(1,i+1,j+1),I(1,i+1,j))]
        F+=[(I(0,i,0),I(1,i,0),I(1,i+1,0),I(0,i+1,0)),(I(0,i,NV),I(0,i+1,NV),I(1,i+1,NV),I(1,i,NV))]
    for j in range(NV):
        F+=[(I(0,0,j),I(0,0,j+1),I(1,0,j+1),I(1,0,j)),(I(0,NU,j),I(1,NU,j),I(1,NU,j+1),I(0,NU,j+1))]
    return V,F
def obj(nm,V,F):
    m=bpy.data.meshes.new(nm); m.from_pydata(V.tolist(),[],F); bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    nm_=sum(not e.is_manifold for e in bm.edges); v=bm.calc_volume(signed=True)
    if v<0: bmesh.ops.reverse_faces(bm,faces=bm.faces); v=-v
    print("[",nm,"faces",len(bm.faces),"nonmanifold",nm_,"vol",round(v,1)); bm.to_mesh(m); bm.free()
    o=bpy.data.objects.new(nm,m); bpy.context.scene.collection.objects.link(o); return o
Tn=obj("_RIM_T",*ring(A.depth+.4,.05,2,0,False)); Cu=obj("_RIM_C",*ring(A.depth,0,0,.7,True))
if A.dump: np.savez(A.dump,TH=TH,Z=Z,RH=RH,RO=RO,R=R,T=T,ztf=ztf,eR=eR,eL=eL)
src=Ho.data; fc0=len(src.polygons)
for op,o in(("DIFFERENCE",Cu),("UNION",Tn)):
    md=Ho.modifiers.new("b","BOOLEAN"); md.operation=op; md.object=o; md.solver="MANIFOLD"; bpy.context.view_layer.update()
    ev=Ho.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(ev); Ho.modifiers.remove(md); assert len(me.polygons)>1000,op; Ho.data=me; print("[",op,len(me.polygons))
bm=bmesh.new(); bm.from_mesh(Ho.data); bm.verts.ensure_lookup_table(); drop=[]; seen=set(); sh=[]
for v in bm.verts:
    if v.index in seen: continue
    q=[v]; seen.add(v.index); n=0
    while q:
        x=q.pop(); n+=1
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); q.append(y)
    sh.append(n)
    if n<20: drop+=[v.index]
drop=[bm.verts[i] for i in drop]
for v0 in drop:
    q=[v0]; S={v0}
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in S: S.add(y); q.append(y)
    print("[ drop crumb",len(S),"at",[round(x,1) for x in list(S)[0].co]); bmesh.ops.delete(bm,geom=list(S),context="VERTS")
bm.to_mesh(Ho.data); print("[ RESULT faces",len(bm.faces),"nonmanifold",sum(not e.is_manifold for e in bm.edges),"shells",sorted(sh)[::-1][:6],"degenerate",sum(f.calc_area()<1e-9 for f in bm.faces),"vol",round(bm.calc_volume(),1)); bm.free()
b=bmesh.new(); b.from_mesh(src); print("[ old vol",round(b.calc_volume(),1)); b.free()
for o in(Tn,Cu): bpy.data.objects.remove(o)
assert Ho.data is not src
if A.save_as: bpy.ops.wm.save_as_mainfile(filepath=A.save_as,compress=False,copy=True); print("[ WROTE",A.save_as)
