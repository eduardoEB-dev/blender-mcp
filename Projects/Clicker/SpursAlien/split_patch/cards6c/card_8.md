CARD 8 - TEST both runs
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test" --body beam --body-color White --colors 5 --split auto --dry-run > "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\run_auto.txt" 2>&1
python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --name SpursAlien --out-dir "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_test_none" --body beam --body-color White --colors 5 --split none --dry-run > "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\run_none.txt" 2>&1
Output goes to files - do NOT read whole logs. grep them for: colors: base: split: cap: body: SUPPORTS WARNING "BL overhang" "@@ probe" "@@ part" ERROR Traceback FAIL
Done = both: no ERROR/Traceback/FAIL, split volume OK, none overhang ~1210.
Error in a run -> fix ONLY that error (read 30 lines around it), log "card 8 fix: ..." in FIXLOG, rerun. Max 3 tries, then STOP.
Tell user: "6c done, logs in cards6c\run_auto.txt + run_none.txt" + one line on what preview_split.png shows.
