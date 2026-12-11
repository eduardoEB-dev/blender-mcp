#!/bin/sh
# deep ribbon: sh Scripts/ribbon_deep.sh NAME TOP SIDE BOT   (mm above the navy) -> Work/ribbon_deep_NAME.npz
set -e; cd "$(dirname "$0")/.."
python -I Scripts/ribbon_deep_2d.py "$@"
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P Scripts/ribbon_deep_build.py -- "$1" 2>&1 | grep -vE "^Info|^Blender|^$"
