"""Hat band rebuilt clean, 2026-12-27: V2 plush skin + ONE swept core (fill, wedge, flat base, lip) - ONE smooth hat clearance. Replaces the band of 2_fix / 5_ear_lip.
blender -b V3.blend --python 6_band_rebuild.py -- <out.blend or -> <npz dir> <V2.blend>     only V5_HatCuff changes (hat as left by 5_ear_lip)"""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"2_fix.py")).read(); exec(src[:src.index("# ---------------------------------------------------------------- 1 left ear")])   # helpers only
def ax1(x,w,f):      # f over a sliding window of 2w+1 along axis 0, edges repeated (no scipy in Blender)
    q=np.concatenate([np.repeat(x[:1],w,0),x,np.repeat(x[-1:],w,0)]); return f(np.stack([q[i:i+len(x)] for i in range(2*w+1)]))
def gaussian_filter1d(x,s,mode=None): w=int(4*s)+1; k=np.exp(-.5*(np.arange(-w,w+1)/s)**2); k/=k.sum(); return ax1(np.asarray(x,float),w,lambda q:np.tensordot(k,q,1))
maximum_filter1d=lambda x,k:ax1(np.asarray(x),k//2,lambda q:q.max(0)); minimum_filter1d=lambda x,k:ax1(np.asarray(x),k//2,lambda q:q.min(0))
def maximum_filter(x,k): return maximum_filter1d(maximum_filter1d(x,k[0]).T,k[1]).T
def gaussian_filter(x,s,mode=None): return gaussian_filter1d(gaussian_filter1d(x,s[0]).T,s[1]).T
V2=sys.argv[-1]; Tr=lambda o:(lambda v,t:BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True))(*arr(o)); U=lambda a:np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
with D.libraries.load(V2) as (s,d): d.objects=["V5_HatCuff"]
skin=d.objects[0]; W.collection.objects.link(skin); bpy.context.view_layer.update(); skin=[skin,cp(skin)][1]; D.objects.remove(d.objects[0]); P("V2 skin",stat(skin))
TH,TE,TX,TS=map(Tr,(hat,ear,head,skin)); A=np.arange(18.,242.1,.5); n=len(A); at=lambda a:int(round((a-A[0])*2)); g=lambda x,s:gaussian_filter1d(x,s*2,mode="nearest"); ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
def inw(t,a,z,r1=95.,miss=0.):
    h=t.ray_cast(Vector((*(C+U(a)*r1),z)),Vector((*-U(a),0)),r1-20)[0]; return float(np.hypot(h.x-C[0],h.y-C[1])) if h else miss
up_=lambda t,a,r:(lambda h:h.z if h else np.nan)(t.ray_cast(Vector((*(C+U(a)*r),245.)),Vector((0,0,1)),80)[0])
base=np.array([[pz(*(C+U(a)*r)) for r in(0.,1.)] for a in A]); bz=lambda i,r:base[i,0]+(base[i,1]-base[i,0])*r+.02      # base plane along a ray
# hat wall radius over (azimuth, z); only the wall the band touches, top 3 mm fades into the plush
Zw=np.arange(264.,299.1,.7); Rw=np.array([[inw(TH,a,z) for z in Zw] for a in A])
pl=np.array([[(O*2**.5+z-(C@b[:2]))/max(U(a)@b[:2],1e-3) for z in Zw] for a in A])                                    # radius where the 45 deg back cut meets that height
onwall=(Rw>57)&~((U(A).T@b[:2]>.05)[:,None]&(Rw>pl-1.5)&(np.abs(Rw-pl)<1.5)); 
for i in range(n):                                                                                                      # below the back cut there is no wall: carry it straight down
    k=np.where(onwall[i])[0]; Rw[i]=np.interp(Zw,Zw[k],Rw[i][k]) if len(k)>1 else np.nan
