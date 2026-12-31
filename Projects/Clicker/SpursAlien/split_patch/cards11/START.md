QWEN 11 CARDS - v7 "UFO Clicker – Alien Pilot": full workflow run (v6 + crisp cap paint from SVG). Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards11\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards11\card_<n>.md).
3. Do the card.
4. Append ONE line to FIXLOG.md per the card. Failed -> "card <n> FAIL: <why>" and STOP, tell user.
5. Card says STOP -> stop and tell user. Else go to 1. Do NOT ask to proceed.

Rules (all cards):
- The ONLY script you run is the STAGED step.py: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py (never Projects\Workflows\Image Clicker\step.py).
- Never edit any .py / .json / .md tool file. Never read tool .py files. Never touch v1-v6 or split_patch\head_* / cap_svg_test folders.
- check_3mf "obj <n>" numbers are 3MF object ids, NOT part names: never guess which part a warning is on. Report the line as printed.
