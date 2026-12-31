CARD 2 - start v8 with the build args in ONE command. Prev: card 1 (fix installed). Next: card 3.

1. Run EXACTLY (one line, copy as is; inner quotes are SINGLE quotes on purpose):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" init "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer_Alien.glb" --design SpursAlien --version 8 --args "--body beam --body-color White --colors 6 --split auto --split-joint biscuits --badge 'AREA 51' --separate 'Alien Head' --head-svg 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Eyes/Final/SpursAlienEyes_Black.svg' --cap-svg-top 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapTop' --cap-svg-bottom 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Cap/Final/CapBottom'"
   Must print "initialised G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v8". Other folder or error -> STOP.
2. CHECK the printed card's VITAL block: Build args must contain --split-joint biscuits AND --head-svg AND --cap-svg-top AND --cap-svg-bottom. Missing -> STOP.
FIXLOG: "card 2 DONE | v8 init, args OK"
