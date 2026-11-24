import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
F=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/044ef108-49bd-4393-92b4-f97cfc88413e/scratchpad/field_s.npz'); SPACING=1.0; PROTH=1.0; LAM=0.5; WZ=0.5
assert bpy.context.mode=='OBJECT'
src=bpy.data.objects['_TMP_Head_V5SmoothEyes']; NAME='_TMP_Head_V5SmoothEyes_EyeLSide'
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
bm=bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
from mathutils import Vector as _V
_cc=_V(c.tolist()); reg0=[e for e in bm.edges if ((e.verts[0].co+e.verts[1].co)/2-_cc).length<40]
_m=np.array([((e.verts[0].co+e.verts[1].co)/2)[:] for e in reg0])-c
_dE,_=samp(F['dE'],_m@u,_m@v,0); _dR,_=samp(F['dR'],_m@u,_m@v,0); _dN,_=samp(F['dN'],_m@u,_m@v,0)
_ok=np.array([min(e.verts[0].co.z,e.verts[1].co.z)>0 for e in reg0])&(_dE>0.9)&(_dR>1.5)&(_dN>2.0)&(np.abs(_m@nw)<6)&(_dE<36)
reg=[e for e,k in zip(reg0,_ok) if k]
_wv=list({vv for e in reg for vv in e.verts}); _nv0=len(bm.verts)
bmesh.ops.remove_doubles(bm,verts=_wv,dist=0.005)
print('welded',_nv0-len(bm.verts))
reg=[e for e in reg if e.is_valid]
nf0=len(bm.faces); bmesh.ops.dissolve_degenerate(bm,dist=1e-3,edges=reg); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.verts.index_update(); bm.faces.index_update()
print('degenerate dissolve faces',nf0,'->',len(bm.faces))
_merged=0
for _it in range(5):
    _fs=set(f for e in reg if e.is_valid for f in e.link_faces)
    zt=[f for f in _fs if f.is_valid and len(f.verts)==3 and f.calc_area()<1e-5]
    if not zt: break
    done=set()
    for f in zt:
        if not f.is_valid: continue
        vs=list(f.verts)
        if any(x in done for x in vs): continue
        L=[(vs[(i+1)%3].co-vs[(i+2)%3].co).length for i in range(3)]; i=int(np.argmax(L)); B=vs[i]; A=vs[(i+1)%3]; C=vs[(i+2)%3]
        T_=A if (B.co-A.co).length<(B.co-C.co).length else C
        if (B.co-T_.co).length>0.5: continue
        bmesh.ops.pointmerge(bm,verts=[B,T_],merge_co=T_.co.copy()); done|={B,T_}; _merged+=1
    reg=[e for e in reg if e.is_valid]
bmesh.ops.dissolve_degenerate(bm,dist=1e-4,edges=[e for e in reg if e.is_valid])
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.verts.index_update(); bm.faces.index_update()
print('zero-area merges',_merged,'faces',len(bm.faces))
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
dE,ok=samp(F['dE'],pu,pv,0); dR,_=samp(F['dR'],pu,pv,0); dN,_=samp(F['dN'],pu,pv,0); dT,_=samp(F['dT'],pu,pv,0)
H0,_=samp(F['H0'],pu,pv,-1e3); Hs,_=samp(F['Hs'],pu,pv,np.nan)
outer=ok&FR&~S&(np.abs(ph-H0)<0.5)&(np.abs(pu)<45)
R0,R1=16.0,32.0
Wout=lambda dE,dR,dN,uu,vv,dEa: ss((R1-dE)/(R1-R0))*ss((dR-1.5)/2.0)*ss((dN-2.0)/3.0)*ss((12.5-uu)/3.5)*ss((uu+40)/3)*ss((vv+50)/2.5)*ss((dEa-0.3)/1.5)
dEa,_=samp(F['dEar'],pu,pv,0); Wo=Wout(dE,dR,dN,pu,pv,dEa); W=ss((dE-0.8)/2.0)*ss((dT-0.3)/2.0)*Wo; W[~outer]=0
from mathutils.bvhtree import BVHTree
HB=BVHTree.FromObject(bpy.data.objects['_TMP_Hat_GreenCurve'],bpy.context.evaluated_depsgraph_get())
hatd=np.full(n,99.0)
for i in np.nonzero(co[:,2]>250)[0]:
    r=HB.find_nearest(co[i].tolist(),3.0)
    if r[0] is not None: hatd[i]=r[3]
