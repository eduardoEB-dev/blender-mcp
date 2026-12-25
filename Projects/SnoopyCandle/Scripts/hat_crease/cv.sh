# cv.sh tag...   sheet: rows? columns = f r l per tag
W=$(cygpath -m $PWD); B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
for x in "$@"; do if [ $x = orig ]; then a="orig=n/orig.npz"; else a="hat=$x/hat.npz cuff=$x/cuff.npz"; fi; "$B" -b --factory-startup --python cv.py -- $W/nr/C_$x $a 2>&1 | grep -E "Error|line " & done; wait
"/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe" - "$@" <<'P'
import sys; from PIL import Image,ImageDraw
T=sys.argv[1:]; s=Image.new("RGB",(1800,len(T)*900)); d=ImageDraw.Draw(s)
for j,x in enumerate(T):
    for i,v in enumerate("frl"): s.paste(Image.open(f"nr/C_{x}_{v}.png").convert("RGB"),(i*600,j*900))
    d.text((10,j*900+8),x,fill="yellow",font_size=34)
s.save("nr/crease.png")
P
