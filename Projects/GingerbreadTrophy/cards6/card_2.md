CARD 2 - PLAN the 6 files (read-only, writes nothing). Prev: card 1. Next: card 3.

RUN these 6, one at a time (W = G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize, S = G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed):
python -I "W\optimize.py" plan "S\GB Girl Bodies x11.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "W\optimize.py" plan "S\GB Girl Dress x11.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "W\optimize.py" plan "S\GB Girl Hem x11.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "W\optimize.py" plan "S\GB Girl Black x11.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "W\optimize.py" plan "S\GB Girl Red x11.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "W\optimize.py" plan "S\GB Girl White x11.3mf" --printer P1S --nozzle 0.4 --use decorative
(write W and S out in full in each command)

CHECK: each plan printed a QUESTIONS block and a NEXT line. In FIXLOG one entry per file: "<file> QUESTIONS: <pasted> | NEXT: <pasted>".

STOP. Ask the user ALL questions in ONE numbered message (WORKFLOW.md step 2). Suggested answers (user decides):
Bodies, Dress, Hem, White = supports ON (all objects); Black, Red = supports OFF (flat backs); White also support_top_z_distance 0.275 (as boy White).
Wait for the answers. Write them into FIXLOG as "answers: ...".
