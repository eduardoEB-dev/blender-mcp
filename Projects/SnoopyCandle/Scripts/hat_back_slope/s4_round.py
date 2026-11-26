# polar profile cutter: per angle, round bottom outer corner (R) + soften band-top convex corner (gauss min). base _TMP_HatSlope -> _TMP_HatSlopeR
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
import math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ZL=259.62; PL=264.98076; XA=392.0; XB=514.25; R=globals().get('R',1.5); SIG=globals().get('SIG',0.5)
C=np.array([454.3,3.9]); TJ0,TJ1=globals().get('TJ0',84.75),globals().get('TJ1',140.0); TH0,TH1,THF=15.0,205.0,199.5
def zc(x):
    s=np.clip((x-XA)/(XB-XA),0,1); return ZL+(PL-ZL)*s*s*(3-2*s)
base=D['_TMP_HatSlope']; dg=bpy.context.evaluated_depsgraph_get(); T=BVHTree.FromObject(base,dg)
ths=np.arange(TH0,TH1+1e-6,0.25); NK=121
def rcast(d,z):
    best=None; tn=(-d[1],d[0])
    for off in (-0.04,0.0,0.04,-0.11,0.11):
        o=Vector((C[0]+d[0]*100+tn[0]*off,C[1]+d[1]*100+tn[1]*off,z)); h=T.ray_cast(o,Vector((-d[0],-d[1],0)))
        if h[0]:
            r=(h[0].x-C[0])*d[0]+(h[0].y-C[1])*d[1]
            if best is None or r>best[0]: best=(r,h[0])
        if off==0.04 and best is not None: break
    return best
inner=[]; prof=[]
for th in ths:
    d=np.array([math.cos(math.radians(th)),math.sin(math.radians(th))])
    # bottom height at the outer wall: find outline radius at bottom by marching
    ro=None
    zs_probe=[]
    # estimate wall x for zc: use r at z slightly above local bottom; iterate
    xw=C[0]+62*d[0]; zb=float(zc(xw))
    for it in range(3):
        b=rcast(d,zb+0.05)
        if b is None: break
        xw=b[1].x; zb=float(zc(xw))
    Rpre=min(R,max(0.0,264.9-zb)); z0=zb-0.5; z1=min(max(zb+Rpre+0.2,264.65),265.1)
    if TJ0-0.01<=th<TJ1: z1=265.25
    zs=np.linspace(z0,z1,NK); rold=np.full(NK,np.nan)
    for k,z in enumerate(zs):
        if z<zb+0.01: continue
        b=rcast(d,z)
        if b is not None: rold[k]=b[0]
    ok=~np.isnan(rold)
    if ok.sum()<5: prof.append(None); continue
    rold=np.interp(np.arange(NK),np.where(ok)[0],rold[ok])   # fill below-bottom rows with wall r
    prof.append((zs,rold,zb,float(rold[np.where(ok)[0][0]])))
# jog trim target: band radius blends smoothly from TJ0 to TJ1
rb_at=lambda T: [p[3] for t,p in zip(ths,prof) if p and abs(t-T)<0.13][0]
R0,R1=rb_at(TJ0),rb_at(TJ1); print('band r',TJ0,R0,TJ1,R1)
P0=[p for t,p in zip(ths,prof) if p and abs(t-TJ0)<0.13][0]; P0z,P0r=P0[0],P0[1].copy(); P0r[P0z<P0[2]]=R0
for th,p in zip(ths,prof):
    if p is None: print("NONE",th); inner.append((inner[-1][0],np.full(NK,90.0))); continue
    zs,rold,zb,_=p
    rraw=rold.copy()
    if TJ0<th<TJ1:
        s_=(th-TJ0)/(TJ1-TJ0); rt=np.interp(zs,P0z,P0r,right=P0r[-1])+(R1-R0)*s_*s_*(3-2*s_); rold=np.minimum(rold,rt)
    fade=np.clip((TH1-th)/(TH1-THF),0,1)*np.clip((th-TH0)/2.5,0,1)
    Re=min(R,max(0.0,264.9-zb))*fade
    rnew=rold.copy()
    if Re>0.05:
        u=np.clip(zb+Re-zs,0,Re); rb=rold-Re+np.sqrt(Re*Re-u*u); rnew=np.minimum(rnew,np.where(zs<zb+Re,rb,rold))
    dz=zs[1]-zs[0]; g=np.exp(-0.5*((np.arange(-40,41)*dz)/SIG)**2); g/=g.sum()
    pad=np.r_[np.full(40,rold[0]),rold,np.full(40,rold[-1])]; sm=np.convolve(pad,g,'valid')
    w=np.clip((264.6-zs)/0.3,0,1)*fade*(zs>zb+Re)
    rnew=np.minimum(rnew, rold+w*np.minimum(sm-rold,0))
    dl=np.maximum(rraw-rnew,0); rc=rnew+0.05*np.clip(1-dl/0.05,0,1)
    rc[zs<zb]=rc[np.searchsorted(zs,zb)]
    inner.append((zs,rc))
nT=len(ths); V=[]
for i,th in enumerate(ths):
    d=(math.cos(math.radians(th)),math.sin(math.radians(th))); zs,rc=inner[i]
    for k in range(NK): V.append((C[0]+d[0]*rc[k],C[1]+d[1]*rc[k],zs[k]))
for i,th in enumerate(ths):
    d=(math.cos(math.radians(th)),math.sin(math.radians(th))); zs,rc=inner[i]
    for k in range(NK): V.append((C[0]+d[0]*90,C[1]+d[1]*90,zs[k]))
N=nT*NK; idx=lambda i,k:i*NK+k; F=[]
for i in range(nT-1):
    for k in range(NK-1):
        F.append([idx(i,k),idx(i+1,k),idx(i+1,k+1),idx(i,k+1)])
        F.append([N+idx(i,k),N+idx(i,k+1),N+idx(i+1,k+1),N+idx(i+1,k)])
    F.append([idx(i,0),N+idx(i,0),N+idx(i+1,0),idx(i+1,0)])
    F.append([idx(i,NK-1),idx(i+1,NK-1),N+idx(i+1,NK-1),N+idx(i,NK-1)])
for i,s in ((0,1),(nT-1,-1)):
    for k in range(NK-1):
        f=[idx(i,k),idx(i,k+1),N+idx(i,k+1),N+idx(i,k)]
        F.append(f if s==1 else f[::-1])
me=bpy.data.meshes.new('_TMP_RoundCut'); me.from_pydata(V,[],F); me.update()
K=mk('_TMP_RoundCut',me)
_b=bmesh.new(); _b.from_mesh(K.data); sv=_b.calc_volume(signed=True); _b.free()
if sv<0: K.data.flip_normals(); K.data.update()
st=stats(K)
print(st)
Rr=mk('_TMP_HatSlopeR',boolean(base,K,'DIFFERENCE')); print(stats(Rr))
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
r=comps_info(Rr); print("comps",len(r),"crumb vol",sum(x[0] for x in r[1:]))
if len(r)>1:
    drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(Rr.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(Rr.data); bm.free(); Rr.data.update()
print(stats(Rr))
