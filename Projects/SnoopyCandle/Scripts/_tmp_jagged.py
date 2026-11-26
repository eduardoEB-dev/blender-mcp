import bpy
from mathutils import Vector

def wv(obj, v):
    return obj.matrix_world @ v.co

def world_normals(obj):
    m = obj.matrix_world.to_3x3()
    return [(m @ p.normal) for p in obj.data.polygons]

# Streak targets (head surface between eyes)
targets = {
    "A_left":  Vector((445.0, -52.0, 232.0)),
    "B_right": Vector((480.0, -52.0, 230.0)),
}

# Candidate meshes that own geometry near bridge
cands = [
    "_TMP_Head_V5SmoothEyes_UpperFace",
    "_TMP_Head_V5SmoothEyes_FaceSmooth",
    "_TMP_LiftCut",
]

for name in cands:
    obj = bpy.data.objects.get(name)
    if not obj:
        print(f"== {name}: NOT FOUND")
        continue
    verts = obj.data.vertices
    n = len(verts)
    # Gather world positions (may be heavy but meshes ~100k verts)
    # Sample: find verts within 15 mm of each target
    for label, t in targets.items():
        close = []
        for i in range(0, n, max(1, n//200000)):  # stride for speed
            v = verts[i]
            w = wv(obj, v)
            d = (w - t).length
            if d < 15.0:
                close.append((d, i))
        if not close:
            print(f"== {name} [{label}]: no verts < 15mm (sampled)")
            continue
        close.sort()
        near_verts = [verts[i] for d, i in close[:400]]
        # Build adjacency: for these verts, list neighbor verts
        # Use mesh vertex faces
        face_lookup = {}
        for p in obj.data.polygons:
            for vi in p.vertices:
                if vi in [v.index for v in near_verts]:
                    face_lookup.setdefault(vi, []).append(p.index)
        # Count faces per near vert, look for low-connectivity (jagged shards)
        face_counts = {}
        for vi in face_lookup:
            face_counts[vi] = len(set(face_lookup[vi]))
        # Find verts with very few faces (1-3) = likely jagged edge verts
        low_conn = {vi: c for vi, c in face_counts.items() if c <= 3}
        print(f"== {name} [{label}]: near_verts_sampled={len(near_verts)} low_conn_verts={len(low_conn)}")
        if low_conn:
            # Show a few low-conn vert world positions
            for vi in list(low_conn.keys())[:8]:
                w = wv(obj, verts[vi])
                print(f"   lowconn vert idx={vi} faces={low_conn[vi]} world=({w.x:.2f},{w.y:.2f},{w.z:.2f})")
