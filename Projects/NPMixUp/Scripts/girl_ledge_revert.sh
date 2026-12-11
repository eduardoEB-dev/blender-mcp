#!/bin/sh
# Girl elf WITH sticker ledge back (project folder, Git Bash), then save with bx.py Scripts/save_blend.py. If the cog is already in the backing: rebuild the girl backing afterwards.
set -e
python -I Scripts/bx.py Scripts/girl_ledge_revert.py
cp -p Blender/Backup_2026-12-10_girl-ledge/Work/tripo_elf_* Blender/Backup_2026-12-10_girl-ledge/Work/girl_machine_* Work/
