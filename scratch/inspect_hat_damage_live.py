import bpy,bmesh,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
print('FILE',bpy.data.filepath,'MODE',bpy.context.mode,'ACTIVE',bpy.context.active_object.name)
for name in ['_SC_Rest','_SC_Piece','PlushHat']:
 o=bpy.data.objects[name]
 if o.mode=='EDIT':o.update_from_editmode()
 bm=bmesh.new();bm.from_mesh(o.data)
 bad=[e for e in bm.edges if not e.is_manifold]
 boundary=[e for e in bm.edges if e.is_boundary]
 badverts=set(v for e in bad for v in e.verts)
 selected=[v for v in bm.verts if v.select]
 print(name,'verts',len(bm.verts),'faces',len(bm.faces),'bad',len(bad),'boundary',len(boundary),'wire',sum(e.is_wire for e in bm.edges),'selected',len(selected))
 for label,verts in [('bad',badverts),('selected',selected)]:
  pts=[o.matrix_world@v.co for v in verts]
  print(label,'bounds',[(round(min(p[i] for p in pts),5),round(max(p[i] for p in pts),5)) for i in range(3)] if pts else None)
 if badverts:
  from pathlib import Path
  (Path(r'G:\Blender\blender-mcp\scratch')/(name+'_damage.json')).write_text(json.dumps([list(o.matrix_world@v.co) for v in badverts],indent=2))
 print('matrix',list(map(list,o.matrix_world)))
 bm.free()
