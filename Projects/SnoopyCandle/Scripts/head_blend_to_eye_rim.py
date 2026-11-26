import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
C=242.15; FALL=1.5
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
b=np.load(S+r"\domebuild_R3.npz"); ring,hr=b['ring'],b['hr']; out=np.load(S+r"\ring_out.npy"); N=len(ring)
pd=bpy.data.objects['PlushDog']
if pd.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
assert pd.mode=='OBJECT'
me=pd.data; Mw=np.array(pd.matrix_world); Mi=np.linalg.inv(Mw)
V=np.array([v.co[:] for v in me.vertices]); W=(Mw[:3,:3]@V.T).T+Mw[:3,3]
me.calc_loop_triangles(); bvh=BVHTree.FromPolygons([tuple(p) for p in W],[tuple(t.vertices) for t in me.loop_triangles])
def mir(X): X=X.copy(); X[...,0]=2*C-X[...,0]; return X
g=np.exp(-0.5*(np.arange(-12,13)/4.0)**2); g/=g.sum()
Wn=W.copy()
for side in ('R','L'):
    M=(lambda X:X) if side=='R' else mir
    hd=np.full(N,np.nan)
    for i in range(N):
        u,v=ring[i]+0.2*out[i]; o=M(O+u*e1+v*e2+20*n); dirv=M(O+u*e1+v*e2+19*n)-o
        hit=bvh.ray_cast(Vector(o),Vector(dirv),40)
        if hit[0] is not None: hd[i]=20-hit[3]
    D=hr-hd; valid=np.isfinite(D)&(np.abs(D)<0.8); valid[196:237]=False
    D=np.where(valid,D,0.0)
    Ds=np.convolve(np.r_[D[-12:],D,D[:12]],g,'same')[12:-12]
    # verts near this eye
    X=M(W)-O; uvw=np.c_[X@e1,X@e2,X@n]
    near=np.where((np.abs(uvw[:,0])<13)&(np.abs(uvw[:,1])<12)&(uvw[:,2]>-0.5)&(uvw[:,2]<9))[0]
    q=uvw[near]; best=np.zeros(len(q),int); bd=np.full(len(q),9e9)
    for c0 in range(0,N,64):
        dd=np.hypot(q[:,None,0]-ring[None,c0:c0+64,0],q[:,None,1]-ring[None,c0:c0+64,1]); k=dd.argmin(1); m=dd[np.arange(len(q)),k]<bd
        best[m]=c0+k[m]; bd[m]=dd[np.arange(len(q)),k][m]
    sgn=np.sign(((q[:,:2]-ring[best])*out[best]).sum(1)); dout=bd*sgn
    fall=np.clip(1-np.clip(dout,0,FALL)/FALL,0,1)**2*(dout>-0.3)
    wf=np.clip(q[:,2]/np.maximum(hr[best],0.5),0,1)**2
    dw=Ds[best]*fall*wf
    mv=np.abs(dw)>1e-5
    q2=q.copy(); q2[:,2]+=dw
    Wq=O+np.outer(q2[:,0],e1)+np.outer(q2[:,1],e2)+np.outer(q2[:,2],n)
    Wn[near[mv]]=M(Wq[mv])
    print(side,'valid edge pts',valid.sum(),'edge diff before: max up %.2f max down %.2f'%(D.max(),D.min()),'verts moved',mv.sum(),'max move %.2f'%np.abs(dw).max())
L=(Mi[:3,:3]@Wn.T).T+Mi[:3,3]; me.vertices.foreach_set('co',L.ravel()); me.update()
q=bmesh.new(); q.from_mesh(me); print('head bad',sum(1 for e in q.edges if not e.is_manifold)); q.free()
