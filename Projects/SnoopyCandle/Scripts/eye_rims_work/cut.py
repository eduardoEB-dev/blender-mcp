# Rim band rebuild on _TMP_Head_V5SmoothEyes_EyeRims (fresh copy of UpperFace + rim ngons triangulated).
# Projection along eye axis a; zone = face-level verts 0.2..RZ mm off eyes; CDT refill; heights = robust MLS of outer face.
# Globals: OBJ, RZ, RZ_LOW, SP, SIG, RAD, TUK, CZ, MINC, OUTNPZ
import bpy, bmesh, numpy as np, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt
t0=time.time()
ob=bpy.data.objects[OBJ]; assert bpy.context.mode=='OBJECT' and ob.matrix_world.is_identity; me=ob.data
def wb(o): M=o.matrix_world; return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
EYES=['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome']
OTH=['V5_PlushNose','V5_GlueKey12','V5_GlueKey13','V5_PlushEarL','V5_PlushEarR','_TMP_Hat_GreenCurve']
TE=[wb(bpy.data.objects[n]) for n in EYES]; TO=[wb(bpy.data.objects[n]) for n in OTH]; TN=wb(bpy.data.objects['V5_PlushNose'])
ALLT=TE+TO
a=np.array(AX,float); a/=np.linalg.norm(a); av=Vector(a); NW=Vector((0,-0.913,0.407)).normalized()
e1=np.cross(np.cross(a,[1,0,0]),a); e1/=np.linalg.norm(e1); e2=np.cross(a,e1)
DIRS=[NW,Vector((0,-1,0.12)).normalized(),Vector((0,-1,-0.15)).normalized(),Vector((-0.3,-0.95,0.1)).normalized(),Vector((0.3,-0.95,0.1)).normalized()]
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.normal_update()
nv=len(bm.verts); V=np.array([v.co[:] for v in bm.verts]); VN=np.array([v.normal[:] for v in bm.verts])
box=(V[:,1]<-26)&(V[:,0]>414)&(V[:,0]<512)&(V[:,2]>222)&(V[:,2]<265.3)
ZB=(V[:,0]>XLO)&(V[:,0]<XHI)
dE=np.full(nv,99.); dO=np.full(nv,99.); dN=np.full(nv,99.); inside=np.zeros(nv,bool)
for i in np.nonzero(box)[0]:
    p=Vector(V[i]); dE[i]=min((t.find_nearest(p,12)[3] or 99) for t in TE)
    dO[i]=min((t.find_nearest(p,3)[3] or 99) for t in TO); dN[i]=TN.find_nearest(p,5)[3] or 99
    if dE[i]<2.5: inside[i]=all(any(t.ray_cast(p+dd*0.05,dd,40)[0] is not None for t in TE) for dd in DIRS)
seatv=np.zeros(nv,bool); ngv=np.zeros(nv,bool)
def seatf(f): c=f.calc_center_median(); return (f.normal.z>0.97 and c.z>255) or (c.z>259.5 and f.normal.dot(NW)<0.2 and c.y>-42)
SF=np.array([seatf(f) for f in bm.faces])
for f in bm.faces:
    if SF[f.index]:
        for v in f.verts: seatv[v.index]=True
    elif len(f.verts)>3:
        for v in f.verts: ngv[v.index]=True
P2=np.c_[V@e1,V@e2]; Hh=V@a
fl=box&~inside&~seatv&(dE>=0.4)&(VN@a>0.45)
par=np.arange(nv)
def find(x):
    r=x
    while par[r]!=r: r=par[r]
    while par[x]!=r: par[x],x=r,par[x]
    return r
for e in bm.edges:
    u_,v_=e.verts[0].index,e.verts[1].index
    if fl[u_] and fl[v_]:
        ru,rv=find(u_),find(v_)
        if ru!=rv: par[ru]=rv
