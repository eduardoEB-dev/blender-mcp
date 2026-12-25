import bpy, bmesh, json, math, pathlib, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = pathlib.Path(__file__).parent
sys.path.insert(0, 'C:/Users/eduar/.agents/skills/blender-asset-qa/scripts')
import qa_check

targets = ['_TMP_Head_V5SmoothEyes_UpperFace', 'ChubbyBeagle_FULL_ORIGINAL_Scaled']
data = {}
for name in targets:
    obj = bpy.data.objects[name]
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(obj.matrix_world)
    tree = BVHTree.FromBMesh(bm)
    # Probe the outside outline on horizontal rays from an approximate neck axis.
    cx, cy = (462.9, -8.35) if name == targets[0] else (-237.482, 231.901)
    profiles = []
    for angle in range(0, 360, 2):
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        offset = Vector((dx, dy, 0))
        rows = []
        for z in range(145, 206):
            center = Vector((cx, cy, z))
            hit, _, _, _ = tree.ray_cast(center + 125 * offset, -offset, 125)
            rows.append([z, round((hit-center).dot(offset), 3) if hit is not None else None])
        profiles.append([angle, rows])
    columns = []
    for x in (cx-12, cx, cx+12):
        for y in (cy-12, cy, cy+12):
            origin = Vector((x, y, 150))
            hits = []
            for _ in range(16):
                hit, _, _, _ = tree.ray_cast(origin, Vector((0,0,1)), 200)
                if hit is None:
                    break
                hits.append(round(hit.z, 3))
                origin.z = hit.z + 0.002
            columns.append([x,y,hits])
    data[name] = dict(bounds=[list(obj.matrix_world@Vector(c)) for c in obj.bound_box],
        vertices=len(bm.verts), edges=len(bm.edges), faces=len(bm.faces),
        boundary=sum(e.is_boundary for e in bm.edges),
        overfull=sum(len(e.link_faces)>2 for e in bm.edges),
        winding=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
        profiles=profiles, columns=columns)
    bm.free()
(out/'neck_profiles.json').write_text(json.dumps(data))
qa = qa_check.run(objects=[targets[0]], profile='print', eps=1.0, tol=2.0)
(out/'baseline_qa.json').write_text(json.dumps(qa, indent=2))
