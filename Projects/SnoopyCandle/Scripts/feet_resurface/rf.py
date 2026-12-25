import bpy,sys,math
from mathutils import Vector
show,tag=sys.argv[-2].split(","),sys.argv[-1]; D=bpy.data; S=bpy.context.scene
for o in D.objects: o.hide_render=o.name not in show
for n in show: o=D.objects[n]; o.hide_viewport=False; o.hide_set(False)
if show[0].startswith("ChubbyBeagle"): D.objects[show[0]].location+=Vector((254.88,-240.58,112.48))
S.render.engine="BLENDER_WORKBENCH"; s=S.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.8,.8,.8); s.show_cavity=True; s.cavity_type="WORLD"; s.show_backface_culling=False
cd=D.cameras.new("q"); cd.type="ORTHO"; cd.clip_end=5000; cam=D.objects.new("q",cd); S.collection.objects.link(cam); S.camera=cam
S.render.resolution_x=1000; S.render.resolution_y=650
V=[(0,.25),(60,.25),(120,.25),(180,.25),(240,.25),(300,.25),(0,1.2),(0,-1.2)]
for i,(az,e) in enumerate(V):
    a=math.radians(az); d=Vector((math.sin(a),-math.cos(a),0))*math.cos(math.atan(e)*(1 if abs(e)<1 else 1.3))+Vector((0,0,math.sin(math.atan(e)*(1 if abs(e)<1 else 1.3))))
    d.normalize(); cd.ortho_scale=215; cam.location=Vector((460,-20,28))+d*800; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); S.render.filepath=f"//../{tag}_{i}.png"; S.render.filepath=sys.argv[-3]+f"/{tag}_{i}.png"; bpy.ops.render.render(write_still=True)
