CARD 7 - validate, renders, release over the old one, delete the filament version. Prev: card 6 (user OK'd Bambu). Next: none.

1. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7"
2. Follow the cards step.py prints, one at a time, to the end. ASK cards = STOP and wait for the user.
3. renders_spec must print "frame_mm": 75 and "tz_mm": 21.7. Other -> STOP, tell user.
Known answer (still ASK): title "Area 51 Fidget Clicker" exactly. The user already said: replace the old files in G:\Blender\blender-mcp\Projects\Clicker\Final\Area 51 Fidget Clicker\ .
4. Only after ALL STEPS DONE, run:
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards12\override.py" finish v7 "Area 51 Fidget Clicker"
   It checks the new release, then deletes G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\_old_v7. Must end with "FINISH OK v7". ERROR -> STOP, paste the line. Never delete by hand.
Render step fails -> max 2 tries with the doc's Fixing table, then STOP and paste the FAIL lines.
FIXLOG: one line per finished workflow step: "card 7 step <id> DONE | <key lines>". At the end: "card 7 DONE | FINISH OK v7" and STOP, tell user.
