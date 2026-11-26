import bpy,bmesh,numpy as np,os,json
from mathutils import Matrix
W=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.mode=='EDIT_MESH':bpy.ops.object.mode_set(mode='OBJECT')
left=bpy.data.objects['EyeL_black'];right=bpy.data.objects['EyeR_black']
# Assembly was scaled after the historical x=242.15 mirror; derive current plane.
domes=[]
for name in ['EyeL_dome','EyeR_dome']:
 o=bpy.data.objects[name];p=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]);domes.append(p)
C=float((domes[0][:,0].min()+domes[0][:,0].max()+domes[1][:,0].min()+domes[1][:,0].max())/4)
from mathutils.bvhtree import BVHTree
from mathutils import Vector
rd=bpy.data.objects['EyeR_dome'];rd.data.calc_loop_triangles();tri=[t.vertices[:] for t in rd.data.loop_triangles]
bvh=BVHTree.FromPolygons([Vector(p) for p in domes[1]],tri,all_triangles=True)
test=domes[0].copy();test[:,0]=2*C-test[:,0];err=np.array([bvh.find_nearest(Vector(p))[3] for p in test]);print('plane/surface reference',C,np.percentile(err,[50,95,99,100]));assert np.percentile(err,95)<.10
bk=bpy.data.filepath.replace('.blend','_pre_eyeL_mirror.blend')
if not os.path.exists(bk):bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
if not right.get('before_approved_left_mirror'):
 old=right.data.copy();old.use_fake_user=True;right['before_approved_left_mirror']=old.name
MIR=Matrix.Translation((C,0,0))@Matrix.Diagonal((-1,1,1,1))@Matrix.Translation((-C,0,0))
me=left.data.copy();me.name='EyeR_black_approved_mirror';me.transform(right.matrix_world.inverted()@MIR@left.matrix_world)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True)*abs(right.matrix_world.determinant());bm.to_mesh(me);bm.free();assert bad==0 and vol>0
right.data=me
l=np.array([(left.matrix_world@v.co)[:] for v in left.data.vertices]);r=np.array([(right.matrix_world@v.co)[:] for v in right.data.vertices]);l[:,0]=2*C-l[:,0];maxerr=float(np.linalg.norm(l-r,axis=1).max());assert maxerr<.0001
report={'mirror_plane_x':C,'dome_reference_p99_mm':float(np.percentile(err,99)),'vertices_each':len(l),'right_non_manifold_edges':bad,'max_mirror_error_mm':maxerr,'right_volume_mm3':vol}
open(W+'/mirror_report.json','w').write(json.dumps(report,indent=2));print(json.dumps(report));bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
