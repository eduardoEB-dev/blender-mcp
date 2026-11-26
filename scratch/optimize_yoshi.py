import json, zipfile, re
from pathlib import Path
root=Path(r'G:\Blender\blender-mcp')
wf=root/'Projects/Workflows/3MF_Print_Optimize'
src=Path(r'C:\Users\eduar\Downloads\YOSHI_OEUF_multipart.3mf')
tpl=root/'Projects/NewCupProject/Final/Etsy Snoopy/Snoopy Cooler Cup X2D - Etsy.3mf'
dst=root/'scratch/YOSHI_OEUF_X2D_profile.3mf'
with zipfile.ZipFile(src) as zs, zipfile.ZipFile(tpl) as zt:
 b=json.loads(zs.read('Metadata/project_settings.config')); a=json.loads(zt.read('Metadata/project_settings.config'))
 nf=len(b['filament_colour']); nt=len(a['filament_colour']); nv=len(a['filament_extruder_variant'])//nt
 out=dict(a)
 skip={'wipe_tower_x','wipe_tower_y','different_settings_to_system','flush_volumes_matrix','flush_volumes_vector'}
 for k,v in a.items():
  if k in skip or not isinstance(v,list): continue
  if len(v)==nt: out[k]=[v[0]]*nf
  elif len(v)==nt*nv: out[k]=v[:nv]*nf
 out['filament_colour']=b['filament_colour']
 out['filament_self_index']=[str(i+1) for i in range(nf) for _ in range(nv)]
 out['filament_map']=['1']*nf
 out['flush_volumes_matrix']=b['flush_volumes_matrix'][:nf*nf]*2
 out['flush_volumes_vector']=['140']*(2*nf)
 # Same 256 mm bed and plate grid: preserve all build transforms.
 for k in ['wipe_tower_x','wipe_tower_y']: out[k]=b[k]
 changes=['enable_support','skeleton_infill_density','skin_infill_density','sparse_infill_density','layer_height','sparse_infill_pattern','support_type','support_threshold_angle']
 for k in changes:
  if k in b: out[k]=b[k]
 out['different_settings_to_system']=[';'.join(changes)]+['']*nf+['']
 # Every plate is a single color; do not inherit the cup's support color or purge overrides.
 for k in ['support_filament','support_interface_filament','flush_into_support','support_on_build_plate_only']:
  if k in b: out[k]=b[k]
 rep={'Metadata/project_settings.config':json.dumps(out,indent=4).encode()}
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as zo:
  for it in zs.infolist():
   if re.search(r'\.gcode|Metadata/plate_\d+\.json$',it.filename): continue
   zo.writestr(it.filename,rep.get(it.filename,zs.read(it.filename)),compress_type=it.compress_type)
 with zipfile.ZipFile(dst) as zz:
  assert zz.testzip() is None
  assert all(zz.read(n)==zs.read(n) for n in zz.namelist() if n!='Metadata/project_settings.config')
 p=json.loads((wf/'plans/YOSHI_OEUF_source_plan.json').read_text())
 p['source']=str(dst); p['printer']=out['printer_model']
 p['global'].update(support_top_z_distance='0.275',outer_wall_speed='40',outer_wall_acceleration='1000')
 for oid,o in p['objects'].items():
  if oid=='14': o['set'].update(wall_loops='4',sparse_infill_density='15%',sparse_infill_pattern='gyroid')
  if oid in ['4','28','36','18','2']:
   o['set'].update(enable_support='1',support_type='tree(auto)',support_critical_regions_only='0')
 (wf/'plans/YOSHI_OEUF_X2D_plan.json').write_text(json.dumps(p,indent=2))
 print('X2D profile converted; original geometry, placements, colors preserved:',out['printer_model'])

