import bpy, json, numpy as np, runpy, sys, math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(r"G:/Blender/blender-mcp/Projects/SnoopyCandle")
O=P/"Renders/2026-11-24_eye-bridge"
F=P/"Blender/ChubbyBeagleCandle_EyeRimRepair.blend"
assert Path(bpy.data.filepath)==F
source=bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
head=bpy.data.objects["_TMP_ChubbyBeagle_ScreenLeft_Notch_Preview"]
mesh=head.data
names=["_TMP_V5_EyeL_SmoothJoin","V5_EyeL_dome","_TMP_V5_EyeR_SmoothJoin","V5_EyeR_dome"]
eyes=[bpy.data.objects[n] for n in names]
scene=bpy.context.scene
d=Vector((0,-.985,.17)).normalized()
q=(-d).to_track_quat("-Z","Y")
center=Vector((460,-60,239))
unit=74/1200
def project(a):
    p=q.inverted()@(Vector(a)-center)
    return 600+p.x/unit,420-p.y/unit
def arrays(ob):
    m=ob.data
    m.calc_loop_triangles()
    return np.array([ob.matrix_world@v.co for v in m.vertices],dtype=np.float64),np.array([t.vertices[:] for t in m.loop_triangles],dtype=np.int32)
A,T=arrays(head)
parts=[arrays(e) for e in eyes]
def bvh(a,t):
    return BVHTree.FromPolygons(a.tolist(),t.tolist(),all_triangles=True)
trees=[bvh(*p) for p in parts]
ref=np.array(json.loads((P/"Scripts/under_eye_reference_points.json").read_text()))
ref_tree=KDTree(len(ref))
for j,p in enumerate(ref):
    ref_tree.insert(p,j)
ref_tree.balance()
polys=list(mesh.polygons)
adj=[set() for _ in A]
pinned=set()
for e in mesh.edges:
    a,b=e.vertices
    adj[a].add(b)
    adj[b].add(a)
for f in polys:
    if len(f.vertices)>3:
        pinned.update(f.vertices)
tri_faces=np.array([t.polygon_index for t in mesh.loop_triangles])
gaps=np.full(len(A),99.)
sys.path.insert(0,r"C:/Users/eduar/.agents/skills/blender-asset-qa/scripts")
import self_intersect as si
tol=.00003
weld=si._weld_ids(A,tol)
part_ids=[np.arange(len(p[0]),dtype=np.int64)+len(A) for p in parts]
def incidence(indices):
    return np.flatnonzero(np.isin(T,list(indices)).any(axis=1))
def classify(a,b,ia,ib):
    return si.classify(a,b,ia,ib,tol)
def unsafe(before,after,indices):
    tris=incidence(indices)
    current=bvh(after,T)
    new=[]
    for j in tris:
        t=T[j]
        old=before[t]; new_t=after[t]
        if np.array_equal(new_t,old):
            continue
        normal=np.cross(new_t[1]-new_t[0],new_t[2]-new_t[0])
        old_normal=np.cross(old[1]-old[0],old[2]-old[0])
        if np.dot(normal,old_normal)<=0 or np.linalg.norm(normal)<1.e-7:
            new.append(("flip",int(j),-1))
            continue
        mid=new_t.mean(axis=0)
        rad=np.linalg.norm(new_t-mid,axis=1).max()+tol*2
        low=new_t.min(axis=0)-tol; high=new_t.max(axis=0)+tol
        for k,(tree_,coords,tri,vid) in enumerate([(current,after,T,weld),*[(et,v,f,ei) for et,(v,f),ei in zip(trees,parts,part_ids)]]):
            for _,_,l,_ in tree_.find_nearest_range(Vector(mid),rad):
                if k==0 and l==j:
                    continue
                u=tri[l]; other=coords[u]
                if (other.max(axis=0)<low).any() or (other.min(axis=0)>high).any():
                    continue
                result=classify(new_t,other,weld[t],vid[u])
                if result not in {"crossing","overlap"}:
                    continue
                prior=classify(old,(before if k==0 else coords)[u],weld[t],vid[u])
                if prior!=result:
                    new.append((result,int(j),int(l) if k==0 else -1))
    return new
def eye_safe(i,p):
    v=Vector(p)
    for t in trees:
        hit,n,_,gap=t.find_nearest(v,4)
        if hit is not None and (v-hit).dot(n)<.09:
            return False
    return True
def write_points(X):
    inv=head.matrix_world.inverted()
    for i in np.flatnonzero((X!=A).any(axis=1)):
        mesh.vertices[int(i)].co=inv@Vector(X[i])
    mesh.update()

Y=A.copy()
original,original_triangles=arrays(source)
# Restore the source diagonals in the small earlier bridge trial.
# The final clearance audit can then compare the same triangle pairs.
T=original_triangles
weld=si._weld_ids(original,tol)
A=original
before=A[T]
normal0=np.cross(before[:,1]-before[:,0],before[:,2]-before[:,0])
size0=np.linalg.norm(normal0,axis=1)
right_origin=Vector((463,-62,241))+190*d
extension={74291:(808,472.51,195.91),73200:(846.5,505.47,195.51),73266:(914,546.37,195.70)}
for i,(x,y,z) in extension.items():
    v=right_origin+q@Vector(((x-500)*.023,(370-y)*.023,-z))
    if eye_safe(i,v):
        Y[i]=v
def across_bridge(i):
    x,y=project(A[i])
    return 570<x<824 and 195<y<485
initial_ids=set(np.flatnonzero((Y!=A).any(axis=1)))
angle_rolled=set()
for step in range(3):
    adjusted=Y[T]
    n=np.cross(adjusted[:,1]-adjusted[:,0],adjusted[:,2]-adjusted[:,0])
    size=np.linalg.norm(n,axis=1)
    align=np.sum(n*normal0,axis=1)/np.maximum(size*size0,1e-12)
    width=max(0.001,.32)
    length=np.max(np.linalg.norm(adjusted-np.roll(adjusted,1,axis=1),axis=2),axis=1)
    needle=(length>.25)&(size/np.maximum(length,1.e-6)<.085)
    bad=np.flatnonzero((size0>1.e-6)&((needle&(align<math.cos(math.radians(14)))) | (align<math.cos(math.radians(24)))))
    rejected={int(i) for t in T[bad] for i in t if i in initial_ids and not across_bridge(i)}
    angle_rolled.update(rejected)
    for i in rejected:
        Y[i]=A[i]
reverted=set()
for retry in range(15):
    active=set(np.flatnonzero((Y!=A).any(axis=1)))
    issues=unsafe(A,Y,active)
    print("quality pass",retry,len(active),len(issues),flush=True)
    if not issues:
        break
    for _,j,k in issues:
        for i in set(T[j]) | (set(T[k]) if k>=0 else set()):
            if i in active:
                Y[i]=A[i]
                reverted.add(int(i))
else:
    raise RuntimeError("Quality pass did not converge")
head.data=source.data.copy()
mesh=head.data
write_points(Y)
print("quality guard reverted",len(angle_rolled),len(reverted),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(F),compress=True)
(O/"eye_rim_quality_refinement.json").write_text(json.dumps({"normal_guard_reverted":len(angle_rolled),"collision_guard_reverted":len(reverted),"changed":int(np.count_nonzero(np.linalg.norm(Y-A,axis=1)>1e-5))}))

