from pathlib import Path
import re,json,zipfile,hashlib,xml.etree.ElementTree as E
import numpy as np
R=Path('Projects/SnoopyCandle/Renders/2026-11-15_print-optimize');P=Path('Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf');W=Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work');BACKUP=W/'eye_color_fix/ChubbyBeagleCandleHolder_X2D_before_eye_color_fix.3mf'
def meta(o,key):return next((m.get('value') for m in o.findall('metadata') if m.get('key')==key),None)
def transform(t):
 a=np.array([float(v) for v in t.split()]);M=np.eye(4);M[:3,:3]=a[:9].reshape(3,3).T;M[:3,3]=a[9:12];return M
# Update only the affected plate thumbnails; preserve every other entry exactly.
tmp=P.with_suffix('.eye_thumbnail.tmp.3mf')
with zipfile.ZipFile(P) as zi,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
 for n in zi.namelist():zo.writestr(n,(R/f'plate_{n.split("plate_")[-1]}').read_bytes() if n in ['Metadata/plate_2.png','Metadata/plate_4.png'] else zi.read(n))
tmp.replace(P)
with zipfile.ZipFile(P) as z,zipfile.ZipFile(BACKUP) as old:
 assert z.testzip() is None
 main=z.read('3D/3dmodel.model').decode();oldmain=old.read('3D/3dmodel.model').decode();ms=E.fromstring(z.read('Metadata/model_settings.config'));cfg=json.loads(z.read('Metadata/project_settings.config'));objects={o.get('id'):o for o in ms.findall('object')};items={i:transform(t) for i,t in re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"',main)}
 old_meshes=re.findall(r'<object id="\d+"[^>]*><mesh>.*?</object>',oldmain,re.S);assert all(mesh in main for mesh in old_meshes);assert len(old_meshes)==24
 part_colors={meta(p,'name'):int(meta(p,'extruder') or meta(o,'extruder')) for o in objects.values() for p in o.findall('part')}
 assert part_colors['EyeL_dome']==part_colors['EyeR_dome']==2
 assert part_colors['EyeL_black']==part_colors['EyeR_black']==4
 assert cfg['filament_colour'][1]=='#FFFFFF' and cfg['filament_colour'][3]=='#000000'
 assert main.count('paint_fuzzy_skin=')==366198
 assert len(objects)==24 and len(ms.findall('plate'))==8
 report={'mesh_resources_identical_to_previous':True,'mesh_count':24,'object_count':24,'plate_count':8,'eye_part_filaments':{k:v for k,v in part_colors.items() if k.startswith('Eye')},'plate_colors':{},'smooth_dom es':True,'fuzzy_face_annotations_preserved':366198,'plate_2_bounds':{}}
 boxes={}
 for plate in ms.findall('plate'):
  pn=int(meta(plate,'plater_id'));colors=set();offset=np.array([((pn-1)%3)*307.2,-((pn-1)//3)*307.2,0])
  for inst in plate.findall('model_instance'):
   oid=meta(inst,'object_id');obj=objects[oid];M=items[oid];wrapper=re.search(r'<object id="'+oid+r'"[^>]*>\s*<components>.*?</components></object>',main,re.S).group();vs=[]
   for part in obj.findall('part'):
    colors.add(int(meta(part,'extruder') or meta(obj,'extruder')))
    if meta(part,'name').endswith('_dome'):assert meta(obj,'fuzzy_skin')=='none'
    sub=part.get('id');mesh=re.search(r'<object id="'+sub+r'"[^>]*>.*?</object>',main,re.S).group();v=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',mesh),float);vs.append(v@M[:3,:3].T+M[:3,3]-offset)
   pts=np.concatenate(vs);lo,hi=pts.min(0),pts.max(0)
   assert lo[:2].min()>=-1e-5 and hi[:2].max()<=256.00001,(pn,oid,lo,hi)
   assert abs(lo[2])<.0002,(pn,oid,lo[2])
   if pn==2:boxes[oid]=(lo,hi);report['plate_2_bounds'][meta(obj,'name')]=[lo.tolist(),hi.tolist()]
  assert len(colors)==1,(pn,colors)
  report['plate_colors'][pn]=list(colors)
 for a,(lo,hi) in boxes.items():
  for b,(lj,hj) in boxes.items():
   if a>=b:continue
   gap=np.maximum(lj[:2]-hi[:2],lo[:2]-hj[:2]);assert gap.max()>10,(a,b,gap)
 report['slicer_status']='CLI crashes on unchanged control and corrected input; automatic re-slice unavailable.'
 report['sha256']=hashlib.sha256(P.read_bytes()).hexdigest();report['smooth_domes']=report.pop('smooth_dom es')
 (W/'eye_color_fix/final_validation.json').write_text(json.dumps(report,indent=2));print('Verified white domes, black eye/eyelid parts; all 24 meshes unchanged; all 8 plates single-color; flat bed contact and >10 mm spacing on affected white plate.')
 # Update the prior verification record to distinguish baseline slicing from this color correction.
 vpath=P.with_name('ChubbyBeagleCandleHolder_X2D_validation.json');v=json.loads(vpath.read_text());v['baseline_all_eight_plates_sliced']=True;v['all_eight_plates_sliced']=False;v['final_payload_matches_sliced_input']=False;v['sha256']=report['sha256'];v['eye_color_correction']=report;v['slicer_result']='Previous baseline sliced successfully. Color correction statically verified; fresh automatic slicing blocked by CLI crashes on both control and revised files.';vpath.write_text(json.dumps(v,indent=2))
