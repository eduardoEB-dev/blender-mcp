W=$(cygpath -m $PWD); B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; PY="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"
"$B" -b u8.blend --python c5/4_slot.py -- $2 $W/$1.blend 2>&1 | grep -E '^\[|Error|line [0-9]+'
sed 's#n/{k}.npz#'$1'/{k}.npz#; s#makedirs("n"#makedirs("'$1'"#; s#,orig="ChubbyBeagle_FULL_ORIGINAL_Scaled"##' dump.py > dump_$1.py; "$B" -b $1.blend --python dump_$1.py 2>&1 | grep -E Error
"$B" -b --factory-startup --python rs.py -- $1 $W 2>&1 | grep -E "Error|line " & "$PY" s2.py $1 "(2.8,3.2,3.5,3.8,4.1,4.4,4.7,5,5.5,6,6.5,7,7.5,8,8.5,9,10,14)" & wait
"$PY" -c "
from PIL import Image
s=Image.new('RGB',(1600,1920))
for i,n in enumerate(('hatin','bottom','all')):
    for j,t in enumerate(('u8','$1')): s.paste(Image.open(f'nr/S_{t}_{n}.png').convert('RGB'),(j*800,i*640))
s.save('nr/S.png')"
