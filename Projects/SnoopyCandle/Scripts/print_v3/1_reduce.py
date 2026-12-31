"""V3 (read only) -> reduced closed meshes red/<Part>.npz in V3 coordinates.  blender -b V3.blend --python 1_reduce.py   (cwd = work folder)"""
import bpy,bmesh,sys,os,json,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lib import P
KEYS={**{"GlueKey%d"%i:"V5_GlueKey%d"%i for i in (12,13)},**{"Biscuit"+k:"V6_Biscuit"+k for k in("L1","L2","R1","R2")}}   # hat band keys dropped, arm biscuits added 2026-12-27
GOAL=dict(Body=320000,Head=240000,ArmL=110000,ArmR=110000,FootL=120000,FootR=120000,Hat=320000,Cuff=110000,Brim=140000,Tongue=40000)
MAXD=.025; rep={}
def arr(m):
    m.calc_loop_triangles(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",c); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); return c.reshape(-1,3),t.reshape(-1,3)
def nonman(t):
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); n=np.unique(e,axis=0,return_counts=True)[1]; return int((n!=2).sum())
def near(tree,q): return np.array([tree.find_nearest(p)[3] for p in q])
def vol(c,t): return float(np.einsum('ij,ij->i',c[t[:,0]],np.cross(c[t[:,1]],c[t[:,2]])).sum()/6)
for k,n in {**P,**KEYS}.items():
    o=bpy.data.objects[n]; b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); nm0=sum(not e.is_manifold for e in b.edges)
    lo=np.min([v.co[:] for v in b.verts],0); hi=np.max([v.co[:] for v in b.verts],0); ctr=(lo+hi)/2
    for v in b.verts: v.co-=type(v.co)(ctr)
    bmesh.ops.triangulate(b,faces=b.faces[:],quad_method='BEAUTY',ngon_method='EAR_CLIP')
    m=bpy.data.meshes.new(k); b.to_mesh(m); b.free(); C,T=arr(m); goal=GOAL.get(k); full=len(T); best=None
    src=BVHTree.FromPolygons(C.tolist(),T.tolist(),all_triangles=True); rng=np.random.default_rng(0); qs=C[rng.permutation(len(C))[:150000]]
    if goal:
        for _ in range(4):
            w=bpy.data.objects.new(k,m); bpy.context.scene.collection.objects.link(w); d=w.modifiers.new('d','DECIMATE'); d.ratio=min(1,goal/full); d.use_collapse_triangulate=True
            bpy.context.view_layer.update(); r=bpy.data.meshes.new_from_object(w.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(w)
            c,t=arr(r); a=near(src,c); g=near(BVHTree.FromPolygons(c.tolist(),t.tolist(),all_triangles=True),qs); dm=max(a.max(),g.max())
            print("[",k,"try",len(t),"max dev",round(float(dm),4),"p99.9",round(float(np.percentile(g,99.9)),4),"nonman",nonman(t),flush=True)
            if best is None or dm<best[2]: best=(c,t,float(dm))
            if dm<=(.1 if k=='Hat' else MAXD): break
            goal=int(goal*1.4)
        c,t,dm=best
    else: c,t,dm=C,T,0.
    f=c.astype(np.float32).astype(float); u,inv=np.unique(f,axis=0,return_inverse=True); tt=inv.ravel()[t]; bad=(tt[:,0]==tt[:,1])|(tt[:,1]==tt[:,2])|(tt[:,2]==tt[:,0]); tt=tt[~bad]
    rep[k]=dict(full=full,out=len(tt),maxdev=round(dm,4),nonman_src=nm0,nonman_tri=nonman(T),nonman_out=nonman(tt),vol0=round(vol(C,T),1),vol=round(vol(u,tt),1)); print("[",k,rep[k],flush=True)
    np.savez("red/"+k+".npz",v=u+ctr,t=tt,ctr=ctr)
json.dump(rep,open("red/report.json","w"),indent=1); print("[ DONE")
