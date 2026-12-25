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
N=np.array([head.matrix_world.to_3x3()@v.normal for v in mesh.vertices])
normal_length=np.linalg.norm(N,axis=1)
N/=np.maximum(normal_length,1e-10)[:,None]
axes=[Vector((-.37,-.86,.344)).normalized(),Vector((.371,-.863,.344)).normalized()]
sample_bases=[(-a).to_track_quat("-Z","Y").inverted() for a in axes]
sample_pos=[np.array([basis@Vector(p) for p in A]) for basis in sample_bases]
tree=bvh(A,T)
zone=np.where((A[:,0]>420)&(A[:,0]<507)&(A[:,1]<-27)&(A[:,2]>222)&(A[:,2]<262))[0]
gaps=np.full(len(A),99.)
signed=np.full(len(A),99.)
side=np.full(len(A),-1)
visible=np.zeros(len(A),dtype=bool)
protected=set()
for i in zone:
    p=Vector(A[i])
    close=[(k,*v) for k,t in enumerate(trees) if (v:=t.find_nearest(p,6))[0] is not None]
    if not close:
        continue
    k,hit,n,_,gap=min(close,key=lambda v:v[-1])
    gaps[i]=gap
    signed[i]=min((p-h).dot(n) for _,h,n,_,_ in close)
    side[i]=k//2
    if ref_tree.find(p)[2]<1.15:
        protected.add(int(i))
    for v in (d,axes[k//2]):
        hit,_,_,_=tree.ray_cast(p+v*10,-v,10.04)
        if hit is not None and (hit-p).length<.12:
            visible[i]=True
            break
fits={}
for s,axis in enumerate(axes):
    frame=sample_pos[s]
    cosine=N@np.array(axis)
    sample=np.array([i for i in zone if side[i]==s and 0.78<gaps[i]<5.9 and signed[i]>.25 and cosine[i]>.45 and visible[i]],dtype=int)
    kd=KDTree(len(sample))
    for j,i in enumerate(sample):
        kd.insert((frame[i,0],frame[i,1],0),j)
    kd.balance()
    for i in zone:
        if side[i]!=s or i in pinned or i in protected or not 0.115<gaps[i]<2.65 or signed[i]<.079 or not visible[i]:
            continue
        x,y,h=frame[i]
        near=kd.find_range((x,y,0),3.25)
        ids=sample[[n[1] for n in near]]
        ids=ids[np.abs(frame[ids,2]-h)<2.15]
        if len(ids)<7:
            continue
        D=frame[ids,:2]-frame[i,:2]
        U=np.column_stack((np.ones(len(ids)),D))
        gaussian=np.exp(-np.sum(D**2,axis=1)/4.8)
        H=frame[ids,2]-h
        w=gaussian.copy()
        for _ in range(3):
            b=np.linalg.lstsq(U*w[:,None],H*w,rcond=None)[0]
            w=gaussian*np.minimum(1,.16/np.maximum(abs(H-U@b),1e-8))
        residual=float(b[0])
        nn=np.array(axis)-b[1]*np.array(sample_bases[s].inverted()@Vector((1,0,0)))-b[2]*np.array(sample_bases[s].inverted()@Vector((0,1,0)))
        nn/=np.linalg.norm(nn)
        if not -.95<residual<.88 or cosine[i]<-.37:
            continue
        fits[int(i)]=(residual,nn)
print("candidate vertices",len(fits),"protected reference",len(protected),flush=True)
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
def checkpoint():
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(F),compress=False)
def smoothstep(t):
    x=np.clip(t,0,1)
    return x*x*(3-2*x)
def fair(X,ids):
    Y=X.copy()
    ids=set(ids)
    for i in ids:
        value,n=fits[i]
        fade=float(smoothstep((2.65-gaps[i])/1.45))
        height=float(np.clip(value,-.48,.57))*fade
        target=X[i]+n*height
        nb=[j for j in adj[i] if j in fits and abs(gaps[j]-gaps[i])<.55 and np.linalg.norm(X[j]-X[i])<1.1]
        if len(nb)>=2 and gaps[i]<1.12:
            correction=(X[nb].mean(axis=0)-X[i])*.27*fade
            correction-=np.dot(correction,n)*n
            target+=correction
        if eye_safe(i,target):
            Y[i]=target
    attempted=set(int(i) for i in np.flatnonzero((X!=Y).any(axis=1)))
    rejected=set()
    for retry in range(24):
        problems=unsafe(X,Y,attempted-rejected)
        print("stage validation",retry,len(attempted-rejected),len(problems),flush=True)
        if not problems:
            return Y,rejected
        bad={int(i) for _,j,k in problems for tri in ([T[j]] if k==-1 else [T[j],T[k]]) for i in tri if i in attempted}
        if retry<3:
            for i in bad:
                Y[i]=X[i]+.45*(Y[i]-X[i])
        else:
            for i in bad:
                Y[i]=X[i]
            rejected.update(bad)
    final=unsafe(X,Y,attempted-rejected)
    if final:
        raise RuntimeError("Unresolved local topology conflicts")
    return Y,rejected
bridge=set()
for i in fits:
    x,y=project(A[i])
    if 573<x<805 and 205<y<480 and abs(x-(654+max(y-320,0)*.7))<104:
        bridge.add(i)
X,skipped_bridge=fair(A,bridge)
write_points(X)
checkpoint()
Y,skipped= fair(X,set(fits)-bridge)
write_points(Y)
checkpoint()
moved=np.flatnonzero(np.linalg.norm(Y-A,axis=1)>1.e-5)
print("moved",len(moved),"bridge",len(set(moved)&bridge),"reverted",len(skipped|skipped_bridge),flush=True)
(O/"eye_rim_finish_geometry.json").write_text(json.dumps({"moved":[[int(i),*project(A[i]),float(np.linalg.norm(Y[i]-A[i]))] for i in moved],"reverted":[[int(i),*project(A[i])] for i in sorted(skipped|skipped_bridge)],"protected_ref_vertices":len(protected),"affected_triangles":int(len(incidence(moved))),"position_delta_max":float(np.max(np.linalg.norm(Y-A,axis=1)))}))



