CARD 4 - GOLD bells + buttons (gold + black). Prev: card 3. Next: card 5.

RUN one at a time:
$env:BASE="NP5_Gold"
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_seed.py" split_gold "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_gold.seed.3mf"
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_run.py" "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_gold.seed.3mf" "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\NPMixUp55 Split Gold x14 A1mini.3mf" A1mini 0.4 105,105

CHECK: the output has "RESULT: PASS" and a "READY" line, and the file exists. Paste into FIXLOG: the "slots" line, the RESULT line, the line with hours + grams, the READY line.
"NOT READY" or "NO FILE" = FAIL: paste the FAIL lines, STOP.
