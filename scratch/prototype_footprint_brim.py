import bpy,bmesh,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle')
def boolean(ob,cut,op):
 m=ob.modifiers.new('body footprint','BOOLEAN');m.object=cut;m.operation=op;m.solver='MANIFOLD'
 bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear();ob.data=me
def make(name,V,F):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob
for ob in list(bpy.data.objects):
 if ob.name.startswith('_FP_'):bpy.data.objects.remove(ob,do_unlink=True)
source=bpy.data.objects['PlushHat'];bm=bmesh.new();bm.from_mesh(source.data);bm.transform(source.matrix_world)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,279),plane_no=(0,0,1))
es=set(e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and all(abs(v.co.z-279)<.001 for v in e.verts))
seen=set();loops=[]
for edge in es:
 if edge in seen:continue
 v=edge.verts[0];start=v;ring=[];last=None
 while True:
  ring.append(v.co.copy());edges=[e for e in v.link_edges if e in es and e not in seen]
  if not edges:break
  e=edges[0];seen.add(e);v=e.other_vert(v)
  if v==start:break
 if len(ring)>3:loops.append(ring)
print('footprint loops',[len(p) for p in loops])
def area(p):return sum(p[i].x*p[(i+1)%len(p)].y-p[(i+1)%len(p)].x*p[i].y for i in range(len(p)))/2
ring=max(loops,key=lambda p:abs(area(p)));bm.free()
if area(ring)<0:ring=ring[::-1]
V=[(v.x,v.y,z) for z in [250,279.5] for v in ring];n=len(ring)
F=[list(range(n-1,-1,-1)),list(range(n,2*n))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
mask=make('_FP_mask',V,F)
bm=bmesh.new();bm.from_mesh(mask.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mask.data);bm.free()
d=np.load(ROOT/'Scripts/brim_original_loft.npz');anchor=np.array([240.71409606933594,0,0]);V=(d['brim_V']-anchor-np.array([0,0,80]))*1.5+anchor
B=make('_FP_brim',V.tolist(),d['brim_F'].tolist());boolean(B,mask,'DIFFERENCE')
H=make('_FP_hat',[list(source.matrix_world@v.co) for v in source.data.vertices],[list(p.vertices) for p in source.data.polygons]);boolean(H,B,'DIFFERENCE')
for f in ['brim_protected_left.json','brim_protected_right.json']:
 bv=BVHTree.FromPolygons([v.co for v in B.data.vertices],[list(p.vertices) for p in B.data.polygons]);P=json.loads((ROOT/'Scripts'/f).read_text())
 print(f,'min distance',min(bv.find_nearest(Vector(p))[3] for p in P))
np.savez_compressed(ROOT/'Scripts/protected_brim_work/body_footprint.npz',V=np.array([v.co for v in mask.data.vertices]),F=np.array([tuple(p.vertices) for p in mask.data.polygons],dtype=object))
for ob in [mask,B,H]:ob.hide_set(True);ob.hide_render=True
