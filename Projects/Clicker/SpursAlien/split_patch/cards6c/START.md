QWEN 6c CARDS - split saucer fixes. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\FIXLOG.md. Find the first card not marked DONE or SKIP (card 9 = done via card 10).
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\card_<n>.md) and ONLY the line ranges it names. Never read whole files.
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what changed, lines> | check: <result>". Failed -> "card <n> FAIL: <why>" and STOP, tell user.
5. Forget the card. Go to 1. Do NOT ask to proceed.

Rules (all cards):
- Edit ONLY G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py and clicker3d_blender.py. Never Projects\Workflows\. No new scripts.
- keep=True ONLY on the pin-hole cutter. A probe that passes by checking the wrong object = bug.
- Context: --split cuts the cap into bottom half (socket + post, prints FLIPPED, split face on bed) and top half
  (as assembled, split face on bed). 3 pin holes d1.9, 3.0 deep into EACH half. No supports.
- Line numbers are approximate (~): grep for the named code first, then read 30 lines around it.
