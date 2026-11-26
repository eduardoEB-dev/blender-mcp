"""Import clean front body + ribbons to Glove_Build, hide old GloveFront/GloveBack, render close-ups. OUT set by replace at send time."""
import bpy, bmesh, math
from mathutils import Vector
assert bpy.data.filepath.endswith('Glove.blend'), bpy.data.filepath
R='G:/Blender/blender-mcp/Projects/Glove/STL/'; OUT='@@OUT@@'
col=bpy.data.collections['Glove_Build']; M=bpy.data.materials
for nm,mat,rt in (('GloveFront_Clean',M['Tan'],.42),('GloveBack_Clean',M['Tan'],.42),('Ribbons_Front',M['Black'],1)):
    o=bpy.data.objects.get(nm)
    if o: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.stl_import(filepath=R+nm+'_raw.stl')
    o=bpy.context.selected_objects[0]; o.name=nm; o.data.name=nm
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
    if rt<1:
        m=o.modifiers.new('dec','DECIMATE'); m.ratio=rt; bpy.ops.object.modifier_apply(modifier=m.name)
    else:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(o.data); bm.free()
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(50)) if hasattr(o.data,'set_sharp_from_angle') else None
    o.data.materials.clear(); o.data.materials.append(mat)
    bm=bmesh.new(); bm.from_mesh(o.data)
    print(nm,len(bm.faces),'nm e',sum(1 for e in bm.edges if not e.is_manifold),[round(x,2) for x in o.dimensions]); bm.free()
for n in ('GloveFront','GloveBack'):
    o=bpy.data.objects.get(n)
    if o: o.hide_set(True); o.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
# render with temporary camera + lights, scene settings restored
sc=bpy.context.scene; old=(sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath)
cd=bpy.data.cameras.new('_cam'); cd.lens=70; cam=bpy.data.objects.new('_cam',cd); sc.collection.objects.link(cam); sc.camera=cam
lights=[]
for nm,loc,e,sz in (('_k',(60,-160,190),120000,150),('_f',(-150,-120,40),40000,200),('_r',(170,-40,60),50000,100)):
    ld=bpy.data.lights.new(nm,'AREA'); ld.energy=e; ld.size=sz; l=bpy.data.objects.new(nm,ld); sc.collection.objects.link(l)
    l.location=loc; l.rotation_euler=(Vector((0,0,50))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); lights.append(l)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; oldsh=(sh.color_type,sh.show_cavity,sh.show_shadows,sh.light)
sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.light='STUDIO'; sc.display.render_aa='8'
sc.render.resolution_x,sc.render.resolution_y=1100,900
def shot(name,pos,tgt,lens):
    cd.lens=lens; cam.location=pos; cam.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=OUT+'/'+name+'.png'; bpy.ops.render.render(write_still=True)
shot('top',(30,-190,130),(10,-10,78),90)
shot('right',(95,-210,30),(30,-8,42),115)
shot('front',(6,-250,70),(16,-8,72),120)
shot('left',(-110,-190,30),(-28,-8,38),100)
shot('bottom',(10,-210,-60),(2,-8,16),100)
shot('full',(0,-260,50),(0,0,50),60)
sh.color_type,sh.show_cavity,sh.show_shadows,sh.light=oldsh
for l in lights: bpy.data.lights.remove(l.data)
bpy.data.cameras.remove(cd)
sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath=old
print('done')
