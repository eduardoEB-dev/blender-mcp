"""Build 13Chime base: 3 steps (slab, mid step, tall text block) w/ rect clock slot in top step.
Params in chime_common.py.
Run: blender -b 13Chime.blend --python Scripts/build_base_back.py
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import *  # noqa: E402,F403

NAME = "BaseBack"
COLL = "BaseBack"

reset_collection(COLL)

# --- build ---
slab = box(NAME, SLAB_W, SLAB_D, SLAB_H)
bevel(slab, EDGE_BEVEL)

# overlap each step slightly into the one below so union is manifold
step2 = box("Step2", SLAB_W - 2 * STEP2_INSET, SLAB_D - 2 * STEP2_INSET, STEP2_H, z=SLAB_H - 0.01)
bevel(step2, EDGE_BEVEL)
boolean(slab, step2, "UNION")

step3 = box("Step3", STEP3_W, STEP3_D, STEP3_H, y=STEP3_Y, z=SLAB_H + STEP2_H - 0.01)
bevel(step3, EDGE_BEVEL)
boolean(slab, step3, "UNION")

slot_w = CLOCK_T + 2 * CLEAR
cutter = box("SlotCutter", SLOT_L, slot_w, SLOT_DEPTH + 1.0, y=SLOT_CY, z=BASE_TOP - SLOT_DEPTH)
boolean(slab, cutter, "DIFFERENCE")

cleanup(slab)

print(f"BUILT {NAME} dims={tuple(round(v, 2) for v in slab.dimensions)} "
      f"slot={SLOT_L}x{slot_w}x{SLOT_DEPTH} floor={BASE_TOP - SLOT_DEPTH}")

bpy.ops.wm.save_mainfile()
