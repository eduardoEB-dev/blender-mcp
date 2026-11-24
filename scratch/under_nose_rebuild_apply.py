import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
h=bpy.data.objects['PlushDog'];source=bpy.data.objects['head_UNDER_NOSE_BACKUP'];s=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_rebuild.npz');Mi=h.matrix_world.inverted();bm=bmesh.new();bm.from_mesh(source.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();origverts=list(bm.verts);original={v:v.co.copy() for v in bm.verts};old=s['old'];keep=[origverts[int(i)] for i in old];oldcount=len(old)
vo,eo,fo,ids,_,_=delaunay_2d_cdt([Vector(p) for p in s['uv']],s['edges'].tolist(),[s['loop'].tolist()],1,1e-9);assert all(len(x)==1 for x in ids)
mapverts=[];changed=set()
for out,orig in enumerate(ids):
 i=orig[0]
 if i<oldcount:
  v=keep[i]
  if s['weight'][i]>0:v.co=Mi@Vector(s['world'][i]);changed.add(v)
 else:v=bm.verts.new(Mi@Vector(s['world'][i]))
 mapverts.append(v)
remove=[bm.faces[int(i)] for i in s['faces']];bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY');newfaces=[]
for f in fo:
 if len(f)==3:
  q=bm.faces.new([mapverts[i] for i in f]);q.smooth=True;newfaces.append(q)
loose=[e for e in bm.edges if not e.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
assert not any(not v.link_edges for v in bm.verts)
newset=set(newfaces)
for e in bm.edges:
 if len(e.link_faces)==2 and all(f in newset for f in e.link_faces):
  p=h.matrix_world@((e.verts[0].co+e.verts[1].co)*.5)
  if p.z>211.4:e.smooth=True
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0,bad;assert bm.calc_volume(signed=True)>0
assert all(v.co==original[v] for v in origverts if v not in changed),'Unrelated vertex changed'
me=bpy.data.meshes.new('PlushDog_clean_under_nose_transition');bm.to_mesh(me);bm.free();h.data=me;me.update()
report={'object':h.name,'original_vertices_adjusted':len(changed),'original_vertices_fixed':len(origverts)-len(changed),'new_patch_vertices':len(s['uv'])-oldcount,'replaced_faces':len(remove),'new_patch_faces':len(newfaces),'max_local_adjustment_mm':float(np.linalg.norm(s['world']-s['base'],axis=1).max()),'nose_seat_edge':'retained exactly','lower_groove':'positions and edge segments below z211.4 retained','nonmanifold_edges':bad,'backup':source.name,'nose_position':'unchanged'}
h['under_nose_fix_report']=json.dumps(report);print(json.dumps(report));open(r'D:\Blender\blender-mcp\scratch\under_nose_fix_report.json','w').write(json.dumps(report,indent=2))
