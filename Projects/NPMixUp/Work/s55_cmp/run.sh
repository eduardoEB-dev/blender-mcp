cd /g/Blender/blender-mcp/Projects/NPMixUp; C=Work/s55_cmp; GLV='{"mmu_segmented_region_max_width":"1.0","mmu_segmented_region_interlocking_depth":"0"}'
ov(){ o=""; for i in $(seq 1000 $1); do o="$o$i:ironing_type=no ironing;$i:sparse_infill_density=10%;"; done; echo "${o%;}"; }
O8=$(ov 1007); O14=$(ov 1013)
BASE=NP5_White python -I Scripts/s55_seed.py machinesP $C/B.seed.3mf
BASE=NP5_Gold python -I Scripts/s55_seed.py machinesPc $C/C.seed.3mf
cp $C/C.seed.3mf $C/D.seed.3mf
BASE=NP5_Skin python -I Scripts/s55_seed.py elves $C/E.seed.3mf
d=$(mktemp -d); "/c/Program Files/Bambu Studio/bambu-studio.exe" --slice 1 --outputdir $d --export-3mf out.3mf "STL/Size55/Machines/NPMixUp55 Machines for globe insert 1 x8 X2D.3mf" >/dev/null 2>&1; cp $d/out.3mf $C/A.sliced.3mf; echo "A sliced"
r(){ echo "== $1"; GL="$3" python -I Scripts/s55_run.py $C/$1.seed.3mf $C/$1.final.3mf X2D 0.4 $2 --override "$4" 2>&1 | grep -v "WARN THIN" | grep -E "READY|PASS|FAIL|slice|h[0-9][0-9] |sliced"; }
r B 185,180 "$GLV" "$O8" &
r C 185,180 "{}" "$O8"; wait
r D 185,180 "$GLV" "$O8" &
r E 170,193 "$GLV" "$O14"; wait
echo ALLDONE
