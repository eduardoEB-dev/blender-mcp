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
print('deleted faces',len(delf),'excluded (crossing)',len(EXF),'fins',nfin)
bE=[e for e in bm.edges if e.is_boundary]; bV=sorted({v for e in bE for v in e.verts},key=lambda x:OI[x]); bid={v:i for i,v in enumerate(bV)}
B=np.array([[np.dot(v.co,e1),np.dot(v.co,e2)] for v in bV]); BH=np.array([np.dot(v.co,a) for v in bV])
segs=np.array([[bid[e.verts[0]],bid[e.verts[1]]] for e in bE]); A0=B[segs[:,0]]; A1=B[segs[:,1]]
print('boundary edges',len(bE))
def ins(P):
    cr=np.zeros(len(P),int)
    for p,q in zip(A0,A1):
        cond=(p[1]>P[:,1])!=(q[1]>P[:,1]); xi=p[0]+(P[:,1]-p[1])*(q[0]-p[0])/np.where(q[1]-p[1]==0,1e-12,q[1]-p[1]); cr+=cond&(P[:,0]<xi)
    return cr%2==1
def segd(P):
    d=np.full(len(P),1e9); ab=A1-A0; L2=np.maximum((ab**2).sum(1),1e-12)
    for k in range(len(A0)):
        t=np.clip(((P-A0[k])@ab[k])/L2[k],0,1); d=np.minimum(d,np.linalg.norm(P-(A0[k]+t[:,None]*ab[k]),axis=1))
    return d
lo=B.min(0); hi=B.max(0); pts=[]
for j,yy in enumerate(np.arange(lo[1],hi[1]+SP,SP*np.sqrt(3)/2)):
    xs=np.arange(lo[0]+(SP/2 if j%2 else 0),hi[0]+SP,SP); pts.append(np.c_[xs,np.full(len(xs),yy)])
P=np.vstack(pts); P=P[ins(P)]; P=P[segd(P)>0.6*SP]
kb=KDTree(len(B))
for i,b in enumerate(B): kb.insert((b[0],b[1],0),i)
kb.balance()
HP=np.array([mls(p,BH[kb.find((p[0],p[1],0))[1]],9) for p in P])
print('lattice',len(P),'nan fit',int(np.isnan(HP).sum()))
allp=np.vstack([B,P]); res=delaunay_2d_cdt([Vector(p) for p in allp],[tuple(map(int,s)) for s in segs],[],0,1e-7,True)
assert len(res[0])==len(allp),('cdt added verts',len(res[0]),len(allp))
tris=np.array([t for t in res[2] if len(t)==3]); tris=tris[ins(allp[tris].mean(1))]
q=allp[tris]; cr=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]); tris[cr<0]=tris[cr<0][:,::-1]
newv=[bm.verts.new(Vector(p[0]*e1+p[1]*e2+(0 if np.isnan(h) else h)*a)) for p,h in zip(P,HP)]; allv=bV+newv
nf=0; fail=0; NEWF=[]
skip=0
for t in tris:
    vs=[allv[k] for k in t]
    ex=[bm.edges.get((vs[i],vs[(i+1)%3])) for i in range(3)]
    if any(e is not None and len(e.link_faces)>=2 for e in ex): skip+=1; continue
    try: f=bm.faces.new(vs); f.smooth=False; nf+=1; NEWF.append(f)
    except ValueError: fail+=1
print('tris skipped (edge already 2 faces)',skip)
keep=[i for i,v in enumerate(newv) if v.link_edges]
for v in newv:
    if not v.link_edges: bm.verts.remove(v)
