# Loops lean: bottom ends 2 deg past boxes. Move those corners Body_Lower -> Belt, shifted 0.15 + 0.05 up to close the old 0.1 notch gap.
import bpy, bmesh, json, math
from mathutils import Vector, Matrix
D=json.load(open(r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_belt.json"))
st,sb=D['top'],D['bot']; c=D['c']; sc=bpy.context.scene; GAP=.1
pbot=lambda x,y:x*sb[0]+y*sb[1]+sb[2]
PATCH=[('L1',-153.3,-150.2,-1.15,19.9,24.6)]  # L2 checked, not clipped
assert 'DoomSnoopy' in bpy.data.filepath
B=bpy.data.objects['Belt']; L=bpy.data.objects['Body_Lower']
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
assert len(B.data.vertices)==37037 and len(L.data.vertices)==70313
for o,nm in ((B,'Belt_preloop'),(L,'Body_Lower_preloop')):
    if nm not in bpy.data.objects:
        k=bpy.data.objects.new(nm,o.data.copy()); o.users_collection[0].objects.link(k); k.hide_set(True); k.hide_render=True
def box(name,a,b,low,ub,uf,g):
    m=math.radians((a+b)/2); h=math.radians((b-a)/2); u=(math.cos(m),math.sin(m)); t=(-u[1],u[0]); w=22.3*math.sin(h)+g
    bm=bmesh.new(); xy=[(c[0]+u[0]*p+t[0]*q,c[1]+u[1]*p+t[1]*q) for p in (ub-g,uf) for q in (-w,w)]
    T=[bm.verts.new((x,y,pbot(x,y)+.0)) for x,y in xy]; Bo=[bm.verts.new((x,y,pbot(x,y)+low-g)) for x,y in xy]
    bm.faces.new([T[i] for i in (0,1,3,2)]); bm.faces.new([Bo[i] for i in (2,3,1,0)])
    for i,j in ((0,1),(1,3),(3,2),(2,0)): bm.faces.new((T[i],Bo[i],Bo[j],T[j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o,Vector((-t[0],-t[1],0))
def bo(o,op,cu):
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=cu; m.solver='MANIFOLD'
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); o.modifiers.remove(m); o.data=me
nb=Vector((-sb[0],-sb[1],1)).normalized()
for nm,a,b,low,ub,uf in PATCH:
    c1,tdir=box('_p1',a,b,low,ub,uf,0); c2,_=box('_p2',a,b,low,ub,uf,GAP); bpy.context.view_layer.update()
    pc=bpy.data.objects.new('_piece',L.data.copy()); sc.collection.objects.link(pc); bpy.context.view_layer.update()
    bo(pc,'INTERSECT',c1); print(nm,'piece verts',len(pc.data.vertices))
    pc.data.transform(Matrix.Translation(tdir*.15+nb*.05))
    bo(B,'UNION',pc); bo(L,'DIFFERENCE',c2)
    for x in (pc,c1,c2): bpy.data.objects.remove(x,do_unlink=True)
for m_ in list(bpy.data.meshes):
    if m_.users==0: bpy.data.meshes.remove(m_)
for o in (B,L):
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); sz=[]
    for w in bm.verts:
        if w in seen: continue
        s=[w]; seen.add(w); k=0
        while s:
            a=s.pop(); k+=1
            for e in a.link_edges:
                x=e.other_vert(a)
                if x not in seen: seen.add(x); s.append(x)
        sz.append(k)
    print(o.name,len(bm.verts),'islands',sorted(sz,reverse=True)[:5],'nm',sum(not e.is_manifold for e in bm.edges)); bm.free()
