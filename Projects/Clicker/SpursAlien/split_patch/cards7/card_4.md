CARD 4 - TEST real build (not dry run) into a test folder. Prev: card 3. Next: STOP, Claude reviews the 3MF.

Delete G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test_build if it exists. Run EXACTLY (one line), log full stdout+stderr
to G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards7\run_build.txt (overwrite):
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test_build" --body beam --body-color White --colors 5 --split auto --printers X2D
grep the log only (never read whole): split: SUPPORTS "@@ part" "@@ probe" DBG check_3mf "SETTINGS OK" WROTE filaments: ERROR Traceback FAIL
Done = "@@ part" lines nonmanifold 0, no DBG, "SETTINGS OK, 3MF validation PASS", "check_3mf RESULT: PASS (0 FAIL", WROTE line, no ERROR/Traceback/FAIL.
Append FIXLOG.md: "card 4 DONE | check: <paste those grep lines>". Then STOP, tell user. Do NOT judge pictures or open the 3MF.
