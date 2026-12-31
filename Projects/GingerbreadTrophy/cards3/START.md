QWEN 8 CARDS - GingerbreadTrophy BOY v2 rebuild (bow/mouth/eyes traced from the real bumps, tilted pocket floors, white icing all the way round = 8 strips) -> 4 Bambu files -> optimize P1S 0.4. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards3\FIXLOG.md. Find the first card not marked DONE.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards3\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what> | check: <pasted output line>". Failed -> FIRST append "card <n> FAIL: <pasted error>" to FIXLOG.md (check it is there with Get-Content), THEN STOP and tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Do NOT edit any script, workflow file or 3MF. Only run the commands given, exactly (PowerShell). Commands overwrite the old v1 files: that is wanted.
- Paste numbers from the command output. Never retype or round them yourself. A CHECK line must match EXACTLY, else FAIL.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects. Do not open the live Blender (headless only).
- Write files only under G:\Blender\blender-mcp\Projects\GingerbreadTrophy\.

NOTE (Claude 2026-12-14): cards3 reported Red PASS but GB Boy Red x7_p1s_optimized.3mf kept its 17:50 v1 time. Superseded by cards4 (checks file times).
