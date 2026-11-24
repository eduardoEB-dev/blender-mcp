# 3D local fairing (no projection) for regions where folds overlap in projection.
# Globals: OBJ, REGIONS=[(center xyz, radius, z_min)], TONGUE_OFF, ITERS
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ob=bpy.data.objects[OBJ]; assert bpy.context.mode=='OBJECT'
bm=bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
PARTS=['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','V5_GlueKey12','V5_GlueKey13','V5_PlushEarL','V5_PlushEarR','_TMP_Hat_GreenCurve']
def wbvh(o,M):
    vs=[M@x.co for x in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
trees=[(wbvh(bpy.data.objects[p],bpy.data.objects[p].matrix_world),0.2 if 'Eye' in p else 1.0) for p in PARTS]
def in_region(co):
    for cen,rad,zmin in REGIONS:
        if (co-Vector(cen)).length<rad and co.z>zmin and co.y<-30: return True
    return False
def seatface(f): c=f.calc_center_median(); return (f.normal.z>0.97 and c.z>255) or (c.z>259.5 and f.normal.dot(Vector((0,-0.913,0.407)))<0.2 and c.y>-42)
seatv=set(v for f in bm.faces if seatface(f) for v in f.verts)
def fixed(v):
    if v in seatv or not in_region(v.co): return True
    for B,th in trees:
        r=B.find_nearest(v.co,th)
        if r[0] is not None: return True
    return False
reg_faces=[f for f in bm.faces if not seatface(f) and any(in_region(v.co) for v in f.verts)]
FIX={v:fixed(v) for f in reg_faces for v in f.verts}
reg_faces=[f for f in reg_faces if not all(FIX[v] for v in f.verts)]
print('region faces',len(reg_faces),'free verts',sum(1 for v,k in FIX.items() if not k))
fs=set(reg_faces)
def inner_edges(): return [e for e in {e for f in fs if f.is_valid for e in f.edges} if len(e.link_faces)==2 and all(g in fs for g in e.link_faces)]
r=bmesh.ops.beautify_fill(bm,faces=[f for f in fs if f.is_valid],edges=inner_edges()); fs={f for f in fs if f.is_valid}|{g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)}
for _ in range(NSUB):
    long_=[e for e in inner_edges() if e.calc_length()>1.2 and not (FIX.get(e.verts[0],True) and FIX.get(e.verts[1],True) and False)]
    if not long_: break
    r=bmesh.ops.subdivide_edges(bm,edges=long_,cuts=1,use_grid_fill=False)
    for v in r['geom_inner']:
        if isinstance(v,bmesh.types.BMVert): FIX[v]=False
    newf={f for v in r['geom_inner'] if isinstance(v,bmesh.types.BMVert) for f in v.link_faces}
    bmesh.ops.triangulate(bm,faces=[f for f in newf if len(f.verts)>3])
    fs={f for f in bm.faces if any(v in FIX for v in f.verts) and not seatface(f) and not all(FIX.get(v,True) for v in f.verts)}
    r=bmesh.ops.beautify_fill(bm,faces=list(fs),edges=inner_edges()); fs={f for f in fs if f.is_valid}|{g for g in r['geom'] if isinstance(g,bmesh.types.BMFace)}
free=[v for v in {v for f in fs for v in f.verts} if not FIX.get(v,True)]
print('free verts after refine',len(free))
idx={v:i for i,v in enumerate({v for f in fs for v in f.verts}|{e.other_vert(v) for v in free for e in v.link_edges})}
V=list(idx); P=np.array([v.co[:] for v in V]); P0=P.copy()
E=np.array([(idx[e.verts[0]],idx[e.verts[1]]) for v in free for e in v.link_edges])
fr=np.array([idx[v] for v in free]); deg=np.bincount(E.ravel(),minlength=len(V)).astype(float)
def lap(X):
    acc=np.zeros_like(X); np.add.at(acc,E[:,0],X[E[:,1]]); np.add.at(acc,E[:,1],X[E[:,0]])
    return acc/np.maximum(deg,1)[:,None]-X
for _ in range(ITERS):
    P[fr]+=0.5*lap(P)[fr]; P[fr]+=-0.53*lap(P)[fr]
for v,i in idx.items(): v.co=Vector(P[i])
# keep clear of parts: free verts that ended inside a part go back to their start
back=0
for v in free:
    for B,th in trees:
        rr=B.find_nearest(v.co,4.0)
        if rr[0] is not None and (v.co-rr[0]).dot(rr[1])<0.02:
            v.co=Vector(P0[idx[v]]); back+=1; break
bmesh.ops.beautify_fill(bm,faces=[f for f in fs if f.is_valid],edges=inner_edges())
bm.normal_update()
mv=np.linalg.norm(P-P0,axis=1)[fr]; print('moved max %.3f mean %.3f; reverted near parts %d'%(mv.max(),mv.mean(),back))
_seen={}; _dup=[]
bm.verts.index_update()
for f in bm.faces:
    k=frozenset(v.index for v in f.verts)
    if k in _seen: _dup.append(f)
    else: _seen[k]=f
if _dup: bmesh.ops.delete(bm,geom=_dup,context='FACES_ONLY'); print('duplicate faces removed',len(_dup))
nme=[e for e in bm.edges if not e.is_manifold]; nm=len(nme)
open(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/044ef108-49bd-4393-92b4-f97cfc88413e/scratchpad/dbg.txt','w').write(repr([( [round(x,2) for x in (e.verts[0].co+e.verts[1].co)/2], len(e.link_faces)) for e in nme[:20]]))
assert nm==0, ('nonmanifold',nm)
bm.to_mesh(ob.data); ob.data.update(); bm.free()
