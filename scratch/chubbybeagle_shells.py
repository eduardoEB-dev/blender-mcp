import json,numpy as np
from pathlib import Path
m=json.loads(Path('Projects/SnoopyCandle/STL/ChubbyBeagle/Current_Parts/export_manifest.json').read_text())
for p in m['parts']:print(p['object'],p['dimensions_mm'],p['volume_mm3'])
for name in ['PlushEarR','EyeR_black','EyeL_black','PlushDog']:
 z=np.load(Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work')/(name+'.npz'));v=z['v'];print(name,'bounds',v.min(0),v.max(0));t=z['t'];p=np.arange(len(v))
 def find(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 for tri in t:
  for j in [1,2]:
   a,b=find(tri[0]),find(tri[j]);p[a]=b
 roots=np.array([find(i) for i in range(len(v))]);rs,c=np.unique(roots,return_counts=True)
 for r in rs[np.argsort(c)[-8:]]:
  q=v[roots==r];print('shell',len(q),q.min(0),q.max(0))
