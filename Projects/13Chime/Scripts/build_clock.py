"""Build 13Chime clock body: disc + 12:00 finial + shoulder (step up, then 10° slope) + slot tab.
Placed assembled on base; print lying on its back. Front face (−Y) is flat for SVG relief.
Params shared w/ base in chime_common.py.
Run: blender -b 13Chime.blend --python Scripts/build_clock.py
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import *  # noqa: E402,F403

# --- clock params (mm); CLOCK_R / CLOCK_GAP in chime_common ---
SEGMENTS = 128            # disc smoothness

SHOULDER_W = 84.0         # shoulder width at base (> SLOT_L so it covers slot)
SHOULDER_H = 4.0          # vertical step up
SHOULDER_ANGLE = 10.0     # slope (deg from horizontal) toward disc
SHOULDER_X1 = 8.0         # x where slope ends (must be buried in disc)

CAP_R = 6.0               # round bump on rim at 12:00
SPIKE_W, SPIKE_H = 7.0, 14.0  # diamond spike above cap

NAME = "Clock"
COLL = "Clock"

reset_collection(COLL)

y0, y1 = SLOT_CY - CLOCK_T / 2, SLOT_CY + CLOCK_T / 2
cz = CLOCK_CZ
top = cz + CLOCK_R                    # disc top z

# disc
bpy.ops.mesh.primitive_cylinder_add(vertices=SEGMENTS, radius=CLOCK_R, depth=CLOCK_T,
                                    location=(0, SLOT_CY, cz), rotation=(math.radians(90), 0, 0))
clock = bpy.context.active_object
clock.name = NAME
bpy.ops.object.transform_apply(rotation=True)

# shoulder: step up, then slope inward at SHOULDER_ANGLE into the disc
a = SHOULDER_W / 2
z_step = BASE_TOP + SHOULDER_H
z_peak = z_step + (a - SHOULDER_X1) * math.tan(math.radians(SHOULDER_ANGLE))
disc_z_at_x1 = cz - math.sqrt(CLOCK_R ** 2 - SHOULDER_X1 ** 2)
assert z_peak > disc_z_at_x1 + 0.5, "shoulder slope doesn't reach disc; raise SHOULDER_X1 or lower CLOCK_GAP"
shoulder = prism_xz("Shoulder", [(-a, BASE_TOP), (a, BASE_TOP), (a, z_step),
                                 (SHOULDER_X1, z_peak), (-SHOULDER_X1, z_peak), (-a, z_step)], y0, y1)
boolean(clock, shoulder, "UNION")

# tab into slot (clearance on length + bottom; slot width already has clearance)
tab_l = SLOT_L - 2 * CLEAR
tab_h = SLOT_DEPTH - CLEAR
tab = box("Tab", tab_l, CLOCK_T, tab_h + 0.01, y=SLOT_CY, z=BASE_TOP - tab_h)
boolean(clock, tab, "UNION")

# 12:00 finial: round cap + diamond spike
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=CAP_R, depth=CLOCK_T,
                                    location=(0, SLOT_CY, top), rotation=(math.radians(90), 0, 0))
cap = bpy.context.active_object
bpy.ops.object.transform_apply(rotation=True)
boolean(clock, cap, "UNION")

sw = SPIKE_W / 2
spike = prism_xz("Spike", [(0, top), (sw, top + SPIKE_H * 0.45), (0, top + SPIKE_H),
                           (-sw, top + SPIKE_H * 0.45)], y0, y1)
boolean(clock, spike, "UNION")

cleanup(clock)

print(f"BUILT {NAME} dims={tuple(round(v, 2) for v in clock.dimensions)} "
      f"tab={tab_l}x{CLOCK_T}x{tab_h} in slot {SLOT_L}x{CLOCK_T + 2 * CLEAR}x{SLOT_DEPTH} "
      f"total_h={round(top + SPIKE_H, 2)}")

bpy.ops.wm.save_mainfile()
