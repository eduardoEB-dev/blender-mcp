P=/g/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/print_v3; PY="/g/Blender/blender-mcp/Projects/Workflows/Seam Cut/.venv/Scripts/python.exe"; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
bash go.sh "G:/Blender/blender-mcp/Projects/SnoopyCandle/Blender/Previews/ChubbyBeagleCandle_V3_PREVIEW_hat_back_cut.blend" | grep -vE 'strip|union'
cd sw; sed -i 's/MAXD=.025/MAXD=.1/' r1.py; rm -f red/*.npz
"$BL" -b "G:/Blender/blender-mcp/Projects/SnoopyCandle/Blender/Previews/ChubbyBeagleCandle_V3_PREVIEW_hat_back_cut.blend" --python r1.py 2>&1 | grep -E "^\[ (Hat|Cuff) \{|Error"
"$PY" $P/2_clean.py | cut -c1-120; "$PY" b4.py "$(cygpath -w $PWD/out/stl)" "$(cygpath -w $PWD/out)" | grep -E 'Hat |Hat_Band|BUILT' | cut -c1-140
for p in X2D P1S; do bash $P/5_slice.sh $p 6 8; for n in 6 8; do "$PY" $P/6_check.py $p $n; done; done
