QWEN 6 CARDS - GingerbreadTrophy BOY build: SVGs (+ white icing) -> body with glue slots + 10 glue-in pieces -> 4 Bambu files -> optimize for P1S 0.4 nozzle. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards2\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards2\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what> | check: <pasted output line>". Failed -> FIRST append "card <n> FAIL: <pasted error>" to FIXLOG.md (check it is there with Get-Content), THEN STOP and tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Do NOT edit any script, workflow file or 3MF. Only run the commands given, exactly (PowerShell).
- Paste numbers from the command output. Never retype or round them yourself.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects. Do not open the live Blender (headless only).
- Write files only under G:\Blender\blender-mcp\Projects\GingerbreadTrophy\.
