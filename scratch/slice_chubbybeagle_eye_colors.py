from pathlib import Path
import subprocess,json
W=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work\eye_color_fix');src=W.parent.parent.parent/'STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf'
assert src.exists(),src
for plate in [2,4]:
 out=W/f'plate_{plate}';out.mkdir(exist_ok=True)
 cmd=[r'C:\Program Files\Bambu Studio\bambu-studio.exe','--slice',str(plate),'--debug','2','--outputdir',str(out),'--export-3mf','verified.3mf',str(src)]
 print('Slicing corrected plate',plate,flush=True)
 with (out/'slicer.log').open('w') as log:r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=r'C:\Program Files\Bambu Studio',creationflags=subprocess.CREATE_NO_WINDOW)
 print('returncode',r.returncode,flush=True)
 result=out/'result.json'
 if result.exists():
  data=json.loads(result.read_text());print(data.get('error_string'),[(p['id'],p.get('filament_change_times'),p.get('warning_message')) for p in data.get('sliced_plates',[])],flush=True)
 if r.returncode:break
