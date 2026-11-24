# usage: pipe.sh "<common params>" ; env S, W
set -e
B="$1"
python $S/run.py $S/fresh.py | tail -1
python $S/run.py $S/cut.py "$B;AX=(0,-0.913,0.407);XLO=0;XHI=999"
python $S/run.py $S/rim.py "$B;AX=(0,-0.913,0.407);XLO=0;XHI=999;OUTNPZ=r'$W\p1.npz'" | grep -E "inliers|excluded|nonmanifold|lattice|NOT"
if [ -n "$BRIDGE" ]; then
python $S/run.py $S/cut.py "$B;AX=(-0.5,-0.78,0.35);XLO=458;XHI=463"
python $S/run.py $S/rim.py "$B;AX=(-0.5,-0.78,0.35);XLO=458;XHI=463;GROW=1;OUTNPZ=r'$W\p2.npz'" | grep -E "excluded|nonmanifold|lattice|NOT"
python $S/run.py $S/cut.py "$B;AX=(0.5,-0.78,0.35);XLO=463;XHI=468"
python $S/run.py $S/rim.py "$B;AX=(0.5,-0.78,0.35);XLO=463;XHI=468;GROW=1;OUTNPZ=r'$W\p3.npz'" | grep -E "excluded|nonmanifold|lattice|NOT"
fi
