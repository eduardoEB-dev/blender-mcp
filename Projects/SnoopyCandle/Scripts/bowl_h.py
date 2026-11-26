# V3 bowl proportion (user 2026-10-31: bowl too tall vs head, ref figurine = shallow dog bowl).
# Run: python run.py bowl_h.py  -> rebuilds Bowl + Paw via bowl.py w/ shorter H, same Ø135 / Ø124 / pocket Ø106 x 12.
# Height 45 -> 37 (-18%); convex wall (BOWL_BULGE_A); paw re-centered; peg-hole cone truncated (Ø12 flat bridge) so pocket floor stays >= 5 mm.
import bpy, bmesh, os

BOWL_H = 37.0
OVERALL_H = BOWL_Z + BOWL_H
PAW_Z = 17.5                     # paw outline z 6..31 (was 22 @ H45: centered on wall below rim)
HOLE_TIP_R = 6.0                 # cone ceiling apex 25.7 -> flat Ø12 at z 19.7; pocket floor z 25 -> 5.3 floor
PAW_SVG = r"G:\Blender\blender-mcp\Projects\SnoopyCap\Images\SnoopyPaw.svg"   # 2026-11-01 user paw (was ellipse pad + 4 toes)
PAW_W = 30.0                     # svg fit width -> ~30 x 22.6 (old 28 x 25)
BOWL_BULGE_A = 0.0              # bulge tried 2026-10-31 (5.374 -> Ø142 convex), user REJECTED: keep straight taper

cur = bpy.data.objects["Bowl"].location.copy()   # remix placement (flat head top center)
exec(open(os.path.join(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts", "bowl.py"), encoding="utf-8").read())
for n in ("Bowl", "Paw"):
    bpy.data.objects[n].location = cur
jar = bpy.data.objects["L_Jar"]
jar.location = (cur.x, cur.y, cur.z + BOWL_H - POCKET_DEPTH + JAR_H / 2)

# floor check: min material between peg-hole ceiling and pocket floor along axis
ceil_z = BOWL_PEG_H + 0.5 + BOWL_PEG_R + PEG_CLR - HOLE_TIP_R
print("pocket floor z", BOWL_H - POCKET_DEPTH, "hole ceiling z", round(ceil_z, 2), "floor", round(BOWL_H - POCKET_DEPTH - ceil_z, 2))
print("jar z", round(jar.location.z, 1), "bowl top", round(cur.z + BOWL_H, 1))

# bulge: exact boolean leaves a sliver hole at paw bottom edge (z 6, x 0..1.9) -> weld + fill
for n in ("Paw", "Bowl"):
    o = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bad = [e for e in bm.edges if not e.is_manifold]
    if bad:
        bmesh.ops.holes_fill(bm, edges=bad, sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    print(n, "non-manifold after fix", sum(1 for e in bm.edges if not e.is_manifold))
    bm.to_mesh(o.data); bm.free()
