"""Build 13Chime moon: disc behind clock (upper right) w/ craters on front face + flat glue pocket
where the clock's back sits (clock outline + clearance, POCKET_D deep, no craters).
Two craters sit exactly under the bat's pegs (bat_placement() in chime_common) for alignment;
random craters avoid the bat footprint.
Placed assembled; print front-up. Clock params shared via chime_common.py.
Run: blender -b 13Chime.blend --python Scripts/build_moon.py
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import *  # noqa: E402,F403

# --- params (mm); moon size/pos, crater depth, bat in chime_common ---
SEGMENTS = 128
CRATERS = 10              # random craters, target count (fewer if they don't fit)
CRATER_R = (1.5, 4.5)     # random crater radius range
SEED = 13

NAME = "Moon"
COLL = "Moon"

reset_collection(COLL)

front_y = MOON_FRONT_Y
mx, mz = MOON_CX, MOON_CZ
pocket_r = CLOCK_R + POCKET_CLEAR


def cyl(name, r, x, z, y0, y1, verts=SEGMENTS):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=y1 - y0,
                                        location=(x, (y0 + y1) / 2, z), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.transform_apply(rotation=True)
    return o


moon = cyl(NAME, MOON_R, mx, mz, front_y, front_y + MOON_T)

# glue pocket: clock disc footprint, flat floor at clock back
boolean(moon, cyl("Pocket", pocket_r, 0, CLOCK_CZ, front_y - 1.0, CLOCK_BACK_Y), "DIFFERENCE")

# craters: spherical bowls on exposed front face only
bat_outline, bat_pegs = bat_placement()[:2]
placed = [(x, z, BAT_PEG_R) for x, z in bat_pegs]
rng = random.Random(SEED)
for _ in range(2000):
    if len(placed) == CRATERS + len(bat_pegs):
        break
    r = rng.uniform(*CRATER_R)
    a, d = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * (MOON_R - r - CRATER_GAP)
    x, z = mx + d * math.cos(a), mz + d * math.sin(a)
    if math.hypot(x, z - CLOCK_CZ) < pocket_r + r + CRATER_GAP:
        continue
    if any(math.hypot(x - px, z - pz) < r + pr + CRATER_GAP for px, pz, pr in placed):
        continue
    if point_in_poly((x, z), bat_outline) or dist_to_poly((x, z), bat_outline) < r + CRATER_GAP:
        continue  # hidden under bat
    placed.append((x, z, r))

for i, (x, z, r) in enumerate(placed):
    rs = (r * r + CRATER_D * CRATER_D) / (2 * CRATER_D)  # sphere radius for cap r wide, CRATER_D deep
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=rs,
                                         location=(x, front_y + CRATER_D - rs, z))
    bpy.context.active_object.name = f"Crater{i}"
    boolean(moon, bpy.context.active_object, "DIFFERENCE")

cleanup(moon)
print(f"BUILT {NAME} dims={tuple(round(v, 2) for v in moon.dimensions)} craters={len(placed)} (bat pegs {[(round(x, 2), round(z, 2)) for x, z in bat_pegs]}) "
      f"front_y={front_y} pocket r={pocket_r} depth={POCKET_D}")

bpy.ops.wm.save_mainfile()
