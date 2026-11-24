# L ear: remove PlushDog 'melted' dome over PlushEarL guide block (user picks earL_blob_work/picks.json).
# Cutter = convex hull of ear top outline offset OFF mm, extruded z Z0..Z1 (no x clip). Mirrors R lobe+wall cuts.
import bpy, bmesh, numpy as np
OFF=globals().get('OFF',1.6); Z0=globals().get('Z0',260.0); Z1=globals().get('Z1',300.0)
from pathlib import Path
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
bk=path.with_name('SnoopyCandle_V4_pre_earL_lobe_cut.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
d=bpy.data.objects['PlushDog']; e=bpy.data.objects['PlushEarL']; assert d.mode!='EDIT' and e.mode!='EDIT'
ev=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices]); zt=ev[:,2].max(); P=ev[ev[:,2]>zt-0.02][:,:2]
def hull(p):
    p=sorted(map(tuple,p)); 
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for q in p:
        while len(lo)>=2 and cr(lo[-2],lo[-1],q)<=0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up)>=2 and cr(up[-2],up[-1],q)<=0: up.pop()
        up.append(q)
    return np.array(lo[:-1]+up[:-1])
H=hull(P); n=len(H)
# offset convex CCW polygon: move each edge out by OFF, intersect neighbours
E=[]
for i in range(n):
    a,b=H[i],H[(i+1)%n]; t=(b-a)/np.linalg.norm(b-a); nn=np.array([t[1],-t[0]]); E.append((a+nn*OFF,t))
O=[]
for i in range(n):
    (p1,t1),(p2,t2)=E[i-1],E[i]
    A=np.array([t1,-t2]).T
    if abs(np.linalg.det(A))<1e-9: O.append(p2); continue
    s=np.linalg.solve(A,p2-p1); O.append(p1+t1*s[0])
O=np.array(O)
def clip(poly,x0):
    out=[]
    for i in range(len(poly)):
        a,b=poly[i-1],poly[i]; ia,ib=a[0]>=x0,b[0]>=x0
        if ib:
            if not ia: out.append(a+(b-a)*(x0-a[0])/(b[0]-a[0]))
            out.append(b)
        elif ia: out.append(a+(b-a)*(x0-a[0])/(b[0]-a[0]))
    return np.array(out)
C=O
bm=bmesh.new()
bot=[bm.verts.new((x,y,Z0)) for x,y in C]; f=bm.faces.new(bot)
r=bmesh.ops.extrude_face_region(bm,geom=[f]); top=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
for v in top: v.co.z=Z1
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
cm=bpy.data.meshes.new('_wallcut'); bm.to_mesh(cm); bm.free()
c=bpy.data.objects.new('_wallcut',cm); bpy.context.scene.collection.objects.link(c)
def vol(me):
    b=bmesh.new(); b.from_mesh(me); v=b.calc_volume(); bad=sum(not x.is_manifold for x in b.edges); b.free(); return v*d.matrix_world.to_scale()[0]**3,bad
v0,_=vol(d.data)
m=d.modifiers.new('wall','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='MANIFOLD'
bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(d.evaluated_get(bpy.context.evaluated_depsgraph_get()))
d.modifiers.clear(); old=d.data; d.data=me; assert d.data==me; bpy.data.meshes.remove(old)
bpy.data.objects.remove(c,do_unlink=True)
v1,bad=vol(d.data)
# loose shells
b=bmesh.new(); b.from_mesh(d.data); b.verts.ensure_lookup_table(); seen=set(); sh=[]
for v in b.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); k=0
    while st:
        x=st.pop(); k+=1
        for ed in x.link_edges:
            y=ed.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    sh.append(k)
b.free()
from mathutils.bvhtree import BVHTree
from mathutils import Vector
me.calc_loop_triangles(); bv=BVHTree.FromPolygons([d.matrix_world@v.co for v in me.vertices],[t.vertices[:] for t in me.loop_triangles])
import json; pk=np.array(json.load(open(r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_blob_work/picks.json')))
left=sum(bv.find_nearest(Vector(x))[3]<0.01 for x in pk)
print('zt',round(zt,3),'hull pts',n,'removed mm3',round(v0-v1,1),'bad',bad,'shells',sorted(sh,reverse=True)[:5],'picks still on head',left,'/',len(pk))

result='done'
