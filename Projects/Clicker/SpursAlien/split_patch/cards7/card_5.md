CARD 5 - REAL BUILD through the STAGED workflow. Prev: cards 1-4 PASS (Claude). Next: none (workflow cards to the end).

The ONLY script you run is the STAGED step.py: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py  (never Projects\Workflows\Image Clicker\step.py).
1. python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --design SpursAlien
   It prints the out folder (next vN). Use that exact path as <out> below.
2. Right after init, BEFORE any step runs:
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" set "<out>" --args "--body beam --body-color White --colors 5 --split auto"
3. Then follow the cards step.py prints, one at a time, to the end. ASK cards = STOP and wait for the user.
Known answers (still ASK, then use them): printers X2D only. Supports: off (split). THIN WARN lines = painted detail on a 3D model: tell the user the colors, user decides.
Release title: ASK the user. Never use "Spurs" in a title, file name or description (the user's title is "UFO Clicker").
Append FIXLOG.md one line per finished workflow step: "card 5 step <id> DONE | <key lines>". Any step FAIL -> STOP, tell user.
