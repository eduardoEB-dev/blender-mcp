"""feet 4/4 (Blender): Solid cut z 0..45, biscuit holes copied. V2.blend -- out.blend"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; C=bpy.context; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
z=np.load("feet_f1.npz"); O=np.load("orig.npz"); X=z["X"].copy(); P=z["P"]; belly=z["belly"]; d=z["d"]; tail=z["tail"]
X=np.load("feet_f3.npz")["X"]
c=O["c"].copy(); c[z["u"]]=X
assert np.isfinite(c).all()
def new(n,b): me=D.meshes.new(n); b.to_mesh(me); o=D.objects.new(n,me); C.scene.collection.objects.link(o); return o
me=D.meshes.new("full"); me.from_pydata(c.tolist(),[],O["t"].tolist()); full=D.objects.new("full",me); C.scene.collection.objects.link(full)
def box(lo,hi):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1); lo,hi=np.array(lo,float),np.array(hi,float)
    for v in b.verts: v.co=Vector((np.array(v.co)+.5)*(hi-lo)+lo)
    o=new("box",b); b.free(); return o
def bo(o,c_,op):
    for q in(o,c_): q.hide_viewport=False; q.hide_set(False)
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=c_; m.solver="MANIFOLD"; C.view_layer.update(); me=D.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; D.meshes.remove(old); D.objects.remove(c_)
def info(o):
    b=bmesh.new(); b.from_mesh(o.data); r=(len(b.faces),"vol",round(b.calc_volume(),1),"nm",sum(not e.is_manifold for e in b.edges)); b.free(); return r
b=bmesh.new(); b.from_mesh(full.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); print("[ inconsistent edges left",sum(not x.is_contiguous for x in b.edges)); b.to_mesh(full.data); b.free()   # original has 2 flipped faces: MANIFOLD refuses them
n0=len(full.data.polygons); bo(full,box((300,-200,0),(620,200,45)),"INTERSECT"); assert len(full.data.polygons)<n0*.6; feet=D.objects["V5_PlushFeet"]; print("[ new solid",info(full),"old",info(feet))
old=feet.copy(); old.data=feet.data.copy(); C.scene.collection.objects.link(old)
holes=box((400,-65,38),(520,48,45.0)); bo(holes,old,"DIFFERENCE"); print("[ holes",info(holes)); 
b=bmesh.new(); b.from_mesh(holes.data)
for v in b.verts:
    if v.co.z>44.99: v.co.z=46
b.to_mesh(holes.data); b.free(); bo(full,holes,"DIFFERENCE")
b=bmesh.new(); b.from_mesh(full.data); seen=set(); G=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g.append(y)
    G.append(g)
G.sort(key=len); print("[ shells",[len(g) for g in G][-6:])
for g in G[:-1]: bmesh.ops.delete(b,geom=g,context="VERTS")
b.transform(feet.matrix_world.inverted()); b.to_mesh(full.data); b.free()
o_=feet.data; nm=o_.name; feet.data=full.data; D.objects.remove(full); D.meshes.remove(o_); feet.data.name=nm; feet.data.materials.clear(); print("[ feet now",info(feet))
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
