#!/bin/sh
# Elf Boy geometry rebuild (project folder, Git Bash): cut -> outline -> backing -> Blender. Colours must be redone after this.
set -e
python -I Scripts/bx.py Scripts/boy_elf_cut.py
python -I Scripts/boy_elf_outline.py
ELF_FILL=0 ELF_SIL=boy_elf_sil.wkt ELF_FOOT=boy_elf_foot.wkt BACKING_OUT=boy_backing.json python -I Scripts/backing.py
python -I Scripts/bx.py Scripts/boy_build_backing.py
