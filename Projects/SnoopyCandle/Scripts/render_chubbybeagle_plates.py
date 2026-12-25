# Plate previews and valid 3MF thumbnail resources; temporary render objects only.
import bpy,json,math,os
from pathlib import Path
from mathutils import Matrix,Vector
W=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');OUT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_print-optimize');OUT.mkdir(parents=True,exist_ok=True)
# The builder's geometry and layout routines are pure Python up to config creation.
s={};source=(W.parent/'build_chubbybeagle_print.py').read_text();exec(source[:source.index('# Five PLA Basic')],s)
objects=s['objects'];mapping={'Hat':'_SC_Rest','HatBrim':'_SC_Piece'}
sc=bpy.context.scene;render=sc.render;shade=sc.display.shading
state=(render.engine,render.filepath,render.resolution_x,render.resolution_y,render.resolution_percentage,sc.camera,shade.color_type,shade.light,shade.show_shadows,shade.show_cavity)
hr={o:o.hide_render for o in sc.objects};made=[]
try:
 for o in sc.objects:o.hide_render=True
 camdata=bpy.data.cameras.new('_ChubbyBeaglePrintPreview');cam=bpy.data.objects.new('_ChubbyBeaglePrintPreview',camdata);sc.collection.objects.link(cam);made.append(cam);sc.camera=cam;camdata.type='ORTHO'
 render.engine='BLENDER_WORKBENCH';render.resolution_x=render.resolution_y=800;render.resolution_percentage=100;shade.color_type='OBJECT';shade.light='STUDIO';shade.show_shadows=True;shade.show_cavity=True
 colors=[(.4,.18,.065,1),(.92,.92,.92,1),(.75,.03,.035,1),(.025,.025,.025,1),(.68,.54,.36,1)]
 for pn in globals().get('PLATES',range(1,9)):
  clones=[];bounds=[]
  for item in objects:
   if item['plate']!=pn:continue
   R=Matrix(item['R'].tolist()).to_4x4();delta=Vector((float(item['xy'][0]),float(item['xy'][1]),float(-item['lo'][2])))-R.to_3x3()@Vector(item['center'])
   X=R.copy();X.translation=delta
   for name in item['names']:
    orig=bpy.data.objects[mapping.get(name,name)];clone=bpy.data.objects.new('_ChubbyBeaglePrint_'+name,orig.data);sc.collection.objects.link(clone);clone.matrix_world=X@orig.matrix_world;clone.color=colors[item['color']-1];clone.hide_render=False;clones.append(clone);made.append(clone)
    bounds.extend(clone.matrix_world@Vector(v) for v in clone.bound_box)
  lo=Vector(tuple(min(v[i] for v in bounds) for i in range(3)));hi=Vector(tuple(max(v[i] for v in bounds) for i in range(3)));target=(lo+hi)/2
  camdata.ortho_scale=max(hi.x-lo.x,hi.y-lo.y,hi.z-lo.z)*1.5+12
  cam.location=target+Vector((400,-600,420));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();render.filepath=str(OUT/f'plate_{pn}.png');bpy.ops.render.render(write_still=True)
  for clone in clones:bpy.data.objects.remove(clone,do_unlink=True);made.remove(clone)
finally:
 for o in made:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 for o,h in hr.items():o.hide_render=h
 render.engine,render.filepath,render.resolution_x,render.resolution_y,render.resolution_percentage,sc.camera,shade.color_type,shade.light,shade.show_shadows,shade.show_cavity=state
print('previews',OUT)
