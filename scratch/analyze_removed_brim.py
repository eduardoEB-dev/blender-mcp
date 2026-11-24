import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
root=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle');hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece']
kd=KDTree(len(brim.data.vertices))
for v in brim.data.vertices:kd.insert(hat.matrix_world@v.co,v.index)
kd.balance()
with bpy.data.libraries.load(str(root/'Blender/SnoopyCandle_V4_pre_brim_overcut_fix.blend'),link=False) as (a,b):b.objects=['_SC_Piece']
ref=b.objects[0];missing=[hat.matrix_world@v.co for v in ref.data.vertices if kd.find(hat.matrix_world@v.co)[2]>.002]
print('missing',len(missing),'bounds',[(min(p[i] for p in missing),max(p[i] for p in missing)) for i in range(3)])
u=Vector((85.9,33.8,0)).normalized();front=Vector((u.y,-u.x,0));base=Vector((200.942952,-52.8,0))
print('depth',min(-(p-base).dot(front) for p in missing),max(-(p-base).dot(front) for p in missing),'u',min((p-base).dot(u) for p in missing),max((p-base).dot(u) for p in missing))
for file in ['brim_extension_picks.json','brim_remaining_picks.json','brim_overcut_picks.json']:
 P=json.loads((root/'Scripts'/file).read_text());ds=[kd.find(Vector(p))[2] for p in P]
 print(file,'remaining',sum(d<.002 for d in ds),'missing',sum(d>.01 for d in ds),'total',len(P))
(root/'Scripts/brim_manually_removed.json').write_text(json.dumps([list(p) for p in missing],indent=2))
bpy.context.scene.collection.objects.link(ref);ref.name='_RepairReferenceBrim';ref.matrix_world=hat.matrix_world.copy();ref.hide_set(True);ref.hide_render=True
