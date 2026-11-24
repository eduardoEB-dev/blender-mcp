import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
d=bpy.data.objects['PlushDog'];b=bpy.data.objects['_SC_Piece'];h=bpy.data.objects['_SC_Rest_Rebuild']
bvh=BVHTree.FromPolygons([d.matrix_world@v.co for v in d.data.vertices],[tuple(p.vertices) for p in d.data.polygons])
nm=b.matrix_world.to_3x3().inverted().transposed();gaps=[];pts=[]
# Uniformly subsample underside faces of the brim, including the insertion area.
for p in list(b.data.polygons)[::30]:
 n=(nm@p.normal).normalized()
 if n.z>-.6:continue
 center=b.matrix_world@p.center
 hit=bvh.ray_cast(center+Vector((0,0,.001)),Vector((0,0,-1)),100)
 if hit[0] is not None:
  gaps.append(hit[3]-.001);pts.append(list(center))
report={'brim_underside_samples_over_head':len(gaps),'vertical_head_gap_mm_p0_p10_p50_p90_p100':np.percentile(gaps,[0,10,50,90,100]).tolist() if gaps else None,'head_top_z':max((d.matrix_world@Vector(p)).z for p in d.bound_box),'hat_bottom_z':min((h.matrix_world@Vector(p)).z for p in h.bound_box)}
from pathlib import Path
Path(r'D:/Blender/blender-mcp/scratch/brim_sandwich_check.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
