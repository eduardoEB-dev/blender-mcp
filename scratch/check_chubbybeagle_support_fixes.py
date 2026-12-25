import subprocess,json
from pathlib import Path
root=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');src=root.parent.parent/'STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf'
for pn in [4,5,7]:
 out=root/f'slice_final_plate_{pn}';out.mkdir(exist_ok=True);cmd=[r'C:\Program Files\Bambu Studio\bambu-studio.exe','--slice',str(pn),'--debug','2','--outputdir',str(out),'--export-3mf','verified.3mf',str(src)]
 print('Checking plate',pn,flush=True)
 with (out/'slicer.log').open('w') as log:r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=r'C:\Program Files\Bambu Studio',creationflags=subprocess.CREATE_NO_WINDOW)
 print('exit',r.returncode,flush=True)
 if (out/'result.json').exists():
  data=json.loads((out/'result.json').read_text());print(data.get('error_string'),[(p['id'],p.get('warning_message')) for p in data.get('sliced_plates',[])],flush=True)
 if r.returncode:break