_eo=bpy.data.objects['V5_PlushEarL']; _M=_eo.matrix_world
EB=BVHTree.FromPolygons([_M@vv.co for vv in _eo.data.vertices],[tuple(p.vertices) for p in _eo.data.polygons])
eard=np.full(n,99.0)
for i in np.nonzero((co[:,0]<445)&(co[:,1]<20)&(co[:,2]>150))[0]:
    r=EB.find_nearest(co[i].tolist(),3.0)
    if r[0] is not None: eard[i]=r[3]
print('ear contact verts (<1mm)',(eard<1.0).sum())
PROT=S|(hatd<PROTH)|(eard<1.0); print('protected verts',PROT.sum(),'hat contact(<1mm) non-seat',(~S&(hatd<PROTH)).sum())
assert np.isfinite(Hs[W>0]).all()
from mathutils.kdtree import KDTree
_low=np.nonzero(PROT&(co[:,2]<264.9))[0]; kd=KDTree(len(_low))
for i in _low: kd.insert(co[i],int(i))
kd.balance()
dStep=np.array([kd.find(co[i])[2] if abs(pu[i])<45 and abs(pv[i])<45 else 99 for i in range(n)])
print('low-seat/step verts',len(_low))
W=W*ss((dStep-0.3)/1.5); W[PROT]=0
Z=(dStep>0.3)&~PROT&outer&(dE>1.0)&(Wo>=0.15)&(pu<12.0)&(dT>0.25)&(dR>3.0)&(dN>2.0)
# blend kept ramp verts
nh=ph.copy(); m=(W>0)&~Z; nh[m]=(1-W[m])*ph[m]+W[m]*Hs[m]
for i in np.nonzero(m)[0]: bm.verts[i].co=Vector(c+pu[i]*u+pv[i]*v+nh[i]*nw)
bm.edges.ensure_lookup_table()
def seg_cross(P0,P1):
    # returns midpoints of properly crossing segment pairs (not sharing verts)
    out=[]
    d=P1-P0
    for i in range(len(P0)):
        a,b=P0[i],P1[i]; e=d[i]
        den=e[0]*d[:,1]-e[1]*d[:,0]; ok=np.abs(den)>1e-12
        w=P0-a; t=(w[:,0]*d[:,1]-w[:,1]*d[:,0])/np.where(ok,den,1); s_=(w[:,0]*e[1]-w[:,1]*e[0])/np.where(ok,den,1)
        hit=ok&(t>1e-6)&(t<1-1e-6)&(s_>1e-6)&(s_<1-1e-6); hit[:i+1]=False
        for j in np.nonzero(hit)[0]: out.append(a+t[j]*e)
    return out