lab=np.array([find(i) if fl[i] else -1 for i in range(nv)]); ul,cnt=np.unique(lab[lab>=0],return_counts=True)
samp=fl&np.isin(lab,ul[cnt>=MINC])&(dE>=0.6)&(dO>1.0)
si=np.nonzero(samp)[0]; kd=KDTree(len(si))
for k,i in enumerate(si): kd.insert((P2[i,0],P2[i,1],0),k)
kd.balance()
def _rob(q,href,excl=-1):
    nb=kd.find_range((q[0],q[1],0),RAD)
    j=si[[k for _,k,_ in nb]]; j=j[(np.abs(Hh[j]-href)<2.5)&(j!=excl)]
    if len(j)<4: return np.nan
    d=P2[j]-q; g=np.exp(-np.sum(d*d,1)/(2*SIG**2)); A=np.c_[np.ones(len(j)),d]; y=Hh[j]; rw=np.ones(len(j))
    for it in range(4):
        ww=np.sqrt(g*rw)
        if ww.sum()<1e-6: return np.nan
        c,*_=np.linalg.lstsq(A*ww[:,None],y*ww,rcond=None); r=y-A@c; rw=np.where(np.abs(r)<TUK,(1-(r/TUK)**2)**2,0)
    return c[0]
_res=np.array([Hh[i]-_rob(P2[i],Hh[i],i) for i in si])
_inl=np.isfinite(_res)&(np.abs(_res)<INL)
print('samples',len(si),'inliers',_inl.sum())
si=si[_inl]; kd=KDTree(len(si))
for k,i in enumerate(si): kd.insert((P2[i,0],P2[i,1],0),k)
kd.balance()
def mls(q,href,de):
    nb=kd.find_range((q[0],q[1],0),3*SIG)
    if len(nb)<5: return np.nan
    j=si[[k for _,k,_ in nb]]; j=j[np.abs(Hh[j]-href)<2.5]
    if len(j)<5: return np.nan
    d=P2[j]-q; g=np.exp(-np.sum(d*d,1)/(2*SIG**2)); A=np.c_[np.ones(len(j)),d,d[:,0]**2,d[:,0]*d[:,1],d[:,1]**2] if len(j)>=12 else np.c_[np.ones(len(j)),d]
    ww=np.sqrt(g); c,*_=np.linalg.lstsq(A*ww[:,None],Hh[j]*ww,rcond=None)
    return c[0]
cheekok=(V[:,2]>236.5)|(dE<RZ_LOW)
pre=box&ZB&~seatv&~ngv&(dE<RZ)&(dO>1.2)&(dN>1.5)&cheekok&(~inside|(dE<1.2))
fit=np.full(nv,np.nan)
for i in np.nonzero(pre)[0]: fit[i]=mls(P2[i],Hh[i],dE[i])

sd=Hh-fit
steepF={f for f in bm.faces if not SF[f.index] and np.dot(f.normal,a)<0.5}
cross=[]
for e in bm.edges:
    i,j=e.verts[0].index,e.verts[1].index
    if not (np.isfinite(sd[i]) and np.isfinite(sd[j])): continue
    if (sd[i]>0)==(sd[j]>0): continue
    if min(dE[i],dE[j])>=RZ: continue
    if not any(f in steepF for f in e.link_faces): continue
    cross.append(e)
newcut=set()
for e in cross:
    v0,v1=e.verts; s0,s1=sd[v0.index],sd[v1.index]; t=s0/(s0-s1)
    if t<0.03 or t>0.97:
        newcut.add(v0 if t<0.5 else v1); continue
    p=v0.co.lerp(v1.co,t)
    ne,nv_=bmesh.utils.edge_split(e,v0,t); nv_.co=p; newcut.add(nv_)
conn=0; skipf=0
for f in {f for v in newcut for f in v.link_faces}:
    cv=[v for v in f.verts if v in newcut]
    if len(cv)==2 and not any(e for e in f.edges if set(e.verts)==set(cv)):
        try: bmesh.ops.connect_verts(bm,verts=cv); conn+=1
        except Exception: skipf+=1
    elif len(cv)>2: skipf+=1
big=[f for f in bm.faces if len(f.verts)>3 and any(v in newcut for v in f.verts)]
bmesh.ops.triangulate(bm,faces=big)
bm.normal_update()
nm=sum(1 for e in bm.edges if not e.is_manifold)
print('cross edges',len(cross),'cut verts',len(newcut),'connected',conn,'skipped faces',skipf,'nonmanifold',nm)
if nm==0:
    bm.to_mesh(me); me.update()
bm.free()
