QWEN CARDS1 - NPMixUp ELF SPLIT: make 5 plates (14 elves). Paste ONLY this file into a NEW Qwen chat.

Loop:
1. Read G:\Blender\blender-mcp\Projects\NPMixUp\cards1\FIXLOG.md. Check cards 1, 2, 3, 4, 5 in that order: the first one WITHOUT a line starting "card <n> DONE" is your card. A "FAIL" or "OLD FAIL" line = NOT done: do that card again now (it was fixed). Never skip to a later card.
2. Read ONLY that card file (G:\Blender\blender-mcp\Projects\NPMixUp\cards1\card_<n>.md).
3. Do the card. Run its CHECK.
4. Append ONE line to FIXLOG.md: "card <n> DONE: <what> | check: <pasted output lines>". Failed -> append "card <n> FAIL: <pasted error>", then STOP and tell user.
5. Card says STOP -> stop and tell user. Else forget the card, go to 1. Do NOT ask to proceed.
6. Say "All cards done" ONLY if FIXLOG.md has 5 lines starting "card <n> DONE" (1, 2, 3, 4, 5).

Rules (all cards):
- Do NOT edit any script, workflow file or 3MF. Only run the commands given, exactly (PowerShell), in G:\Blender\blender-mcp\Projects\NPMixUp.
- Each run takes 1-10 minutes: use a 15 minute timeout, never start it twice.
- Paste numbers from the command output. Never retype or round them.
- Final message to the user = copy lines from FIXLOG.md, never from memory.
- Never touch G:\Blender\NeverOpen, *.locked, Active.md, or other projects. Do not open Blender.
