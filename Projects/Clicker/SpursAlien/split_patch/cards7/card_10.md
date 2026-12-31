CARD 10 - REAL BUILD v4 through the STAGED workflow. Prev: card 9 (Claude PASS). Next: none (workflow cards to the end).

v3 stays as it is (its .blend has the bugs fixed in cards 6-9). Do NOT touch v3.
The ONLY script you run is the STAGED step.py: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py  (never Projects\Workflows\Image Clicker\step.py).
1. python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --design SpursAlien
   It prints the out folder (should be v4). Use that exact path as <out>.
2. Right after init, BEFORE any step runs:
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" set "<out>" --args "--body beam --body-color White --colors 5 --split auto" --user-ok "user 2026-12-12: white beam, 5 colors keep orange; 2026-12-13: split saucer GO, no supports"
2b. CHECK: the next card's VITAL block must show 'Build args: --body beam --body-color White --colors 5 --split auto'. '(none yet)' = you skipped step 2: STOP.
3. Follow the cards step.py prints, one at a time, to the end. ASK cards = STOP and wait for the user.
Known answers (still ASK, then use them): printers X2D only. Supports off (split). THIN WARN = painted detail on a 3D model: tell the user the colors, user decides.
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines to the user. Never read tool .py files, never suggest changing colors to make a render pass.
Release title: ASK the user. Never "Spurs" in a title, file name or description (user's title: "UFO Clicker").
Append FIXLOG.md one line per finished workflow step: "card 10 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.

