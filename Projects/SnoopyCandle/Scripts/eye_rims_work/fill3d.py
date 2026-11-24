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
lev=np.isfinite(fit)&(Hh>=fit-0.3); up=np.isfinite(fit)&(Hh>=fit-0.01)
Z=pre&lev&((dE>=0.2)|(Hh>=fit-0.1))
# fade band: ease kept face-level verts (not in zone) onto the same fit, weight 1 at RZ -> 0 at RZ+FB
ss_=lambda x: np.where(x<=0,0,np.where(x>=1,1,x*x*(3-2*x)))
ext=box&ZB&~seatv&~ngv&~inside&(dE>=0.6)&(dE<RZ+FB)&(dO>1.2)&(dN>1.5)&((V[:,2]>236.5)|(dE<RZ_LOW+FB))&~Z
nrel=0; mx=0
for i in np.nonzero(ext)[0]:
    f_=fit[i] if np.isfinite(fit[i]) else mls(P2[i],Hh[i],dE[i])
    if not np.isfinite(f_) or Hh[i]<f_-0.3: continue
    rz=RZ if V[i,2]>236.5 else RZ_LOW
    wgt=float(ss_((rz+FB-dE[i])/FB)); dh=float(np.clip((f_-Hh[i])*wgt,-0.3,0.3))
    if abs(dh)>1e-5:
        bm.verts[i].co=bm.verts[i].co+av*dh; nrel+=1; mx=max(mx,abs(dh))
print('fade band verts moved',nrel,'max %.3f'%mx)
print('zone verts',Z.sum(),'(contact<0.2 at face level',(Z&(dE<0.2)).sum(),') t %.0fs'%(time.time()-t0))
dset={f.index for f in bm.faces if not SF[f.index] and any(Z[v.index] for v in f.verts) and (all(up[v.index] for v in f.verts) if np.dot(f.normal,a)<0.5 else all(lev[v.index] for v in f.verts))}
EXF=set(); X_=[]
for it in range(12):
    cur=dset-EXF
    if globals().get('FILL3D'): X_=[]; break
    be=[e for e in bm.edges if sum(1 for f in e.link_faces if f.index in cur)==1 and len(e.link_faces)==2]
    vi=np.array([[e.verts[0].index,e.verts[1].index] for e in be]); uv_,inv=np.unique(vi.ravel(),return_inverse=True)
    r=delaunay_2d_cdt([Vector(P2[k]) for k in uv_],[tuple(x) for x in inv.reshape(-1,2).tolist()],[],0,1e-7,True)
    X_=[np.array(r[0][k]) for k in range(len(uv_),len(r[0]))]
    print('iter',it,'boundary crossings',len(X_))
    if X_: open(OUTNPZ+'.log','a').write(str(it)+' '+str([ [round(x,1) for x in V[np.argmin(np.sum((P2-q)**2,1))]] for q in X_[:12]])+chr(10))
    if not X_: break
    rr=(0.4*(1+it))**2
    for q in X_:
        near=np.sum((P2-q)**2,1)<rr
        if globals().get('GROW'):
            dset|={f.index for f in bm.faces if not SF[f.index] and any(near[v.index] for v in f.verts) and all((dE[v.index]>=0.2 or up[v.index]) and ZB[v.index] and box[v.index] for v in f.verts)}
            EXF|={fi for fi in cur if any(near[v.index] for v in bm.faces[fi].verts)} if it>=6 else set()
        else:
            EXF|={fi for fi in cur if any(near[v.index] for v in bm.faces[fi].verts)}
