import bpy,bmesh,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=Path(r'D:\Blender\blender-mcp\scratch\head_cluster_work\before_audit');o=bpy.data.objects['head_PRE_FOLDED_CLUSTER_BACKUP'];me=o.data;me.calc_loop_triangles();world=np.array([(o.matrix_world@v.co)[:] for v in me.vertices]);tri=np.array([t.vertices[:] for t in me.loop_triangles]);poly=np.array([t.polygon_index for t in me.loop_triangles]);bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
for v in bm.verts:v.tag=False
component=np.full(len(world),-1,int);counts=[];vols=[]
for seed in bm.verts:
 if seed.tag:continue
 label=len(counts);stack=[seed];seed.tag=True;indices=[]
 while stack:
  v=stack.pop();indices.append(v.index)
  for e in v.link_edges:
   for q in e.verts:
    if not q.tag:q.tag=True;stack.append(q)
 component[indices]=label;counts.append(len(indices))
main=int(np.argmax(counts));bad=sum(not e.is_manifold for e in bm.edges);bm.free();np.savez(W/'audit_source.npz',w=world,tri=tri,polygon=poly,component=component,main=main,component_sizes=counts)
# Self-overlap pairs on the head only. Filter topologically adjacent triangles.
headids=np.where(world[tri][:,:,2].max(1)>160)[0];ht=tri[headids];tree=BVHTree.FromPolygons([Vector(p) for p in world],ht.tolist(),all_triangles=True,epsilon=0.0);pairs=tree.overlap(tree);nonadj=[]
for a,b in pairs:
 if a>=b:continue
 if set(ht[a]).intersection(ht[b]):continue
 nonadj.append([int(headids[a]),int(headids[b])])
np.save(W/'head_nonadjacent_intersections.npy',np.array(nonadj,dtype=int).reshape(-1,2));r={'head_triangles_examined':len(ht),'nonmanifold_edges':bad,'connected_components_existing':len(counts),'main_component_vertices':counts[main],'nonadjacent_overlap_pairs':len(nonadj)};print(json.dumps(r));open(W/'audit_initial.json','w').write(json.dumps(r,indent=2))
