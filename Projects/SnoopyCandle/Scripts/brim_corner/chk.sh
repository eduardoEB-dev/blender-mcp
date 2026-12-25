B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; S=/g/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_inspect; PY="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"
"$B" -b $1.blend --python mesh_fast.py -- head brim hat > k1 2>&1 &
"$B" -b $1.blend --python $S/pair.py -- brim:hat head:hat head:brim cuff:hat cuff:brim earL:hat earR:hat earR:brim earL:head earR:head k14:hat k15:hat k14:brim k15:brim k12:hat k13:hat > k2 2>&1 &
"$B" -b $1.blend --python $S/thin.py -- hat brim > k3 2>&1 &
"$PY" sec2.py $1 nr/slot.png "(86,90,93,95,98,105,115,125,140,170,200,208,212)" "((56,74),(258,272))" &
"$PY" sec2.py $1 nr/tip.png "(214,216,218,220,221,222,223,224,225,226,228,230)" "((48,66),(258,274))" &
wait; for k in k1 k2 k3; do echo "== $k"; grep -E '^\[|Error' $k; done