assert not X_, 'crossings remain'
np.save(OUTNPZ.replace('.npz','_exf.npy'),np.array([bm.faces[i].calc_center_median()[:] for i in EXF]).reshape(-1,3)); np.save(OUTNPZ.replace('.npz','_xq.npy'),np.array([[0,0]]))
dset-=EXF
if globals().get('DRY_ONLY'): bm.free(); raise ValueError('dry: excluded %d'%len(EXF))
OI={v:v.index for v in bm.verts}
OLDF=None
delf=[bm.faces[i] for i in dset]
bmesh.ops.delete(bm,geom=delf,context='FACES_ONLY')
for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
nfin=0
for _ in range(10):
    fins=[f for f in bm.faces if f.calc_area()<0.02 and sum(1 for e in f.edges if e.is_boundary)>=2]
    if not fins: break
    nfin+=len(fins); bmesh.ops.delete(bm,geom=fins,context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
OLDF=set(bm.faces)
print('deleted faces',len(delf),'excluded (crossing)',len(EXF),'fins',nfin)

# ---- 3D fill (no projection CDT): holes_fill -> refine -> 3D relax -> depth from fit + harmonic seam correction
for v in bm.verts: v.tag=False
OLD_L=bm.faces.layers.int.new('oldf')
for f in bm.faces: f[OLD_L]=1
bE=[e for e in bm.edges if e.is_boundary]
for e in bE:
    for v in e.verts: v.tag=True
r_=bmesh.ops.holes_fill(bm,edges=bE,sides=100000)
bmesh.ops.triangulate(bm,faces=r_['faces'],quad_method='BEAUTY',ngon_method='BEAUTY')
# new faces = faces whose all verts are boundary verts and that did not exist before: identify by not in OLDF
NF={f for f in bm.faces if f[OLD_L]==0}
print('3d fill faces',len(NF))
print('boundary edges',len(bE),'new faces after fill',len(NF))
assert len(NF)<20000
for k in range(8):
    inner=[e for e in {e for f in NF for e in f.edges} if len(e.link_faces)==2 and all(g in NF for g in e.link_faces) and e.calc_length()>SP*1.3]
    if not inner: break
    rr=bmesh.ops.subdivide_edges(bm,edges=inner,cuts=1,use_grid_fill=False)
    NF={f for f in bm.faces if f[OLD_L]==0}
    tr=bmesh.ops.triangulate(bm,faces=[f for f in NF if len(f.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
    NF={f for f in bm.faces if f[OLD_L]==0}
    ie=[e for e in {e for f in NF for e in f.edges} if len(e.link_faces)==2 and all(g in NF for g in e.link_faces)]
    rb=bmesh.ops.beautify_fill(bm,faces=list(NF),edges=ie)
    NF={f for f in bm.faces if f[OLD_L]==0}
bVs={v for v in bm.verts if v.tag}; print('boundary verts',len(bVs))
interior=[v for v in {v for f in NF for v in f.verts} if v not in bVs]
print('refined faces',len(NF),'interior verts',len(interior))
nodes=list(bVs)+interior; nid={v:i for i,v in enumerate(nodes)}; nb=len(bVs)
E=np.array([(nid[e.verts[0]],nid[e.verts[1]]) for e in {e for v in interior for e in v.link_edges} if e.verts[0] in nid and e.verts[1] in nid])
deg=np.bincount(E.ravel(),minlength=len(nodes)).astype(float)
X=np.array([v.co[:] for v in nodes])
for _ in range(400):
    acc=np.zeros_like(X); np.add.at(acc,E[:,0],X[E[:,1]]); np.add.at(acc,E[:,1],X[E[:,0]])
    X[nb:]=(acc/np.maximum(deg,1)[:,None])[nb:]
Q=np.c_[X@e1,X@e2]; H=X@a
bf=np.array([mls(Q[i],H[i],9) for i in range(nb)]); mis=np.where(np.isfinite(bf),H[:nb]-bf,0.0)
corr=np.zeros(len(nodes)); corr[:nb]=mis
for _ in range(1500):
    acc=np.zeros(len(nodes)); np.add.at(acc,E[:,0],corr[E[:,1]]); np.add.at(acc,E[:,1],corr[E[:,0]]); corr[nb:]=(acc/np.maximum(deg,1))[nb:]
nan=0
for i in range(nb,len(nodes)):
    f_=mls(Q[i],H[i],9)
    if np.isfinite(f_): H[i]=f_+corr[i]
    else: nan+=1
for i in range(nb,len(nodes)): nodes[i].co=Vector(Q[i,0]*e1+Q[i,1]*e2+H[i]*a)
print('fit nan interior',nan,'seam mismatch max %.3f p95 %.3f'%(np.abs(mis).max(),np.percentile(np.abs(mis),95)))
pulled=0
for v in interior:
    for t in ALLT:
        rr_=t.find_nearest(v.co,1.0)
        if rr_[0] is not None and (v.co-rr_[0]).dot(rr_[1])<0.05:
            v.co=rr_[0]+rr_[1]*0.06; pulled+=1
print('interior verts pushed out of parts',pulled)
for f in NF: f.smooth=False
bm.normal_update()
nme=[e for e in bm.edges if not e.is_manifold]; nm=len(nme)
flip=sum(1 for f in NF if f.is_valid and np.dot(f.normal,a)<0)
print('nonmanifold',nm,[([round(x,2) for x in (e.verts[0].co+e.verts[1].co)/2],len(e.link_faces)) for e in nme[:6]],'new faces flipped',flip,'of',len(NF))
if nm==0 or FORCE:
    bm.to_mesh(me); me.update()
else: print('NOT WRITTEN')
bm.free()
