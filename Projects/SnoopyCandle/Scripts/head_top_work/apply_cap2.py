# replace PlushDog above ZC with cap rings (cap.npz). backup blend first.
import bpy, bmesh, numpy as np, shutil, os
from mathutils import Vector, Matrix
W=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
assert bpy.context.mode=='OBJECT'
bk=bpy.data.filepath.replace('.blend','_pre_cap2.blend')
if not os.path.exists(bk): bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
d=np.load(W+r'\cap.npz'); rings=d['rings']; ZC=float(d['ZC'])
o=bpy.data.objects['PlushDog']; M=o.matrix_world.copy(); Mi=M.inverted()
# restore original head from backup (rerun-safe)
# work on CURRENT PlushDog (keeps other chats' edits below ZC); refuse if cap already present
import numpy as _np
_v=_np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',_v); _v=_v.reshape(-1,3)@_np.array(M)[:3,:3].T+_np.array(M)[:3,3]
assert _v[:,2].max()>266.5, 'cap seems already applied (top <= 266.5)'
bm=bmesh.new(); bm.from_mesh(o.data)
co=Mi@Vector((0,0,ZC)); no=(M.to_3x3().transposed()@Vector((0,0,1))).normalized()
r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True,dist=1e-5)
bnd=[e for e in bm.edges if e.is_boundary]
# order boundary loops
from collections import defaultdict
adj=defaultdict(list)
for e in bnd: a,b=e.verts; adj[a].append(b); adj[b].append(a)
seen=set(); Ls=[]
for v0 in adj:
    if v0 in seen: continue
    L=[v0]; seen.add(v0); cur=v0
    while True:
        nx=[x for x in adj[cur] if x not in seen]
        if not nx: break
        cur=nx[0]; seen.add(cur); L.append(cur)
    Ls.append(L)
Ls.sort(key=len,reverse=True)
print('boundary loops',[len(L) for L in Ls[:5]])
assert len(Ls)==1, 'unexpected extra boundary loops'
B=Ls[0]; Bw=np.array([(M@v.co)[:] for v in B])
def ccw(P): return np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])>0
if not ccw(Bw): B=B[::-1]; Bw=Bw[::-1]
R0=rings[0]; i0=int(np.argmin(np.linalg.norm(Bw[:,:2]-R0[0,:2],axis=1))); B=B[i0:]+B[:i0]; Bw=np.roll(Bw,-i0,0)
# new ring verts
RV=[[bm.verts.new(Mi@Vector(p)) for p in ring] for ring in rings]
N=rings.shape[1]
for k in range(len(RV)-1):
    for i in range(N): bm.faces.new((RV[k][i],RV[k][(i+1)%N],RV[k+1][(i+1)%N],RV[k+1][i]))
RS=set(sum(RV,[]))
capf=[f for f in bm.faces if all(v in RS for v in f.verts)]
for f in capf: f.smooth=True
top=bm.faces.new(RV[-1]); bmesh.ops.triangulate(bm,faces=[top],quad_method='BEAUTY',ngon_method='BEAUTY')
# zipper boundary B (closed) to ring0 by arc-length param
def par(P):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([P,P[:1]])[:,:2],axis=0),axis=1))]; return s[:-1]/s[-1]
pr=np.arange(N)/N
A2=R0[:,:2]; B2=np.roll(A2,-1,0); E=B2-A2
def proj(p):
    t=np.clip(np.einsum('ij,ij->i',p-A2,E)/np.einsum('ij,ij->i',E,E),0,1); q=A2+E*t[:,None]
    j=int(np.argmin(np.linalg.norm(q-p,axis=1))); return (j+t[j])/N
pb=np.array([proj(p[:2]) for p in Bw])
pb[:len(pb)//4][pb[:len(pb)//4]>0.75]-=1   # start wrap
pb[-len(pb)//4:][pb[-len(pb)//4:]<0.25]+=1  # end wrap
pb=np.maximum.accumulate(pb); pb=pb-pb[0]; nb=len(B); i=j=0
while i<nb or j<N:
    a=B[i%nb]; c=RV[0][j%N]
    nb_t=pb[i+1] if i+1<nb else 1.0; nr_t=pr[j+1] if j+1<N else 1.0
    if j>=N or (i<nb and nb_t<=nr_t):
        bm.faces.new((a,B[(i+1)%nb],c)); i+=1
    else:
        bm.faces.new((a,RV[0][(j+1)%N],c)) if False else bm.faces.new((c,a,RV[0][(j+1)%N])); j+=1
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
nm=sum(1 for e in bm.edges if not e.is_manifold); print('non-manifold edges',nm)
assert o.mode=='OBJECT'
bm.to_mesh(o.data); bm.free(); o.data.update()
print('verts',len(o.data.vertices))
