CARD 4 - RE-RENDER v7 with more top padding. Prev: card 3 (stopped at renders_ok: user said head right at the top edge). Next: none.
State now: v7 = G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7. Claude widened the frame (65 -> 75 mm) and moved the spec away (spec.json.bak-tight). Do NOT touch any .py/.json file. Do NOT rebuild the 3MF. Do NOT approve renders_ok from card 3.

Do steps 1-3 in order. Each one is ONE command. After each, append its FIXLOG line.
1. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" back "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7" renders_spec
   Must print "back at step ... (renders_spec)".  FIXLOG: "card 4 step 1 DONE | back at renders_spec"
2. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" run "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7"
   Must print "SPEC OK ... (written)" with "frame_mm": 75. "(kept)" or frame_mm 65 -> STOP, tell user.  FIXLOG: "card 4 step 2 DONE | spec written frame_mm 75"
3. Follow the cards step.py prints, one at a time, to the end (renders_test, renders_ok, renders_final, title, release, log). ASK cards = STOP and wait for the user.
   renders_ok ASK: give the user the full path of the test contact sheet; the user checks the head has space above it.
Known answers (still ASK, then use them): title "Area 51 Fidget Clicker". Never "Spurs" in a title, file name or description.
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines to the user.
Always give the user FULL paths. Append FIXLOG.md one line per finished workflow step: "card 4 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.
