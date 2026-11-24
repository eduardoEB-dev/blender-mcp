# Mark hat bottom corner edge sharp near user row (shading only, no vertex moves). Rerun-safe.
import bpy, numpy as np, json
o=bpy.data.objects['_SC_Rest_Rebuild']; me=o.data; n=len(me.vertices)
bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']
a=np.empty(n*3);me.vertices.foreach_get('co',a); b=np.empty(n*3);bk.data.vertices.foreach_get('co',b)
assert np.abs(a-b).max()==0, 'hat not restored'
m=np.array(o.matrix_world); W=a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
P0=np.array([239.84,-59.88,262.72]); P1=np.array([245.59,-59.12,262.83])
# distance to user segment, extended 4 mm
def dseg(X):
    d=P1-P0; t=np.clip(((X-P0)@d)/(d@d),0,1); return np.linalg.norm(X-(P0+t[:,None]*d),axis=1)
E=np.empty(len(me.edges)*2,dtype=np.int64);me.edges.foreach_get('vertices',E);E=E.reshape(-1,2)
cand=np.where((dseg(W[E[:,0]])<4)&(dseg(W[E[:,1]])<4))[0]
# dihedral via face normals
me.calc_loop_triangles() if hasattr(me,'calc_loop_triangles') else None
pn=np.empty(len(me.polygons)*3);me.polygons.foreach_get('normal',pn);pn=pn.reshape(-1,3)
ek={}
lp=np.empty(len(me.loops),dtype=np.int64);me.loops.foreach_get('edge_index',lp)
ls=np.empty(len(me.polygons),dtype=np.int64);me.polygons.foreach_get('loop_start',ls)
lt=np.empty(len(me.polygons),dtype=np.int64);me.polygons.foreach_get('loop_total',lt)
cs=set(cand.tolist())
pid=np.repeat(np.arange(len(me.polygons)),lt)
for li in np.where(np.isin(lp,cand))[0]: ek.setdefault(int(lp[li]),[]).append(int(pid[li]))
sharp=[e for e,f in ek.items() if len(f)==2 and np.degrees(np.arccos(np.clip(pn[f[0]]@pn[f[1]],-1,1)))>45]
at=me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge','BOOLEAN','EDGE')
before=np.zeros(len(me.edges),dtype=bool); at.data.foreach_get('value',before)
v=before.copy(); v[sharp]=True; at.data.foreach_set('value',v); me.update()
print(json.dumps({'cand_edges':len(cand),'marked_sharp':len(sharp),'previously_sharp_total':int(before.sum()),'verts_moved':0}))
