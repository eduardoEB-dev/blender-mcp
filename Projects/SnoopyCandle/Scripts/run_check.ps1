$blenderPath = "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
$blendFile = "G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle.blend"
$scriptPath = "G:/Blender/blender-mcp/Projects/SnoopyCandle/scripts/check_object.py"

& $blenderPath -b $blendFile --python $scriptPath 2>&1
