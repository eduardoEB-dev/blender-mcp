import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
h=bpy.data.objects['PlushDog'];s=np.load(r'D:\Blender\blender-mcp\scratch\cheek_triangle_patch.npz');a=np.load(r'D:\Blender\blender-mcp\scratch\cheek_triangle_adjustment.npz');bm=bmesh.new();bm.from_mesh(h.data);tag=bm.faces.layers.int.new('cheek_clean_patch');bm.verts.ensure_lookup_table();center=bm.verts[9102];boundary=[bm.verts[int(i)] for i in s['boundary']];remove=list(center.link_faces);assert len(remove)==4
vo,eo,fo,orig,_,_=delaunay_2d_cdt([Vector(p) for p in s['uv']],[(0,1),(1,2),(2,3),(3,0)],[[0,1,2,3]],1,1e-9);assert all(len(x)==1 for x in orig);Mi=h.matrix_world.inverted();verts=[]
for item in orig:
 i=item[0];verts.append(boundary[i] if i<4 else bm.verts.new(Mi@Vector(s['world'][i])))
bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY')
for f in fo:
 if len(f)==3:
  q=bm.faces.new([verts[i] for i in f]);q.smooth=True;q[tag]=1
loose=[e for e in bm.edges if not e.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='EDGES')
loose=[v for v in bm.verts if not v.link_edges]
if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
newfaces={f for f in bm.faces if f[tag]}
for e in bm.edges:
 if any(f in newfaces for f in e.link_faces):e.smooth=True
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0
me=bpy.data.meshes.new('PlushDog_clean_local_cheek');bm.to_mesh(me);bm.free();h.data=me;me.update()
normals=[n.vector.copy() for n in me.corner_normals];N=h.matrix_world.to_3x3().transposed();c=a['coef'];origin=a['origin'];e1=a['e1'];e2=a['e2'];n=a['n'];flag=me.attributes['cheek_clean_patch']
for f in me.polygons:
 if not flag.data[f.index].value:continue
 for li in f.loop_indices:
  p=np.array((h.matrix_world@me.vertices[me.loops[li].vertex_index].co)[:])-origin;u=p@e1;v=p@e2;du=c[1]+2*c[3]*u+c[4]*v;dv=c[2]+c[4]*u+2*c[5]*v;normal=n-du*e1-dv*e2;normals[li]=(N@Vector(normal)).normalized()
me.normals_split_custom_set(normals);me.attributes.remove(flag);me.update()
r=json.load(open(r'D:\Blender\blender-mcp\scratch\cheek_triangle_report.json'));r.update({'old_faces_replaced':len(remove),'clean_patch_faces':len(fo),'interior_grid_vertices':len(s['world'])-4,'one_fold_vertex_replaced':True,'new_total_vertices':len(me.vertices),'nonmanifold_edges':bad});h['cheek_triangle_fix_report']=json.dumps(r);open(r'D:\Blender\blender-mcp\scratch\cheek_triangle_report.json','w').write(json.dumps(r,indent=2));print(json.dumps(r))
