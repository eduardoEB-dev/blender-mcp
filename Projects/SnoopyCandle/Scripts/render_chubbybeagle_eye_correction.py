import bpy,zipfile,re,json,xml.etree.ElementTree as E
from pathlib import Path
from mathutils import Matrix,Vector
W=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');OUT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_print-optimize');OUT.mkdir(exist_ok=True)
# Render the rebuilt package's actual transforms and filament assignments.
z=zipfile.ZipFile(W.parent.parent/'STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf');main=z.read('3D/3dmodel.model').decode();ms=E.fromstring(z.read('Metadata/model_settings.config'));z.close()
def meta(o,k):return next((m.get('value') for m in o.findall('metadata') if m.get('key')==k),None)
def mat(t):
 a=[float(x) for x in t.split()];M=Matrix.Identity(4)
 for row in range(3):
  for col in range(3):M[row][col]=a[col*3+row]
 M.translation=a[9:12];return M
items={int(i):mat(t) for i,t in re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"',main)}
parts={int(o.get('id')):o for o in ms.findall('object')};mapping={'Hat':'_SC_Rest','HatBrim':'_SC_Piece'}
sc=bpy.context.scene;r=sc.render;sh=sc.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,sc.camera,sh.color_type,sh.light,sh.show_shadows,sh.show_cavity)
visibility={o:o.hide_render for o in sc.objects};made=[]
try:
 for o in sc.objects:o.hide_render=True
 ca=bpy.data.cameras.new('_EyeCorrectionCam');cam=bpy.data.objects.new('_EyeCorrectionCam',ca);sc.collection.objects.link(cam);made.append(cam);sc.camera=cam;ca.type='ORTHO'
 r.engine='BLENDER_WORKBENCH';r.resolution_x=r.resolution_y=800;r.resolution_percentage=100;sh.color_type='OBJECT';sh.light='STUDIO';sh.show_shadows=True;sh.show_cavity=True
 for pn in [2,4]:
  plate=next(p for p in ms.findall('plate') if meta(p,'plater_id')==str(pn));clones=[];bounds=[];index=pn-1;grid=Vector(((index%3)*307.2,-(index//3)*307.2,0))
  for inst in plate.findall('model_instance'):
   oid=int(meta(inst,'object_id'));ob=parts[oid];M=items[oid].copy();M.translation-=grid
   for part in ob.findall('part'):
    name=meta(part,'name');orig=bpy.data.objects[mapping.get(name,name)];center=Vector(tuple(float(meta(part,'source_offset_'+axis)) for axis in 'xyz'))
    clone=bpy.data.objects.new('_CorrectEye_'+name,orig.data);sc.collection.objects.link(clone);clone.matrix_world=M@Matrix.Translation(-center)@orig.matrix_world
    color=int(meta(part,'extruder') or meta(ob,'extruder'));clone.color=(.95,.95,.95,1) if color==2 else (.025,.025,.025,1);clone.hide_render=False;made.append(clone);clones.append(clone);bounds.extend(clone.matrix_world@Vector(c) for c in clone.bound_box)
  lo=Vector(tuple(min(p[i] for p in bounds) for i in range(3)));hi=Vector(tuple(max(p[i] for p in bounds) for i in range(3)));target=(lo+hi)/2;ca.ortho_scale=max(hi.x-lo.x,hi.y-lo.y,hi.z-lo.z)*1.5+12;cam.location=target+Vector((400,-600,420));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();r.filepath=str(OUT/f'plate_{pn}.png');bpy.ops.render.render(write_still=True)
  for clone in clones:bpy.data.objects.remove(clone,do_unlink=True);made.remove(clone)
 # Assembled close-up for an unambiguous color check.
 clones=[];eyes=[]
 for name in ['PlushDog','PlushNose','EyeL_dome','EyeR_dome','EyeL_black','EyeR_black']:
  orig=bpy.data.objects[name];clone=bpy.data.objects.new('_CorrectEye_'+name,orig.data);sc.collection.objects.link(clone);clone.matrix_world=orig.matrix_world;clone.color=(.95,.95,.95,1) if name=='PlushDog' or name.endswith('_dome') else (.025,.025,.025,1);clone.hide_render=False;clones.append(clone);made.append(clone)
  if name.startswith('Eye'):eyes.extend(orig.matrix_world@Vector(c) for c in orig.bound_box)
 lo=Vector(tuple(min(p[i] for p in eyes) for i in range(3)));hi=Vector(tuple(max(p[i] for p in eyes) for i in range(3)));target=(lo+hi)/2;ca.ortho_scale=95;cam.location=target+Vector((0,-650,150));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();r.filepath=str(OUT/'eyes_corrected_front.png');bpy.ops.render.render(write_still=True)
finally:
 for o in made:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 for o,hidden in visibility.items():o.hide_render=hidden
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,sc.camera,sh.color_type,sh.light,sh.show_shadows,sh.show_cavity=state
 if ca.users==0:bpy.data.cameras.remove(ca)
print('Updated plate 2/4 and assembled eye previews:',OUT)
