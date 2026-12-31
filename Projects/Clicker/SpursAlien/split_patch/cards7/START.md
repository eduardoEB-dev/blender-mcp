QWEN 7 CARDS - split saucer: 3MF layout fix, test build, then real build. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards7\FIXLOG.md. Find the first card not marked DONE or SKIP.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards7\card_<n>.md) and ONLY the line ranges it names. Never read whole files.
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what changed, lines> | check: <result>". Failed -> "card <n> FAIL: <why>" and STOP, tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Cards 1-3: edit ONLY G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py and clicker3d_blender.py. Never Projects\Workflows\. No new scripts.
- Line numbers are approximate (~): grep for the named code first, then read 20 lines around it.
- Context: --split auto cuts the cap into CapSplit_B (prints FLIPPED, split face on bed, socket up) and CapSplit_T
  (prints as assembled, split face on bed, dome up). Both go on 3MF plate 1, SIDE BY SIDE. Body on plate 2.
