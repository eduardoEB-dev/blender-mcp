W=$(cygpath -m $PWD); for x in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python b6/view.py -- $W $x 2>&1 | grep -E "Error|line " & done; wait
"/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe" - "$@" <<'P'
import sys; from PIL import Image,ImageDraw
T=sys.argv[1:]; s=Image.new("RGB",(1000*len(T),2000)); d=ImageDraw.Draw(s)
for i,x in enumerate(T):
    for j in range(4): s.paste(Image.open(f"nr/L_{x}_{j}.png").convert("RGB"),(i*1000,j*500))
    d.text((12,8) if i==0 else (i*1000+12,8),x,fill="yellow",font_size=36)
s.save("nr/line.png")
P
