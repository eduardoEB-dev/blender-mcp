"""Rebuild head top band (under brim) + hat bottom band (above brim).
cwd = folder with front/shape.npz, front/B.npz, ear/smp.npz, ear/shape.npz: blender -b in.blend --python 4_build.py -- --save-as X"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=sys.argv[sys.argv.index("--save-as")+1]; CX=460.; ZTOP=264.981
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
sc=bpy.context.scene.collection; tmp=[]; s=np.load("front/shape.npz")
def mk(co,F):
    m=bpy.data.meshes.new("_b"); m.from_pydata(np.asarray(co).tolist(),[],[list(map(int,x)) for x in F]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces,ngon_method="EAR_CLIP"); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    assert all(e.is_manifold for e in b.edges); b.to_mesh(m); b.free(); o=bpy.data.objects.new("_b",m); sc.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons),op; o.data=me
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
def bil(T,Y,R,t,y):
    x=np.clip((t-T[0])/(T[1]-T[0]),0,len(T)-1.001); v=np.clip((y-Y[0])/(Y[1]-Y[0]),0,len(Y)-1.001); i=x.astype(int); j=v.astype(int); a,b=x-i,v-j
    return (R[i,j]*(1-a)+R[i+1,j]*a)*(1-b)+(R[i,j+1]*(1-a)+R[i+1,j+1]*a)*b
def band(th,ro,zo,ri,zi):   # arrays (nt,nz): outer and inner sheet
    nt,nz=ro.shape; a=np.radians(th)[:,None]; f=lambda r,z: np.stack([CX+r*np.cos(a),r*np.sin(a),z],-1).reshape(-1,3); I=np.arange(nt*nz).reshape(nt,nz); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); K=nt*nz; F=[*q,*(q[:,::-1]+K)]
    for b in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): F+=list(np.stack([b[:-1],b[:-1]+K,b[1:]+K,b[1:]],-1))
    return mk(np.vstack([f(ro,zo),f(ri,zi)]),F)
# ---- head
H=bpy.data.objects["V5_Head"]; info(H,"old"); t,zh,R=s["t"],s["zh"],s["head"]; T0,T1=229.,347.; Z0=261.6
g=lambda x,y: bil(t,zh,R,np.clip(x,t[0],343.2),np.clip(y,zh[0],zh[-1]))+np.clip(x-343.2,0,9)*(bil(t,zh,R,np.full_like(x,343.2),np.clip(y,zh[0],zh[-1]))-bil(t,zh,R,np.full_like(x,341.7),np.clip(y,zh[0],zh[-1])))/1.5
def hp(cut):
    th=np.arange(T0 if cut else T0-.6,T1+.01,.2); z=np.linspace(Z0,ZTOP,14) if cut else np.r_[Z0-.4,Z0-.2,np.linspace(Z0,ZTOP,14)]; TT,ZZ=np.meshgrid(th,z,indexing="ij"); r=g(TT,ZZ)
    if cut: ZZ=ZZ.copy(); ZZ[:,-1]=ZTOP+3; return band(th,r+1.5,ZZ,r-2.4,ZZ)
    e=(TT<T0-.01)|(ZZ<Z0-.01); r=r+np.where(e,-.05,.003); return band(th,r,ZZ,r-np.where(TT<T0-.01,.9,2.8),ZZ)
C,P=hp(True),hp(False)
f=np.load("ear/smp.npz"); q=np.load("ear/shape.npz"); fr=f["ER_fr"]; N,cen,ex,ey=fr[:3],fr[4:7],fr[7:10],fr[10:13]; O=q["ER_O"]; n=np.roll(O,-1,0)-np.roll(O,1,0); n/=np.linalg.norm(n,axis=1)[:,None]; O=O+np.stack([n[:,1],-n[:,0]],1)*.17
K=len(O); i=np.arange(K); j=(i+1)%K; w=lambda h: cen+np.outer(O[:,0],ex)+np.outer(O[:,1],ey)+N*h; pk=mk(np.vstack([w(-.17),w(60.)]),[i[::-1],i+K]+[(x,y,y+K,x+K) for x,y in zip(i,j)])
for o in(C,P): boo(o,pk,"DIFFERENCE")
# anything beyond the pocket goes away
for o in(C,P):
    b=bmesh.new(); b.from_mesh(o.data); seen=set(); G=[]
    for v in b.verts:
        if v in seen: continue
        k=[v]; gg=[v]; seen.add(v)
        while k:
            for e in k.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); k.append(y); gg.append(y)
        G.append(gg)
    G.sort(key=len); print("[ band pieces",[len(x) for x in G]); [bmesh.ops.delete(b,geom=x,context="VERTS") for x in G[:-1]]; b.to_mesh(o.data); b.free()
th=np.arange(218.,229.41,.2); z=np.r_[np.linspace(Z0,ZTOP,14),ZTOP+2]; TT,ZZ=np.meshgrid(th,z,indexing="ij"); wt=np.clip((TT-218)/3,0,1)*np.clip((ZZ-261.5)/.6,0,1)
SH=band(th,g(TT,ZZ)+2.,ZZ,g(TT,ZZ)+.02*(1-wt),ZZ); boo(H,SH,"DIFFERENCE")   # shave the proud step at the left end
boo(H,C,"DIFFERENCE"); boo(H,P,"UNION"); info(H,"new")
# ---- hat
A=bpy.data.objects["_TMP_Hat_GreenCurve"]; info(A,"old",0); t,hh,R=s["T"],s["hh"],s["hat"]; b_=np.load("front/B.npz"); BR=BVHTree.FromPolygons(b_["c"].tolist(),b_["t"].tolist()); T0,T1=237.,379.; HT=7.
def bz(TT,r):
    z=np.empty(r.shape)
    for k in np.ndindex(r.shape):
        a=np.radians(TT[k]); p=BR.ray_cast(Vector((CX+r[k]*np.cos(a),r[k]*np.sin(a),283)),Vector((0,0,-1)))[0]; z[k]=p.z if p else np.nan
    assert np.isfinite(z).all(),np.argwhere(~np.isfinite(z))[:5]; return z
def ap(cut):
    th=np.arange(T0,T1+.01,.2) if cut else np.arange(T0-.6,T1+.61,.2); h=np.linspace(0,HT,29) if cut else np.r_[np.linspace(0,HT,29),HT+.25,HT+.5]; TT,HH=np.meshgrid(th,h,indexing="ij"); r=bil(t,hh,R,TT,HH); z63=np.array([bz(TT[:,:1],np.full((len(th),1),63.))])[0]; ZZ=z63+HH
    e=(TT<T0-.01)|(TT>T1+.01)|(HH>HT+.01); ri=r-(5. if cut else 5.4)
    if cut: ZZ=ZZ.copy(); ZZ[:,0]-=1.5; return band(th,r+1.5,ZZ,ri,ZZ)
    r=r+np.where(e,-.05,.003); zo,zi=ZZ.copy(),ZZ.copy(); zo[:,0]=bz(TT[:,:1],r[:,:1])[:,0]+.01; zi[:,0]=bz(TT[:,:1],ri[:,:1])[:,0]+.01; return band(th,r,zo,ri,zi)
C,P=ap(True),ap(False); boo(A,C,"DIFFERENCE"); boo(A,P,"UNION"); info(A,"new")
for o in tmp: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE",out)
