V="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; P=G:/Blender/blender-mcp/Projects/SnoopyCandle; M=$(cygpath -m $PWD); K='^@|Error|Trace|line'
"$B" -b $P/Blender/ChubbyBeagleCandle_V2.blend --python build.py -- $M/s1.blend 2>&1 | grep -E "$K"
"$B" -b $M/s1.blend --python ../ear_on.py 2>&1 | grep -E 'Error'
"$B" -b $M/s1.blend --python back_tail.py -- $M/s2.blend 2>&1 | grep -E "$K"
"$V" plan.py
"$B" -b $M/s2.blend --python joint.py -- $M/s3.blend 2>&1 | grep -E "$K"
O=$P/Blender/Previews/ChubbyBeagleCandle_V3_PREVIEW_step3_joints.blend
"$B" -b $M/s3.blend --python colors3.py -- "$O" $M/c3 2>&1 | grep -E '^@|Error|Trace'
"$V" - "$P/Renders/2026-12-25_sitting-v3" <<'Q'
import sys
from PIL import Image
def sh(ns,o):
    S=Image.new('RGB',(900*len(ns),900))
    for i,n in enumerate(ns): S.paste(Image.open(f'c3_{n}.png').convert('RGB'),(i*900,0))
    S.save(sys.argv[1]+'/'+o)
sh(('zoom','fr34','back34'),'07_step3_colors.png'); sh(('x_front','x_back','x_under'),'08_step3_joints_apart.png')
Q
