#!/bin/sh
# Machine geometry rebuild (project folder, Git Bash): cut + depth map -> trim -> outlines -> both backings -> Blender. Colours must be redone after this (machine_recolor.sh).
set -e
python -I Scripts/bx.py Scripts/elf_shift.py
python -I Scripts/bx.py Scripts/machine_cut.py
python -I Scripts/machine_outline.py trim
python -I Scripts/bx.py Scripts/machine_trim.py
python -I Scripts/machine_outline.py final
for w in boy girl; do CLOSE_IN=75,140,112,185,6 ELF_FILL=0 ELF_SIL=${w}_machine_sil.wkt ELF_FOOT=${w}_machine_foot.wkt BACKING_OUT=${w}_machine_backing.json python -I Scripts/backing.py; done
python -I Scripts/bx.py Scripts/machine_build_backing.py
