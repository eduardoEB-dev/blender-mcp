import sys, pathlib, collections, json, bpy, bmesh, numpy as np
p=pathlib.Path(__file__).parent
sys.path.insert(0,str(p))
import self_intersect as si
ob=bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
co,tri,poly,_=si._mesh_arrays(ob,[462.9,-8.35,176],73)
_, ids=np.unique(co,axis=0,return_inverse=True)
signature=np.sort(ids.ravel()[tri],axis=1)
_, counts=np.unique(signature,axis=0,return_counts=True)
bm=bmesh.new()
bm.from_mesh(ob.data)
try:
    incidence=collections.Counter(len(e.link_faces) for e in bm.edges)
finally:
    bm.free()
data=dict(regional_exact_coordinate_duplicate_groups=int(np.sum(counts>1)),
          regional_exact_coordinate_duplicate_pairs=int(np.sum(counts*(counts-1)//2)),
          regional_exact_coordinate_duplicate_surplus_triangles=int(np.sum(counts-1)),
          whole_source_edge_face_incidence=incidence)
(p/"source_geometry.json").write_text(json.dumps(data,indent=2))
print(data)
