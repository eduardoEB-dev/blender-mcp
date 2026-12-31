QWEN CARDS7 - GingerbreadTrophy GIRL White A1mini: rebuild the 3mf with valid plate names. Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards7\FIXLOG.md. Find the first card (1, 2) not marked DONE. Both DONE -> stop.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards7\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append the card's Log line to FIXLOG.md. Failed -> append "card <n> FAIL: <pasted error>", THEN STOP and tell the user.
5. Forget the card, go to 1. Do NOT ask to proceed.

Rules (all cards):
- Do NOT edit any script, workflow file or 3MF. Only run the commands given, exactly (PowerShell). Overwriting the old _a1mini_optimized.3mf is wanted.
- Paste numbers and names from the command output. Never retype them.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects. Do not open Blender.
