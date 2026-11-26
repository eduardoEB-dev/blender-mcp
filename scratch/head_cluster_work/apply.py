import bpy,bmesh,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
W=Path(r'G:\Blender\blender-mcp\scratch\head_cluster_work');head=bpy.data.objects['PlushDog'];source=bpy.data.objects['head_PRE_FOLDED_CLUSTER_BACKUP'];bm=bmesh.new();bm.from_mesh(source.data);mark=bm.verts.layers.int.new('cluster_patch_normal');
for v in bm.verts:v[mark]=-1
bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();original=list(bm.verts);originalpos={v:v.co.copy() for v in original};Mi=head.matrix_world.inverted();prepared=[];normaldata=[];offset=0
for label in json.load(open(W/'config.json')):
 s=np.load(W/(label+'_ready.npz'));prepared.append((label,s,[bm.faces[int(i)] for i in s['faces']]));normaldata.extend(s['normals'])
results=[]
for label,s,faces in prepared:
 nb=int(s['nb']);bdy=[original[int(i)] for i in s['loop']];vo,eo,fo,ids,_,_=delaunay_2d_cdt([Vector(p) for p in s['uv']],[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-9);assert all(len(x)==1 for x in ids);verts=[]
 for item in ids:
  i=item[0];v=bdy[i] if i<nb else bm.verts.new(Mi@Vector(s['world'][i]));assert i>=nb or v[mark]<0,'Overlapping patches';v[mark]=offset+i;verts.append(v)
 bmesh.ops.delete(bm,geom=faces,context='FACES_ONLY');new=[]
 for f in fo:
  if len(f)==3:q=bm.faces.new([verts[i] for i in f]);q.smooth=True;new.append(q)
 for e in {e for f in new for e in f.edges}:e.smooth=True
 results.append({'patch':label,'old_faces_replaced':len(faces),'new_faces':len(new),'new_grid_vertices':len(s['uv'])-nb,'max_adjustment_mm':float(s['maximum'])});offset+=len(s['uv'])
loose=[e for e in bm.edges if not e.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
loose=[v for v in bm.verts if not v.link_edges]
if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;retained=[v for v in original if v.is_valid];assert all(v.co==originalpos[v] for v in retained)
new=bpy.data.meshes.new('PlushDog_two_local_cheek_repairs');bm.to_mesh(new);bm.free();head.data=new;new.update();loops=[n.vector.copy() for n in new.corner_normals];N=head.matrix_world.to_3x3().transposed();attr=new.attributes['cluster_patch_normal']
for f in new.polygons:
 for li in f.loop_indices:
  i=attr.data[new.loops[li].vertex_index].value
  if i>=0:loops[li]=(N@Vector(normaldata[i])).normalized()
new.normals_split_custom_set(loops);new.attributes.remove(attr);new.update();report={'patches':results,'retained_original_vertices_fixed':len(retained),'old_interior_vertices_replaced':len(original)-len(retained),'head_vertices':len(new.vertices),'nonmanifold_edges':bad,'backup':source.name,'approved_prior_work':'unchanged'};head['folded_cluster_repairs']=json.dumps(report);open(W/'repair_report.json','w').write(json.dumps(report,indent=2));print(json.dumps(report))
