# view.sh blend tag
B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; W=$(cygpath -m $PWD); PY="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"
sed 's#n/{k}.npz#'$2'/{k}.npz#; s#makedirs("n"#makedirs("'$2'"#' dump.py > dump_$2.py
"$B" -b $1 --python dump_$2.py 2>&1 | grep -E '^\[ |Error'; n=$2
"$B" -b --factory-startup --python nr.py -- $W/nr/${n}_asm head=$n/head.npz hat=$n/hat.npz brim=$n/brim.npz cuff=$n/cuff.npz earL=$n/earL.npz >a.log 2>&1 &
"$B" -b --factory-startup --python nr.py -- $W/nr/${n}_nocuff head=$n/head.npz hat=$n/hat.npz brim=$n/brim.npz >b.log 2>&1 &
"$B" -b --factory-startup --python nr.py -- $W/nr/orig orig=n/orig.npz >c.log 2>&1 &
"$PY" sec.py nr/${n}_sec.png hat=$n/hat.npz brim=$n/brim.npz head=$n/head.npz &
wait; grep -h Error a.log b.log c.log
"$PY" - $n <<'P'
import sys; from PIL import Image
n=sys.argv[1]; s=Image.new("RGB",(4*750,3*583))
for j,p in enumerate((n+"_asm",n+"_nocuff","orig")):
    for i,v in enumerate("abcd"): s.paste(Image.open(f"nr/{p}_{v}.png").convert("RGB").resize((750,583)),(i*750,j*583))
s.save(f"nr/{n}_sheet.png")
P
