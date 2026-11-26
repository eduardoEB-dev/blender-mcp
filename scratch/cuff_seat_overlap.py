import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
h=bpy.data.objects['_SC_Rest_Rebuild'];c=bpy.data.objects['HatCuff']
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
c.location.y=0.0;c.hide_set(False);c.hide_render=False
bpy.context.view_layer.update()
me=h.data
verts=[h.matrix_world@v.co for v in me.vertices]
bvh=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in me.polygons],all_triangles=False)
C=np.array([234.3045,2.6945]); nm=c.matrix_world.to_3x3().inverted().transposed()
rows=[]
for p in c.data.polygons:
 center=c.matrix_world@p.center;normal=(nm@p.normal).normalized();q=np.array(center[:2])-C;r=np.linalg.norm(q)
 if r<1:continue
 radial=float(np.dot(q/r,np.array(normal[:2])))
 if radial>-.6:continue
 near=bvh.find_nearest(center)
 if near[0] is None:continue
 signed=(center-near[0]).dot(near[1]);depth=-near[3] if signed>0 else near[3]
 rows.append([float(np.degrees(np.arctan2(q[1],q[0]))),center.z,depth])
a=np.array(rows)
report={'cuff_location':list(c.location),'inner_face_samples':len(a),'inside_hat_percent':float(100*np.mean(a[:,2]>.02)),'gap_percent':float(100*np.mean(a[:,2]<-.02)),'overlap_depth_percentiles_mm':np.percentile(a[:,2],[0,5,25,50,75,95,100]).tolist(),'height_range': [float(a[:,1].min()),float(a[:,1].max())]}
bins=[]
for lo in range(-180,180,10):
 s=a[(a[:,0]>=lo)&(a[:,0]<lo+10)]
 if len(s):bins.append({'angle':lo,'n':len(s),'overlap_pct':round(float(np.mean(s[:,2]>.02)*100),1),'depth_median':round(float(np.median(s[:,2])),3),'worst_gap':round(float(s[:,2].min()),3)})
report['angular_bins']=bins
from pathlib import Path
Path(r'G:/Blender/blender-mcp/scratch/cuff_overlap_report.json').write_text(json.dumps(report,indent=2))
np.save(r'G:/Blender/blender-mcp/scratch/cuff_overlap_samples.npy',a)
print(json.dumps(report))
