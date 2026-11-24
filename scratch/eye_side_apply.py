import bpy,bmesh,numpy as np,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
left=bpy.data.objects['EyeL_black'];right=bpy.data.objects['EyeR_black'];adjust=np.load(r'D:\Blender\blender-mcp\scratch\eye_side_adjustment.npz');delta=adjust['delta'];allowed=adjust['allowed']
assert len(delta)==len(left.data.vertices)==len(right.data.vertices)
for name in ['EyeL_black','EyeR_black','EyeL_dome','EyeR_dome']:
 src=bpy.data.objects[name];backupname=name+'_SIDE_BACKUP';assert not bpy.data.objects.get(backupname),'Refusing repeated side pass'
 b=src.copy();b.data=src.data.copy();b.name=backupname;bpy.context.scene.collection.objects.link(b);b.hide_set(True);b.hide_render=True
report=[]
for obj,flip in [(left,False),(right,True)]:
 orig=[v.co.copy() for v in obj.data.vertices];change=delta.copy()
 if flip:change[:,0]*=-1
 rot=obj.matrix_world.inverted().to_3x3()
 from mathutils import Vector
 for i in np.where(allowed)[0]:obj.data.vertices[int(i)].co=orig[int(i)]+rot@Vector(change[i])
 obj.data.update();assert all(obj.data.vertices[i].co==orig[i] for i in np.where(~allowed)[0])
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.to_mesh(obj.data);bm.free();obj.data.update()
 # Retain flat backing shading and smooth the outer wall shading.
 for f in obj.data.polygons:
  if any(allowed[i] for i in f.vertices):
   depth=np.array([(obj.matrix_world@obj.data.vertices[i].co)[:] for i in f.vertices])@np.array([-.25256 if flip else .25256,.91693,-.30897]);f.use_smooth=bool(np.ptp(depth)>.003)
 row={'object':obj.name,'vertices_changed':int(sum(allowed)),'vertices_fixed':int(sum(~allowed)),'max_displacement_mm':float(np.linalg.norm(change,axis=1).max()),'nonmanifold_edges':bad,'front_eyelid_details':'fixed','domes':'unchanged'};obj['side_smoothing_report']=json.dumps(row);report.append(row)
print(json.dumps(report));open(r'D:\Blender\blender-mcp\scratch\eye_side_report.json','w').write(json.dumps(report,indent=2))
