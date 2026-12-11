# Task: NPMixUp name plates -> 0.2 nozzle (A1 mini + X2D)

Not Blender work. Don't open Blender. Run the commands below in PowerShell, in order, exactly as written. Don't edit any script or 3mf by hand. Don't touch the 0.4 files.
Answers already given by the user: DECORATIVE, 0.2 nozzle, iron all plates, gold (slot 2) = Bambu PLA Silk, bed = Textured PEI. Don't ask them again. The "10.0 mm apart" WARN on A1 mini is accepted: no `--space`.
If a gate fails: STOP, paste the FAIL / ERROR line word for word. No workaround, no temp copies, no retry with other flags.

## 1. Set the paths (same PowerShell window for everything; new window = run this again)
```powershell
$W  = "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize"
$NP = "G:\Blender\blender-mcp\Projects\NPMixUp\STL\NamePlates"
$FIN = "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\nameplate_finish.py"
$OV = (1000..1014 | ForEach-Object { "${_}:ironing_type=top" }) -join ";"
$A = "$NP\StepRuns\Opt_NPMixUp_NamePlates_Navy_A1_mini_0_2_v1"
$X = "$NP\StepRuns\Opt_NPMixUp_NamePlates_Navy_X2D_0_2_v1"
```

## 2. Make the 0.2 source copies
```powershell
Copy-Item "$NP\NPMixUp NamePlates Navy A1 mini 0.4.3mf" "$NP\NPMixUp NamePlates Navy A1 mini 0.2.3mf"
Copy-Item "$NP\NPMixUp NamePlates Navy X2D 0.4.3mf" "$NP\NPMixUp NamePlates Navy X2D 0.2.3mf"
```

## 3. A1 mini
```powershell
python -I "$W\step.py" init "$NP\NPMixUp NamePlates Navy A1 mini 0.2.3mf" --design "NPMixUp NamePlates Navy A1 mini 0.2" --printers A1mini --args="--nozzle 0.2"
python -I "$W\step.py" var $A use decorative
python -I "$W\step.py" var $A override $OV
python -I "$W\step.py" run $A
python -I "$W\step.py" run $A
```
The first `run` = plan, the second `run` = optimize + check.
GATE: first run `PLAN OK`, target says `A1 mini 0.2 nozzle`. Second run `ALL PRINTERS PASS`.

## 4. X2D
```powershell
python -I "$W\step.py" init "$NP\NPMixUp NamePlates Navy X2D 0.2.3mf" --design "NPMixUp NamePlates Navy X2D 0.2" --printers X2D --args="--nozzle 0.2"
python -I "$W\step.py" var $X use decorative
python -I "$W\step.py" var $X override $OV
python -I "$W\step.py" run $X
python -I "$W\step.py" run $X
```
GATE: same, target says `X2D 0.2 nozzle`.

## 5. Finish: silk gold, Textured PEI, 210 C (the step runner does NOT do this, never skip it)
```powershell
python -I $FIN "$NP\NPMixUp NamePlates Navy A1 mini 0.2_a1mini_optimized.3mf" "$NP\Work\finish_02_a1mini.json" "@BBL A1M 0.2 nozzle"
python -I "$W\apply_3mf.py" "$NP\Work\finish_02_a1mini.json" "$NP\NPMixUp NamePlates Navy A1 mini 0.2 PRINT.3mf"
python -I "$W\check_3mf.py" "$NP\NPMixUp NamePlates Navy A1 mini 0.2 PRINT.3mf"

python -I $FIN "$NP\NPMixUp NamePlates Navy X2D 0.2_x2d_optimized.3mf" "$NP\Work\finish_02_x2d.json" "@BBL X2D 0.2 nozzle"
python -I "$W\apply_3mf.py" "$NP\Work\finish_02_x2d.json" "$NP\NPMixUp NamePlates Navy X2D 0.2 PRINT.3mf"
python -I "$W\check_3mf.py" "$NP\NPMixUp NamePlates Navy X2D 0.2 PRINT.3mf"
```
`SKIP length ...` and `sanity: ... differing keys` lines are normal.
GATE, both printers:
- apply: `settings: all applied` and `geometry/paint/thumbnails unchanged: True`
- check: `RESULT: PASS`, `0.2 nozzle`, `bed Textured PEI Plate`, `filaments 3`, layer column = 0.12 on all 15 plates

## 6. Close the two step runs
```powershell
python -I "$W\step.py" done $A --note "report sent"
python -I "$W\step.py" done $A --note "NPMixUp name plates 0.2 A1mini, decorative, ironing, silk gold, PEI, PASS"
python -I "$W\step.py" done $X --note "report sent"
python -I "$W\step.py" done $X --note "NPMixUp name plates 0.2 X2D, decorative, ironing, silk gold, PEI, PASS"
```

## 7. Report
Only: the two ` PRINT.3mf` paths, the `printer:` + `RESULT:` line of each from step 5, WARN lines, one run_log row per printer (don't edit the workflow folder). Remind the user: print the ` PRINT.3mf` files, not the `_optimized` ones.
