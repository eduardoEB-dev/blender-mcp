import bpy,bmesh,json,numpy as np
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
h=bpy.data.objects['_SC_Rest_Rebuild'];b=bpy.data.objects['_SC_Piece'];c=bpy.data.objects['HatCuff']
def stats(o):
 bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);vol=abs(bm.calc_volume())*abs(o.matrix_world.determinant());bm.free();return {'vertices':len(o.data.vertices),'faces':len(o.data.polygons),'nonmanifold_edges':bad,'volume_mm3':vol}
assert np.max(np.abs(np.array(b.location)-np.array(list(b['seated_loc']))))<1e-4,'Brim not seated'
assert len(h.modifiers)==0 and len(b.modifiers)==0,'Unexpected modifiers; inspect before cut'
report={'hat':stats(h),'brim':stats(b),'brim_location':list(b.location),'cuff_location':list(c.location)}
from pathlib import Path
Path(r'G:/Blender/blender-mcp/scratch/hat_brim_boolean_before.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
