# front-left slope: EarL front -> brim. 1) lift cut (bottom follows cuff: slow then steep, ends on existing brim-slope edge)
# 2) polar profile cutter: band-tip/box envelope trim + ledge soften (no step) + R1.5 bottom round. V5_HatRest -> _TMP_HatFS2 (live untouched)
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
import math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
G=globals()
R=G.get('R',1.5); SIG=G.get('SIG',1.2); C=np.array([454.3,3.9])
KN=G.get('KN',[(204,259.5),(206,259.85),(214,259.95),(222,260.15),(227,260.45),(229,260.9),(230.5,261.8),(231.5,263.2),(232.5,265.1),(233.2,266.6),(241.0,266.6)])
TL1=G.get('TL1',240.0)            # lift stops here (existing slope edge takes over)
TE0,TE1=G.get('TE0',223.0),G.get('TE1',231.0)   # band-tip envelope blend
TH0,TH1=196.0,G.get('TH1',233.5)  # profile cutter range
H=D['V5_HatRest']
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
if 'V5_HatRest_BEFORE_FRONTSLOPE' not in D:
    bk=mk('V5_HatRest_BEFORE_FRONTSLOPE',H.data.copy()); bk.hide_render=True; print("backup made")
src=D['V5_HatRest_BEFORE_FRONTSLOPE']
kt,kz=np.array(KN).T
def zl(th):
    th=np.asarray(th,float); z=np.interp(th,kt,kz)
    # smooth knot polyline (gauss 0.8 deg)
    o=np.arange(-30,31)*0.1; g=np.exp(-0.5*(o/0.8)**2); g/=g.sum()
    return (np.interp(th[...,None]+o,kt,kz)*g).sum(-1)
# ---- 1) lift cutter: polar grid, top = 259.6 + (zl-259.6)*w(r)
ths=np.arange(TH0+8,TL1+1e-6,0.2); rs=np.arange(20,95.01,0.5); nt,nr=len(ths),len(rs)
TT,RR=np.meshgrid(ths,rs,indexing='ij')
w=np.clip((RR-G.get('WR0',28.0))/(58.5-G.get('WR0',28.0)),0,1); w=w*w*(3-2*w)
Zt=259.6+(zl(TT)-259.6)*w
Zt=np.minimum(Zt,np.interp(RR,[57,58,59,60,61,62,63,64],[269.0,267.6,266.8,266.12,265.77,265.5,265.38,265.36]))   # follow liked brim-side slope cross-section (theta236), no lip
X=C[0]+RR*np.cos(np.radians(TT)); Y=C[1]+RR*np.sin(np.radians(TT))
vt=np.c_[X.ravel(),Y.ravel(),Zt.ravel()]; vb=np.c_[X.ravel(),Y.ravel(),np.full(nt*nr,240.0)]
N=nt*nr; idx=np.arange(N).reshape(nt,nr)
a=idx[:-1,:-1].ravel(); b=idx[1:,:-1].ravel(); c=idx[1:,1:].ravel(); d=idx[:-1,1:].ravel()
faces=[list(f) for f in np.c_[a,b,c,d]]+[list(f) for f in np.c_[a,d,c,b]+N]
bd=list(idx[:,0])+list(idx[-1,1:])+list(idx[::-1,-1][1:])+list(idx[0,::-1][1:-1])
for k in range(len(bd)):
    i,j=bd[k],bd[(k+1)%len(bd)]; faces.append([j,i,i+N,j+N])
me=bpy.data.meshes.new('_TMP_LiftCut'); me.from_pydata(np.vstack([vt,vb]).tolist(),[],[list(map(int,f)) for f in faces]); me.update()
K=mk('_TMP_LiftCut',me)
_b=bmesh.new(); _b.from_mesh(K.data); sv=_b.calc_volume(signed=True); _b.free()
if sv<0: K.data.flip_normals(); K.data.update()
print("liftcut",stats(K))
L1=mk('_TMP_HatFS',boolean(src,K,'DIFFERENCE')); print(stats(L1))
# ---- 2) profile cutter
dg=bpy.context.evaluated_depsgraph_get(); T=BVHTree.FromObject(L1,dg)
def rcast(dv,z):
    best=None; tn=(-dv[1],dv[0])
    for off in (-0.04,0.0,0.04):
        o=Vector((C[0]+dv[0]*100+tn[0]*off,C[1]+dv[1]*100+tn[1]*off,z)); h=T.ray_cast(o,Vector((-dv[0],-dv[1],0)))
        if h[0]:
            r=(h[0].x-C[0])*dv[0]+(h[0].y-C[1])*dv[1]
            if best is None or r>best: best=r
    return best
pth=np.arange(TH0,TH1+1e-6,0.2); NK=200; ZTOP=266.8
def sm(x,a,b): s=np.clip((x-a)/(b-a),0,1); return s*s*(3-2*s)
def valid(dv,z):
    r=rcast(dv,z); return r if (r is not None and r>59) else None
