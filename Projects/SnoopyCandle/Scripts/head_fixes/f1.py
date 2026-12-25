# trim hat where the brim (as seated) runs into its wall
import sys; sys.path.insert(0,"insp"); from common import *
H=O["hat"]; Bm=O["brim"]; gap=float(sys.argv[-2]); out=sys.argv[-1]
c=Bm.copy(); c.data=Bm.data.copy(); bpy.context.scene.collection.objects.link(c); n=Vector((-.5547,.832,0)).normalized(); c.location=c.location+n*gap; c.hide_viewport=False
m=H.modifiers.new("b","BOOLEAN"); m.operation="DIFFERENCE"; m.object=c; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(H.evaluated_get(bpy.context.evaluated_depsgraph_get())); H.modifiers.remove(m); H.data=me
b=bmesh.new(); b.from_mesh(me); seen=set(); kill=[]; sh=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g.append(y)
    x=np.array([y.co for y in g]); sh.append((len(g),np.ptp(x,axis=0).round(2).tolist(),x.mean(0).round(1).tolist()))
    if len(g)<200: kill+=g
sh.sort(key=lambda x:-x[0]); print("[ shells",len(sh)); [print("[   ",x) for x in sh[:8]]
bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(me); print("[ hat faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1)); b.free(); bpy.data.objects.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
