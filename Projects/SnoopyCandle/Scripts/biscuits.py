# 4 alignment biscuits across the z45 body/feet glue plane. Biscuit = stadium L x W, H tall (H/2 each side), CH chamfer top/bottom,
# prints standing (no supports). Holes = stadium +CL per side, depth H/2+DCL into PlushDog and PlushFeet (open on each part's bed face:
# far end bridges W+2CL -> no supports). Biscuits = separate objects PlushBiscuit1-4, seated in place.
import bpy, bmesh, math, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
ZP=45.0; L=16.0; W=6.0; H=8.0; CH=0.6; CL=0.2; DCL=0.3
C=(242.9,-8.4); R=45.0
SPOTS=[((C[0],C[1]+R),0),((C[0],C[1]-R),0),((C[0]+R,C[1]),90),((C[0]-R,C[1]),90)]   # (xy, long-axis angle deg)
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_biscuits.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
sc=bpy.context.scene.collection
def stadium(l,w,n=24):
    r=w/2; a=l/2-r; pts=[]
    for k in range(n+1): t=-math.pi/2+math.pi*k/n; pts.append((a+r*math.cos(t),r*math.sin(t)))
    for k in range(n+1): t=math.pi/2+math.pi*k/n; pts.append((-a+r*math.cos(t),r*math.sin(t)))
    return pts
def prism(name,rings):   # rings: list of (z, inset)
    bm=bmesh.new(); loops=[]
    for z,ins in rings: loops.append([bm.verts.new((x,y,z)) for x,y in stadium(L+2*ins if ins>0 else L+2*ins, W+2*ins)])
    for a,b in zip(loops,loops[1:]):
        n=len(a)
        for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bm.faces.new(list(reversed(loops[0]))); bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.objects.link(o); return o
dog=bpy.data.objects['PlushDog']; feet=bpy.data.objects['PlushFeet']
for k in range(1,5):
    o=bpy.data.objects.get(f'PlushBiscuit{k}')
    if o: m=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(m)
h=H/2; dh=h+DCL
cutters=[]
for k,((x,y),ang) in enumerate(SPOTS,1):
    Mw=Matrix.Translation((x,y,ZP))@Matrix.Rotation(math.radians(ang),4,'Z')
    b=prism(f'PlushBiscuit{k}',[(-h,-CH),(-h+CH,0),(h-CH,0),(h,-CH)]); b.matrix_world=Mw
    for c in dog.users_collection:
        if b.name not in c.objects: c.objects.link(b)
    if b.name in sc.objects and dog.name not in sc.objects: sc.objects.unlink(b)
    c=prism(f'_bcut{k}',[(-dh,CL),(dh,CL)]); c.matrix_world=Mw; cutters.append(c)
bpy.context.view_layer.update()
def diff(o,cut):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation='DIFFERENCE'; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; assert o.data==me; bpy.data.meshes.remove(old); me.name=nm
s3=dog.matrix_world.to_scale()[0]**3
def st(o,s=1):
    bm=bmesh.new(); bm.from_mesh(o.data); b=sum(not e.is_manifold for e in bm.edges); v=abs(bm.calc_volume())*s; bm.free(); return dict(v=len(o.data.vertices),bad=b,vol=round(v,1))
print('before dog',st(dog,s3),'feet',st(feet,s3))
for c in cutters: diff(dog,c); diff(feet,c)
print('after  dog',st(dog,s3),'feet',st(feet,s3))
for k in range(1,5): print(f'PlushBiscuit{k}',st(bpy.data.objects[f'PlushBiscuit{k}']))
for c in cutters: m=c.data; bpy.data.objects.remove(c,do_unlink=True); bpy.data.meshes.remove(m)
dog['biscuits']=feet['biscuits']=f'4x stadium {L}x{W}x{H}, clr {CL}/side, depth {h+DCL}'
bpy.ops.wm.save_mainfile(); print('saved')
