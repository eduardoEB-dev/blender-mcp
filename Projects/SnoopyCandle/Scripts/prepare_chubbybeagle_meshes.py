from pathlib import Path
import sys
import numpy as np,json
ROOT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\ChubbyBeagle\Current_Parts');OUT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');OUT.mkdir(exist_ok=True)
if len(sys.argv)>1:ROOT=Path(sys.argv[1])
if len(sys.argv)>2:OUT=Path(sys.argv[2]);OUT.mkdir(exist_ok=True)
manifest=json.loads((ROOT/'export_manifest.json').read_text())
for part in manifest['parts']:
 p=ROOT/part['file'];a=np.fromfile(p,dtype=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')]),offset=84);v,idx=np.unique(a['v'].reshape(-1,3),axis=0,return_inverse=True);t=idx.reshape(-1,3).astype(np.int32);np.savez(OUT/(p.stem+'.npz'),v=v,t=t)
print('cached',len(manifest['parts']),'meshes')
