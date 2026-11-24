# Base band: plain oval band, 2" back opening, bobby pin loops at ends (run inside Blender).
# Fit-tested; gold parts glue onto it. Exports STL/base_band.stl.
import bpy, bmesh, math
from mathutils import Vector

exec(open(r"D:\Blender\blender-mcp\Projects\Crown\Scripts\crown_lib.py", encoding="utf-8").read())
N_SEG = 360
PHI_END = band_end()

c = coll("Crown")
bm = bmesh.new()
phis, arc = arc_phis(-PHI_END, PHI_END, N_SEG)
sweep(bm, [(oval(p), oval_n(p)) for p in phis], rrect(BAND_T, BAND_H, EDGE_R, BED_R))
band = mesh_obj("BaseBand", bm, c)

for s in (1, -1):
    bm = bmesh.new()
    lc = loop_center(PHI_END); lc.x *= s
    ring_tube(bm, lc, LOOP_RI, LOOP_RO, BAND_H, EDGE_R, BED_R)
    union(band, mesh_obj(f"Loop{s}", bm, c))

# report
bm = bmesh.new(); bm.from_mesh(band.data)
manifold = all(e.is_manifold for e in bm.edges); bm.free()
xs = [v.co.x for v in band.data.vertices]; ys = [v.co.y for v in band.data.vertices]
print(f"perim {perimeter():.1f}  band arc {arc:.1f}  phi_end {math.degrees(PHI_END):.1f}  "
      f"size {max(xs)-min(xs):.1f} x {max(ys)-min(ys):.1f} x {BAND_H}  manifold {manifold}")

bpy.ops.object.select_all(action='DESELECT'); band.select_set(True)
bpy.context.view_layer.objects.active = band
bpy.ops.wm.stl_export(filepath=r"D:\Blender\blender-mcp\Projects\Crown\STL\base_band.stl",
                      export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
