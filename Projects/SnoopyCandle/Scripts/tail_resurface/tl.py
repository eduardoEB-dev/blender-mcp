import bpy,sys
from mathutils import Vector
show,tag,O=sys.argv[-2].split(","),sys.argv[-1],sys.argv[-3]; D=bpy.data; S=bpy.context.scene
for o in D.objects: o.hide_render=o.name not in show
for n in show: o=D.objects[n]; o.hide_viewport=False; o.hide_set(False)
if show[0].startswith("ChubbyBeagle"): D.objects[show[0]].location+=Vector((254.88,-240.58,112.48))
S.render.engine="BLENDER_WORKBENCH"; s=S.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.8,.8,.8); s.show_cavity=True; s.cavity_type="WORLD"
cd=D.cameras.new("q"); cd.type="ORTHO"; cd.clip_end=5000; cam=D.objects.new("q",cd); S.collection.objects.link(cam); S.camera=cam; S.render.resolution_x=S.render.resolution_y=700
for i,d in enumerate([(0,1,.1),(1,.4,.1),(1,0,0),(-1,.4,.1),(0,.5,-1),(0,.6,1),(0,-1,.1)]):
    d=Vector(d).normalized(); cd.ortho_scale=62; cam.location=Vector((461,75,57))+d*600; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); S.render.filepath=f"{O}/{tag}_{i}.png"; bpy.ops.render.render(write_still=True)
