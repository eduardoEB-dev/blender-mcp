# cards2 FIXLOG (one line per card)
card 1 DONE: re-made boy SVGs incl. white icing (Boy_White.svg exists) | check: traced icing_arm_L: 62 samples, ridge width 1.00, strip half-width 0.80 / traced icing_arm_R: 63 samples, ridge width 1.00, strip half-width 0.80 / traced icing_leg_L: 63 samples, ridge width 1.00, strip half-width 0.80 / traced icing_leg_R: 66 samples, ridge width 1.00, strip half-width 0.80
card 2 DONE: print-scale outlines + glue gaps (gb_boy_shapes.json exists) | check: parts 10
card 3 DONE: built boy body+10 pieces (Boy_Body.stl + 3 renders exist) | check: CHECK parts 11 empty 0 bad_edges 0 clash_max 0.000 / BODY vol 26686.5 removed 886.2 nonmanifold 0 size [55.0, 15.25, 69.99]
card 4 DONE: 4 Bambu seed files (4 x7.3mf in STL/Boy/Seed) | check: GB Boy Bodies x7 objects 7 span 134 x 70 mm / GB Boy Black x7 objects 21 span 42 x 117 mm / GB Boy Red x7 objects 21 span 48 x 135 mm / GB Boy White x7 objects 28 span 73 x 173 mm
card 5 DONE: plans run, questions sent to user | output will be: G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy Bodies x7_p1s_optimized.3mf / G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy Black x7_p1s_optimized.3mf / G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy Red x7_p1s_optimized.3mf / G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7_p1s_optimized.3mf
card 6: GB Boy Bodies x7_p1s_optimized.3mf RESULT: PASS | WARNs: none
card 6: GB Boy Black x7_p1s_optimized.3mf RESULT: PASS | WARNs: none
card 6: GB Boy Red x7_p1s_optimized.3mf RESULT: PASS | WARNs: none
card 6: GB Boy White x7_p1s_optimized.3mf RESULT: FAIL | WARNs: none | FAIL: support_top_z_distance 0.2 (user rule 0.275 when supports are on)
card 6 FIX (Claude): White re-run with --global support_top_z_distance=0.275 (house rule) + supports 1000-1027 -> RESULT: PASS (0 FAIL, 0 WARN), overwrote GB Boy White x7_p1s_optimized.3mf 18:16
