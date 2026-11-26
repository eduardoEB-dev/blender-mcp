import bpy,bmesh,numpy as np,json
from mathutils import Matrix,Vector
from mathutils.geometry import delaunay_2d_cdt
head=bpy.data.objects['PlushDog'];old=bpy.data.objects.get('_EYE_POSE_Head')
if old:
 me=old.data;bpy.data.objects.remove(old,do_unlink=True)
 if me.users==0:bpy.data.meshes.remove(me)
bm=bmesh.new();bm.from_mesh(head.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();patchlayer=bm.verts.layers.int.new("eye_seat_patch");origv=list(bm.verts);origf=list(bm.faces);M=head.matrix_world;Mi=M.inverted();poly_map=np.load('G:/Blender/blender-mcp/scratch/eye_patch_poly_map.npy');remove=set()
for side in ['L','R']:
 d=np.load('G:/Blender/blender-mcp/scratch/eye_patch_grid_'+side+'.npz');world=np.load('G:/Blender/blender-mcp/scratch/eye_patch_world_'+side+'.npy');pts=d['pts'];nb=len(d['loop']);boundary=[origv[int(i)] for i in d['loop']]
 vo,eo,fo,orig,_,_=delaunay_2d_cdt([Vector(p) for p in pts],[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-7);assert all(len(v)==1 for v in orig)
 newv=[]
 for ids in orig:
  i=ids[0];newv.append(boundary[i] if i<nb else bm.verts.new(Mi@Vector(world[i])))
 for vv in newv:
  if vv not in boundary:vv[patchlayer]=1
 remove.update(origf[int(i)] for i in np.unique(poly_map[d['sel']]))
 for f in fo:bm.faces.new([newv[i] for i in f]).smooth=True
bmesh.ops.delete(bm,geom=list(remove),context='FACES_ONLY');unused=[e for e in bm.edges if not e.link_faces]
if unused:bmesh.ops.delete(bm,geom=unused,context='EDGES')
unused=[v for v in bm.verts if not v.link_edges]
if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0,bad
me=bpy.data.meshes.new('Head_reangled_eye_seats');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('_EYE_POSE_Head',me);bpy.context.collection.objects.link(o);o.matrix_world=M.copy();o.hide_set(True);o.hide_render=True
D=np.load('G:/Blender/blender-mcp/scratch/eye_pose_target.npz')
for side in ['L','R']:
 T=Matrix(D[side].tolist())
 for part in ['black','dome']:
  name='Eye'+side+'_'+part;bpy.data.objects['_EYE_POSE_'+name].matrix_world=T@bpy.data.objects[name].matrix_world
 cut=bpy.data.objects.get('_EYE_NEW_SEAT_'+side)
 if cut is None:
  cut=bpy.data.objects['_FIT_CUT_Eye'+side].copy();cut.data=cut.data.copy();cut.name='_EYE_NEW_SEAT_'+side;bpy.context.collection.objects.link(cut);cut.hide_set(True);cut.hide_render=True
 cut.matrix_world=T@bpy.data.objects['_FIT_CUT_Eye'+side].matrix_world
for f in o.data.polygons:f.use_smooth=True
bm=bmesh.new();bm.from_mesh(o.data);print(json.dumps({'candidate_vertices':len(bm.verts),'nonmanifold':sum(not e.is_manifold for e in bm.edges),'zero_faces':sum(f.calc_area()<1e-18 for f in bm.faces)}));assert not any(not e.is_manifold for e in bm.edges);bm.free()
