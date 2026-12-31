CARD 1 - move the old filament v5 aside, start v5 again with biscuits. Prev: none. Next: card 2.

1. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards12\override.py" start v5
   Must end with "START OK v5". ERROR -> STOP, paste the line to the user.
2. Run EXACTLY (one line, copy as is; inner quotes are SINGLE quotes on purpose):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb" --design SpursAlien --version 5 --args "--body beam --body-color White --colors 5 --split auto --split-joint biscuits --badge 'AREA 51'"
   Must print "initialised G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v5". Other folder or error -> STOP.
3. CHECK the printed card's VITAL block: Build args must contain --split-joint biscuits AND --colors 5. Missing -> STOP.
Never delete anything yourself. The old files stay in G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\_old_v5 until card 3.
FIXLOG: "card 1 DONE | v5 restarted, args OK"
