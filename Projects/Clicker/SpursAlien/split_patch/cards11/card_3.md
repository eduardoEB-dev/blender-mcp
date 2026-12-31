CARD 3 - RE-RENDER v7 ad images (head was cut off) + re-release. Prev: card 1 (v7 released, ALL STEPS DONE). Next: none.
State now: v7 = G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7. Claude fixed the framing (flow_hooks _frame now counts the head) and moved the old spec.json away (spec.json.bak-headcut). Do NOT touch any .py/.json file. Do NOT rebuild the 3MF.

Do steps 1-3 in order. Each one is ONE command. After each, append its FIXLOG line.
1. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" back "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7" renders_spec
   Must print "back at step ... (renders_spec)".  FIXLOG: "card 3 step 1 DONE | back at renders_spec"
2. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" run "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7"
   Must print "SPEC OK ... (written)" with "tz_mm": 21.7. "(kept)" or tz_mm 16.3 -> STOP, tell user.  FIXLOG: "card 3 step 2 DONE | spec written tz_mm 21.7"
3. Follow the cards step.py prints, one at a time, to the end (renders_test, renders_ok, renders_final, title, release, log). ASK cards = STOP and wait for the user.
   renders_ok ASK: give the user the full path of the test contact sheet; the user checks the alien head is fully in frame.
Known answers (still ASK, then use them): title "Area 51 Fidget Clicker". Never "Spurs" in a title, file name or description.
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines to the user.
Always give the user FULL paths. Append FIXLOG.md one line per finished workflow step: "card 3 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.