newv=[newv[i] for i in keep]; P=P[keep]; HP=HP[keep]
print('new faces',nf,'fail',fail)
bfit=np.array([mls(b,h,9) for b,h in zip(B,BH)]); mis=np.where(np.isfinite(bfit),BH-bfit,0.0)
np.savez(OUTNPZ.replace('.npz','_b.npz'),B3=np.array([v.co[:] for v in bV]),mis=mis,bfit=bfit)
nodes=bV+newv; nid={v:i for i,v in enumerate(nodes)}; nb=len(bV)
E=np.array([(nid[e.verts[0]],nid[e.verts[1]]) for v in newv for e in v.link_edges if e.verts[0] in nid and e.verts[1] in nid])
deg=np.bincount(E.ravel(),minlength=len(nodes)).astype(float)
corr=np.zeros(len(nodes)); corr[:nb]=mis
for _ in range(2000):
    acc=np.zeros(len(nodes)); np.add.at(acc,E[:,0],corr[E[:,1]]); np.add.at(acc,E[:,1],corr[E[:,0]]); corr[nb:]=(acc/np.maximum(deg,1))[nb:]
hab=np.concatenate([BH,np.where(np.isnan(HP),np.nan,HP+corr[nb:])])
nanm=np.isnan(hab)
if nanm.any():
    hab[nanm]=np.nanmean(hab); fr=np.nonzero(nanm)[0]
    for _ in range(1500):
        acc=np.zeros(len(nodes)); np.add.at(acc,E[:,0],hab[E[:,1]]); np.add.at(acc,E[:,1],hab[E[:,0]]); hab[fr]=(acc/np.maximum(deg,1))[fr]
for v,p,h in zip(newv,P,hab[nb:]): v.co=Vector(p[0]*e1+p[1]*e2+h*a)
pulled=0
for v in newv:
    for t in ALLT:
        r=t.find_nearest(v.co,1.0)
        if r[0] is not None and (v.co-r[0]).dot(r[1])<0.05:
            hit=t.ray_cast(v.co+av*3,-av,6.0)
            if hit[0] is not None: v.co=hit[0]+av*0.05; pulled+=1
print('new verts pulled out of parts',pulled)
bm.normal_update()
nset=set(nodes)
be_=[e for e in bm.edges if e.is_boundary and (e.verts[0] in nset or e.verts[1] in nset)]
if be_:
    r_=bmesh.ops.holes_fill(bm,edges=be_,sides=12); print('holes filled',len(r_['faces']))
    bmesh.ops.triangulate(bm,faces=r_['faces'])
bm.normal_update()
print('open edges total',sum(1 for e in bm.edges if e.is_boundary))
NS=set(NEWF)
for _r in range(4):
    bad=[e for e in bm.edges if not e.is_manifold and not e.is_boundary]
    if not bad: break
    kill={f for e in bad for f in e.link_faces if f in NS and f.is_valid}
    # also remove new faces sharing a vert with the bad edge to give holes_fill room
    kill|={f for e in bad for v in e.verts for f in v.link_faces if f in NS and f.is_valid}
    bmesh.ops.delete(bm,geom=list(kill),context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    be2=[e for e in bm.edges if e.is_boundary]
    r2=bmesh.ops.holes_fill(bm,edges=be2,sides=16); bmesh.ops.triangulate(bm,faces=r2['faces']); NS|=set(r2['faces'])
    print('nm repair',_r,'bad',len(bad),'killed',len(kill),'refilled',len(r2['faces']),'open',sum(1 for e in bm.edges if e.is_boundary))
NEWF=[f for f in NS if f.is_valid]
bm.normal_update()
nme=[e for e in bm.edges if not e.is_manifold]; nm=len(nme); print('nm sample',[([round(x,2) for x in (e.verts[0].co+e.verts[1].co)/2],len(e.link_faces)) for e in nme[:8]])
flip=sum(1 for f in NEWF if f.is_valid and np.dot(f.normal,a)<0)
print('nonmanifold',nm,'new faces flipped',flip,'of',len(NEWF),'boundary mismatch max %.3f p95 %.3f'%(np.abs(mis).max(),np.percentile(np.abs(mis),95)))
np.savez(OUTNPZ,V=V,dE=dE,Z=Z,fit=fit,inside=inside,samp=samp)
if nm==0 or FORCE:
    bm.to_mesh(me); me.update()
else: print('NOT WRITTEN')
bm.free()
print('verts',len(me.vertices),'t %.0fs'%(time.time()-t0))
