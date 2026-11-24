"""Build 13Chime name plate: flat plate (lies on bed) w/ raised border + 2 dots for gold.
Text added later in Bambu Studio. Notched ends like the guide.
Run: blender -b 13Chime.blend --python Scripts/build_nameplate.py
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import NAMEPLATE_H, NAMEPLATE_W, boolean, cleanup, inset_polygon, prism_xy, reset_collection  # noqa: E402,E501

# --- params (mm) ---
PLATE_W, PLATE_H = NAMEPLATE_W, NAMEPLATE_H   # outline (chime_common)
PLATE_T = 2.0                   # plate thickness
RAISE = PLATE_T                 # border + dots rise above plate face (= plate thickness)
NOTCH_SIDE = 12.0               # straight end length (centered)
NOTCH_LEDGE = 1.5               # horizontal ledge at each corner
BORDER_INSET = 1.0              # border distance from plate edge
BORDER_W = 1.2                  # border width (3 lines @ 0.4 nozzle)
DOT_R = 1.0                     # dot radius (2 mm dia)
DOT_X = PLATE_W / 2 - 6.0       # dot center |x|
OFFSET_X = 0.0                  # place beside other parts (0 = origin)
OFFSET_Y = -60.0

NAME = "NamePlate"
COLL = "NamePlate"


def outline():
    """CCW notched-end outline: end side -> ledge -> 45 deg shoulder (concave notch) -> long edge."""
    w, h, s = PLATE_W / 2, PLATE_H / 2, NOTCH_SIDE / 2
    c = h - s  # shoulder rise (= run, 45 deg)
    right = [(w, -s), (w, s), (w - NOTCH_LEDGE, s), (w - NOTCH_LEDGE - c, h)]
    left = [(-x, y) for x, y in reversed(right)]
    bottom = [(-x, -y) for x, y in right[2:]] + [(x, -y) for x, y in reversed(right[2:])]
    return [(x + OFFSET_X, y + OFFSET_Y) for x, y in right + left + bottom]


reset_collection(COLL)
base = outline()

plate = prism_xy(NAME, base, 0.0, PLATE_T)
top = PLATE_T + RAISE
ring = prism_xy("BorderOuter", inset_polygon(base, BORDER_INSET), PLATE_T - 0.01, top)
hole = prism_xy("BorderInner", inset_polygon(base, BORDER_INSET + BORDER_W), PLATE_T - 1.0, top + 1.0)
boolean(ring, hole, "DIFFERENCE")
boolean(plate, ring, "UNION")

for sx in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=DOT_R, depth=RAISE + 0.01,
                                        location=(sx * DOT_X + OFFSET_X, OFFSET_Y, PLATE_T + (RAISE - 0.01) / 2))
    boolean(plate, bpy.context.active_object, "UNION")

cleanup(plate)
print(f"BUILT {NAME} dims={tuple(round(v, 3) for v in plate.dimensions)} verts={len(plate.data.vertices)}")
bpy.ops.wm.save_mainfile()
