#!/bin/sh
# puzzle backings (machine ledge + a nub per piece): seeds -> print files. sh Scripts/puzzle_backing_seed.sh
R="G:/Blender/blender-mcp/Projects/NPMixUp"; W="G:/Blender/blender-mcp/Projects/Workflows/3MF_Print_Optimize"; P="$R/STL/Print/Puzzle"
python -I - <<'PY'
import re
s=open("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/print_3mf_seed.py").read()
s=re.sub(r"JOBS = \{.*\}",'JOBS = {"Backing Girl Puzzle": ["Backing_Girl"], "Backing Boy Puzzle": ["Backing_Boy"]}',s).replace('f"print_{p}.npz"','f"puzzle_{p}.npz"')
open("G:/Blender/blender-mcp/Projects/NPMixUp/Work/_bseed.py","w").write(s)
PY
python -I "$R/Work/_bseed.py" "$P/Seeds_Backing" 128; rm "$R/Work/_bseed.py"
B="1000:layer_height=0.2;1000:sparse_infill_density=8%"
r() { echo "## $1"; d="$P/$1 X2D.3mf"; s="$P/Seeds_Backing/NPMixUp $1.3mf"; shift; rm -f "$d"; python -I "$W/optimize.py" run "$s" "$d" --printer X2D --use decorative --override "$B" "$@" 2>&1 | grep -E "RESULT|FAIL|WARN"; }
r "Backing Girl Puzzle" $GROT; r "Backing Boy Puzzle" $BROT
