import bpy, sys
from mathutils import Vector, Matrix
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; bpy.ops.wm.open_mainfile(filepath=R+"Blender/NPMixUp_Print.blend"); D=bpy.data.objects; S=bpy.context.scene
cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.clip_end=3000; cam=D.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine="BLENDER_WORKBENCH"; sh=S.display.shading; sh.light="STUDIO"; sh.color_type="MATERIAL"; sh.show_cavity=False; S.view_settings.view_transform="Standard"; S.render.resolution_x=S.render.resolution_y=1400
W=S.world or bpy.data.worlds.new("w"); S.world=W; W.color=(.5,.5,.5)
for n,c,s in (("ElfGirl",(70,-70,124),92),("ElfBoy",(68,-70,126),92),("Machine",(141,-70,140),118)):
    for o in D:
        if o.type=="MESH": o.hide_render=o.name!=n; o.hide_set(False)
    d=Vector((0,-1,0)); cd.ortho_scale=s; cam.matrix_world=Matrix.Translation(Vector(c)+d*600)@(-d).to_track_quat("-Z","Y").to_matrix().to_4x4(); S.render.filepath=R+"Renders/2026-12-10_puzzle/src_"+n+".png"; bpy.ops.render.render(write_still=True)
