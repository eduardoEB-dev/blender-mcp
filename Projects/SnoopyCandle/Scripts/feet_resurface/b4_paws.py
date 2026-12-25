"""Step 12b: paw + crease skin of V5_PlushFeet: refine to .7 mm, volume-keeping (Taubin) de-jitter. Sole, joint face, pockets, finished belly kept. -- out.blend iterations"""
import bpy,bmesh,sys,numpy as np
out,IT=sys.argv[-2],int(sys.argv[-1]); s=open("b3_build.py").read(); s=s[s.index("f=np.load"):s.index("for name in(")]; exec(s)
o=bpy.data.objects["V5_PlushFeet"]; me=o.data; off=np.array(o.matrix_world.translation); b=bmesh.new(); b.from_mesh(me); vol=b.calc_volume()
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=lambda: np.array([v.co[:] for v in b.verts])+off
# pocket verts: reachable from joint face pockets = close to a biscuit
BB=[np.array([(q.matrix_world@v.co)[:] for v in q.data.vertices]) for q in[bpy.data.objects[f"V5_PlushBiscuit{i}"] for i in(1,2,3,4)]]; TB=BVHTree
def W():
    p=P(); w1=weight(p); z=p[:,2]; k=ss((z-.4)/1.2)*ss((44.6-z)/.8)*(1-w1)
    for c in BB: lo,hi=c.min(0)-.6,c.max(0)+.6; k[((p>lo)&(p<hi)).all(1)]=0
    return p,k
for it in range(12):
    p,k=W(); b.verts.index_update(); n=0; es=sorted([(e.calc_length(),i,e) for i,e in enumerate(b.edges) if k[e.verts[0].index]>0 and k[e.verts[1].index]>0 and e.calc_length()>.8],key=lambda t:-t[0])
    for L,_,e in es:
        fs=list(e.link_faces)
        if len(fs)!=2 or any(len(x.verts)!=3 for x in fs) or any(y.calc_length()>L+1e-7 for x in fs for y in x.edges): continue
        op=[next(v for v in x.verts if v not in e.verts) for x in fs]
        if op[0] is op[1]: continue
        m=bmesh.utils.edge_split(e,e.verts[0],.5)[1]; n+=1
        for x,q in zip(fs,op): bmesh.utils.face_split(x,m,q)
    if not n: break
p,k=W(); b.verts.index_update(); E=np.array([[v.index for v in e.verts] for e in b.edges]); p0=p.copy(); N=len(p)
def lap(p):
    d=p[E[:,1]]-p[E[:,0]]; w=1/np.maximum(np.linalg.norm(d,axis=1),.05); S=np.zeros((N,3)); 
    for a in range(3): S[:,a]=np.bincount(E[:,0],w*d[:,a],N)-np.bincount(E[:,1],w*d[:,a],N)
    return S/(np.bincount(E[:,0],w,N)+np.bincount(E[:,1],w,N))[:,None]
for _ in range(IT): p=p+.5*k[:,None]*lap(p); p=p-.53*k[:,None]*lap(p)
b.normal_update(); nr=np.array([v.normal[:] for v in b.verts]); mv=np.abs(((p-p0)*nr).sum(1))[k>.5]; print("[ paw points",(k>0).sum(),"normal shift p50/99/max",np.percentile(mv,[50,99,100]).round(3))
b.verts.ensure_lookup_table()
for i in np.where(k>0)[0]: b.verts[i].co=p[i]-off
print("[ faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"zero",sum(f.calc_area()<1e-8 for f in b.faces),"volume",round(vol,1),round(b.calc_volume(),1),"minz",p[:,2].min()); b.to_mesh(me); b.free()
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
