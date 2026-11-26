ITER=40
# Taubin-smooth front face skin around eyes/nose; pin hole walls/floors. rerun-safe (orig coords cached).
import bpy, numpy as np, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def _sh(a,dx,dz,fill):
    b=np.full_like(a,fill); X,Z=a.shape
    b[max(dx,0):X+min(dx,0),max(dz,0):Z+min(dz,0)]=a[max(-dx,0):X+min(-dx,0),max(-dz,0):Z+min(-dz,0)]; return b
SQ=[(i,j) for i in (-1,0,1) for j in (-1,0,1)]; PL=[(0,0),(1,0),(-1,0),(0,1),(0,-1)]
def morph(a,r,op):
    f=np.max if op=='d' else np.min; fill=-1e9 if op=='d' else 1e9
    for k in range(r): a=f([_sh(a,dx,dz,fill) for dx,dz in (SQ if k%2 else PL)],axis=0)
    return a
W=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work'
ITER=int(globals().get('ITER',40)); PIN=float(globals().get('PIN',0.8)); APPLY=globals().get('APPLY',True)
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
bk=bpy.data.filepath.replace('.blend','_pre_face_smooth.blend')
if not os.path.exists(bk): bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
o=bpy.data.objects['PlushDog']; me=o.data; M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
n=len(me.vertices); oc=W+r'\face_orig.npz'
co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
if os.path.exists(oc):
    z=np.load(oc); assert len(z['co'])==n; co=z['co'].copy()
else: np.savez(oc,co=co)
v=co@M[:3,:3].T+M[:3,3]
# depth image by front raycast (world) -> BVH in local
me.vertices.foreach_set('co',co.ravel()); me.update()
bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
X0,X1,Z0,Z1,S=192,296,190,262,0.25
xs=np.arange(X0,X1,S); zs=np.arange(Z0,Z1,S); H=np.full((len(xs),len(zs)),np.nan)
dl=Vector((Mi[:3,:3]@np.array([0,1,0])))
for i,x in enumerate(xs):
    for j,zz in enumerate(zs):
        hit=bvh.ray_cast(Vector((Mi@np.array([x,-200,zz,1]))[:3]),dl)
        if hit[0] is not None: H[i,j]=-(M@np.array([*hit[0],1]))[1]
Hf=np.where(np.isnan(H),np.nanmin(H),H)
C=morph(morph(Hf,70,'d'),70,'e')   # ~17.5 mm octagon closing fills holes
# per-vertex depth below face envelope
ix=np.clip(((v[:,0]-X0)/S).round().astype(int),0,len(xs)-1); iz=np.clip(((v[:,2]-Z0)/S).round().astype(int),0,len(zs)-1)
inbox=(v[:,0]>X0+1)&(v[:,0]<X1-1)&(v[:,2]>Z0+1)&(v[:,2]<Z1-1)
depth=C[ix,iz]-(-v[:,1])
HM=(C-Hf)>2.0
HM=morph(HM.astype(float),8,'d')>0.5      # holes + 2 mm
dist=np.full(HM.shape,99.0); cur=HM.astype(float)
for k in range(1,16):
    nx=morph(cur,1,'d'); dist[(nx>0.5)&(cur<0.5)]=k*S; cur=nx
dist[HM]=0
dv=dist[ix,iz]
skin=inbox&(depth<PIN)&(depth>-0.5)&(v[:,2]<254.0)
# falloff weight: distance from box edge & cap seam
e=np.minimum.reduce([v[:,0]-X0,X1-v[:,0],v[:,2]-Z0,254.0-v[:,2]])
w=np.clip(e/6,0,1)*np.clip(dv/3,0,1); w=w*w*(3-2*w); w[~skin]=0; w[dv==0]=0
# adjacency
ed=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
deg=np.bincount(ed.ravel(),minlength=n).astype(float)
def lap(p):
    s=np.zeros_like(p); np.add.at(s,ed[:,0],p[ed[:,1]]); np.add.at(s,ed[:,1],p[ed[:,0]])
    return s/np.maximum(deg,1)[:,None]-p
p=v.copy()
for k in range(ITER):
    for lam in (0.5,-0.53): p+=lam*w[:,None]*lap(p)
dsp=np.linalg.norm(p-v,axis=1)
print('skin verts',int(skin.sum()),'moved >0.05',int((dsp>0.05).sum()),'disp p50/p95/max',np.percentile(dsp[skin],[50,95]).round(3),dsp.max().round(3))
# rim shift: verts with depth in [PIN-0.3,PIN+0.5]
rim=inbox&(depth>0.3)&(depth<1.5)&(v[:,2]<254)
print('rim-zone disp p95/max',np.percentile(dsp[rim],95).round(3),dsp[rim].max().round(3))
if APPLY:
    lc=(np.c_[p,np.ones(n)]@Mi.T)[:,:3]
    me.vertices.foreach_set('co',lc.ravel()); me.update()
np.savez(W+r'\face_mask.npz',skin=skin,w=w,depth=depth)
print('applied' if APPLY else 'dry')
