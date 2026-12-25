import json
from pathlib import Path
d=json.loads(Path(__file__).with_name('neck_profiles.json').read_text())
for name, obj in d.items():
 print(name, obj['vertices'],obj['edges'],obj['faces'],obj['boundary'],obj['overfull'],obj['winding'])
 print(obj['columns'])
 for a,p in obj['profiles'][::15]:
  print(a, [(z,round(r,1) if r is not None else None) for z,r in p[::4]])
