import bpy,bmesh,numpy as np,heapq,json
from mathutils import Vector
p=np.load(r'D:\Blender\blender-mcp\scratch\eye_wall_loops.npz');a=np.load(r'D:\Blender\blender-mcp\scratch\eye_side_adjustment.npz');src=np.load(r'D:\Blender\blender-mcp\scratch\EyeL_black_side_source.npz');w=src['w'];n=src['n'];left=bpy.data.objects['EyeL_black'];right=bpy.data.objects['EyeR_black'];bm=bmesh.new();bm.from_mesh(bpy.data.objects['EyeL_black_SIDE_BACKUP'].data);tag=bm.faces.layers.int.new('eye_side_wall');origid=bm.verts.layers.int.new('eye_original_index');bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();fs=[bm.faces[int(i)] for i in p['faces']];
for i,v in enumerate(bm.verts):v[origid]=i
wall={v.index for f in fs for v in f.verts};adj={i:[] for i in wall}
for e in {e for f in fs for e in f.edges}:
 i,j=[v.index for v in e.verts];length=np.linalg.norm(w[i]-w[j]);adj[i].append((j,length));adj[j].append((i,length))
dist=np.full(len(w),np.inf);heap=[]
for i in p['front']:dist[i]=0;heapq.heappush(heap,(0,int(i)))
while heap:
 d,i=heapq.heappop(heap)
 if d!=dist[i]:continue
 for j,l in adj[i]:
  if d+l<dist[j]:dist[j]=d+l;heapq.heappush(heap,(d+l,j))
weight=np.zeros(len(w));ids=np.array(sorted(wall));weight[ids]=np.clip(dist[ids]/1.5,0,1);weight=weight*weight*(3-2*weight)
bottom=np.clip((241.50856927117286-w[:,2])/5,0,1);bottom=bottom*bottom*(3-2*bottom);weight[ids]=np.maximum(weight[ids],bottom[ids])
full=a['full_delta'];delta=full*weight[:,None];Mi=left.matrix_world.inverted().to_3x3();orig=[v.co.copy() for v in bm.verts]
for i in ids:
 if weight[i]>0:bm.verts[int(i)].co=orig[int(i)]+Mi@Vector(delta[i])
for i in p['front']:
 if weight[i]==0:assert bm.verts[int(i)].co==orig[int(i)]
for f in fs:f.smooth=True;f[tag]=1
# Triangulate side faces only to avoid warped polygon interpolation.
bmesh.ops.triangulate(bm,faces=fs);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0
new=bpy.data.meshes.new('EyeL_smooth_oval_exterior_wall');bm.to_mesh(new);bm.free();left.data=new
# Apply the mirrored displacement to the same original right-side vertices, preserving details exactly.
right.data=bpy.data.objects['EyeR_black_SIDE_BACKUP'].data.copy();inv=right.matrix_world.inverted().to_3x3()
for i in ids:
 if weight[i]>0:
  v=Vector(delta[i]);v.x=-v.x;right.data.vertices[int(i)].co+=inv@v
bm=bmesh.new();bm.from_mesh(right.data);tag=bm.faces.layers.int.new('eye_side_wall');origid=bm.verts.layers.int.new('eye_original_index');bm.faces.ensure_lookup_table();faces=[bm.faces[int(i)] for i in p['faces']]
for i,v in enumerate(bm.verts):v[origid]=i
for f in faces:f.smooth=True;f[tag]=1
bmesh.ops.triangulate(bm,faces=faces);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert not any(not e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.to_mesh(right.data);bm.free();right.data.update()
# The old narrow triangles give unstable averaged normals even on the fitted surface.
# Use the smooth contour's tangent for outer wall normals, preserving all other loop normals.
for obj,mirror in [(left,False),(right,True)]:
 mesh=obj.data;mesh.update();normals=[item.vector.copy() for item in mesh.corner_normals];flags=mesh.attributes.get('eye_side_wall');assert flags
 transform=obj.matrix_world.to_3x3().transposed()
 for poly in mesh.polygons:
  if not flags.data[poly.index].value:continue
  for loopid in poly.loop_indices:
   vid=mesh.attributes['eye_original_index'].data[mesh.loops[loopid].vertex_index].value;wgt=weight[vid]
   if wgt<=0:continue
   v=Vector(a['analytic_normals'][vid])
   if mirror:v.x=-v.x
   local=(transform@v).normalized();normals[loopid]=normals[loopid].lerp(local,wgt).normalized()
 mesh.normals_split_custom_set(normals);mesh.attributes.remove(flags);mesh.attributes.remove(mesh.attributes['eye_original_index']);mesh.update()
report={'objects':['EyeL_black','EyeR_black'],'vertices_each':len(new.vertices),'wall_vertices_smoothed_each':int(sum(weight>0)),'vertices_fixed_each':int(sum(weight==0)),'front_seam_vertices_fixed':int(sum(weight[p['front']]==0)),'white_domes':'unchanged','back_outline_vertices_each':len(p['back']),'max_outline_move_mm':float(np.linalg.norm(delta,axis=1).max()),'nonmanifold_edges':0,'parts_separate':True,'head_cuts':'none','method':'fair oval perimeter, local geodesic fade along original sidewall; front rim and all other vertices pinned'}
for o in [left,right]:o['side_smoothing_report']=json.dumps(report)
print(json.dumps(report));open(r'D:\Blender\blender-mcp\scratch\eye_side_report.json','w').write(json.dumps(report,indent=2))
