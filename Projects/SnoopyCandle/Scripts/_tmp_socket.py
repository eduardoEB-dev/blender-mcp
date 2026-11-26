import bpy, math
from mathutils import Vector

def wv(obj, v):
    return obj.matrix_world @ v.co

def nearest_world(obj, target):
    best = (1e9, None)
    for v in obj.data.vertices:
        d = (wv(obj, v) - target).length
        if d < best[0]:
            best = (d, v)
    return best

def face_info(obj, vert):
    faces = [p for p in obj.data.polygons if vert.index in p.vertices]
    n = len(faces)
    if n < 2:
        return None
    # sample first 200 faces around
    info = []
    for p in faces[:300]:
        area = p.area
        normal = obj.matrix_world.to_3x3() @ p.normal
        info.append((area, normal))
    return info

# Two target streaks (pink, between eyes, on head surface)
# Streak A: left side (below EyeL) - from screenshot 1/2
# Streak B: right side (below EyeR) + lower right extension

# Reference: head mesh candidates
candidates = [
    "_TMP_Head_V5SmoothEyes_UpperFace",
    "_TMP_V5_EyeL_SmoothJoin",
    "_TMP_V5_EyeR_SmoothJoin",
    "_TMP_Head_V5SmoothEyes_FaceSmooth",
]

# Eye objects
eyes = ["V5_EyeL_black", "V5_EyeR_black", "V5_EyeL_dome", "V5_EyeR_dome"]

# Approximate world-space points on the two long streaks (from screenshots)
# Streak A: left of bridge, between eyes, lower area ~ z 235-245, x ~440-450
# Streak B: right of bridge, lower area with extension ~ z 232-240, x ~475-490

# Use head surface point near EyeL bottom (left streak)
# EyeL bounds: x 429.7-461.1, z 230.5-261.3, y -61.3 to -41.7
# Head surface just below/around EyeL socket
streakA_target = Vector((445.0, -52.0, 232.0))   # left streak, head surface
streakB_target = Vector((480.0, -52.0, 230.0))   # right streak, head surface

print("=== SOCKET ANALYSIS ===")
print(f"Streak A target (left): {streakA_target}")
print(f"Streak B target (right): {streakB_target}")
print()

for name in candidates:
    obj = bpy.data.objects.get(name)
    if not obj:
        print(f"  {name}: NOT FOUND")
        continue
    # Nearest vertex to each streak target
    for label, target in [("A(left)", streakA_target), ("B(right)", streakB_target)]:
        dist, vert = nearest_world(obj, target)
        if vert:
            w = wv(obj, vert)
            # Count faces containing this vertex
            nfaces = sum(1 for p in obj.data.polygons if vert.index in p.vertices)
            print(f"  {name} [{label}]: dist={dist:.3f} vert={w} faces_at_vert={nfaces}")
print()

# Check visibility (hide_viewport / hide_render / display state)
print("=== OBJECT VISIBILITY ===")
for name in candidates + eyes:
    obj = bpy.data.objects.get(name)
    if obj:
        print(f"  {name}: hide_vp={obj.hide_viewport} hide_render={obj.hide_render} hide_globe={obj.hide_get()} visible={obj.visible_get()}")
    else:
        print(f"  {name}: NOT FOUND")