fcen=np.array([f.calc_center_median()[:] for f in bm.faces])-c; fu_,fv_=fcen@u,fcen@v
fdE,_=samp(F['dE'],fu_,fv_,0); fdR,_=samp(F['dR'],fu_,fv_,0); fdN,_=samp(F['dN'],fu_,fv_,0); fdT,_=samp(F['dT'],fu_,fv_,0)
fDs=np.array([kd.find(fcc[k])[2] for k in range(len(fcc))])
fdEa,_=samp(F['dEar'],fu_,fv_,0); fWo=Wout(fdE,fdR,fdN,fu_,fv_,fdEa); allprot=np.array([all(PROT[vv.index] for vv in f.verts) for f in bm.faces])
FZ=(fDs>0.5)&~allprot&frontF&~seatF&(fdE>1.0)&(fWo>=0.15)&(fu_<12.0)&(fdR>3.0)&(fdN>2.0)&(fcz<264.95)
near_=ok&(np.abs(ph-H0)<3.0)
fouter=np.array([all(near_[vv.index] or S[vv.index] for vv in f.verts) for f in bm.faces]); FZ&=fouter
print('centroid-zone faces',FZ.sum())
EXF=set(); _vuv=np.c_[pu,pv]
for it in range(12):
    dset={f.index for f in bm.faces if (FZ[f.index] or any(Z[vv.index] for vv in f.verts)) and f.index not in EXF}
    for _k in range(3):
        add={g.index for f in bm.faces if f.index in dset for e in f.edges for g in e.link_faces if g.index not in dset and g.calc_area()<1e-4}
        if not add: break
        dset|=add
    be=[e for e in bm.edges if sum(1 for f in e.link_faces if f.index in dset)==len(e.link_faces)-1 and len(e.link_faces)==2]
    P0=np.array([[pu[e.verts[0].index],pv[e.verts[0].index]] for e in be]); P1=np.array([[pu[e.verts[1].index],pv[e.verts[1].index]] for e in be])
    # use blended positions for ramp verts (uv unchanged by h-only moves)
    _vi=np.array([[e.verts[0].index,e.verts[1].index] for e in be]); _uv,_inv=np.unique(_vi.ravel(),return_inverse=True)
    _r=delaunay_2d_cdt([Vector((pu[k],pv[k])) for k in _uv],[tuple(x) for x in _inv.reshape(-1,2).tolist()],[],0,1e-7,True)
    X_=[np.array(_r[0][k]) for k in range(len(_uv),len(_r[0]))]
    print('iter',it,'crossings',len(X_))
    if not X_: break
    rr=(1.0+it)**2
    for q in X_:
        near_v=((pu-q[0])**2+(pv-q[1])**2)<rr
        EXF|={f.index for f in bm.faces if f.index in dset and any(near_v[vv.index] for vv in f.verts)}
OI={vv:vv.index for vv in bm.verts}
delf=[f for f in bm.faces if f.index in dset]
assert not any(seatF[f.index] for f in delf)
bad=[f for f in delf if fn[f.index]@nw<-0.2]; print('del faces',len(delf),'backfacing among them',len(bad))
bmesh.ops.delete(bm,geom=delf,context='FACES_ONLY')
wire=[e for e in bm.edges if not e.link_faces]; bmesh.ops.delete(bm,geom=wire,context='EDGES_ONLY') if False else None
for e in wire: bm.edges.remove(e)
loose=[vv for vv in bm.verts if not vv.link_faces]; print('loose',len(loose),'zone verts',Z.sum())
bmesh.ops.delete(bm,geom=loose,context='VERTS')
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bE=[e for e in bm.edges if e.is_boundary]
bV=sorted({vv for e in bE for vv in e.verts},key=lambda x:x.index)
cnt={}
for e in bE:
    for vv in e.verts: cnt[vv]=cnt.get(vv,0)+1
print('boundary edges',len(bE),'verts',len(bV),'deg hist',np.bincount(list(cnt.values())))
def uvof(vv): x=np.array(vv.co)-c; return np.array([x@u,x@v])
B=np.array([uvof(vv) for vv in bV]); bidx={vv:i for i,vv in enumerate(bV)}
segs=np.array([[bidx[e.verts[0]],bidx[e.verts[1]]] for e in bE]); A0=B[segs[:,0]]; A1=B[segs[:,1]]
def inside(P):
    cr=np.zeros(len(P),int)
    for a,b in zip(A0,A1):
        cond=(a[1]>P[:,1])!=(b[1]>P[:,1])
        xi=a[0]+(P[:,1]-a[1])*(b[0]-a[0])/np.where(b[1]-a[1]==0,1e-12,b[1]-a[1])
        cr+=cond&(P[:,0]<xi)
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
allp=np.vstack([B,P]); res=delaunay_2d_cdt([Vector(p) for p in allp],[tuple(map(int,sg)) for sg in segs],[],0,1e-7,True)
vo,eo,fo=res[0],res[1],res[2]; assert len(vo)==len(allp), ('cdt added verts',len(vo),len(allp))
tris=np.array([t for t in fo if len(t)==3]); cen=allp[tris].mean(1); tris=tris[inside(cen)]
a=allp[tris]; cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); tris[cr<0]=tris[cr<0][:,::-1]
HsP,_=samp(F['Hs'],P[:,0],P[:,1],np.nan); assert np.isfinite(HsP).all()
newv=[bm.verts.new(Vector(c+p[0]*u+p[1]*v+h*nw)) for p,h in zip(P,HsP)]
allv=bV+newv
smooth=bool(np.mean([f.smooth for f in bm.faces])>0.5); nf=0; fail=0
for t in tris:
    try: f=bm.faces.new([allv[k] for k in t]); f.smooth=smooth; nf+=1
    except ValueError: fail+=1
