import bpy,numpy as np,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
h=bpy.data.objects['_SC_Rest_Rebuild'];backup=bpy.data.objects['hat_BEFORE_CORNER_MIRROR'];src=bpy.data.objects['ChubbyBeagle_FULL_ORIGINAL_Scaled'];m=bpy.data.objects['PlushHat'].matrix_world
# Fit against the visible skin of the exact full-model reference supplied by user.
bvh=BVHTree.FromPolygons([m@p.co for p in src.data.vertices],[tuple(p.vertices) for p in src.data.polygons],all_triangles=True)
s=np.load(r'G:/Blender/blender-mcp/scratch/hat_corner_mirror_source.npz');v=s['v'];out=v.copy();C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
ad=lambda t:np.abs((th-t+180)%360-180)
w=np.clip((10-np.minimum(ad(21),ad(-122)))/5,0,1)*np.clip((z-265)/4,0,1)*np.clip((308-z)/4,0,1)*np.clip((r-55)/2,0,1);w=w*w*(3-2*w)
ids=np.where(w>0)[0];used=0
for i in ids:
 p,n,_,d=bvh.find_nearest(Vector(v[i]));u=Vector((q[i,0]/r[i],q[i,1]/r[i],0))
 if d<5 and n.dot(u)>.05:
  out[i]+=(np.array(p)-v[i])*w[i]*.98*np.clip((5-d)/1.5,0,1);used+=1
mi=np.linalg.inv(np.array(h.matrix_world));local=out@mi[:3,:3].T+mi[:3,3];h.data=backup.data.copy();h.data.vertices.foreach_set('co',local.ravel());h.data.update()
np.save(r'G:/Blender/blender-mcp/scratch/hat_corner_full_reference_target.npy',out)
print(json.dumps({'full_reference_fit_vertices':used,'max_move_mm':float(np.linalg.norm(out-v,axis=1).max()),'saved':False}))
