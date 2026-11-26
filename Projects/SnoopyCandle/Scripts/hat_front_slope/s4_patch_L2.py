# v2 (s4): Hermite slope-matched blend of 3 intact sections per side, v-normalized (bottom edge..ZTOP). Local patch rebuild of upside-down-L on a FRESH duplicate of _TMP_HatFS3 -> _TMP_HatFS3_fix (source untouched).
# Patch = faces with all verts in (theta THL..THR, z zb+U0..ZTOP, r>RMIN). Hole refilled by CDT in (s,z) param space;
# r = blend of intact rounded profiles at THL/THR (param u = z - bottom edge), + harmonic correction to match border exactly.
import bpy, bmesh, math, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
G=globals(); C=(454.3,3.9); RS=62.0
_LOG=open(r'G:/Blender/blender-mcp/scratch/s4_log.txt','w')
def print(*a):
    _LOG.write(' '.join(map(str,a))+chr(10)); _LOG.flush()
THL,THR=G.get('THL',228.9),G.get('THR',233.0); U0=G.get('U0',0.12); ZTOP=G.get('ZTOP',266.2); RMIN=G.get('RMIN',59.0)
CHECK_ONLY=G.get('CHECK_ONLY',False)
src=bpy.data.objects['_TMP_HatFS3']
bm=bmesh.new(); bm.from_mesh(src.data); bm.verts.ensure_lookup_table()
T=BVHTree.FromBMesh(bm)
def dvec(th): return (math.cos(math.radians(th)),math.sin(math.radians(th)))
def rcast(th,z):
    d=dvec(th); h=T.ray_cast(Vector((C[0]+d[0]*100,C[1]+d[1]*100,z)),Vector((-d[0],-d[1],0)))
    if not h[0]: return None
    r=(h[0].x-C[0])*d[0]+(h[0].y-C[1])*d[1]; return r if r>RMIN else None
def bottom(th):
    lo=None
    for z in np.arange(259.5,268,0.04):
        if rcast(th,z) is not None: lo=z; break
    a,b=lo-0.04,lo
    for _ in range(8):
        m=(a+b)/2
        if rcast(th,m) is None: a=m
        else: b=m
    return b
tg=np.arange(THL-0.6,THR+0.61,0.05); zbg=np.array([bottom(t) for t in tg])
zb=lambda th: float(np.interp(th,tg,zbg))
print('bottom edge z: THL %.2f  THR %.2f'%(zb(THL),zb(THR)))
def polar(co):
    return math.degrees(math.atan2(co[1]-C[1],co[0]-C[0]))%360, math.hypot(co[0]-C[0],co[1]-C[1]), co[2]
inreg={}
for v in bm.verts:
    th,r,z=polar(v.co)
    if THL<=th<=THR and r>RMIN and zb(th)+U0<=z<=ZTOP: inreg[v.index]=True
dele=[f for f in bm.faces if all(v.index in inreg for v in f.verts)]
print('region verts',len(inreg),'faces to delete',len(dele))
# boundary of patch (prune faces at pinch verts until boundary is 2-valent)
for _it in range(20):
    fs=set(dele); bedges=[e for e in bm.edges if sum(1 for f in e.link_faces if f in fs)==1]
    adj={}
    for e in bedges:
        a,b=e.verts; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    bad=[v for v,n in adj.items() if len(n)!=2]
    if not bad: break
    bs=set(bad); dele=[f for f in dele if not any(v in bs for v in f.verts)]
    # drop faces left dangling (only edge-connected to patch via <=1 edge)
    fs=set(dele); dele=[f for f in dele if sum(1 for e in f.edges if any(g in fs and g is not f for g in e.link_faces))>=2]
print('prune iters',_it,'faces now',len(dele))
inreg={v.index:True for f in dele for v in f.verts}
loops=[]; seen=set()
for s in adj:
    if s in seen: continue
    lp=[s]; seen.add(s); prev=None; cur=s
    while True:
        nx=[u for u in adj[cur] if u is not prev and u not in seen]
        if not nx: break
        prev,cur=cur,nx[0]; lp.append(cur); seen.add(cur)
    loops.append(lp)
