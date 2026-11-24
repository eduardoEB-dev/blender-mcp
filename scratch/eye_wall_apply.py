import bpy,bmesh,numpy as np,json
from mathutils import Vector
p=np.load(r'D:\Blender\blender-mcp\scratch\eye_wall_rebuild.npz');src=np.load(r'D:\Blender\blender-mcp\scratch\EyeL_black_side_source.npz');left=bpy.data.objects['EyeL_black'];right=bpy.data.objects['EyeR_black'];backup=bpy.data.objects['EyeL_black_SIDE_BACKUP']
bm=bmesh.new();bm.from_mesh(backup.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();oldverts=list(bm.verts);orig={v:v.co.copy() for v in bm.verts};front=[bm.verts[int(i)] for i in p['front']];back=[bm.verts[int(i)] for i in p['back']];M=left.matrix_world.inverted()
for v,w in zip(back,p['newback']):v.co=M@Vector(w)
remove=[bm.faces[int(i)] for i in p['faces']];bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY')
rows=[[bm.verts.new(M@Vector(w)) for w in row] for row in p['rows']];N=len(rows[0]);total=float(p['total']);theta=np.arange(N)*total/N;wall=[]
def face(v):wall.append(bm.faces.new(v))
def stitch(a,ta,b,tb):
 i=j=0;na=len(a);nb=len(b)
 while i<na or j<nb:
  xa=ta[(i+1)%na]+(total if i+1>=na else 0) if i<na else float('inf')
  xb=tb[(j+1)%nb]+(total if j+1>=nb else 0) if j<nb else float('inf')
  if xa<=xb:face([a[i%na],b[j%nb],a[(i+1)%na]]);i+=1
  else:face([a[i%na],b[j%nb],b[(j+1)%nb]]);j+=1
stitch(front,p['tfront'],rows[0],theta)
for a,b in zip(rows,rows[1:]):
 for j in range(N):face([a[j],a[(j+1)%N],b[(j+1)%N],b[j]])
stitch(rows[-1],theta,back,p['tback'])
loose=[e for e in bm.edges if not e.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
loose=[v for v in bm.verts if not v.link_edges]
if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
for v in oldverts:
 if v.is_valid and v not in back:assert v.co==orig[v],'Unrelated original vertex moved'
for f in wall:f.smooth=True
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update();bad=sum(not e.is_manifold for e in bm.edges);assert bad==0,bad;assert bm.calc_volume(signed=True)>0
me=bpy.data.meshes.new('EyeL_clean_oval_sidewall');bm.to_mesh(me);bm.free();left.data=me
# Both existing black parts are approved mirrors with identical topology; mirror only this rebuilt surface.
rightme=me.copy();C=242.8679428100586
from mathutils import Matrix
mirror=Matrix.Translation((C,0,0))@Matrix.Diagonal((-1,1,1,1))@Matrix.Translation((-C,0,0))
rightme.transform(right.matrix_world.inverted()@mirror@left.matrix_world)
bm=bmesh.new();bm.from_mesh(rightme);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));assert not any(not e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.to_mesh(rightme);bm.free();right.data=rightme
# Preserve every untouched original right front/inside vertex exactly, rather than mirror roundoff.
# Original vertices survive in their original order at the start of the rebuilt mesh.
left_old_coords={tuple(v.co):i for i,v in enumerate(backup.data.vertices)}
right_original=bpy.data.objects['EyeR_black_SIDE_BACKUP'].data
backids=set(int(v) for v in p['back']);fixed=0
for i,v in enumerate(left.data.vertices):
 oldid=left_old_coords.get(tuple(v.co))
 if oldid is not None and oldid not in backids:right.data.vertices[i].co=right_original.vertices[oldid].co;fixed+=1
right.data.update()
report={'objects':['EyeL_black','EyeR_black'],'vertices_each':len(me.vertices),'front_seam_vertices_fixed':len(front),'white_domes':'unchanged','new_wall_vertices_each':len(p['rows'])*N,'back_outline_vertices_each':len(back),'max_outline_move_mm':float(np.max(np.linalg.norm(p['newback']-src['w'][p['back']],axis=1))),'nonmanifold_edges':0,'parts_separate':True,'head_cuts':'none','right_front_inside_vertices_restored_exactly':fixed}
print(json.dumps(report));open(r'D:\Blender\blender-mcp\scratch\eye_side_report.json','w').write(json.dumps(report,indent=2))
for o in [left,right]:o['side_smoothing_report']=json.dumps(report)
