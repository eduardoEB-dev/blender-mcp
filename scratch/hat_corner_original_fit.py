import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
h=bpy.data.objects['_SC_Rest_Rebuild'];s=np.load(r'D:/Blender/blender-mcp/scratch/hat_corner_mirror_source.npz');v=s['v'];ref=bpy.data.objects['PlushHat'];m=np.array(ref.matrix_world);src=np.load(r'D:/Blender/blender-mcp/scratch/original_hat_source.npz');sv=src['v']@m[:3,:3].T+m[:3,3]
bvh=BVHTree.FromPolygons([Vector(x) for x in sv],src['f'].tolist(),all_triangles=True)
C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
ad=lambda t:np.abs((th-t+180)%360-180)
angular=np.clip((9-np.minimum(ad(21),ad(-122)))/5,0,1);w=angular*np.clip((z-267)/4,0,1)*np.clip((307-z)/4,0,1)*np.clip((r-55)/2,0,1);w=w*w*(3-2*w)
ids=np.where(w>0)[0];out=v.copy();distance=[]
for i in ids:
 near=bvh.find_nearest(Vector(v[i]));delta=np.array(near[0])-v[i];d=np.linalg.norm(delta)
 # Restrict fitting to local original surfaces; avoid crossing into other features.
 blend=np.clip((5-d)/2,0,1)
 out[i]+=delta*w[i]*.98*blend;distance.append(d)
np.save(r'D:/Blender/blender-mcp/scratch/hat_corner_original_fit.npy',out)
mi=np.linalg.inv(np.array(h.matrix_world));local=out@mi[:3,:3].T+mi[:3,3];h.data.vertices.foreach_set('co',local.ravel());h.data.update()
move=np.linalg.norm(out-v,axis=1);report={'affected_vertices':int((move>1e-6).sum()),'max_move_mm':float(move.max()),'method':'local nearest-surface fitting to original hat at both junctions; radial mirror trial reverted','saved':False,'cuts':False}
Path(r'D:/Blender/blender-mcp/scratch/hat_corner_original_fit_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
