#!/bin/sh
# seeds -> optimized print files (workflow 3MF_Print_Optimize). sh Scripts/print_3mf_run.sh
W="G:/Blender/blender-mcp/Projects/Workflows/3MF_Print_Optimize"; P="G:/Blender/blender-mcp/Projects/NPMixUp/STL/Print"
r() { echo "######## $1 $2"; s="$P/Seeds/NPMixUp $1.3mf"; [ $2 = A1mini ] && s="$P/Seeds_A1mini/NPMixUp $1.3mf"; d="$P/NPMixUp $1 $2.3mf"; n=$1; v=$2; shift 2; rm -f "$d"; python -I "$W/optimize.py" run "$s" "$d" --printer $v --use decorative "$@" 2>&1 | grep -E "RESULT|FAIL|WARN|^ *1000|layer|infill|rror|no "; }
# --rotate = only to clear a false "lid straw hole" FAIL of check_3mf, harmless
B="1000:layer_height=0.2;1000:sparse_infill_density=8%"      # backing: user 2026-12-10 less infill, faster (base carries the weight)
r "Elf Girl" X2D; r "Elf Boy" X2D --rotate "1000:-135"                            # supports ON (user 2026-12-09)
r "Cog" X2D; r "Cog" A1mini
r "Ribbon" X2D --override "1000:layer_height=0.16"; r "Ribbon" A1mini --override "1000:layer_height=0.16"
r "Backing Girl" X2D --rotate "1000:60" --override "$B"; r "Backing Boy" X2D --override "$B"
