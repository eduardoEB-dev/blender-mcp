"""Render NP3_* ribbon (front, oblique, close) -> Renders/2026-12-09_ribbon-v2/. Run via bx.py."""
import bpy
from mathutils import Vector
S=bpy.context.scene; cam=bpy.data.objects["_rcam"]
show=[o for o in bpy.data.objects if o.name.startswith("NP3_")]
prev={x.name:x.hide_render for x in bpy.data.objects}
for x in bpy.data.objects:
    if x.type=="MESH": x.hide_render = x not in show
S.render.engine="BLENDER_WORKBENCH"; S.display.shading.light="STUDIO"; S.display.shading.color_type="OBJECT"; S.display.shading.show_cavity=False
pts=[o.matrix_world@Vector(c) for o in show for c in o.bound_box]
mn=Vector([min(p[i] for p in pts) for i in range(3)]); mx=Vector([max(p[i] for p in pts) for i in range(3)]); ctr=(mn+mx)/2
cam.data.type="ORTHO"
for tag,d,c,sc in (("front",Vector((0,-1,0)),ctr,(mx.x-mn.x)*1.05),("oblique",Vector((0.5,-0.75,0.45)),ctr,(mx.x-mn.x)*1.05),("close",Vector((0.4,-0.8,0.45)),Vector((ctr.x+20,ctr.y,ctr.z-12)),40)):
    d.normalize(); cam.data.ortho_scale=sc; cam.location=c+d*300; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
    S.render.resolution_x,S.render.resolution_y=1800,900
    S.render.filepath=f"G:/Blender/blender-mcp/Projects/NPMixUp/Renders/2026-12-09_ribbon-v2/np3_{tag}.png"; bpy.ops.render.render(write_still=True)
for n,h in prev.items(): bpy.data.objects[n].hide_render=h
print("RENDERED np3_front.png np3_oblique.png np3_close.png")
