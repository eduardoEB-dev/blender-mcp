# Simplify export copies only, with measured maximum surface error <= 0.03 mm.
import bpy,bmesh,numpy as np,json,gc
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');OUT=W/'print_meshes';OUT.mkdir(exist_ok=True)
ONLY=globals().get('ONLY',['Hat'])
ratios={'Hat':.2,'HatCuff':.25,'HatBrim':.3,'PlushFeet':.25,'PlushArmL':.3,'PlushArmR':.3,'PlushDog':.5,'PlushEarL':.35,'PlushEarR':.35,'EyeL_black':.4,'EyeR_black':.4,'EyeL_dome':.4,'EyeR_dome':.4}
report={}
for name in ONLY:
 data=np.load(W/(name+'.npz'));v=data['v'];t=data['t'];original=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(f) for f in t],all_triangles=True)
 ratio=ratios.get(name,1.0)
 while True:
  me=bpy.data.meshes.new('_PrintSimplify');me.from_pydata([tuple(p) for p in v],[],[tuple(f) for f in t]);me.update();o=bpy.data.objects.new('_PrintSimplify',me);bpy.context.scene.collection.objects.link(o)
  if ratio<1:
   mod=o.modifiers.new('print_resolution','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True
  bpy.context.view_layer.update();new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));new.calc_loop_triangles();nv=np.array([tuple(p.co) for p in new.vertices],np.float32);nt=np.array([tuple(f.vertices) for f in new.loop_triangles],np.int32)
  b=bmesh.new();b.from_mesh(new);bad=sum(not e.is_manifold for e in b.edges);b.free()
  bv=BVHTree.FromPolygons([tuple(p) for p in nv],[tuple(f) for f in nt],all_triangles=True)
  # All original vertices, all new vertices and all new face centers.
  olderr=max(bv.find_nearest(Vector(p))[3] for p in v)
  newerr=max(original.find_nearest(Vector(p))[3] for p in nv)
  cenerr=max(original.find_nearest(Vector(p))[3] for p in nv[nt].mean(1))
  error=max(olderr,newerr,cenerr)
  bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(me);bpy.data.meshes.remove(new)
  if bad==0 and error<=.03:break
  if ratio>=.99:raise RuntimeError((name,bad,error))
  ratio=min(1.,ratio*1.5);print('retry',name,ratio,'bad',bad,'error',error)
 np.savez(OUT/(name+'.npz'),v=nv,t=nt)
 # Transfer the joint mask conservatively using vertices + centroid + edge midpoints.
 maskpath=W/(name+'_fuzzy.npy')
 if maskpath.exists():
  oldmask=np.load(maskpath);qq=nv[nt];fuzzy=np.ones(len(nt),bool)
  samples=[qq[:,0],qq[:,1],qq[:,2],qq.mean(1),(qq[:,0]+qq[:,1])*.5,(qq[:,1]+qq[:,2])*.5,(qq[:,2]+qq[:,0])*.5]
  for points in samples:
   for i in np.where(fuzzy)[0]:
    hit=original.find_nearest(Vector(points[i]));fuzzy[i]=oldmask[hit[2]]
  np.save(OUT/(name+'_fuzzy.npy'),fuzzy)
 report[name]={'original_triangles':len(t),'print_triangles':len(nt),'ratio':ratio,'max_surface_error_mm':float(error),'max_original_vertex_error_mm':float(olderr),'max_new_vertex_error_mm':float(newerr),'max_new_face_center_error_mm':float(cenerr),'nonmanifold_edges':bad}
 print(name,report[name]);del original,bv;gc.collect()
p=OUT/'simplification_report.json';existing=json.loads(p.read_text()) if p.exists() else {};existing.update(report);p.write_text(json.dumps(existing,indent=2));print('DONE')