print('interior pts',len(P),'new faces',nf,'fail',fail)
bm.verts.ensure_lookup_table(); bm.verts.index_update()
# solve heights: unknown = newv; rows = newv + boundary verts with W>0 (orig idx)
_keep=[i for i,vv in enumerate(newv) if vv.link_edges]
for i,vv in enumerate(newv):
    if not vv.link_edges: bm.verts.remove(vv)
print('unused interior pts removed',len(newv)-len(_keep))
newv=[newv[i] for i in _keep]; P=P[_keep]; HsP=HsP[_keep]
unk={vv:i for i,vv in enumerate(newv)}; m_=len(newv)
def h3(vv): return (np.array(vv.co)-c)@nw
Wb={vv:W[OI[vv]] for vv in bV}  # bV indices still original (index_update after) -> use stored
rowsV=newv+[vv for vv in bV if Wb[vv]>0 and outer[OI[vv]]]
Arows=[];brows=[]
for r in rowsV:
    nb=[e.other_vert(r) for e in r.link_edges]; row=np.zeros(m_); rhs=0.0; w=1.0/len(nb)
    for q in nb:
        if q in unk: row[unk[q]]+=w
        else: rhs-=w*h3(q)
    if r in unk: row[unk[r]]-=1
    else: rhs+=h3(r)
    Arows.append(row); brows.append(rhs)
WP,_=samp(F['W'],P[:,0],P[:,1],0); lw=np.sqrt(LAM*np.clip(WP,0.02,1))
Am=np.vstack(Arows+[np.diag(lw)]); bv=np.concatenate([brows,lw*HsP])
hsol=np.linalg.solve(Am.T@Am,Am.T@bv)
for vv,p,h in zip(newv,P,hsol): vv.co=Vector(c+p[0]*u+p[1]*v+h*nw)
print('solve dev from Hs max %.3f rms %.3f'%(np.abs(hsol-HsP).max(),np.sqrt(((hsol-HsP)**2).mean())))
bm.normal_update()
_be=[e for e in bm.edges if e.is_boundary]
if _be: _r=bmesh.ops.holes_fill(bm,edges=_be,sides=4); print('small holes filled',len(_r['faces']))
bm.normal_update()
_fl={f for e in bm.edges if not e.is_manifold for f in e.link_faces if f.calc_area()<1e-6}
if _fl:
    bmesh.ops.delete(bm,geom=list(_fl),context='FACES_ONLY')
    for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
    for vv in [vv for vv in bm.verts if not vv.link_faces]: bm.verts.remove(vv)
    print('zero-area flaps removed',len(_fl))
nm=sum(1 for e in bm.edges if not e.is_manifold); flip=sum(1 for f in bm.faces[-nf:] if (np.array(f.normal)@nw)<0) if False else None
bm.faces.ensure_lookup_table()
newf=[f for f in bm.faces if any(vv in unk for vv in f.verts)]
flip=sum(1 for f in newf if np.array(f.normal)@nw<0.2)
if nm: open(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/044ef108-49bd-4393-92b4-f97cfc88413e/scratchpad/dbg.txt','w').write(chr(10).join(repr((len(e.link_faces),round(float((np.array((e.verts[0].co+e.verts[1].co)/2)-c)@u),2),round(float((np.array((e.verts[0].co+e.verts[1].co)/2)-c)@v),2),[round(x,2) for x in e.verts[0].co],[vv in unk for vv in e.verts],[(len(f.verts),round(float(np.array(f.normal)@nw),2),round(f.calc_area(),4)) for f in e.link_faces])) for e in bm.edges if not e.is_manifold))
assert nm==0, ('nonmanifold',nm)
print('nonmanifold',nm,'new faces low/flipped normal',flip,'of',len(newf))
bm.to_mesh(ob.data); ob.data.update(); bm.free()
src.hide_set(True); ob.hide_set(False); bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeLSmooth'].hide_set(True); bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeLWide'].hide_set(True)
print('verts',len(ob.data.vertices))
