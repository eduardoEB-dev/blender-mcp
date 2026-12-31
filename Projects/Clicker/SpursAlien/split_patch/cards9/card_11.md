CARD 11 - RE-TEST (after card 10 head weld fix): real build into a test folder, then STOP. Prev: card 10. Next: none (Claude reviews).

Delete G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\head_test if it exists. Run EXACTLY (one line), log full stdout+stderr
to G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards9\run_head.txt (overwrite):
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer_Alien.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\head_test" --body beam --body-color White --colors 6 --split auto --badge "AREA 51" --separate "Alien Head" --printers X2D
grep the log only (never read whole): "colors:" "separate" split: SUPPORTS "BL head" "BL model" "@@ part" "@@ probe" check_3mf "SETTINGS OK" WROTE filaments: ERROR Traceback FAIL
Fails with "--body-color White: pick one of [...]" -> STOP, tell user the list (do not guess a color).
Done = "@@ part" lines nonmanifold 0, every "@@ probe" OK, "SETTINGS OK, 3MF validation PASS", "check_3mf RESULT: PASS (0 FAIL", WROTE line, no ERROR/Traceback.
Append FIXLOG.md: "card 11 DONE | check: <paste those grep lines>" (or FAIL + the error lines). Then STOP, tell user: "cards9 done, Claude reviews head_test".
Do NOT judge pictures or open the 3MF. Do NOT fix code on a failure: just report.
