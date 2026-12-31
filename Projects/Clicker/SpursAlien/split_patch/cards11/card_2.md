CARD 2 - FIX v7 ARGS, then continue the workflow. Prev: card 1 (closed: you skipped its step 2, v7 dry run had NO args). Next: none (workflow cards to the end).
State now: v7 = G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7, waiting at step 8 (ask_layout). Its numbers (4 colors, cup body, supports ON 923 mm2) are WRONG. Do NOT ask the user that question.

Do steps 1-4 in order. Each one is ONE command. Do not skip any. After each, append its FIXLOG line.
1. Run EXACTLY (one line, copy it as is; inner quotes are SINGLE quotes on purpose; never \" ):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" set "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7" --args "--body beam --body-color White --colors 6 --split auto --badge 'AREA 51' --separate 'Alien Head' --head-svg 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Eyes/Final/SpursAlienEyes_Black.svg' --cap-svg-top 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapTop' --cap-svg-bottom 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapBottom'" --user-ok "user 2026-12-13: white beam, alien head separate + glued, 6 colors, AREA 51 badge, X2D, SVG eyes, SVG cap paint (looks good)"
   Must print "args = --body beam ...". Error -> copy the line again exactly. 2nd error -> STOP.
   FIXLOG: "card 2 step 1 DONE | args = <first 40 chars>"
2. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" back "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7" dryrun_3d
   Must print "back at step ... (dryrun_3d)".  FIXLOG: "card 2 step 2 DONE | back at dryrun_3d"
3. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7"
   CHECK the VITAL block: Build args must contain --head-svg AND --cap-svg-top AND --cap-svg-bottom. Missing -> STOP.  FIXLOG: "card 2 step 3 DONE | VITAL has cap svg args"
4. Follow the cards step.py prints, one at a time, to the end. ASK cards = STOP and wait for the user.
   Expected in the dry run AND build output (any missing -> STOP, tell user):
   "colors:" with 6 colors (Black, Red, LightBlue, Yellow, White, Orange)
   "head art: 'SpursAlienEyes_Black.svg' Black, raised 0.6 mm" + "BL head art: 2 shell(s)" + "SUPPORTS head: ON (tree)" + "SUPPORTS: off (split)"
   "cap svg top: 'CapTop' 5 colors" + "cap svg bottom: 'CapBottom' 5 colors"
   "@@ probe knife volume CapSplit_B: ... OK, degenerate 0" + "@@ probe knife volume CapSplit_T: ... OK, degenerate 0"
   "BL cap svg paint CapSplit_B: ..." + "BL cap svg paint CapSplit_T: ..."
   Step-8 question must start with "Build args: --body beam ..." and show cap 45 x 45 x 17, beam body, 6 colors, cap supports off, head tree supports on.
Known answers (still ASK, then use them): printers X2D only. THIN WARN: tell the user the lines as printed, user decides (v6 had 6: 5 on obj 8, 1 on obj 10; user OK'd them).
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines to the user. Never suggest changing colors to make a render pass.
Release title: ASK the user. Expected answer: "UFO Clicker – Alien Pilot" (en dash). Never "Spurs" in a title, file name or description.
Append FIXLOG.md one line per finished workflow step: "card 2 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.
