import bpy,sys
from mathutils import Vector
show,tag,O=sys.argv[-2].split(","),sys.argv[-1],sys.argv[-3]; D=bpy.data; S=bpy.context.scene
for o in D.objects: o.hide_render=o.name not in show
for n in show: o=D.objects[n]; o.hide_viewport=False; o.hide_set(False)
if show[0].startswith("ChubbyBeagle"): D.objects[show[0]].location+=Vector((254.88,-240.58,112.48))
S.render.engine="BLENDER_WORKBENCH"; s=S.display.shading; s.light="MATCAP"; s.studio_light="metal_carpaint.exr" if 0 else s.studio_light; s.color_type="SINGLE"; s.single_color=(.8,.8,.8); s.light="STUDIO"; s.show_cavity=True; s.cavity_type="BOTH"; s.curvature_ridge_factor=1.5; s.curvature_valley_factor=1.5
cd=D.cameras.new("q"); cd.type="ORTHO"; cd.clip_end=5000; cam=D.objects.new("q",cd); S.collection.objects.link(cam); S.camera=cam
S.render.resolution_x=1000; S.render.resolution_y=700
V=[((422,-70,28),(-.3,-1,.15),95),((500,-70,28),(.3,-1,.15),95),((545,-10,28),(1,-.1,.1),95),((462,60,32),(0,1,-.15),95),((380,-10,28),(-1,-.1,.1),95),((420,-75,38),(-.1,-1,-.5),70),((505,-75,38),(.1,-1,-.5),70),((462,55,35),(.4,1,-.6),70),((462,-20,10),(0,-.15,-1),190)]
for i,(p,d,sc) in enumerate(V):
    d=Vector(d).normalized(); cd.ortho_scale=sc; cam.location=Vector(p)+d*600; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); S.render.filepath=f"{O}/{tag}_{i}.png"; bpy.ops.render.render(write_still=True)
