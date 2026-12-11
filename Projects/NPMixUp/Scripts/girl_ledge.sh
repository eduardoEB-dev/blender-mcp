#!/bin/sh
# Girl elf: sticker ledge off + her backing (project folder, Git Bash). Undo = sh Scripts/girl_ledge_revert.sh
set -e
python -I Scripts/girl_ledge_field.py
python -I Scripts/bx.py Scripts/girl_ledge_apply.py
python -I Scripts/bx.py Scripts/elf_shift.py
python -I Scripts/tripo_elf_outline.py
python -I Scripts/machine_outline.py final
CLOSE_IN=75,140,112,185,6 ELF_FILL=0 ELF_SIL=girl_machine_sil.wkt ELF_FOOT=girl_machine_foot.wkt BACKING_OUT=girl_machine_backing.json python -I Scripts/backing.py
python -I Scripts/bx.py Scripts/girl_ledge_backing.py
