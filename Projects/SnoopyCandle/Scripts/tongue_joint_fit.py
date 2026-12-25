# Smooth the shared tongue joint, shorten its upper point, add 0.1 mm socket clearance.
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(bpy.data.filepath);assert P.name=='SnoopyCandle_V4.blend'
D=bpy.data.objects['PlushDog'];T=bpy.data.objects['PlushTongue'];assert not D.modifiers and not T.modifiers
assert not T.get('joint_smoothed'),'Already applied'
backup=P.with_name('SnoopyCandle_V4_pre_tongue_fit.blend')
if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
for o in list(bpy.data.objects):
 if o.name.startswith('_TongueFit_'):bpy.data.objects.remove(o,do_unlink=True)
def world(o):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);b.normal_update();return b
def obj(name,b):
 m=bpy.data.meshes.new(name);b.to_mesh(m);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def boolean(o,c,op):
 m=o.modifiers.new('tongue_joint','BOOLEAN');m.object=c;m.operation=op;m.solver='MANIFOLD';bpy.context.view_layer.update()
 me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.remove(m);o.data=me

def stats(o):
 b=world(o);s={'vertices':len(b.verts),'bad_edges':sum(not e.is_manifold for e in b.edges),'volume_mm3':abs(b.calc_volume())};b.free();return s
bd=world(D);bv=BVHTree.FromBMesh(bd);bt=world(T)
g={f:(lambda h:h[3]<0.05 and h[1].dot(f.normal)<0)(bv.find_nearest(f.calc_center_median())) for f in bt.faces}
free=[v for v in bt.verts if all(g[f] for f in v.link_faces)]
orig={v:v.co.copy() for v in bt.verts}
for i in range(45):
 coords={v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),0.45) for v in free}
 for v,p in coords.items():v.co=p
maxmove=max((v.co-orig[v]).length for v in free)
# Clip only the last 1.2 mm of the thin upper point. Reconstructed body fills this hidden region.
zmax=max(v.co.z for v in bt.verts);zcut=zmax-1.2
r=bmesh.ops.bisect_plane(bt,geom=list(bt.verts)+list(bt.edges)+list(bt.faces),dist=1e-6,plane_co=(0,0,zcut),plane_no=(0,0,1),clear_outer=True,clear_inner=False)
edges=[e for e in bt.edges if e.is_boundary];bmesh.ops.holes_fill(bt,edges=edges,sides=0);bmesh.ops.recalc_face_normals(bt,faces=list(bt.faces))
new=obj('_TongueFit_new',bt)
# Rejoin original parts first so both sides of the new joint share one smooth surface.
body=obj('_TongueFit_body',bd);boolean(body,T,'UNION')
cutbm=world(new)
for v in cutbm.verts:v.co+=v.normal*0.1
cut=obj('_TongueFit_clearance',cutbm);boolean(body,cut,'DIFFERENCE')
# Drop zero-area loose boolean edges, leaving all solid faces intact.
bb=world(body)
seen={};duplicate_pairs=set()
for f in bb.faces:
 key=tuple(sorted(v.index for v in f.verts))
 if key in seen:duplicate_pairs.update([f,seen[key]])
 else:seen[key]=f
if duplicate_pairs:bmesh.ops.delete(bb,geom=list(duplicate_pairs),context='FACES_ONLY')
bmesh.ops.delete(bb,geom=[e for e in bb.edges if not e.link_faces],context='EDGES')
bmesh.ops.delete(bb,geom=[v for v in bb.verts if not v.link_faces],context='VERTS')
bb.to_mesh(body.data);bb.free()
report={'clearance_mm':0.1,'tip_trim_mm':1.2,'glue_vertices_smoothed':len(free),'max_smoothing_shift_mm':maxmove,'tongue':stats(new),'body':stats(body)}
assert report['tongue']['bad_edges']==0 and report['body']['bad_edges']==0,report
# Install world-space results in existing objects, preserving object names, transforms and materials.
for dest,src in [(T,new),(D,body)]:
 mats=list(dest.data.materials);me=src.data.copy();me.transform(dest.matrix_world.inverted());dest.data=me
 for mat in mats:me.materials.append(mat)
 dest['tongue_joint_clearance_mm']=0.1
T['joint_smoothed']=True
for o in [new,body,cut]:bpy.data.objects.remove(o,do_unlink=True)
bd.free();bt.free();cutbm.free()
bpy.ops.wm.save_mainfile()
Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_tongue_work\fit_result.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))

