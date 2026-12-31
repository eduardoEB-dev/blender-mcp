QWEN 3 CARDS - GingerbreadTrophy BASE + PLAQUE: seed 3MFs (18 bases, 18 plaques) and optimize them (bases A1 0.4, plaques A1 mini 0.2). Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards5\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards5\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what> | check: <pasted output line>". Failed -> FIRST append "card <n> FAIL: <pasted error>" to FIXLOG.md (check it is there with Get-Content), THEN STOP and tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Do NOT edit any script, workflow file or 3MF. Only run the commands given, exactly (PowerShell). Overwriting old files is wanted.
- Paste numbers from the command output. Never retype or round them. A CHECK line must match EXACTLY, else FAIL.
- Your final message to the user = copy lines from FIXLOG.md, never from memory.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects. Do not open Blender.
