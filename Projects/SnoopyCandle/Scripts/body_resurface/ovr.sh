# ovr.sh out.png tag... : body only, 4 sides
o=$1; shift
for t in "$@"; do for a in 0 90 180 270; do echo "$t $a"; done; done | xargs -P 6 -L1 sh -c 'f=$W/$0.blend; [ $0 = v2 ] && f=$V; mkdir -p d_$0; "$B" -b $f --python r.py -- $W/d_$0 body $1 2>&1 | grep Error'
"/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe" - $o "$@" <<'P'
import sys; from PIL import Image,ImageDraw
T=sys.argv[2:]; I=Image.new("RGB",(3600,900*len(T)))
for j,m in enumerate(T):
    for i,a in enumerate((0,90,180,270)): q=Image.open(f"d_{m}/body_{a}.png").convert("RGB"); ImageDraw.Draw(q).text((20,20),f"{m} {a}",fill="yellow",font_size=40); I.paste(q,(900*i,900*j))
I.resize((2400,600*len(T))).save(sys.argv[1])
P
