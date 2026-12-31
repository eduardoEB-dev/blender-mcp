# merged elf plates: sh Scripts/s55_merged_run.sh <faces|face1|hats|bodies> <final name> <nozzle> <main slots> <outdir for slice>   (after MERGE=1 s55_split_2d / _build, s55_split_plates, s55_seed)
P=G:/Blender/blender-mcp/Projects/NPMixUp; D=$P/STL/Size55/Split/Merged; export ARTUP=1
if [ "$3" = 0.2 ]; then export GL='{"mmu_segmented_region_max_width":"1.0","mmu_segmented_region_interlocking_depth":"0"}'; fi   # 0.2 only: colours 1 mm deep = no black under the skin
python -I $P/Scripts/s55_run.py $P/Work/s55_m_$1.seed.3mf $D/Work/$1_auto.3mf X2D $3 181,181 || exit 1
python -I $P/Scripts/s55_nozzle_split.py $D/Work/$1_auto.3mf "$D/$2.3mf" $4 0 || exit 1
mkdir -p $5; "/c/Program Files/Bambu Studio/bambu-studio.exe" --slice 1 --debug 1 --outputdir $5 --export-3mf out.3mf "$D/$2.3mf" >/dev/null 2>&1
echo "== FINAL $2"; python $P/Scripts/s55_rep.py $5 | cut -c1-400
