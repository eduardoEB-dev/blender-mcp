#!/bin/sh
# Machine colours (project folder, Git Bash), after machine_rebuild.sh. Re-dump needs the texture UVs (slot change does not matter, but MI = cut walls is lost after apply -> run rebuild first).
set -e
python -I Scripts/bx.py Scripts/machine_color_dump.py
python -I Scripts/machine_color_front.py
python -I Scripts/machine_color_labels.py
python -I Scripts/bx.py Scripts/machine_color_apply.py
