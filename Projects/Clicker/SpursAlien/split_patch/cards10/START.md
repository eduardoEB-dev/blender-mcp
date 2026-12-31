QWEN 10 CARDS - v6 "UFO Clicker – Alien Pilot": full workflow run (alien head separate part + SVG eyes). Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards10\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards10\card_<n>.md).
3. Do the card.
4. Append ONE line to FIXLOG.md per the card. Failed -> "card <n> FAIL: <why>" and STOP, tell user.
5. Card says STOP -> stop and tell user. Else go to 1. Do NOT ask to proceed.

Rules (all cards):
- The ONLY script you run is the STAGED step.py: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py (never Projects\Workflows\Image Clicker\step.py).
- Never edit any .py / .json / .md tool file. Never read tool .py files. Never touch v1-v5 or split_patch\head_* test folders.
- check_3mf "obj <n>" numbers are 3MF object ids, NOT part names: never guess which part a warning is on. Report the line as printed.
