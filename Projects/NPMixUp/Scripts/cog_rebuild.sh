#!/bin/sh
# Cog + both backings (project folder, Git Bash). Knobs = "cog" in Scripts/placement.json. Elves + machine not touched. Then bx Scripts/save_blend.py. Shows the boy afterwards.
set -e
python -I Scripts/cog_outline.py trim
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python-exit-code 1 -P Scripts/cog_build.py | grep -v INFO
python -I Scripts/cog_outline.py final
python -I Scripts/bx.py Scripts/cog_place.py
python -I Scripts/machine_outline.py final
for w in boy girl; do CLOSE_IN=75,140,112,185,6 ELF_FILL=0 ELF_SIL=${w}_machine_sil.wkt ELF_FOOT=${w}_machine_foot.wkt BACKING_OUT=${w}_machine_backing.json python -I Scripts/backing.py; done
python -I Scripts/bx.py Scripts/machine_build_backing.py
