# c5/go.sh tag : build from u2 (step10b), dump, renders
W=$(cygpath -m $PWD); B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
"$B" -b u2.blend --python c5/3_build.py -- $W/$1.blend 2>&1 | grep -E '^\[|Error|line [0-9]+' 
sed 's#n/{k}.npz#'$1'/{k}.npz#; s#makedirs("n"#makedirs("'$1'"#; s#,orig="ChubbyBeagle_FULL_ORIGINAL_Scaled"##' dump.py > dump_$1.py; "$B" -b $1.blend --python dump_$1.py 2>&1 | grep -E Error
bash cv.sh u2 $1 orig
