# Lower-face (cheeks + jowls) smooth rebuild on a duplicate of _TMP_Head_V5SmoothEyes_EyeLSide.
# Frame/fields from field_f.py (field_f.npz). Protected: hat seats, every part contact (<1 mm, world space) + margin.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
F=np.load(FIELD); SPACING=1.0
assert bpy.context.mode=='OBJECT'
src=bpy.data.objects[SRCN]; NAME=NEWN
ob=bpy.data.objects.get(NAME)
if ob is None:
    ob=bpy.data.objects.new(NAME, src.data.copy()); ob.matrix_world=src.matrix_world.copy()
    for col in src.users_collection: col.objects.link(ob)
else:
    old=ob.data; ob.data=src.data.copy(); assert ob.data is not old and ob.data.users==1; bpy.data.meshes.remove(old)
ob.data.name=NAME; assert src.matrix_world.is_identity
c,nw,u,v=F['c'],F['nw'],F['u'],F['v']; G=float(F['G']); U0=float(F['U0']); V0=float(F['V0']); nu,nv=int(F['nu']),int(F['nv'])
def samp(M,pu,pv,fill):
    gi=(pu-U0)/G; gj=(pv-V0)/G; ok=(gi>=0)&(gi<nu-1)&(gj>=0)&(gj<nv-1)
    i0=np.clip(np.floor(gi).astype(int),0,nu-2); j0=np.clip(np.floor(gj).astype(int),0,nv-2); fi=np.clip(gi-i0,0,1); fj=np.clip(gj-j0,0,1)
    M=np.where(np.isfinite(M),M,fill)
    r=M[i0,j0]*(1-fi)*(1-fj)+M[i0+1,j0]*fi*(1-fj)+M[i0,j0+1]*(1-fi)*fj+M[i0+1,j0+1]*fi*fj
    return np.where(ok,r,fill), ok
ss=lambda x: np.where(x<=0,0,np.where(x>=1,1,x*x*(3-2*x)))
bm=bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
# --- cleanup of near-duplicate / degenerate geometry inside zone only
def zone_e(e):
    m=(e.verts[0].co+e.verts[1].co)/2; x=np.array(m)-c
    pu_,pv_=np.array([x@u]),np.array([x@v]); w,_=samp(F['Wz'],pu_,pv_,0); dp,_=samp(F['dP'],pu_,pv_,0); h0,_=samp(F['H0'],pu_,pv_,-1e3)
    return w[0]>0 and m.y<-20 and dp[0]>0.3 and abs(x@nw-h0[0])<0.3
reg=[e for e in bm.edges if zone_e(e)]
nv0=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=list({vv for e in reg for vv in e.verts}),dist=0.005); print('welded',nv0-len(bm.verts))
reg=[e for e in reg if e.is_valid]; bmesh.ops.dissolve_degenerate(bm,dist=1e-3,edges=reg)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.verts.index_update(); bm.faces.index_update()
n=len(bm.verts); co=np.array([vv.co[:] for vv in bm.verts])
fn=np.array([f.normal[:] for f in bm.faces]); fcc=np.array([f.calc_center_median()[:] for f in bm.faces]); fcz=fcc[:,2]
seatF=((fn[:,2]>0.97)&(fcz>255))|((fcz>259.5)&(fn@nw<0.2)&(fcc[:,1]>-42)); frontF=fn@nw>-0.5
S=np.zeros(n,bool); FR=np.zeros(n,bool)
for f in bm.faces:
    if seatF[f.index]:
        for vv in f.verts: S[vv.index]=True
    elif frontF[f.index]:
        for vv in f.verts: FR[vv.index]=True
X=co-c; pu,pv,ph=X@u,X@v,X@nw
Wg,ok=samp(F['W'],pu,pv,0); Wz,_=samp(F['Wz'],pu,pv,0); dT,_=samp(F['dT'],pu,pv,0)
H0,_=samp(F['H0'],pu,pv,-1e3); Hs,_=samp(F['Hs'],pu,pv,np.nan)
cand=ok&(Wz>0)&(co[:,1]<-20)
# --- protection: world-space contacts with every fitted part
PARTS=['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','V5_GlueKey12','V5_GlueKey13','V5_PlushEarL','V5_PlushEarR','V5_PlushArmL','V5_PlushArmR','_TMP_Hat_GreenCurve']
def wbvh(o,M):
    vs=[M@x.co for x in o.data.vertices]; a=np.array(vs); return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons]),a.min(0),a.max(0)
