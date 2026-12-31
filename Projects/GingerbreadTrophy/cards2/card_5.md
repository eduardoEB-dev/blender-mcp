CARD 5 - PLAN the 4 files for P1S, 0.4 nozzle (read-only), ask the user ONE message. Prev: card 4 (4 seed files). Next: card 6.

W = G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize   (follow its WORKFLOW.md rules; never edit anything in W)
S = G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed

RUN these 4 (one at a time), keep each output's QUESTIONS + NEXT line:
python -I "W\optimize.py" plan "S\GB Boy Bodies x7.3mf" --printer P1S --nozzle 0.4
python -I "W\optimize.py" plan "S\GB Boy Black x7.3mf" --printer P1S --nozzle 0.4
python -I "W\optimize.py" plan "S\GB Boy Red x7.3mf" --printer P1S --nozzle 0.4
python -I "W\optimize.py" plan "S\GB Boy White x7.3mf" --printer P1S --nozzle 0.4
(write W and S out in full in each command)

Then send the user ONE message: all questions of all 4 files, numbered, short, each with Claude's suggestion:
- Use: DECORATIVE for all 4 (trophy figure + glued pieces).
- Supports: Bodies ON (arms + head overhang, as the plan set). White ON (icing shells stand on their thin cut ends, no flat face). Black OFF, Red OFF (flat back on the bed).
- Spacing WARN (if any): add that plate to --space (standing yes, don't ask).
In FIXLOG paste the 4 "output will be:" lines.

STOP. Wait for the user's answers. Card 6 runs them.
