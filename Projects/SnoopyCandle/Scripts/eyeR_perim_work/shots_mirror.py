# Solid viewport (OpenGL viewport capture, not render) of _EyesMirror + both eyes: front ortho + 2 true obliques (30 deg yaw each side, 15 deg down). User view restored.
import bpy, math
from mathutils import Vector
OUT='G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-24_eyeL-mirror/'
P=462.872; CEN=Vector((P,-53.4,243.0))
win=bpy.context.window_manager.windows[0]; scr=win.screen
area=max((a for a in scr.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height); sp=area.spaces.active; r3=sp.region_3d; reg=[r for r in area.regions if r.type=='WINDOW'][0]
saved=(r3.view_location.copy(),r3.view_rotation.copy(),r3.view_distance,r3.view_perspective,sp.shading.type)
for n in ('_TMP_Head_V5SmoothEyes_UpperFace','_TMP_Head_V5SmoothEyes_EyeRSealed','_TMP_Head_V5SmoothEyes_EyeRRecut','_TMP_Head_V5SmoothEyes_EyeRFit'): bpy.data.objects[n].hide_set(True)
for n in ('_TMP_Head_V5SmoothEyes_EyesMirror','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome'): bpy.data.objects[n].hide_set(False)
sp.shading.type='SOLID'
R=bpy.context.scene.render; rs=(R.resolution_x,R.resolution_y,R.resolution_percentage); R.resolution_x,R.resolution_y,R.resolution_percentage=1600,1000,100
def snap(fn):
    with bpy.context.temp_override(window=win,screen=scr,area=area,region=reg): bpy.ops.render.opengl(view_context=True)
    bpy.data.images['Render Result'].save_render(OUT+fn)
def look(d,dist,persp):
    d=Vector(d).normalized(); r3.view_rotation=d.to_track_quat('-Z','Z'); r3.view_location=CEN; r3.view_distance=dist; r3.view_perspective=persp
look((0,1,0),62,'ORTHO'); snap('01_front_both_eyes.png')
for tag,s in (('left',1),('right',-1)):
    yaw=math.radians(30)*s; pit=math.radians(15)
    d=(math.sin(yaw)*math.cos(pit),math.cos(yaw)*math.cos(pit),-math.sin(pit))
    look(d,95,'PERSP'); snap('02_oblique_%s_both_eyes.png'%tag)
R.resolution_x,R.resolution_y,R.resolution_percentage=rs
r3.view_location,r3.view_rotation,r3.view_distance,r3.view_perspective,sp.shading.type=saved
print('ok')
