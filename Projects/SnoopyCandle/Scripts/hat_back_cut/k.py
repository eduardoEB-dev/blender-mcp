import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); W=bpy.context.scene; C=np.array([454.31,2.69])
def mk(n,f):
    z=np.load(f); m=bpy.data.meshes.new(n); m.from_pydata(z["v"].tolist(),[],z["t"].tolist()); o=bpy.data.objects.new(n,m); W.collection.objects.link(o); return o
H=mk("h","new/Hat_full.npz"); H0=mk("h0","ok/Hat.npz")
for n,f in(("band","new/Cuff_full.npz"),("key14","ok/GlueKey14.npz"),("key15","ok/GlueKey15.npz")):
    c=mk(n,f)
    for hn,h in(("new",H),("V3",H0)):
        if n=="band" and hn=="V3": continue
        for dz in(0,-.5,-3,-6,-10,-14,-17,-20,-23):
            c.location=(0,0,dz); k=c.modifiers.new("b","BOOLEAN"); k.operation='INTERSECT'; k.object=h; k.solver='MANIFOLD'; bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); c.modifiers.clear()
            if not m.vertices: print("[",n,hn,dz,0); continue
            m.calc_loop_triangles(); v=np.array([x.co for x in m.vertices]); t=np.array([x.vertices for x in m.loop_triangles]); p=v[t]; q=abs(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6); w=v+[0,0,dz]; r=np.hypot(*(v[:,:2]-C).T); print("[",n,hn,dz,round(q,2),"mm3 az",np.degrees(np.arctan2(v[:,1]-C[1],v[:,0]-C[0])).round(0).min(),np.degrees(np.arctan2(v[:,1]-C[1],v[:,0]-C[0])).round(0).max(),"r",r.min().round(2),r.max().round(2),"z",w[:,2].min().round(1),w[:,2].max().round(1))
