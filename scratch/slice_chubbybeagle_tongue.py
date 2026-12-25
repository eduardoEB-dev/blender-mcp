import subprocess,time
from pathlib import Path
root=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');out=root/'slice_tongue';out.mkdir(exist_ok=True)
cmd=[r'C:\Program Files\Bambu Studio\bambu-studio.exe','--slice','8','--debug','4','--outputdir',str(out),'--export-3mf',str(out/'verified.3mf'),str(root.parent.parent/'STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf')]
print('slicing',cmd[-1],flush=True)
with (root/'slice_tongue_python.log').open('w') as log:
 r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=r'C:\Program Files\Bambu Studio',creationflags=subprocess.CREATE_NO_WINDOW)
print('returncode',r.returncode,flush=True)
