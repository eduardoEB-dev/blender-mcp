import bpy, bmesh, numpy as np, math
from mathutils import Vector
for name in ["_TMP_Head_V5SmoothEyes_NoseRecut", "_TMP_Head_V5SmoothEyes_NoseSealed"]:
    b = bmesh.new(); b.from_mesh(bpy.data.objects[name].data); b.normal_update()
    P = Vector(cen + (-2.09) * u + (-8.91) * w + (-1.01) * n)
    fs = [f for f in b.faces if (f.calc_center_median() - P).length < 1.2]
    print("==", name, "faces near top rim", len(fs))
    for f in fs:
        c = fr(f.calc_center_median()); nb = [g for e in f.edges for g in e.link_faces if g is not f]
        dmax = max([math.degrees(f.normal.angle(g.normal, 0)) for g in nb] or [0])
        if dmax > 60 or f.calc_area() < 1e-4:
            print("  F (%.2f,%.2f,%.3f) area %.5f n.n %.2f maxdihedral %.1f" % (c[0], c[1], c[2], f.calc_area(), float(np.array(f.normal) @ n), dmax))
    b.free()
