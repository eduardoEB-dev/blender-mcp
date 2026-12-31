QWEN 3 CARDS - GingerbreadTrophy setup + BOY SVGs: 3MF -> raw STL + npz, new blend + 4 review renders, then black + red SVGs. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards1\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards1\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what> | check: <pasted output line>". Failed -> FIRST append "card <n> FAIL: <pasted error>" to FIXLOG.md (check it is there with Get-Content), THEN STOP and tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Do NOT edit any script. Only run the commands given, exactly.
- Paste numbers from the command output. Never retype or round them yourself.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects.
- Write files only under G:\Blender\blender-mcp\Projects\GingerbreadTrophy\.
