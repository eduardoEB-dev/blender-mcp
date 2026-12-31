QWEN 3 CARDS - GingerbreadTrophy BOY v6: re-make Black + Red pieces with smooth gum-drop domes (dome slopes to the edge, no ledge), re-optimize those 2 files. Run AFTER cards3 is finished. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards4\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards4\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what> | check: <pasted output line>". Failed -> FIRST append "card <n> FAIL: <pasted error>" to FIXLOG.md (check it is there with Get-Content), THEN STOP and tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Do NOT edit any script, workflow file or 3MF. Only run the commands given, exactly (PowerShell). Overwriting old files is wanted.
- Paste numbers from the command output. Never retype or round them. A CHECK line must match EXACTLY, else FAIL.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects. Do not open the live Blender (headless only).
- Do NOT re-optimize Bodies or White (they are final from cards3).
