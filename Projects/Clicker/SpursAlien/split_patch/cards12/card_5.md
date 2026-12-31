CARD 5 - move the old filament v7 aside, start v7 again with biscuits. Prev: card 2 (v8, now dropped: the user wants v7 replaced, not a v8). Next: card 6.

1. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards12\override.py" start v7 v8
   Must end with "START OK v7". ERROR -> STOP, paste the line to the user.
2. Run EXACTLY (one line, copy as is; inner quotes are SINGLE quotes on purpose):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer_Alien.glb" --design SpursAlien --version 7 --args "--body beam --body-color White --colors 6 --split auto --split-joint biscuits --badge 'AREA 51' --separate 'Alien Head' --head-svg 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Eyes/Final/SpursAlienEyes_Black.svg' --cap-svg-top 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapTop' --cap-svg-bottom 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapBottom'"
   Must print "initialised G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v7". Other folder or error -> STOP.
3. CHECK the printed card's VITAL block: Build args must contain --split-joint biscuits AND --head-svg AND --cap-svg-top AND --cap-svg-bottom. Missing -> STOP.
Never delete anything yourself. The old files stay in G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\_old_v7 until card 7.
FIXLOG: "card 5 DONE | v7 restarted, args OK"
