import bpy,bmesh,math
from mathutils import Vector
def clean(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();seen=set();cs=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];seen.add(v);c=[]
  while stack:
   q=stack.pop();c.append(q)
   for e in q.link_edges:
    w=e.other_vert(q)
    if w not in seen:seen.add(w);stack.append(w)
  cs.append(c)
 cs.sort(key=len,reverse=True);removed=0
 for c in cs[1:]:
  fs=set(f for v in c for f in v.link_faces);origin=c[0].co
  polygons=[list(f.verts) for f in fs]
  vol=abs(sum((f[0].co-origin).dot((f[i].co-origin).cross(f[i+1].co-origin))/6 for f in polygons for i in range(1,len(f)-1)))
  assert vol<.001,vol
  removed+=vol;bmesh.ops.delete(bm,geom=c,context='VERTS')
 assert all(e.is_manifold for e in bm.edges)
 bm.to_mesh(ob.data);bm.free();print(ob.name,'removed numerical fragments total mm3',removed)
for name in ['_BE_brim','_BE_hat']:clean(bpy.data.objects[name])
newbrim=bpy.data.objects['_BE_brim'];newhat=bpy.data.objects['_BE_hat']
forward=Vector((33.8,-85.9,0)).normalized()
volumes=[]
for depth in [0,.2,.5,1,3,5,10,15,21,25,35,50,75]:
 ob=bpy.data.objects.new('_BE_slide_check',newbrim.data.copy());bpy.context.scene.collection.objects.link(ob)
 ob.location=forward*depth
 m=ob.modifiers.new('Slide interference','BOOLEAN');m.object=newhat;m.operation='INTERSECT';m.solver='MANIFOLD'
 bpy.context.view_layer.update()
 me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
 # Recentering avoids cancellation on thin/degenerate contact fragments.
 if bm.verts:bmesh.ops.translate(bm,verts=list(bm.verts),vec=-bm.verts[0].co.copy())
 vol=abs(bm.calc_volume());bm.free()
 volumes.append(vol)
 print('slide mm',depth,'collision mm3',round(vol,8),'verts',len(me.vertices))
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
assert max(volumes)<.01, max(volumes)
print('SLIDE CHECK PASSED')
