# Pouch button -> gold part Button_Pouch: prism on traced seam along pouch face normal, flat back, recess in Belt.
import bpy, bmesh, json
from mathutils import Vector, Matrix
D=json.load(open(r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_button.json"))
c0,u,v,n=[Vector(D[k]) for k in ('c0','u','v','n')]; C=D['C']; O=D['outline']
BACK=-0.9; GAP=0.1; TOP=3.0; sc=bpy.context.scene
B=bpy.data.objects['Belt']; assert B.mode=='OBJECT' and len(B.data.vertices)==EXPECT and 'DoomSnoopy' in bpy.data.filepath
def offs(g):
    N=len(O); out=[]
    for i,p in enumerate(O):
        a=O[i-1]; b=O[(i+1)%N]; t=Vector((b[0]-a[0],b[1]-a[1])).normalized(); nn=Vector((t.y,-t.x))
        if nn.dot(Vector((p[0]-C[0],p[1]-C[1])))<0: nn=-nn
        out.append((p[0]+nn.x*g,p[1]+nn.y*g))
    return out
def prism(name,g,w0):
    bm=bmesh.new(); P=offs(g); W=lambda a,b,w:c0+u*a+v*b+n*w
    L=[bm.verts.new(W(a,b,w0)) for a,b in P]; H=[bm.verts.new(W(a,b,TOP)) for a,b in P]
    for i in range(len(P)):
        j=(i+1)%len(P); bm.faces.new((L[i],L[j],H[j],H[i]))
    bm.faces.new(L); bm.faces.new(H); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def bo(o,op,c):
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=c; m.solver='MANIFOLD'
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); o.modifiers.remove(m); o.data=me
    return o
bak=bpy.data.objects.get('Belt_prebutton')
if not bak:
    bak=bpy.data.objects.new('Belt_prebutton',B.data.copy()); B.users_collection[0].objects.link(bak); bak.hide_set(True); bak.hide_render=True
c1=prism('_btn',0,BACK); c2=prism('_btn2',GAP,BACK-GAP); bpy.context.view_layer.update()
x=bpy.data.objects.get('Button_Pouch')
if x: bpy.data.objects.remove(x,do_unlink=True)
but=bpy.data.objects.new('Button_Pouch',B.data.copy()); bpy.data.collections['Parts'].objects.link(but); but.color=(.85,.65,.1,1)
bo(but,'INTERSECT',c1); bo(B,'DIFFERENCE',c2)
bpy.data.objects.remove(c1,do_unlink=True); bpy.data.objects.remove(c2,do_unlink=True)
for m_ in list(bpy.data.meshes):
    if m_.users==0: bpy.data.meshes.remove(m_)
def rep(o):
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); isl=0
    for w in bm.verts:
        if w in seen: continue
        isl+=1; s=[w]; seen.add(w)
        while s:
            a=s.pop()
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); s.append(b)
    P=[(q.co-c0) for q in bm.verts]
    print(o.name,len(bm.verts),len(bm.faces),'islands',isl,'nm',sum(not e.is_manifold for e in bm.edges),'u',round(min(p.dot(u) for p in P),2),round(max(p.dot(u) for p in P),2),'v',round(min(p.dot(v) for p in P),2),round(max(p.dot(v) for p in P),2),'w',round(min(p.dot(n) for p in P),2),round(max(p.dot(n) for p in P),2)); bm.free()
rep(but); rep(B)
bpy.ops.wm.save_mainfile(); print('saved')
