B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; W=$(cygpath -m $PWD)
"$B" -b --factory-startup --python fin.py -- $W/nr/F_$1 $1 2>&1 | grep Error
"/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe" - $1 <<'P'
import sys; from PIL import Image, ImageDraw
m=sys.argv[1]; s=Image.new("RGB",(3*800,4*640)); d=ImageDraw.Draw(s)
for i,(n,t) in enumerate((("n","BEFORE (step 9)"),(m,"NOW"),("orig","ORIGINAL"))):
    for j in range(4): s.paste(Image.open(f"nr/F_{n}_{j+1}.png").convert("RGB").resize((800,640)),(i*800,j*640))
    d.text((i*800+15,12),t,fill="yellow",font_size=34)
s.save("nr/final.png")
P
