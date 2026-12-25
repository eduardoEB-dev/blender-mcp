import sys; sys.path.insert(0,"insp"); from common import *
def bb(o): c=np.array([o.matrix_world@Vector(x) for x in o.bound_box]); return c.min(0),c.max(0)
a=sys.argv[sys.argv.index("--")+1:]
for p in a:
    x,y=p.split(":"); A,B_=O[x],O[y]; (l,h),(m,n)=bb(A),bb(B_)
    if (np.maximum(l,m)>np.minimum(h,n)).any(): continue
    o=A.copy(); o.data=A.data.copy(); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new("i","BOOLEAN"); d.operation="INTERSECT"; d.object=B_; d.solver="MANIFOLD"; B_.hide_viewport=False; bpy.context.view_layer.update(); q=bmesh.new(); q.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()); q.transform(o.matrix_world); v=q.calc_volume(); c=np.array([z.co for z in q.verts]) if q.verts else None
    print("[",p,"overlap",round(v,2),"mm3",("box",c.min(0).round(1).tolist(),c.max(0).round(1).tolist()) if c is not None and v>.05 else ""); q.free(); bpy.data.objects.remove(o)
