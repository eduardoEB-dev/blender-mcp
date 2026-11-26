# Solid viewport screenshots of _EyeRFit + eyes: oblique = user's current view (saved/restored), front = FRONT axis centered on EyeR. Not renders.
import bpy
from mathutils import Vector
OUT='G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-24_eyeR-fit/'
win=bpy.context.window_manager.windows[0]; scr=win.screen
area=max((a for a in scr.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
sp=area.spaces.active; r3=sp.region_3d; reg=[r for r in area.regions if r.type=='WINDOW'][0]
saved=(r3.view_location.copy(),r3.view_rotation.copy(),r3.view_distance,r3.view_perspective,sp.shading.type)
for n in ('_TMP_Head_V5SmoothEyes_UpperFace','_TMP_Head_V5SmoothEyes_EyeRSealed','_TMP_Head_V5SmoothEyes_EyeRRecut'): bpy.data.objects[n].hide_set(True)
for n in ('_TMP_Head_V5SmoothEyes_EyeRFit','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome'): bpy.data.objects[n].hide_set(False)
sp.shading.type='SOLID'
R=bpy.context.scene.render; rs=(R.resolution_x,R.resolution_y,R.resolution_percentage); R.resolution_x,R.resolution_y,R.resolution_percentage=1400,1100,100
def snap(fn):
    with bpy.context.temp_override(window=win,screen=scr,area=area,region=reg):
        bpy.ops.render.opengl(view_context=True)
    bpy.data.images['Render Result'].save_render(OUT+fn)
snap('02_fit_oblique_userview.png')
with bpy.context.temp_override(window=win,screen=scr,area=area,region=reg): bpy.ops.view3d.view_axis(type='FRONT')
r3.view_location=Vector((479.07,-53.40,245.14)); r3.view_distance=45; r3.view_perspective='ORTHO'
snap('01_fit_front.png')
r3.view_location,r3.view_rotation,r3.view_distance,r3.view_perspective,sp.shading.type=saved
R.resolution_x,R.resolution_y,R.resolution_percentage=rs
print('saved', saved[1], saved[2])