trees=[wbvh(bpy.data.objects[p],bpy.data.objects[p].matrix_world) for p in PARTS]; THR=[0.2 if ('Eye' in p) else 1.0 for p in PARTS]+[1.0]
to=bpy.data.objects['V5_PlushTongue']; trees.append(wbvh(to,Matrix.Translation(Vector(TONGUE_OFF))@to.matrix_world))
pd=np.full(n,99.0); pdr=np.full(n,99.0); chk=np.nonzero(cand|((co[:,1]<-15)&(np.abs(pu)<80)&(pv>-45)))[0]
for (B,lo,hi),th in zip(trees,THR):
    sel=chk[((co[chk]>lo-3)&(co[chk]<hi+3)).all(1)]
    for i in sel:
        r=B.find_nearest(Vector(co[i]),3.0)
        if r[0] is not None:
            if r[3]<pd[i]: pd[i]=r[3]
            if r[3]/th<pdr[i]: pdr[i]=r[3]/th
PROT=S|(pdr<1.0); print('protected (seat or <1mm part contact) in zone',(PROT&cand).sum())
pl=np.nonzero(PROT&((co[:,1]<-15)&(np.abs(pu)<80)&(pv>-45)))[0]; kd=KDTree(len(pl))
for i in pl: kd.insert(co[i],int(i))
kd.balance()
dPr=np.array([kd.find(co[i])[2] if cand[i] else 99 for i in range(n)])
outer=cand&FR&~S&(np.abs(ph-H0)<0.5)
W=Wg*ss((dPr-0.15)/1.0)*ss((pd-0.3)/1.0); W[~outer]=0; W[PROT]=0
assert np.isfinite(Hs[W>0]).all()
Z=outer&~PROT&(dPr>0.15)&(pd>0.35)&(Wz>=0.15)&(dT>0.25)
nh=ph.copy(); m=(W>0)&~Z; nh[m]=(1-W[m])*ph[m]+W[m]*Hs[m]
for i in np.nonzero(m)[0]: bm.verts[i].co=Vector(c+pu[i]*u+pv[i]*v+nh[i]*nw)
fu_,fv_=(fcc-c)@u,(fcc-c)@v; fWz,_=samp(F['Wz'],fu_,fv_,0)
fDp=np.array([kd.find(fcc[k])[2] if fWz[k]>0 else 0 for k in range(len(fcc))])
allprot=np.array([all(PROT[vv.index] for vv in f.verts) for f in bm.faces])
near_=ok&(np.abs(ph-H0)<3.0)
fouter=np.array([all(near_[vv.index] or S[vv.index] for vv in f.verts) for f in bm.faces])
FZ=(fDp>0.25)&~allprot&frontF&~seatF&(fWz>=0.15)&(fcz<264.95)&fouter&(fcc[:,1]<-20)
print('zone verts',Z.sum(),'centroid-zone faces',FZ.sum())
EXF=set(); bm.edges.ensure_lookup_table()
for it in range(14):
    dset={f.index for f in bm.faces if (FZ[f.index] or any(Z[vv.index] for vv in f.verts)) and f.index not in EXF}
    for _k in range(3):
        add={g.index for f in bm.faces if f.index in dset for e in f.edges for g in e.link_faces if g.index not in dset and g.calc_area()<1e-4}
        if not add: break
        dset|=add
    be=[e for e in bm.edges if len(e.link_faces)==2 and sum(1 for f in e.link_faces if f.index in dset)==1]
    _vi=np.array([[e.verts[0].index,e.verts[1].index] for e in be]); _uv,_inv=np.unique(_vi.ravel(),return_inverse=True)
    _r=delaunay_2d_cdt([Vector((pu[k],pv[k])) for k in _uv],[tuple(x) for x in _inv.reshape(-1,2).tolist()],[],0,1e-7,True)
    X_=[np.array(_r[0][k]) for k in range(len(_uv),len(_r[0]))]
    print('iter',it,'crossings',len(X_))
    if not X_: break
    rr=(1.0+it)**2
    for q in X_:
        nv_=((pu-q[0])**2+(pv-q[1])**2)<rr
        EXF|={f.index for f in bm.faces if f.index in dset and any(nv_[vv.index] for vv in f.verts)}
