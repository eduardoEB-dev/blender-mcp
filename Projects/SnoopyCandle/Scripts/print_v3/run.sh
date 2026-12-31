# rebuild STL + 3MF from V3 (read only). cwd = empty work folder; about 25 min with slicing
PY="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; S=/g/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/print_v3; mkdir -p red ok mask
"$BL" -b "G:/Blender/blender-mcp/Projects/SnoopyCandle/Blender/ChubbyBeagleCandle_V3.blend" --python $S/1_reduce.py; "$PY" $S/2_clean.py; "$BL" -b --python $S/3_fuzzy.py -- "$(cygpath -m $PWD/mask)"; "$BL" -b --python $S/3b_seam.py   # 3b: hat seams under the brim / in the joints
"$PY" $S/4_build.py "$(cygpath -w $PWD/out/stl)" "$(cygpath -w $PWD/out)"; "$PY" $S/4b_stl_clean.py "$(cygpath -w $PWD/out/stl)"
for p in X2D P1S; do bash $S/5_slice.sh $p; for n in 1 2 3 4 5 6 7 8 9; do "$PY" $S/6_check.py $p $n; done; done
