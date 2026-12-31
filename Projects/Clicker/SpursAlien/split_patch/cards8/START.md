QWEN 8 CARDS - hero feature panel: center "WHAT YOU GET" top to bottom, logo card to top-left on that image. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards8\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards8\card_<n>.md) and ONLY the lines it names. Never read whole files.
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what changed, lines> | check: <result>". Failed -> "card <n> FAIL: <why>" and STOP, tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Edit ONLY the file + lines the card names (folder G:\gimp-mcp\Projects\Workflow\Renders\ is allowed for these cards only). No new scripts, no other changes.
- Line numbers are approximate (~): grep for the named code first, then read 15 lines around it.
- Never touch G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v4 or v5.
