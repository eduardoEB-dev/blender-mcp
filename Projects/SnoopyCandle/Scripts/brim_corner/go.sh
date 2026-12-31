PY="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"; "$PY" cr/2_shape.py || exit 1
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b /g/Blender/blender-mcp/Projects/SnoopyCandle/Blender/Previews/ChubbyBeagleCandle_V2_PREVIEW_step9_head_fixes.blend --python cr/3_build.py -- $(cygpath -m $PWD)/$1.blend 2>&1 | grep -E '^\[|Error|line [0-9]+, in' | cut -c1-220 | tail -40
bash view.sh $1.blend $1
