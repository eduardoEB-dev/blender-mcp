CARD 17 - section preview shows both halves. Prev: card 16 (both runs pass). Next: STOP, Claude review.

Card 13 step 2 was missed: clicker3d_blender.py ~452 still "B.section_copy([cap, body] + prox, ...)" -> cap = bot only, dome missing in preview_section.png.
Allowed: that one line only.
Fix: B.section_copy(([bot, top] if cap_top is not None else [cap]) + [body] + prox, J["center"][1])
CHECK: py_compile, then run ONLY the --split auto cmd from G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\QWEN6c.md line 41,
log to G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\run_auto.txt. grep: BL DONE, ERROR, Traceback, FAIL.
Append FIXLOG.md: "card 17 DONE: <line> | check: <grep lines>". Then STOP, tell user. Do NOT judge pictures.
