V="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"; B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; P=G:/Blender/blender-mcp/Projects/SnoopyCandle; PU=$(cygpath -u $P); M=$(cygpath -m $PWD)
O=$P/Blender/Previews/ChubbyBeagleCandle_V3_PREVIEW_step2_back_tail.blend
"$B" -b $M/s1.blend --python back_tail.py -- "$O" 2>&1 | grep -E '^@|Error|Trace|line'
[ -f "$O" ] || exit 1
"$V" tip4.py; "$B" -b --python nm.py -- "$O" 2>&1 | grep '^@'
"$B" -b --python look3.py -- "$O" "$M/v3c" 2>&1 | grep -E '^@|Error|Trace'
"$V" - "$P/Renders/2026-12-25_sitting-v3/04_v3_step2_back_tail.png" "$P/Renders/2026-12-25_sitting-v3/05_side_before_now.png" <<'Q'
import sys
from PIL import Image
N=['front','fr34','left','back','right','under']; S=Image.new('RGB',(2100,1400),'white')
for c,v in enumerate(N): S.paste(Image.open(f'v3c_{v}.png').convert('RGB').resize((700,700)),(c%3*700,c//3*700))
S.save(sys.argv[1])
S=Image.new('RGB',(1800,900)); S.paste(Image.open('s1_right.png').convert('RGB'),(0,0)); S.paste(Image.open('v3c_right.png').convert('RGB'),(900,0)); S.save(sys.argv[2])
Q
cp build.py back_tail.py nm.py go2.sh $PU/Scripts/sitting_v3/; sha256sum $PU/Blender/ChubbyBeagleCandle_V2.blend
