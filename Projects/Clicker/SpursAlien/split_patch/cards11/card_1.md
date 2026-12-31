CARD 1 - REAL BUILD v7 through the STAGED workflow. Prev: cards10 (v6, cap paint ragged, NOT released). Next: none (workflow cards to the end).

1. Run (one line):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer_Alien.glb" --design SpursAlien
   It prints the out folder. It must be G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7. Other folder -> STOP, tell user. Use that path as <out>.
2. Right after init, BEFORE any step runs, run EXACTLY (one line, copy it as is; inner quotes are SINGLE quotes on purpose; never \" ):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" set "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7" --args "--body beam --body-color White --colors 6 --split auto --badge 'AREA 51' --separate 'Alien Head' --head-svg 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Eyes/Final/SpursAlienEyes_Black.svg' --cap-svg-top 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapTop' --cap-svg-bottom 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapBottom'" --user-ok "user 2026-12-13: white beam, alien head separate + glued, 6 colors, AREA 51 badge, X2D, SVG eyes, SVG cap paint (looks good)"
   It must print "args = --body beam ...". "only if the USER asks" error = the line was retyped/changed: copy it again exactly. 2nd error -> STOP.
2b. CHECK: the next card's VITAL block must show those Build args incl. --head-svg AND --cap-svg-top AND --cap-svg-bottom. Missing = you skipped/mistyped step 2: STOP.
3. Follow the cards step.py prints, one at a time, to the end. ASK cards = STOP and wait for the user.
   Expected in the dry run AND build output (if any missing -> STOP, tell user):
   "head art: 'SpursAlienEyes_Black.svg' Black, raised 0.6 mm" + "BL head art: 2 shell(s)" + "SUPPORTS head: ON (tree)"
   "cap svg top: 'CapTop' 5 colors" + "cap svg bottom: 'CapBottom' 5 colors"
   "@@ probe knife volume CapSplit_B: ... OK, degenerate 0" + "@@ probe knife volume CapSplit_T: ... OK, degenerate 0"
   "BL cap svg paint CapSplit_B: ..." + "BL cap svg paint CapSplit_T: ..."
Known answers (still ASK, then use them): printers X2D only. Cap supports off (split); head tree supports on (auto). THIN WARN: tell the user the lines as printed, user decides
(v6 had the same 6 warnings: 5 on obj 8 = cap, 1 on obj 10 = head; user OK'd them).
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines to the user. Never suggest changing colors to make a render pass.
Release title: ASK the user. Expected answer: "UFO Clicker – Alien Pilot" (en dash). Never "Spurs" in a title, file name or description.
Append FIXLOG.md one line per finished workflow step: "card 1 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.