assert not X_, 'crossings remain'
OI={vv:vv.index for vv in bm.verts}
delf=[f for f in bm.faces if f.index in dset]; assert not any(seatF[f.index] for f in delf)
bmesh.ops.delete(bm,geom=delf,context='FACES_ONLY')
for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
loose=[vv for vv in bm.verts if not vv.link_faces]; print('del faces',len(delf),'loose',len(loose))
for vv in loose: bm.verts.remove(vv)
_fins=0
for _it in range(10):
    fins=[f for f in bm.faces if f.calc_area()<0.05 and sum(1 for e in f.edges if e.is_boundary)>=2]
    if not fins: break
    _fins+=len(fins); bmesh.ops.delete(bm,geom=fins,context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
    for vv in [vv for vv in bm.verts if not vv.link_faces]: bm.verts.remove(vv)
print('dangling fins removed',_fins)
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bE=[e for e in bm.edges if e.is_boundary]; bV=sorted({vv for e in bE for vv in e.verts},key=lambda x:OI[x])
def uvof(vv): x=np.array(vv.co)-c; return np.array([x@u,x@v])
B=np.array([uvof(vv) for vv in bV]); bidx={vv:i for i,vv in enumerate(bV)}
segs=np.array([[bidx[e.verts[0]],bidx[e.verts[1]]] for e in bE]); A0=B[segs[:,0]]; A1=B[segs[:,1]]
print('boundary edges',len(bE))
def inside(P):
    cr=np.zeros(len(P),int)
    for a,b in zip(A0,A1):
        cond=(a[1]>P[:,1])!=(b[1]>P[:,1]); xi=a[0]+(P[:,1]-a[1])*(b[0]-a[0])/np.where(b[1]-a[1]==0,1e-12,b[1]-a[1]); cr+=cond&(P[:,0]<xi)
    return cr%2==1
def segdist(P):
    d=np.full(len(P),1e9); ab=A1-A0; L2=np.maximum((ab**2).sum(1),1e-12)
    for k in range(len(A0)):
        t=np.clip(((P-A0[k])@ab[k])/L2[k],0,1); d=np.minimum(d,np.linalg.norm(P-(A0[k]+t[:,None]*ab[k]),axis=1))
    return d
lo=B.min(0); hi=B.max(0); s=SPACING; pts=[]
for j,yy in enumerate(np.arange(lo[1],hi[1]+s,s*np.sqrt(3)/2)):
    xs=np.arange(lo[0]+(s/2 if j%2 else 0),hi[0]+s,s); pts.append(np.c_[xs,np.full(len(xs),yy)])
P=np.vstack(pts); P=P[inside(P)]; P=P[segdist(P)>0.55*s]
HsP,_=samp(F['Hs'],P[:,0],P[:,1],np.nan); assert np.isfinite(HsP).all()
_P3=c+P[:,0:1]*u+P[:,1:2]*v+HsP[:,None]*nw; _pdP=np.full(len(P),99.0)
for Bt,lo_,hi_ in trees:
    sel=np.nonzero(((_P3>lo_-3)&(_P3<hi_+3)).all(1))[0]
    for i in sel:
        r=Bt.find_nearest(Vector(_P3[i]),3.0)
        if r[0] is not None and r[3]<_pdP[i]: _pdP[i]=r[3]
_k=_pdP>0.5; print('lattice pts dropped near parts',(~_k).sum()); P=P[_k]; HsP=HsP[_k]
allp=np.vstack([B,P]); res=delaunay_2d_cdt([Vector(p) for p in allp],[tuple(map(int,sg)) for sg in segs],[],0,1e-7,True)
assert len(res[0])==len(allp), ('cdt added verts',len(res[0]),len(allp))
tris=np.array([t for t in res[2] if len(t)==3]); tris=tris[inside(allp[tris].mean(1))]
a=allp[tris]; cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); tris[cr<0]=tris[cr<0][:,::-1]
HsP,_=samp(F['Hs'],P[:,0],P[:,1],np.nan)
newv=[bm.verts.new(Vector(c+p[0]*u+p[1]*v+h*nw)) for p,h in zip(P,HsP)]; allv=bV+newv
smooth=bool(np.mean([f.smooth for f in bm.faces])>0.5); nf=0; fail=0
for t in tris:
    try: f=bm.faces.new([allv[k] for k in t]); f.smooth=smooth; nf+=1
    except ValueError: fail+=1
