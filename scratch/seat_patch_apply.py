import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
x=bpy.data.objects['PlushDog'];backup=bpy.data.objects['head_PRE_SEAT_SMOOTH_BACKUP']
s=np.load(r'G:\Blender\blender-mcp\scratch\seat_clean_patch.npz');nb=int(s['boundary']);loop=s['loop'];pts=s['pts'];world=s['world'];M=x.matrix_world.inverted()
bm=bmesh.new();bm.from_mesh(backup.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
original_verts=list(bm.verts);boundary=[original_verts[int(i)] for i in loop];remove=[bm.faces[int(i)] for i in s['faces']]
original_positions={v:v.co.copy() for v in bm.verts}
vo,eo,fo,orig,_,_=delaunay_2d_cdt([Vector(p) for p in pts],[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-7)
assert all(len(v)==1 for v in orig),'Unexpected CDT vertex insertion'
newmap=[]
for srcids in orig:
 i=srcids[0]
 newmap.append(boundary[i] if i<nb else bm.verts.new(M@Vector(world[i])))
old_patch_verts=set(v for f in remove for v in f.verts)
bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY')
for f in fo:
 if len(f)==3:bm.faces.new([newmap[i] for i in f])
# Delete only unused elements left by the replaced patch.
unused_edges=[e for e in bm.edges if not e.link_faces]
if unused_edges:bmesh.ops.delete(bm,geom=unused_edges,context='EDGES')
unused_verts=[v for v in bm.verts if not v.link_edges]
if unused_verts:bmesh.ops.delete(bm,geom=unused_verts,context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
bad=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True)
assert bad==0,(bad,'nonmanifold')
assert volume>0
retained=[v for v in original_verts if v.is_valid]
assert all(v.co==original_positions[v] for v in retained),'Retained vertices moved'
for f in bm.faces:f.smooth=True
report={'original_vertices':len(original_verts),'retained_vertices_fixed':len(retained),'old_patch_vertices_replaced':len(original_verts)-len(retained),'new_patch_vertices':sum(v not in original_positions for v in bm.verts),'new_total_vertices':len(bm.verts),'nonmanifold_edges':bad,'replaced_faces':len(remove),'groove_and_rest_of_head_fixed':True,'grid_spacing_mm':.65,'backup':backup.name,'boolean_seat_cuts':'pending; parts remain hidden and unchanged'}
new=bpy.data.meshes.new('PlushDog_local_clean_seat_patches');bm.to_mesh(new);bm.free();x.data=new;x.data.update()
if x.data.attributes.get('.sculpt_mask'):x.data.attributes.remove(x.data.attributes['.sculpt_mask'])
x['seat_patch_rebuild_report']=json.dumps(report)
print(json.dumps(report))
open(r'G:\Blender\blender-mcp\scratch\seat_patch_rebuild_report.json','w').write(json.dumps(report,indent=2))
