import bpy,sys
from mathutils import Vector
# args: outprefix  names(comma) ; views
O,show=sys.argv[-2],sys.argv[-1].split(",");D=bpy.data;S=bpy.context.scene
for o in D.objects:o.hide_render=o.name not in show
for n in show:o=D.objects[n];o.hide_viewport=False;o.hide_set(False)
if show[0].startswith("ChubbyBeagle"):D.objects[show[0]].location+=Vector((254.88,-240.58,112.48))
S.render.engine="BLENDER_WORKBENCH";s=S.display.shading;s.light="STUDIO";s.color_type="SINGLE";s.single_color=(.8,.8,.8);s.show_cavity=True;s.cavity_type="WORLD"
cd=D.cameras.new("q");cd.type="ORTHO";cd.clip_end=5000;cam=D.objects.new("q",cd);S.collection.objects.link(cam);S.camera=cam;S.render.resolution_x=S.render.resolution_y=700
for i,(d,c,z) in enumerate([((1,0,0),(460,0,130),290),((1,0,0),(461,70,57),75),((0,1,.1),(461,75,57),75),((1,1,.4),(461,70,57),75)]):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*900;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
