# Classify external fuzzy skin using assembled mating geometry, with a 1.2 mm smooth border.
import bpy,numpy as np,json,gc
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W=Path(globals().get('CACHE_PATH',r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work'))
NAMES=[p.stem for p in W.glob('*.npz') if not p.stem.endswith('_mask')]
FUZ=['PlushDog','PlushArmL','PlushArmR','PlushFeet']
meshes={n:np.load(W/(n+'.npz')) for n in NAMES}
report={};R=1.2
for name in FUZ:
 v=meshes[name]['v'];t=meshes[name]['t'];blocked=np.zeros(len(v),bool);sources={}
 for other in NAMES:
  if other==name:continue
  q=meshes[other]['v'];lo=q.min(0)-R;hi=q.max(0)+R
  ix=np.where(((v>=lo)&(v<=hi)).all(1)&~blocked)[0]
  if not len(ix):continue
  bv=BVHTree.FromPolygons([tuple(p) for p in q],[tuple(f) for f in meshes[other]['t']],all_triangles=True)
  hits=ix[[bv.find_nearest(Vector(v[i]),R)[0] is not None for i in ix]]
  blocked[hits]=True;sources[other]=len(hits);del bv;gc.collect()
 # Disable whole triangles at the border. No fuzz on horizontal joint or print planes.
 tri=v[t];cr=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);ar=np.linalg.norm(cr,axis=1)*.5;nz=abs(cr[:,2])/np.maximum(2*ar,1e-12)
 fuzzy=~blocked[t].any(1)
 # Broad joint planes get explicit exclusion even if counterparts have tiny clearance artifacts.
 if name=='PlushDog':fuzzy&=tri[:,:,2].min(1)>46.5
 if name=='PlushFeet':fuzzy&=tri[:,:,2].max(1)<43.5
 if name.startswith('PlushArm'):fuzzy&=tri[:,:,2].max(1)<v[:,2].max()-1.2
 np.save(W/(name+'_fuzzy.npy'),fuzzy)
 report[name]={'fuzzy_triangles':int(fuzzy.sum()),'smooth_triangles':int((~fuzzy).sum()),'smooth_border_mm':R,'fuzzy_area_mm2':float(ar[fuzzy].sum()),'smooth_area_mm2':float(ar[~fuzzy].sum()),'mating_neighbors':sources}
(W/'fuzzy_mask_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
