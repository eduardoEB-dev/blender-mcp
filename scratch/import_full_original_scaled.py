import bpy,json,numpy as np
from mathutils import Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
path=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/STL/ChubbyBeagle/plush dog 3d model 2.stl'
bpy.ops.wm.stl_import(filepath=path,global_scale=1.0,use_scene_unit=False)
o=bpy.context.object;o.name='ChubbyBeagle_FULL_ORIGINAL_Scaled'
ref=bpy.data.objects['PlushHat'];o.matrix_world=ref.matrix_world.copy();o.location.x+=400;o.location.y+=250
collection=bpy.data.collections.get('Original Source Reference') or bpy.data.collections.new('Original Source Reference')
if collection.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(collection)
for c in list(o.users_collection):c.objects.unlink(o)
collection.objects.link(o)
o['source_file']=path;o['reference_only']=True;o['assembly_offset_mm']=[400.,250.,0.];o['scale_basis']='Exact PlushHat matrix_world; STL matches 3MF coordinates /100';o['fitted_matrix_world']=[float(x) for row in ref.matrix_world for x in row]
for p in o.data.polygons:p.use_smooth=True
bpy.context.view_layer.update()
bounds=np.array([o.matrix_world@Vector(v) for v in o.bound_box]);dims=bounds.max(0)-bounds.min(0)
for ob in bpy.context.selected_objects:ob.select_set(False)
o.select_set(True);bpy.context.view_layer.objects.active=o
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  reg=next(r for r in area.regions if r.type=='WINDOW')
  with bpy.context.temp_override(area=area,region=reg):bpy.ops.view3d.view_selected(use_all_regions=False)
print(json.dumps({'object':o.name,'vertices':len(o.data.vertices),'triangles':len(o.data.polygons),'scale':list(o.scale),'dimensions_mm':dims.tolist(),'reference_offset_mm':[400,250,0],'saved':False}))
