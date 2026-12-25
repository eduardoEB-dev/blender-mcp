import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=sys.argv[-1]
def arr(n,sh=0):
    o=bpy.data.objects[n]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]+sh
    m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); return co,t.reshape(-1,3)
co,t=arr("ChubbyBeagle_FULL_ORIGINAL_Scaled",np.array([254.88,-240.58,112.48])); tc,tt=arr("V5_PlushTongue")
# connected component of the original containing the tongue front
lab=np.arange(len(co)); 
for it in range(400):
    m=lab[t].min(1); l2=lab.copy(); np.minimum.at(l2,t.ravel(),np.repeat(m,3)); l2=l2[l2]; 
    if (l2==lab).all(): break
    lab=l2
c=co[t].mean(1); k=(np.abs(c-[463,-58,176])<[32,32,28]).all(1); O=BVHTree.FromPolygons(co.tolist(),t[k].tolist()); T=BVHTree.FromPolygons(tc.tolist(),tt.tolist()); tk=t[k]
h=O.ray_cast(Vector((463,-140,170)),Vector((0,1,0))); L=lab[tk[h[2]][0]]; q=lab==L; print("[ components",len(np.unique(lab)),"iters",it,"| tongue comp verts",q.sum(),"bbox",co[q].min(0).round(1),co[q].max(0).round(1))
# visible skin of the original that belongs to the tongue
u=np.unique(tk); n=np.zeros_like(co); fn=np.cross(co[tk[:,1]]-co[tk[:,0]],co[tk[:,2]]-co[tk[:,0]]); [np.add.at(n,tk[:,a],fn) for a in range(3)]; n[u]/=np.maximum(np.linalg.norm(n[u],axis=1),1e-12)[:,None]
D=[Vector(d).normalized() for d in((0,-1,0),(0,-1,-.6),(0,-1,.6),(.7,-1,0),(-.7,-1,0),(.7,-1,-.6),(-.7,-1,-.6),(.5,-1,.6),(-.5,-1,.6))]
P=[];N=[];V=[];U=[]
for i in u:
    p=Vector(co[i]); near=T.find_nearest(p,4)
    if near[0] is None: continue
    ni=Vector(n[i]); vis=sum(1 for d in D if d.dot(ni)>.05 and O.ray_cast(p+ni*.05+d*.02,d)[0] is None)
    if not vis: continue
    if near[3]<1.4 and near[1].dot(ni)>=.75: P.append(p[:]);N.append(ni[:]);V.append(vis)
    else: U.append(p[:])
P=np.array(P);N=np.array(N);dd=np.array([T.find_nearest(Vector(p))[3] for p in P]);print("[ dist to V5 tongue p50 p95",np.percentile(dd,[50,95]).round(2));print("[ non-tongue",len(U)); print("[ skin pts",len(P),P.min(0).round(1),P.max(0).round(1)); np.savez(W+"/skin.npz",P=P,N=N,V=V,U=np.array(U))
import collections
for z in range(163,190,2):
    s=P[(P[:,2]>=z)&(P[:,2]<z+2)]; print("[ z",z,len(s),s.min(0).round(1)[:2] if len(s) else "",s.max(0).round(1)[:2] if len(s) else "")