Rm=np.maximum.accumulate(maximum_filter(Rw,(3,3)),1); R=gaussian_filter(Rm,(3,2.5)); gap=np.interp(Zw,[295.5,299],[.12,-.3]); ex=np.maximum(0,Rm-R); ex[:,Zw>296]=0; R=R+gaussian_filter(maximum_filter(ex,(7,7)),(3,2.5))+gap[None]
wall=R[:,0]                                                                                                             # at the foot
rim=np.array([max(inw(TX,a,bz(i,60.)-.02),inw(TE,a,bz(i,62.)-.02)) for i,a in enumerate(A)]); P('raw rim',[(float(a),round(float(x),2)) for a,x in zip(A,rim) if 172<=a<=190]); ok=rim>52; P('head cut below the band at az',A[~ok].min(),A[~ok].max()); rim=np.interp(A,A[ok],rim[ok]); rim[(A>84)&(A<176)]=rim[at(176)]; rim=np.maximum(rim,g(rim,.6)); rim+=.2
hb=np.array([np.nanmin([up_(TH,a,r) for r in np.arange(min(rim[i],wall[i]-1.),wall[i]-.3,.4)]+[999.]) for i,a in enumerate(A)])
L=g(minimum_filter1d(np.where(np.isfinite(hb)&(hb<270),hb,270),3),1.)
zb=np.array([min(L[i]-.12,99e9) if a<70 else np.nan for i,a in enumerate(A)]); zb[A>=176]=np.array([bz(i,wall[i])+.86 for i in np.where(A>=176)[0]]); q=np.isfinite(zb); zf=np.array([bz(i,wall[i]) for i in range(n)]); zb=zf+np.interp(A,A[q],(zb-zf)[q]); zb=zb-6.*ss((A-207)/1.5)     # past the ear nothing goes under the hat
rel=zb-np.array([bz(i,wall[i]) for i in range(n)])
P("az wall rim shelf-thickness",[(int(a),round(float(wall[at(a)]),1),round(float(rim[at(a)]),1),round(float(rel[at(a)]),2)) for a in(34,40,46,52,60,70,80,120,170,178,186,195,205,214,220,228)])
# plush underside: lowest point and its radius
Rs=np.arange(62,78,.25); zz=np.array([[up_(TS,a,r) for r in Rs] for a in A]); zz=np.where(np.isfinite(zz),zz,999.); zmin=g(zz.min(1),3.); rmin=g(Rs[zz.argmin(1)],5.)
P("az plush low z above base, r",[(int(a),round(float(zmin[at(a)]-bz(at(a),rmin[at(a)])),2),round(float(rmin[at(a)]),1)) for a in(34,40,52,70,120,170,186,205,214,222,228)])
# core sweep
rbk=(O*2**.5+262.3+1.2-.35+.2*2**.5)-C@b[:2]; A0,A1=34.,233.; secs=[]
lift=5.6*ss((A-211)/22.)+4.*ss((A-223)/8.)+5.5*ss((62-A)/27.)      # both ends run up into the plush, one smooth curve each
for i,a in enumerate(A):
    if a<A0 or a>A1: continue
    w=wall[i]; c=U(a)@b[:2]; ri=rim[i] 
    if c>.05: ri=min(ri,max(rbk/c,20.))
    ri=min(ri,w+.6) if a<150 else ri; e=ss((45-a)/9.); ri=ri*(1-e)+(w-.3)*e                       # right end: lip runs out against the hat wall
    if a>205: ri=max(ri,w-.3)
    dz=max(zmin[i]-bz(i,rmin[i])-lift[i],.0); f=ss((a-A0)/26.)*ss((A1-a)/18.); rm=(rmin[i]+.8)*f+(w+1.2)*(1-f); ro=max(rm-.6*dz,ri+.4); B0=lambda r:bz(i,r)+lift[i]; H=4.
    top=296.5; 
    q=[(ri,B0(ri)),(ro,B0(ro)),(ro+.6*H,B0(ro)+H),(w+4.5,max(B0(ro)+H+1.5,268.)),(w+4.5,top),(min(w-1.,ri),top),(min(w-1.,ri),B0(ri)+1.5),(ri,B0(ri)+1.3)]     # everything inside the hat is cut away below
    secs.append(np.array([(*(C+U(a)*r),z) for r,z in q]))
