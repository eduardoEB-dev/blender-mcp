cd /g/Blender/blender-mcp/Projects/NPMixUp; C=Work/s55_cmp
ov(){ o=""; for i in $(seq 1000 $1); do o="$o$i:ironing_type=no ironing;$i:sparse_infill_density=10%;"; done; echo "${o%;}"; }
BASE=NP5_Gold python -I Scripts/s55_seed.py machinesPc2 $C/C2.seed.3mf; cp $C/E.seed.3mf $C/E2.seed.3mf
r(){ echo "== $1"; GL="$3" python -I Scripts/s55_run.py $C/$1.seed.3mf $C/$1.final.3mf X2D 0.4 $2 --override "$4" 2>&1 | grep -v "WARN THIN" | grep -E "READY|RESULT|slice |h[0-9][0-9] |sliced"; }
r C2 185,180 "{}" "$(ov 1007)" &
r E2 170,193 '{"mmu_segmented_region_max_width":"2.0","mmu_segmented_region_interlocking_depth":"0"}' "$(ov 1013)" &
d=$(mktemp -d); "/c/Program Files/Bambu Studio/bambu-studio.exe" --slice 1 --outputdir $d --export-3mf out.3mf "STL/Size55/Elves/NPMixUp55 Elves x14 X2D.3mf" >/dev/null 2>&1; cp $d/out.3mf $C/E0.sliced.3mf; echo "E0 sliced"
wait; echo ALLDONE
