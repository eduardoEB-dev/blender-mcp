# Refine the workflow's first pass from protected, triangulated full-resolution exports.
# All candidates use the workflow's Decimate Collapse helper. Fit tolerance is stricter than display tolerance.
import bpy,bmesh,numpy as np,json,gc
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_print_work');OUT=W/'reduction_checked';OUT.mkdir(exist_ok=True)
code=Path(r'G:\Blender\blender-mcp\Projects\Workflows\Reduce Num Of Vertices\bl_reduce.py').read_text();exec(code.rsplit('\nmain()',1)[0])
lookup={'Hat':'_SC_Rest','HatBrim':'_SC_Piece'}
names=['PlushDog','PlushArmL','PlushArmR','PlushFeet','PlushTail','PlushNose','PlushTongue','PlushEarL','PlushEarR','EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','Hat','HatBrim','HatCuff']
meshes={p.stem:{k:v for k,v in np.load(p).items()} for p in W.glob('*.npz')};report=json.loads((OUT/'reduction_report.json').read_text());names=[n for n in names if report[n]['ratio']>.1]

def locked_decimate(me,ratio,locks):
 tmp=bpy.data.objects.new('_rv_locked',me);bpy.context.scene.collection.objects.link(tmp)
 vg=tmp.vertex_groups.new(name='DecimateAllowed');vg.add(list(range(len(me.vertices))),1.,'REPLACE')
 if locks.any():vg.add(np.where(locks)[0].tolist(),0.,'REPLACE')
 mod=tmp.modifiers.new('rv','DECIMATE');mod.ratio=ratio;mod.vertex_group=vg.name;mod.vertex_group_factor=1.;mod.use_collapse_triangulate=True
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();dg.update();new=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg),depsgraph=dg)
 bpy.data.objects.remove(tmp,do_unlink=True);return new
for name in names:
 data=meshes[name];v=data['v'];t=data['t'];o=bpy.data.objects[lookup.get(name,name)];M=o.matrix_world.copy()
 # Mark every original mating-surface vertex, including a 1.2 mm smooth border.
 maskpath=W/(name+'_fuzzy.npy')
 if maskpath.exists():
  pinned=np.zeros(len(v),bool);pinned[np.unique(t[~np.load(maskpath)])]=True
 else:
  pinned=np.zeros(len(v),bool)
  others=['PlushDog'] if name not in ['Hat','HatBrim','HatCuff'] else ['PlushDog','Hat','HatBrim','HatCuff','GlueKey14','GlueKey15']
  for other in others:
   if other==name:continue
   q=meshes[other]['v'];R=1.2;ix=np.where(((v>=q.min(0)-R)&(v<=q.max(0)+R)).all(1)&~pinned)[0]
   if not len(ix):continue
   bv=BVHTree.FromPolygons([tuple(p) for p in q],[tuple(f) for f in meshes[other]['t']],all_triangles=True)
   pinned[ix]=[bv.find_nearest(Vector(v[i]),R)[0] is not None for i in ix];del bv
  if name=='Hat':
   cx,cy=list(o['candle_mount_center']);radius=float(o['candle_seat_radius']);floor=float(o['candle_seat_z'])
   radial=np.linalg.norm(v[:,:2]-(cx,cy),axis=1);pinned|=((abs(radial-radius)<1.2)&(v[:,2]>=floor-1.2))|((abs(v[:,2]-floor)<1.2)&(radial<radius+1.2))
 original=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(f) for f in t],all_triangles=True)
 pick=np.random.default_rng(0).choice(len(v),min(50000,len(v)),replace=False)
 source=bpy.data.meshes.new('_rv_print_source');source.from_pydata([tuple(p) for p in v],[],[tuple(f) for f in t]);source.update()
 attempts=[];locks=np.zeros(len(v),bool);accepted=False
 for iteration in range(9):
  if iteration==7:locks|=pinned
  ratio=.1
  new=locked_decimate(source,ratio,locks);new.calc_loop_triangles();nv=coords(new);nt=tri_index(new)
  bm=bmesh.new();bm.from_mesh(new);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
  if bad:
   attempts.append({'iteration':iteration,'bad_edges':bad});bpy.data.meshes.remove(new);continue
  bv=BVHTree.FromPolygons(nv.tolist(),nt.tolist(),all_triangles=True)
  ds=np.array([bv.find_nearest(Vector(p))[3] for p in v[pick]])
  jointids=np.where(pinned)[0];fitds=np.array([bv.find_nearest(Vector(p))[3] for p in v[jointids]]);fitmax=float(fitds.max()) if len(fitds) else 0.
  revpoints=nv[::max(1,len(nv)//50000)];revhits=[original.find_nearest(Vector(p)) for p in revpoints];reverse=max(h[3] for h in revhits)
  p99=float(np.percentile(ds,99));mx=float(ds.max());attempts.append({'iteration':iteration,'locked_vertices':int(locks.sum()),'bad_edges':bad,'p99_mm':p99,'max_sample_mm':mx,'max_joint_mm':fitmax,'reverse_sample_mm':reverse})
  if p99<=.05 and mx<=.25 and fitmax<=.025 and reverse<=.1:accepted=True;break
  newlocks=np.zeros(len(v),bool);newlocks[jointids[fitds>.02]]=True;newlocks[pick[ds>(.04 if p99>.05 else .15)]]=True
  for hit in revhits:
   if hit[3]>.08:newlocks[t[hit[2]]]=True
  # Retain the local fan as well as the offending vertex.
  touch=newlocks[t].any(1);newlocks[np.unique(t[touch])]=True;locks|=newlocks
  bpy.data.meshes.remove(new)
 if not accepted:
  bpy.data.meshes.remove(source);report[name]['locked_attempts']=attempts;(OUT/'reduction_report.json').write_text(json.dumps(report,indent=2));continue
 ratio=len(nt)/len(t)
 # Swap back to the original object's local frame; transforms and material slots stay intact.
 new.transform(M.inverted());old=o.data;label=old.name;mats=list(old.materials)
 for mat in mats:new.materials.append(mat)
 o.data=new;new.name=label;o['print_reduction_ratio']=ratio;o['print_reduction_max_joint_error_mm']=fitmax
 if old.users==0:bpy.data.meshes.remove(old)
 bpy.data.meshes.remove(source)
 report[name]={'object':o.name,'original_export_vertices':len(v),'original_export_triangles':len(t),'vertices_after':len(nv),'triangles_after':len(nt),'ratio':ratio,'bad_edges':bad,'p99_surface_error_mm':p99,'max_sample_error_mm':mx,'max_joint_error_mm':fitmax,'joint_vertices_checked':int(pinned.sum()),'attempts':attempts,'locked_vertices':int(locks.sum()),'method':'Decimate Collapse with zero-weight locks at sensitive geometry'}
 (OUT/'reduction_report.json').write_text(json.dumps(report,indent=2));print(name,ratio,len(t),'->',len(nt),'joint',fitmax,'p99',p99)
 del original,bv;gc.collect()
# Already-simple connectors are evaluated and retained to preserve their dimensions.
for name in ['PlushBiscuit1','PlushBiscuit2','PlushBiscuit3','PlushBiscuit4','GlueKey12','GlueKey13','GlueKey14','GlueKey15']:
 o=bpy.data.objects[name];report[name]={'object':name,'vertices_after':len(o.data.vertices),'triangles_after':len(tri_index(o.data)),'skipped':'Already simple connector; preserve the exact profile.'}
(OUT/'reduction_report.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_mainfile();print('SAVED',bpy.data.filepath)
