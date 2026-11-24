"""Build 13Chime bat: flat smooth V-wing silhouette on moon front w/ 2 spherical pegs on its back that drop
into the 2 bat craters on the moon (same bat_placement() as build_moon.py -> always aligned).
Placed assembled; print upside down (front on bed, pegs up).
Run (after build_moon.py): blender -b 13Chime.blend --python Scripts/build_bat.py
"""
import os
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import *  # noqa: E402,F403

NAME = "Bat"
COLL = "Bat"

reset_collection(COLL)
outline, pegs = bat_placement()[:2]

# silhouette in XY (z = depth), then map to world: (x, y, z) -> (x, MOON_FRONT_Y - z, y)
bat = prism_xy(NAME, outline, 0.0, BAT_T)
to_world = Matrix(((1, 0, 0, 0), (0, 0, -1, MOON_FRONT_Y), (0, 1, 0, 0), (0, 0, 0, 1)))
bat.data.transform(to_world)

# pegs: crater sphere shrunk by PEG_CLEAR, clipped to the moon side of the bat's back
rs = (BAT_PEG_R ** 2 + CRATER_D ** 2) / (2 * CRATER_D)
for i, (x, z) in enumerate(pegs):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=rs - PEG_CLEAR,
                                         location=(x, MOON_FRONT_Y + CRATER_D - rs, z))
    peg = bpy.context.active_object
    peg.name = f"Peg{i}"
    keep = box("PegClip", 2 * BAT_PEG_R + 2, CRATER_D + 0.01, 2 * BAT_PEG_R + 2,
               x=x, y=MOON_FRONT_Y + (CRATER_D - 0.01) / 2, z=z - BAT_PEG_R - 1)
    boolean(peg, keep, "INTERSECT")
    boolean(bat, peg, "UNION")

cleanup(bat)
print(f"BUILT {NAME} dims={tuple(round(v, 2) for v in bat.dimensions)} pegs={[(round(x, 2), round(z, 2)) for x, z in pegs]} "
      f"peg depth={CRATER_D - PEG_CLEAR}")

bpy.ops.wm.save_mainfile()
