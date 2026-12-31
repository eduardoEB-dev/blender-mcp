BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
"$BL" -b "G:/Blender/blender-mcp/Projects/SnoopyCandle/Blender/ChubbyBeagleCandle_V3.blend" --python-exit-code 3 --python G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/hat_back_cut/1_cut.py -- "${1:--}" "$(cygpath -m $PWD/new)" > log.txt 2>&1; grep -E '^\[ |Error|line|Trace' log.txt | grep -v crumb | cut -c1-400
"$BL" -b --python pic2.py 2>&1 | grep -iE 'error|trace'
"/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe" - <<'P'
from PIL import Image
f=["b_hat","b_cuff_under","b_cuff_top","b_side_l"]
W=Image.new("RGB",(1800,1400))
for i,x in enumerate(f): W.paste(Image.open(x+".png").convert("RGB"),(900*(i%2),700*(i//2)))
W.save("grid2.png")
P