ZS=[]; RO=np.full((len(pth),NK),np.nan); ZB=np.full(len(pth),np.nan)
for i,th in enumerate(pth):
    dv=(math.cos(math.radians(th)),math.sin(math.radians(th)))
    lo=None
    for z in np.arange(259.0,ZTOP,0.04):
        if valid(dv,z) is not None: lo=z; break
    if lo is None: ZS.append(np.linspace(259,ZTOP,NK)); continue
    a_,b_=lo-0.04,lo
    for _ in range(5):
        m=(a_+b_)/2
        if valid(dv,m) is None: a_=m
        else: b_=m
    zb=b_+0.003; ZB[i]=zb; zc_=np.r_[np.linspace(zb-0.5,zb,13)[:-1],np.linspace(zb,ZTOP,NK-12)]; ZS.append(zc_)
    for k,z in enumerate(zc_):
        if z>=zb: 
            r=valid(dv,z)
            if r is not None: RO[i,k]=r
def fillcol(c):
    ok=~np.isnan(c)
    return np.interp(np.arange(NK),np.where(ok)[0],c[ok]) if ok.sum()>2 else np.full(NK,90.0)
i0=int(np.argmin(abs(pth-TE0))); i1=int(np.argmin(abs(pth-G.get('TP1',232.0))))
P0=(ZS[i0],fillcol(RO[i0])); P1=(ZS[i1],fillcol(RO[i1]))
RC=np.full_like(RO,90.0)
for i,th in enumerate(pth):
    col=RO[i]; ok=~np.isnan(col); zs=ZS[i]
    if ok.sum()<5: continue
    kb=np.where(ok)[0][0]; zb=ZB[i]; rold=fillcol(col); dz=zs[1]-zs[0]
    rn=rold.copy()
    if TE0<th<TE1:
        s=sm(th,TE0,TE1); rn=np.minimum(rn,np.interp(zs,*P0)*(1-s)+np.interp(zs,*P1)*s)
    fade=sm(th,TH0,TH0+2)*(1-sm(th,TH1-2.5,TH1))
    Re=R*fade
    if Re>0.05:
        u=np.clip(zb+Re-zs,0,Re); rb=rn-Re+np.sqrt(np.maximum(Re*Re-u*u,0)); rn=np.where(zs<zb+Re,np.minimum(rn,rb),rn)
    nk=int(4*SIG/dz); gk=np.exp(-0.5*((np.arange(-nk,nk+1)*dz)/SIG)**2); gk/=gk.sum()
    pad=np.r_[np.full(nk,rn[0]),rn,np.full(nk,rn[-1])]; smv=np.convolve(pad,gk,'valid')
    wz=(1-sm(zs,265.3,266.3))*(zs>zb+Re)*sm(th,200,206)*(1-sm(th,TH1-2.5,TH1))
    rn=np.minimum(rn,rold+wz*np.minimum(smv-rold,0))
    rn=np.maximum(rn,rold-7.0)
    dl=np.maximum(rold-rn,0); rc=rn+0.05*np.clip(1-dl/0.05,0,1)
    rc=np.where(ok,rc,np.maximum(rc,rold)); rc[:kb]=rc[kb]
    RC[i]=rc
np.savez(r'G:/Blender/blender-mcp/scratch/fs_prof.npz',pth=pth,ZS=np.array(ZS),RO=RO,RC=RC,ZB=ZB)
if G.get('ONLYPROF'): raise ValueError('profile only')
nT=len(pth); V=[]
for i,th in enumerate(pth):
    dv=(math.cos(math.radians(th)),math.sin(math.radians(th)))
    for k in range(NK): V.append((C[0]+dv[0]*RC[i,k],C[1]+dv[1]*RC[i,k],ZS[i][k]))
for i,th in enumerate(pth):
    dv=(math.cos(math.radians(th)),math.sin(math.radians(th)))
    for k in range(NK): V.append((C[0]+dv[0]*95,C[1]+dv[1]*95,ZS[i][k]))
N=nT*NK; ix=lambda i,k:i*NK+k; F=[]
for i in range(nT-1):
    for k in range(NK-1):
        F.append([ix(i,k),ix(i+1,k),ix(i+1,k+1),ix(i,k+1)]); F.append([N+ix(i,k),N+ix(i,k+1),N+ix(i+1,k+1),N+ix(i+1,k)])
    F.append([ix(i,0),N+ix(i,0),N+ix(i+1,0),ix(i+1,0)]); F.append([ix(i,NK-1),ix(i+1,NK-1),N+ix(i+1,NK-1),N+ix(i,NK-1)])
for i,s in ((0,1),(nT-1,-1)):
    for k in range(NK-1):
        f=[ix(i,k),ix(i,k+1),N+ix(i,k+1),N+ix(i,k)]; F.append(f if s==1 else f[::-1])
me=bpy.data.meshes.new('_TMP_ProfCut'); me.from_pydata(V,[],F); me.update()
K2=mk('_TMP_ProfCut',me)
_b=bmesh.new(); _b.from_mesh(K2.data); sv=_b.calc_volume(signed=True); _b.free()
if sv<0: K2.data.flip_normals(); K2.data.update()
print("profcut",stats(K2))
R2=mk(G.get('OUT','_TMP_HatFS2'),boolean(L1,K2,'DIFFERENCE'))
r=comps_info(R2); print("comps",len(r),"crumb vol",sum(x[0] for x in r[1:]))
if len(r)>1:
    drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(R2.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(R2.data); bm.free(); R2.data.update()
for p in R2.data.polygons: p.use_smooth=True
print(stats(R2))
