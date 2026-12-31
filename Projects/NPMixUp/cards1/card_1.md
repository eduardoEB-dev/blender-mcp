CARD 1 - HATS, green + red. Prev: none. Next: card 2.

RUN one at a time:
$env:BASE="NP5_Green"
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_seed.py" split_hats "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_hats.seed.3mf"
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_run.py" "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_hats.seed.3mf" "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\NPMixUp55 Split Hats x14 X2D.3mf" X2D 0.4 181,181

CHECK: the output has "RESULT: PASS" and a "READY" line, and the file exists. Paste into FIXLOG: the "slots" line, the RESULT line, the line with hours + grams, the READY line.
"NOT READY" or "NO FILE" = FAIL: paste the FAIL lines, STOP.
