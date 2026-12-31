CARD 3 - FACES, beige + white + black, 0.2 nozzle. Prev: card 2. Next: card 4.
The old FAIL in FIXLOG (art faces 319/327) is answered: false alarm. Do this card from the first command. The 2nd FAIL (no faces_auto.3mf) is fixed too: ARTUP was lost between commands.

RUN one at a time. Copy each line WHOLE, from its first character ($env: must be in the same command as python, or it is lost):
$env:BASE="NP5_Skin"; python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_seed.py" split_faces "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_faces.seed.3mf"
$env:ARTUP="1"; python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_run.py" "G:\Blender\blender-mcp\Projects\NPMixUp\Work\s55_split_faces.seed.3mf" "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\Work\faces_auto.3mf" X2D 0.2 181,181
python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_nozzle_split.py" "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\Work\faces_auto.3mf" "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Split\NPMixUp55 Split Faces x14 X2D 0.2 nozzle.3mf" 1,2 0
(last command: must print main = #F1BB8C + #F5F5F5 and aux = #101010. Anything else = FAIL, STOP.)

CHECK: the output has "RESULT: PASS (ARTUP: 14 false" and a "READY" line, the last command printed "wrote", and the final file exists. An earlier "RESULT: FAIL (14 FAIL" line with only "art faces" FAILs is expected: do NOT rotate, do NOT run seam_orient.py. Paste into FIXLOG: the "slots" line, the "RESULT: PASS (ARTUP" line, the line with hours + grams, the READY line, the "main" and "aux" lines, the "wrote" line.
"NOT READY" or "NO FILE" = FAIL: paste the FAIL lines, STOP.
