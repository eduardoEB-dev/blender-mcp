import zipfile,json
from pathlib import Path
p=Path('Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder.3mf');z=zipfile.ZipFile(p)
print(z.namelist())
for name in ['3D/3dmodel.model','Metadata/model_settings.config','Metadata/slice_info.config']:
 if name in z.namelist():print(name,z.read(name).decode()[:14000])
c=json.loads(z.read('Metadata/project_settings.config'))
print('CFG',json.dumps({k:v for k,v in c.items() if any(x in k for x in ['printer','filament_colour','fuzzy','support','wipe_tower','layer_height','nozzle','bed_type'])},indent=2)[:14000])
