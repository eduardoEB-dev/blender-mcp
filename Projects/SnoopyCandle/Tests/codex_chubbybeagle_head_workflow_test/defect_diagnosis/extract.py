"""Read-only: full pair listing from shared validator + triangle arrays + per-triangle exterior visibility.
Never saves the blend. Run headless: blender -b ChubbyBeagleCandle.blend --python extract.py"""
import io, json, sys, time, contextlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).parent
sys.path.insert(0, r"C:\Users\eduar\.agents\skills\blender-asset-qa\scripts")
import self_intersect as si

NAME = "_TMP_Head_V5SmoothEyes_UpperFace"
C, R = [462.9, -8.35, 176.0], 73.0
t0 = time.perf_counter()
ob = bpy.data.objects[NAME]
co, tri, poly, _ = si._mesh_arrays(ob, C, R, None)

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    si.run(objects=[NAME], center=C, radius=R, max_list=10**7)
txt = buf.getvalue()
res = json.loads(txt[txt.index("@@JSON@@") + 8:].strip().splitlines()[0])["results"][NAME]
pairs = res.pop("pairs")
(out / "scan_counts.json").write_text(json.dumps(res, indent=1))
cls = {"crossing": 0, "overlap": 1, "ambiguous": 2}
P = np.array([[p["tri"][0], p["tri"][1], cls[p["class"]], p["shared_verts"]] for p in pairs], dtype=np.int64)
t_scan = time.perf_counter() - t0

# Whole-object BVH (world) for visibility: a triangle is "exterior" if rays from just off its
# centroid escape without hitting anything in many directions.
me = ob.data
me.calc_loop_triangles()
M = np.array(ob.matrix_world)
v = np.empty(len(me.vertices) * 3, np.float64); me.vertices.foreach_get("co", v)
v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
lt = np.array([t.vertices[:] for t in me.loop_triangles])
bvh = BVHTree.FromPolygons([tuple(x) for x in v], lt.tolist(), all_triangles=True)
g = (1 + 5 ** .5) / 2
dirs = []
n = 48
for k in range(n):
    z = 1 - 2 * (k + .5) / n; r = (1 - z * z) ** .5; a = 2 * np.pi * k / g
    dirs.append(Vector((r * np.cos(a), r * np.sin(a), z)))
involved = np.unique(P[:, :2])
pts = co[tri[involved]].mean(1)
nrm = np.cross(co[tri[involved]][:, 1] - co[tri[involved]][:, 0], co[tri[involved]][:, 2] - co[tri[involved]][:, 0])
ln = np.linalg.norm(nrm, axis=1); nrm = nrm / np.where(ln > 0, ln, 1)[:, None]
esc = np.zeros(len(involved), np.int16)
for idx, (p, nn) in enumerate(zip(pts, nrm)):
    cnt = 0
    for d in dirs:
        for sgn in (1, -1):  # start just off either side of the face
            o = Vector((p + sgn * 0.02 * nn).tolist())
            if bvh.ray_cast(o, d, 1000)[0] is None:
                cnt += 1; break
    esc[idx] = cnt
np.savez_compressed(out / "scan_data.npz", co=co, tri=tri, poly=poly, pairs=P,
                    involved=involved, escape=esc, ndirs=n)
print("@@DONE@@", json.dumps({"pairs": len(P), "involved": len(involved),
      "scan_s": round(t_scan, 1), "total_s": round(time.perf_counter() - t0, 1)}), flush=True)