print('boundary edges',len(bedges),'loops',[len(l) for l in loops],'non-2-valent',len(bad))
for l in loops:
    P_=np.array([polar(v.co) for v in l]); print('  loop',len(l),'th %.2f..%.2f r %.2f..%.2f z %.2f..%.2f'%(P_[:,0].min(),P_[:,0].max(),P_[:,1].min(),P_[:,1].max(),P_[:,2].min(),P_[:,2].max()))
for v in bad: print('  bad vert',['%.2f'%x for x in polar(v.co)],len(adj[v]))
def sz(co):
    th,r,z=polar(co); return (math.radians(th)*RS, z)
def simple(poly):
    P=np.array(poly); n=len(P)
    from mathutils.geometry import intersect_line_line_2d
    cnt=0
    for i in range(n):
        a,b=Vector(P[i]),Vector(P[(i+1)%n])
        for j in range(i+2,n):
            if i==0 and j==n-1: continue
            c,d=Vector(P[j]),Vector(P[(j+1)%n])
            if intersect_line_line_2d(a,b,c,d): cnt+=1
    return cnt
ok=len(loops)==1 and not bad
if ok:
    loop=loops[0]; poly=[sz(v.co) for v in loop]; nx=simple(poly); print('self-intersections in (s,z):',nx); ok=nx==0
if CHECK_ONLY or not ok:
    print('STOP: boundary', 'clean' if ok else 'NOT clean'); raise ValueError('check only / boundary not clean')
# orient loop CCW in (s,z) (=> outward normal)
A2=sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
if A2<0: loop=loop[::-1]; poly=poly[::-1]
# intact sections each side, param v=(z-zb)/(ZTOP-zb)
vg=np.linspace(0,1,201); DS=G.get('DS',0.1)
def sec(th):
    zb_=zb(th); out=np.array([rcast(th,zb_+0.003+v*(ZTOP-zb_-0.003)) or np.nan for v in vg]); ok_=~np.isnan(out)
    return np.interp(np.arange(len(vg)),np.where(ok_)[0],out[ok_])
LS=[sec(THL-k*DS) for k in range(3)]; RSs=[sec(THR+k*DS) for k in range(3)]
rL=LS[0]; mL=(LS[0]-LS[2])/(2*DS); rR=RSs[0]; mR=(RSs[2]-RSs[0])/(2*DS)   # dr/dtheta per deg
print('slope L max %.3f R max %.3f mm/deg'%(abs(mL).max(),abs(mR).max()))
D_=THR-THL
def base(s,z):
    th=math.degrees(s/RS); t=min(max((th-THL)/D_,0),1); zb_=zb(th); v=min(max((z-zb_)/(ZTOP-zb_),0),1)
    a0,a1,b0,b1=np.interp(v,vg,rL),np.interp(v,vg,rR),np.interp(v,vg,mL)*D_,np.interp(v,vg,mR)*D_
    h00=2*t**3-3*t*t+1; h10=t**3-2*t*t+t; h01=-2*t**3+3*t*t; h11=t**3-t*t
    return h00*a0+h10*b0+h01*a1+h11*b1
# bevel strip below bottom border (floor edge .. U0): move onto clean profile (topology unchanged, floor verts slide in plane)
nstrip=0; loopset=set(loop)
for v in bm.verts:
    if v.index in inreg or v in loopset: continue
    th,r,z=polar(v.co)
    if not (THL+0.05<th<THR-0.05 and r>RMIN and zb(th)-0.03<=z<zb(th)+U0+0.02 and v.normal.z>-0.95): continue
    tw=min(1,(th-THL)/0.3,(THR-th)/0.3)
    rn=r+tw*(base(math.radians(th)*RS,z)-r); d=dvec(th); v.co.x=C[0]+d[0]*rn; v.co.y=C[1]+d[1]*rn; nstrip+=1
