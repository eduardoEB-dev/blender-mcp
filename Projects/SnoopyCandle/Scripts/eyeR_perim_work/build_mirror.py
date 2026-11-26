# Mirror approved EyeR fit (_EyeRFit) to EyeL on new preview _TMP_Head_V5SmoothEyes_EyesMirror.
# Plane x=P (EyeR->EyeL eyes p99 0.004). D = Fit faces x>P, |p-C0|<RD (connected to EyeR front); E = faces x<P, |p-C0L|<RE (deleted).
# D' = mirror(D), plane verts shared. D' verts blended toward current L surface: pure mirror r<RA, original L r>RB (smoothstep), plane verts pinned.
# Gap RD..RE zipped. NEVER saves. Eyes untouched.
import bpy, bmesh, numpy as np, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; RA=float(os.environ.get('RA','18.5')); RB=float(os.environ.get('RB','23')); RD=24.0; RE=24.6
C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
FIT='_TMP_Head_V5SmoothEyes_EyeRFit'; NEW='_TMP_Head_V5SmoothEyes_EyesMirror'
EYES=['_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome']
mw0={n:[list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
fit=bpy.data.objects[FIT]; assert all(abs(x-(1 if i==j else 0))<1e-9 for i,r in enumerate(fit.matrix_world) for j,x in enumerate(r) if j<3), 'expects identity rot/scale'
assert fit.matrix_world.translation.length<1e-9
bm=bmesh.new(); bm.from_mesh(fit.data); EPS=1e-4
# target surface for blend: current L side of Fit (before edits)
LT=[f for f in bm.faces if all(v.co.x<P+1e-3 for v in f.verts) and (f.calc_center_median()-C0L).length<RE+4]
TL=BVHTree.FromPolygons([v.co.copy() for v in bm.verts],[[v.index for v in f.verts] for f in LT]) if bm.verts.index_update() is None else None
# bisect near plane
geom=[f for f in bm.faces if ((f.calc_center_median()-C0).length<RE+6 or (f.calc_center_median()-C0L).length<RE+6) and min(v.co.x for v in f.verts)<P<max(v.co.x for v in f.verts)]
gg=list(set(geom)|{e for f in geom for e in f.edges}|{v for f in geom for v in f.verts})
res=bmesh.ops.bisect_plane(bm,geom=gg,dist=1e-6,plane_co=(P,0,0),plane_no=(1,0,0))
for v in bm.verts:
    if abs(v.co.x-P)<EPS: v.co.x=P
bmesh.ops.triangulate(bm,faces=[f for f in res['geom'] if isinstance(f,bmesh.types.BMFace) and f.is_valid and len(f.verts)>3])
# densify seam annuli (planar splits only, shape unchanged): L side r(C0L) in [RA-1,RE+3], R side r(C0) in [RD-3,RD+3]
def inz(e):
    c=(e.verts[0].co+e.verts[1].co)/2; rl=(c-C0L).length; rr=(c-C0).length
    return (c.x<P+EPS and RA-1<rl<RE+3) or (c.x>P-EPS and RD-3<rr<RD+3)
def fin(f):
    c=f.calc_center_median(); rl=(c-C0L).length; rr=(c-C0).length
    return (c.x<P+EPS and RA-2<rl<RE+4) or (c.x>P-EPS and RD-4<rr<RD+4)
nsplit=0
for it in range(40):
    E_=set(); touched=set()
    cand=[]
    for f in bm.faces:
        if len(f.verts)==3 and fin(f):
            e=max(f.edges,key=lambda e:e.calc_length())
            if e.calc_length()>0.7: cand.append(e)
    for e in sorted(set(cand),key=lambda e:-e.calc_length()):
        fs=set(e.link_faces)
        if fs&touched: continue
        if any(len(f.verts)!=3 or max(f.edges,key=lambda x:x.calc_length())!=e for f in fs): continue
        E_.add(e); touched|=fs
    if not E_: break
    r_=bmesh.ops.subdivide_edges(bm,edges=list(E_),cuts=1,use_grid_fill=False)
    for m in [x for x in r_['geom_inner'] if isinstance(x,bmesh.types.BMVert)]:
        for f in list(m.link_faces):
            if len(f.verts)!=4: continue
            L=list(f.verts); i=L.index(m); c=L[(i+2)%4]
            if bm.edges.get((m,c)) is None: bmesh.utils.face_split(f,m,c)
    rest=[f for f in bm.faces if len(f.verts)>3 and fin(f)]
    if rest: bmesh.ops.triangulate(bm,faces=rest,quad_method='BEAUTY',ngon_method='BEAUTY')
    nsplit+=len(E_)
print('densify: iterations %d, edges split %d, faces %d, nonmanifold %d'%(it,nsplit,len(bm.faces),sum(1 for e in bm.edges if not e.is_manifold)))
def side(f): xs=[v.co.x for v in f.verts]; return 1 if min(xs)>=P-EPS else (-1 if max(xs)<=P+EPS else 0)
def flood(cond,seed):
    S={seed}; st=[seed]
    while st:
        f=st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g not in S and cond(g): S.add(g); st.append(g)
    return S
condD=lambda f: side(f)==1 and not all(abs(v.co.x-P)<EPS for v in f.verts) and all((v.co-C0).length<RD for v in f.verts)
condE=lambda f: side(f)==-1 and all((v.co-C0L).length<RE for v in f.verts)
def seedface(c,cond):  # front face nearest to point in front of eye center
    best=min((f for f in bm.faces if cond(f)),key=lambda f:(f.calc_center_median()-(c+Vector((0,-1,0))*0.0)).length - 0.0)
    return best
print('straddling faces left:',sum(1 for f in bm.faces if side(f)==0 and ((f.calc_center_median()-C0).length<RE+6 or (f.calc_center_median()-C0L).length<RE+6)))
allD=[f for f in bm.faces if condD(f)]; allE=[f for f in bm.faces if condE(f)]
D=flood(condD,allD[0]);
# components
def comps(fs,cond):
    left=set(fs); out=[]
    while left:
        s=next(iter(left)); c=flood(cond,s); out.append(c); left-=c
    return out
cD=comps(allD,condD); cE=comps(allE,condE)
print('D comps',[len(c) for c in cD],'E comps',[len(c) for c in cE])
D=max(cD,key=len); E=max(cE,key=len)
# D verts
Dv={v for f in D for v in f.verts}
plane={v for v in Dv if abs(v.co.x-P)<EPS}
print('D faces %d verts %d plane verts %d | E faces %d'%(len(D),len(Dv),len(plane),len(E)))
# delete E
Ev={v for f in E for v in f.verts}
bmesh.ops.delete(bm,geom=list(E),context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[e for e in {e for v in Ev if v.is_valid for e in v.link_edges} if not e.link_faces],context='EDGES')
bmesh.ops.delete(bm,geom=[v for v in Ev if v.is_valid and not v.link_faces],context='VERTS')
# add mirrored D
mp={}; nbl=0; wmax=0
for v in Dv:
    if v in plane and v.is_valid: mp[v]=v; continue
    m=Vector((2*P-v.co.x,v.co.y,v.co.z)); r=(m-C0L).length
    s=min(1,max(0,(r-RA)/(RB-RA))); w=s*s*(3-2*s)
    if w>0:
        h=TL.find_nearest(m,3.0)
        if h[0] is not None: m=m.lerp(h[0],w); nbl+=1
    mp[v]=bm.verts.new(m)
newf=[]
for f in D:
    vs=[mp[v] for v in reversed(f.verts)]
    try: newf.append(bm.faces.new(vs))
    except ValueError as ex: print('face exists',ex)
print('mirrored faces %d, blended verts %d'%(len(newf),nbl))
bm.normal_update()
# hole loop near C0L
bnd=[e for e in bm.edges if e.is_boundary]
print('boundary edges near EyeL',len(bnd),'nonmanifold',sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary))
# directed boundary (follow face winding)
nxt={}
for e in bnd:
    f=e.link_faces[0]; L=list(f.verts); i=L.index(e.verts[0]); a,b=(e.verts[0],e.verts[1]) if L[(i+1)%len(L)]==e.verts[1] else (e.verts[1],e.verts[0])
    nxt.setdefault(a,[]).append(b)
Dset=set(D); Nset=set(newf)
for e in [e for e in bm.edges if not e.is_manifold and not e.is_boundary][:15]:
    c=(e.verts[0].co+e.verts[1].co)/2
    print('NM edge x-P %.5f %.5f rL %.2f faces %d kinds %s'%(e.verts[0].co.x-P,e.verts[1].co.x-P,(c-C0L).length,len(e.link_faces),['D' if f in Dset else 'N' if f in Nset else ('L' if side(f)==-1 else 'R' if side(f)==1 else '0') for f in e.link_faces]))
bad=[a for a,l in nxt.items() if len(l)>1]; print('branching boundary verts',len(bad))
start=next(iter(nxt)); loop=[start]; c=nxt[start][0]
while c!=start and len(loop)<100000: loop.append(c); c=nxt[c][0]
print('loop len',len(loop),'of',len(nxt))
newset=set(mp.values())
isA=[v in newset for v in loop]
# rotate so loop starts at first A vert after a B vert
k=next(i for i in range(len(loop)) if isA[i] and not isA[i-1]); loop=loop[k:]+loop[:k]; isA=isA[k:]+isA[:k]
nA=isA.index(False) if False in isA else len(loop)
A=loop[:nA+1] if nA<len(loop) else loop   # include shared plane endpoint? endpoints: A run, then B run
B=loop[nA:]+[loop[0]]
# A from a0..aN, B from aN.. back to a0 (B reversed gives a0..aN direction counterpart)
Br=list(reversed(B))
def cum(ch):
    c=[0.0]
    for i in range(1,len(ch)): c.append(c[-1]+(ch[i].co-ch[i-1].co).length)
    return [x/c[-1] for x in c]
print('chain A %d B %d, A ends on plane %s %s, B ends %s %s'%(len(A),len(Br),abs(A[0].co.x-P)<EPS,abs(A[-1].co.x-P)<EPS,Br[0] is A[0],Br[-1] is A[-1]))
rA=[(v.co-C0L).length for v in A]; rB=[(v.co-C0L).length for v in Br]
print('chain A r %.2f..%.2f len %.1f | B r %.2f..%.2f len %.1f'%(min(rA),max(rA),sum((A[i].co-A[i-1].co).length for i in range(1,len(A))),min(rB),max(rB),sum((Br[i].co-Br[i-1].co).length for i in range(1,len(Br)))))
print('B far verts',[(round(x,1),round(v.co.x-P,1)) for x,v in zip(rB,Br) if x>27][:20])
tA=cum(A); tB=cum(Br); i=j=0; tris=[]
while i<len(A)-1 or j<len(Br)-1:
    if j>=len(Br)-1 or (i<len(A)-1 and tA[i+1]<=tB[j+1]): tris.append((A[i],A[i+1],Br[j])); i+=1
    else: tris.append((A[i],Br[j+1],Br[j])); j+=1
zf=[]
for t in tris:
    if len(set(t))<3: continue
    try: zf.append(bm.faces.new(t))
    except ValueError: pass
bm.normal_update()
# orientation: check contiguity with an existing neighbour, flip strip if needed
bad=sum(1 for f in zf for e in f.edges if len(e.link_faces)==2 and not e.is_contiguous)
if bad>len(zf)//2:
    for f in zf: f.normal_flip()
bm.normal_update()
nm=sum(1 for e in bm.edges if not e.is_manifold); op=sum(1 for e in bm.edges if e.is_boundary); wn=sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)
print('zip tris %d | nonmanifold %d open %d winding %d'%(len(zf),nm,op,wn))
old=bpy.data.objects.get(NEW)
if old: m=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
me=bpy.data.meshes.new(NEW); bm.to_mesh(me); bm.free()
me.polygons.foreach_set('use_smooth',[False]*len(me.polygons)); me.update()
o=bpy.data.objects.new(NEW,me)
for c in fit.users_collection: c.objects.link(o)
o.matrix_world=fit.matrix_world.copy(); o.color=fit.color
fit.hide_set(True); o.hide_set(False)
print('EYE transforms identical:',all([list(r) for r in bpy.data.objects[n].matrix_world]==m for n,m in mw0.items()))
print('NOT SAVED')