keep=[i for i,vv in enumerate(newv) if vv.link_edges]
for vv in newv:
    if not vv.link_edges: bm.verts.remove(vv)
newv=[newv[i] for i in keep]; P=P[keep]; HsP=HsP[keep]
print('interior pts',len(P),'new faces',nf,'fail',fail)
# heights: Hs + harmonic correction of boundary mismatch (Jacobi on patch graph)
bHs,_=samp(F['Hs'],B[:,0],B[:,1],np.nan); bh=np.array([(np.array(vv.co)-c)@nw for vv in bV])
mis=np.where(np.isfinite(bHs),bh-bHs,0.0)
nodes=bV+newv; nid={vv:i for i,vv in enumerate(nodes)}
E=np.array([(nid[e.verts[0]],nid[e.verts[1]]) for vv in newv for e in vv.link_edges if e.verts[0] in nid and e.verts[1] in nid])
corr=np.zeros(len(nodes)); corr[:len(bV)]=mis; nb=len(bV)
deg=np.bincount(E.ravel(),minlength=len(nodes)).astype(float)
for _ in range(3000):
    acc=np.zeros(len(nodes)); np.add.at(acc,E[:,0],corr[E[:,1]]); np.add.at(acc,E[:,1],corr[E[:,0]])
    upd=acc/np.maximum(deg,1); corr[nb:]=upd[nb:]
hnew=HsP+corr[nb:]
badb=np.abs(mis)>1.5
if badb.any():
    dmin=np.min(np.linalg.norm(P[:,None,:]-B[badb][None,:,:],axis=2),axis=1); loc=np.nonzero(dmin<3.0)[0]
    hab=np.concatenate([bh,hnew]); free=nb+loc
    for _ in range(400):
        acc=np.zeros(len(nodes)); np.add.at(acc,E[:,0],hab[E[:,1]]); np.add.at(acc,E[:,1],hab[E[:,0]])
        hab[free]=(acc/np.maximum(deg,1))[free]
    hnew=hab[nb:]; print('outlier boundary pts',badb.sum(),'local relaxed new verts',len(loc))
for vv,p,h in zip(newv,P,hnew): vv.co=Vector(c+p[0]*u+p[1]*v+h*nw)
H0n,_=samp(F['H0'],P[:,0],P[:,1],np.nan); nfix=0
for _pass in range(3):
    for k_,vv in enumerate(newv):
        for Bt,lo_,hi_ in trees:
            x=np.array(vv.co)
            if not ((x>lo_-2)&(x<hi_+2)).all(): continue
            r=Bt.find_nearest(vv.co,2.0)
            if r[0] is not None and (vv.co-r[0]).dot(r[1])<0.05 and np.isfinite(H0n[k_]):
                hh=min(H0n[k_],(x-c)@nw)-0.05*_pass; vv.co=Vector(c+P[k_,0]*u+P[k_,1]*v+hh*nw); nfix+=1
print('new verts pulled back out of parts',nfix)
print('boundary mismatch max %.3f, corr max %.3f'%(np.abs(mis).max(),np.abs(corr[nb:]).max()))
bm.normal_update()
be_=[e for e in bm.edges if e.is_boundary]
if be_: r_=bmesh.ops.holes_fill(bm,edges=be_,sides=4); print('small holes filled',len(r_['faces']))
fl={f for e in bm.edges if not e.is_manifold for f in e.link_faces if f.calc_area()<1e-6}
if fl:
    bmesh.ops.delete(bm,geom=list(fl),context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
    for vv in [vv for vv in bm.verts if not vv.link_faces]: bm.verts.remove(vv)
bm.normal_update()
nm=sum(1 for e in bm.edges if not e.is_manifold)
unk=set(newv); newf=[f for f in bm.faces if any(vv in unk for vv in f.verts)]
flip=sum(1 for f in newf if np.array(f.normal)@nw<0.0)
print('nonmanifold',nm,'new faces flipped',flip,'of',len(newf))
assert nm==0, ('nonmanifold',nm)
bm.to_mesh(ob.data); ob.data.update(); bm.free()
src.hide_set(True); ob.hide_set(False)
print('verts',len(ob.data.vertices))