print('bevel strip verts moved',nstrip)
# interior points
ss=np.array([p[0] for p in poly]); zz=np.array([p[1] for p in poly]); H=G.get('H',0.08)
pts=[(s,z) for s in np.arange(ss.min()+H/2,ss.max(),H) for z in np.arange(zz.min()+H/2,zz.max(),H)]
nb=len(poly); allp=[Vector(p) for p in poly]+[Vector(p) for p in pts]
out=delaunay_2d_cdt(allp,[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-6)
ov,oe,of,oorig=out[0],out[1],out[2],out[3]
print('cdt verts',len(ov),'faces',len(of))
used=sorted({i for f in of for i in f})
# map output verts -> bmesh verts
newv={}; R=np.zeros(len(ov)); fixed=np.zeros(len(ov),bool)
for i in used:
    src_ids=[j for j in oorig[i]]
    bid=[j for j in src_ids if j<nb]
    if bid:
        newv[i]=loop[bid[0]]; fixed[i]=True
        bv=loop[bid[0]]; th,r,z=polar(bv.co)
        if z-zb(th)<U0+0.06 and THL+0.05<th<THR-0.05:   # bottom border on floor edge: move onto clean profile, slides in floor plane
            rn=base(ov[i].x,ov[i].y); d=dvec(th); bv.co.x=C[0]+d[0]*rn; bv.co.y=C[1]+d[1]*rn; R[i]=0.0
        else: R[i]=r-base(ov[i].x,ov[i].y)
    elif src_ids or True:
        if not src_ids: print('WARN: CDT added vert (boundary crossing?)')
        R[i]=0.0
# harmonic residual (Jacobi on CDT graph)
nbrs={i:set() for i in used}
for f in of:
    for k in range(len(f)): a,b=f[k],f[(k+1)%len(f)]; nbrs[a].add(b); nbrs[b].add(a)
free=[i for i in used if not fixed[i]]
for it in range(G.get('JIT',2000)):
    Rn=R.copy()
    for i in free: Rn[i]=np.mean([R[j] for j in nbrs[i]])
    R=Rn
# delete patch faces, build new
bmesh.ops.delete(bm,geom=dele,context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in inreg if bm.verts[i].is_valid and not bm.verts[i].link_faces and bm.verts[i] not in set(loop)],context='VERTS')
for i in used:
    if i in newv: continue
    s,z=ov[i].x,ov[i].y; th=math.degrees(s/RS); r=base(s,z)+R[i]; d=dvec(th)
    newv[i]=bm.verts.new((C[0]+d[0]*r,C[1]+d[1]*r,z))
nf=0
for f in of:
    try: bm.faces.new([newv[i] for i in f]); nf+=1
    except ValueError as e: print('face fail',e)
bm.normal_update()
nm=sum(1 for e in bm.edges if not e.is_manifold)
for i in used:
    if fixed[i] and abs(R[i])>0.3:
        th_,r_,z_=polar(newv[i].co); print('  big res %.2f at th %.2f z %.2f r %.2f u %.2f'%(R[i],th_,z_,r_,z_-zb(th_)))
Rb=R[fixed]; print('border residual p50 %.3f p95 %.3f'%(np.percentile(abs(Rb),50),np.percentile(abs(Rb),95)))
print('new faces',nf,'nonmanifold',nm,'max |residual| at border %.3f'%np.abs(R[fixed]).max())
me=bpy.data.meshes.new('_TMP_HatFS3_fix'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth=True
o=bpy.data.objects.get('_TMP_HatFS3_fix')
if o is None:
    o=bpy.data.objects.new('_TMP_HatFS3_fix',me); src.users_collection[0].objects.link(o)
else:
    old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
o.matrix_world=src.matrix_world.copy(); o.hide_set(False); src.hide_set(True)
print('fix obj',len(me.vertices))