core=sweep("core",secs); P("core",stat(core))
# hat clearance
secs=[]
for i,a in enumerate(A):
    if a<21.or a>239.: continue
    z0=zb[i]; q=[(18.,z0),(wall[i],z0)]+[(R[i,j],max(z,z0+.01+.01*j)) for j,z in enumerate(Zw)]+[(18.,Zw[-1])]; secs.append(np.array([(*(C+U(a)*r),z) for r,z in q]))
H=sweep("clear",secs); P("clear",stat(H)); bo(H,slab(O+.2),'DIFFERENCE'); P("clear cut",stat(H))
new=bo(bo(skin,core,'UNION'),H,'DIFFERENCE'); P("band",stat(new,3000.))
# tidy: weld slivers, clean triangles, shade by real edges
bm=bmesh.new(); bm.from_mesh(new.data); 
for how in(('BEAUTY','BEAUTY'),('BEAUTY','EAR_CLIP'),('SHORT_EDGE','EAR_CLIP'),('LONG_EDGE','BEAUTY'),('FIXED','EAR_CLIP')):      # a triangulation that keeps every edge on 2 faces
    b2=bm.copy(); bmesh.ops.triangulate(b2,faces=[f for f in b2.faces if len(f.verts)>3],quad_method=how[0],ngon_method=how[1]); be=[e for e in b2.edges if not e.is_manifold]; bad=len(be); P("triangulate",how,bad)
    if not bad: break
    bm.verts.ensure_lookup_table(); b2.verts.index_update(); pk=set()
    for e in be: x,y=[bm.verts[v.index] for v in e.verts]; pk|={f for f in x.link_faces if len(f.verts)>3 and f in y.link_faces}
    P("poke",len(pk)); bmesh.ops.poke(bm,faces=list(pk))      # same diagonal wanted twice: give those faces a centre point
bm.free(); bm=b2
P("tidy: nonmanifold",sum(not e.is_manifold for e in bm.edges),"faces",len(bm.faces)); bm.normal_update(); fl=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>np.radians(170)]; P("folded edges",len(fl),[[round(x,1) for x in e.verts[0].co] for e in fl[:8]]); bm.to_mesh(new.data); bm.free()
v,t=arr(new); Mi=np.linalg.inv(np.array(band.matrix_world)); m=new.data; m.vertices.foreach_set("co",(v@Mi[:3,:3].T+Mi[:3,3]).ravel()); m.update(); mats=[x for x in band.data.materials]; old=band.data; nm=old.name; m.materials.clear(); m.materials.append(mats[0]); band.data=m; D.objects.remove(new); D.meshes.remove(old); m.name=nm
m.polygons.foreach_set("material_index",[0]*len(m.polygons)); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); m.set_sharp_from_angle(angle=np.radians(25)); P("final",stat(band))
for o in [o for o in W.collection.objects if o.name.split(".")[0] in("cp","half","core","clear","slab")]: D.objects.remove(o)
os.makedirs(ND,exist_ok=True)
for k,o in dict(Head=head,EarL=ear,EarR=earR,Hat=hat,Brim=brim,Cuff=band,ArmL=armL,ArmR=armR,Body=body,**{"Biscuit"+q:G("V6_Biscuit"+q) for q in("L1","L2","R1","R2")}).items(): v,t=arr(o); np.savez(os.path.join(ND,k+".npz"),v=v,t=t)
P("objects",len(D.objects)); bpy.ops.outliner.orphans_purge(do_recursive=True)
if OUT!="-": bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True); P("SAVED",OUT)
