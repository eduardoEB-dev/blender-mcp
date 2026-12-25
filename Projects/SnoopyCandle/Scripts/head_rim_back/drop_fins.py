"""Remove the 3 paper-thin sheets mouth_graft3d.py left on V5_Body (graft-box rim, inside the head).
Body minus (Head within thin slabs around the sheets), so the real head/body joint is kept.
blender -b X.blend --python drop_fins.py -- --save-as Y.blend"""
import bpy,bmesh,sys,numpy as np
out=sys.argv[sys.argv.index("--save-as")+1]
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
H,Bd=bpy.data.objects["V5_Head"],bpy.data.objects["V5_Body"]; sc=bpy.context.scene.collection; hid=Bd.hide_get(),Bd.hide_viewport
Bd.hide_set(False); Bd.hide_viewport=False
def box(lo,hi):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1); 
    for v in b.verts: v.co=[(l+h)/2+c*(h-l) for l,h,c in zip(lo,hi,v.co)]
    m=bpy.data.meshes.new("s"); b.to_mesh(m); b.free(); o=bpy.data.objects.new("s",m); sc.objects.link(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons),op; o.data=me
def st(o,t):
    b=bmesh.new(); b.from_mesh(o.data); seen=set(); sh=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; seen.add(v); n=0
        while q:
            x=q.pop(); n+=1
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); q.append(y)
        sh.append(n)
    print("[",t,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"shells",sorted(sh)[::-1][:6],"vol",round(b.calc_volume(),1)); b.free()
st(Bd,"body old"); w=.5
C=box((413.94-w,-68,160),(413.94+w,-22,214)); boo(C,box((513.06-w,-68,160),(513.06+w,-22,214)),"UNION"); boo(C,box((413.3,-22.94-w,160),(513.7,-22.94+w,214)),"UNION"); boo(C,H,"INTERSECT")
boo(Bd,C,"DIFFERENCE")
for o in[o for o in bpy.data.objects if o.name=="s" or o.name.startswith("s.")]: bpy.data.objects.remove(o)
b=bmesh.new(); b.from_mesh(Bd.data); seen=set(); kill=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g.append(y)
    if len(g)<200: kill+=g; P=np.array([x.co for x in g]); print("[ drop crumb",len(g),"verts size mm",np.ptp(P,axis=0).round(3),"at",P[0].round(1))
bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(Bd.data); b.free()
st(Bd,"body new"); b=np.array([v.co for v in Bd.data.vertices]); f=b[(b[:,1]<-18)]; print("[ front body z max",f[:,2].max())
Bd.hide_set(hid[0]); Bd.hide_viewport=hid[1]
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE",out)
