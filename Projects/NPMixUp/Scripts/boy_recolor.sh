#!/bin/sh
# Elf Boy colours (project folder, Git Bash), after boy_rebuild.sh: dump -> front raster -> labels -> apply -> renders.
set -e
python -I Scripts/bx.py Scripts/boy_color_dump.py
python -I Scripts/boy_color_front.py
python -I Scripts/boy_color_labels.py
python -I Scripts/bx.py Scripts/boy_color_apply.py
python -I Scripts/bx.py Scripts/boy_render_colors.py
python Scripts/boy_sheet_colors.py
