"""Preview only: copy of NamePlate stood up on the front of the base (like the guide photo).
Not exported (export_stls.py uses the flat NamePlate). Re-run after build_nameplate.py.
Run: blender -b 13Chime.blend --python Scripts/preview_nameplate.py
"""
import math
import os
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import *  # noqa: E402,F403

NAME = "NamePlate_Preview"
COLL = "Preview"
LIFT = 0.0                # plate bottom above table

reset_collection(COLL)
src = bpy.data.objects["NamePlate"]
o = bpy.data.objects.new(NAME, src.data.copy())
bpy.context.collection.objects.link(o)

# flat plate (border up = +Z) -> standing, border facing front (−Y)
me = o.data
me.transform(Matrix.Rotation(math.radians(90), 4, "X") @ src.matrix_world)
xs, ys, zs = zip(*(v.co for v in me.vertices))
me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2,
                                 -SLAB_D / 2 - max(ys),   # back against bottom step front
                                 LIFT - min(zs))))
print(f"PREVIEW {NAME} dims={tuple(round(v, 2) for v in o.dimensions)} "
      f"z {LIFT}..{LIFT + o.dimensions.z:.2f}, front y={-SLAB_D / 2 - o.dimensions.y:.2f}")
bpy.ops.wm.save_mainfile()
