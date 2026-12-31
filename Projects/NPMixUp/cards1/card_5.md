CARD 5 - MOUTHS, black + red, 0.2 nozzle. Prev: card 4. Next: none.

RUN one at a time:
$env:BASE="NP5_Black"
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_seed.py" split_mouths "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_mouths.seed.3mf"
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_run.py" "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_mouths.seed.3mf" "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\NPMixUp55 Split Mouths x14 A1mini 0.2 nozzle.3mf" A1mini 0.2 105,105

CHECK: the output has "RESULT: PASS" and a "READY" line, and the file exists. Paste into FIXLOG: the "slots" line, the RESULT line, the line with hours + grams, the READY line.
"NOT READY" or "NO FILE" = FAIL: paste the FAIL lines, STOP.

STOP. All cards done: copy FIXLOG.md lines to the user.
