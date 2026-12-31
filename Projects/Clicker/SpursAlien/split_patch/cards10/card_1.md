CARD 1 - REAL BUILD v6 through the STAGED workflow. Prev: none (cards9 + Claude head-svg work PASS). Next: none (workflow cards to the end).

1. ALREADY DONE (v6 exists, init printed it). Do NOT init again. Was: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer_Alien.glb" --design SpursAlien
   It prints the out folder (should be v6). Use that exact path as <out>.
2. Right after init, BEFORE any step runs, run EXACTLY (one line, copy it as is; inner quotes are SINGLE quotes on purpose = works in PowerShell and bash; never \" ):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" set "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v6" --args "--body beam --body-color White --colors 6 --split auto --badge 'AREA 51' --separate 'Alien Head' --head-svg 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Eyes/Final/SpursAlienEyes_Black.svg'" --user-ok "user 2026-12-13: white beam, alien head separate + glued, 6 colors, AREA 51 badge, X2D, SVG eyes"
   It must print "args = --body beam ...". "only if the USER asks" error = the line was retyped/changed: copy it again exactly. 2nd error -> STOP.
2b. CHECK: the next card's VITAL block must show those Build args incl. --head-svg. '(none yet)' or no --head-svg = you skipped/mistyped step 2: STOP.
3. Follow the cards step.py prints, one at a time, to the end. ASK cards = STOP and wait for the user.
   Expected in the dry run / build output (if missing -> STOP, tell user):
   "head art: 'SpursAlienEyes_Black.svg' Black, raised 0.6 mm" + "BL head art: 2 shell(s)" + "@@ part Head Art: ... nonmanifold 0" + "SUPPORTS head: ON (tree)".
Known answers (still ASK, then use them): printers X2D only. Cap supports off (split); head tree supports on (auto). THIN WARN: tell the user the lines as printed, user decides (v5 had the same 5 cap warnings; user Bambu-OK'd them).
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines to the user. Never suggest changing colors to make a render pass.
Release title: ASK the user. Expected answer: "UFO Clicker – Alien Pilot" (en dash). Never "Spurs" in a title, file name or description.
Append FIXLOG.md one line per finished workflow step: "card 1 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.
