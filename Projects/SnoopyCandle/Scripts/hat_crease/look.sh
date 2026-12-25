W=$(cygpath -m $PWD); B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; x=$1
"$B" -b --factory-startup --python cz.py -- $W/nr/Z_$x hat=$x/hat.npz cuff=$x/cuff.npz brim=$x/brim.npz head=$x/head.npz 2>&1 | grep -E "Error|line " & "$B" -b --factory-startup --python cz.py -- $W/nr/Y_$x hat=$x/hat.npz cuff=$x/cuff.npz 2>&1 | grep -E "Error|line " & wait
"/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe" - $x <<'P'
import sys; from PIL import Image
x=sys.argv[1]; s=Image.new("RGB",(2400,1800))
for i,n in enumerate((f"Z_{x}_f",f"Z_{x}_r",f"Z_{x}_l",f"Y_{x}_r")): s.paste(Image.open(f"nr/{n}.png").convert("RGB"),(i*600,0))
s.paste(Image.open("nr/crease.png").crop((0,900,1800,1800)),(0,900)); s.save("nr/look.png")
P
