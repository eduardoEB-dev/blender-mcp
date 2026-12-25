"""Intersect source triangles with vertical planes without editing source geometry."""
import bpy, json, math, pathlib
import numpy as np

out = pathlib.Path(__file__).parent
sources = [('_TMP_Head_V5SmoothEyes_UpperFace',462.9,-8.35),
           ('ChubbyBeagle_FULL_ORIGINAL_Scaled',-237.482,231.901)]
results = {}
for name,cx,cy in sources:
    ob = bpy.data.objects[name]
    mesh = ob.data
    coords = np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',coords)
    matrix = np.asarray(ob.matrix_world,dtype=float)
    coords = coords.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3] - [cx,cy,0]
    mesh.calc_loop_triangles()
    tris = np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',tris)
    triangles = coords[tris.reshape(-1,3)]
    triangles = triangles[(triangles[:,:,2].min(axis=1)<=228)&(triangles[:,:,2].max(axis=1)>=145)]
    results[name] = {}
    for angle in (0,30,90,120):
        a = math.radians(angle)
        distances = triangles @ [-math.sin(a), math.cos(a), 0]
        mask = (distances.min(axis=1)<0)&(distances.max(axis=1)>=0)
        segments = []
        for tri, ds in zip(triangles[mask],distances[mask]):
            points = []
            for i,j in ((0,1),(1,2),(2,0)):
                if (ds[i]<0)==(ds[j]<0):
                    continue
                p = tri[i] + (tri[j]-tri[i])*ds[i]/(ds[i]-ds[j])
                points.append([round(float(p@[math.cos(a),math.sin(a),0]),4),round(float(p[2]),4)])
            if len(points)==2:
                segments.append(points)
        results[name][angle]=segments
(out/'true_sections.json').write_text(json.dumps(results))

