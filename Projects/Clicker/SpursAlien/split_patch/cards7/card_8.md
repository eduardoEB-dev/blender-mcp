CARD 8 - TEST build again. Prev: card 7. Next: STOP, Claude checks the .blend.

Delete G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test_build if it exists. Run EXACTLY the card 4 command
(from G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards7\card_4.md, the python line), log to G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards7\run_build2.txt (overwrite).
grep the log only: "@@ part" "@@ probe" check_3mf "SETTINGS OK" WROTE Saved ERROR Traceback FAIL
Done = same as card 4 + a "Saved ...SpursAlien Clicker.blend" line.
Append FIXLOG.md: "card 8 DONE | check: <grep lines>". Then STOP, tell user. Do NOT open the .blend.
