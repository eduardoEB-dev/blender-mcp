# remove the 0.07 mm fins between eye-outline slot and eye-white pocket: cut head with eye-white pieces widened sideways only
import sys; sys.path.insert(0,"insp"); from common import *
H=O["head"]; W=float(sys.argv[-2]); out=sys.argv[-1]
def vol(o): b=bmesh.new(); b.from_mesh(o.data); v=b.calc_volume(); b.free(); return v
v0=vol(H)
for k in("domeL","domeR"):
    b=bmesh.new(); b.from_mesh(O[k].data); b.transform(O[k].matrix_world); b.normal_update()
    # eye axis = area-weighted dominant flat (back) normal
    F=np.array([(*f.normal,f.calc_area()) for f in b.faces]); best=max(F[np.argsort(-F[:,3])][:40],key=lambda r:F[(F[:,:3]@r[:3])>.9995,3].sum()); s=(F[:,:3]@best[:3])>.9995; ax=(F[s,:3]*F[s,3:]).sum(0); ax/=np.linalg.norm(ax); print("[",k,"axis",ax.round(4),"back area",F[s,3].sum().round(1)); a=Vector(ax)
    mv={}
    for v in b.verts:
        L=[f.normal-a*f.normal.dot(a) for f in v.link_faces if abs(f.normal.dot(a))<.35]
        if L:
            n=sum(L,Vector()); 
            if n.length>1e-6: n.normalize(); c=max(.5,min(n.dot(l.normalized()) for l in L)); mv[v]=n*(W/c)
    for v,d in mv.items(): v.co+=d
    # only as deep as the pocket: back stays; do not touch skin beyond the front: dome front stays inside its own bulge
    m=bpy.data.meshes.new("_f"); b.to_mesh(m); print("[   moved verts",len(mv),"of",len(b.verts),"nonmanifold",sum(not e.is_manifold for e in b.edges)); b.free(); o=bpy.data.objects.new("_f",m); bpy.context.scene.collection.objects.link(o)
    d=H.modifiers.new("b","BOOLEAN"); d.operation="DIFFERENCE"; d.object=o; d.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(H.evaluated_get(bpy.context.evaluated_depsgraph_get())); H.modifiers.remove(d); assert len(me.polygons)>1e5; H.data=me; bpy.data.objects.remove(o); v1=vol(H); print("[   removed mm3",round(v0-v1,2)); v0=v1
b=bmesh.new(); b.from_mesh(H.data); seen=set(); kill=[]; sh=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g.append(y)
    x=np.array([y.co for y in g]); sh.append((len(g),np.ptp(x,axis=0).round(2).tolist(),x.mean(0).round(1).tolist()))
    if len(g)<5000: kill+=g
sh.sort(key=lambda x:-x[0]); print("[ shells",len(sh)); [print("[   ",x) for x in sh[:6]]
bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(H.data); print("[ head faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1)); b.free()
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
