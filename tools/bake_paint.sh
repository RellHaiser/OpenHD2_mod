# bake_paint.sh JOB FOLDER GUN.py TAG : bakes one gun, then paints both halves side by side
W=$2/work; ${PYTHON:-python} -B tools/bake_all.py $1 2>&1 | tail -n 3; for h in fpv world; do (${PYTHON:-python} -B tools/paint.py $2/$3 $W/$4_${h}_maps.npz $W/$4_$h.bmp > $W/paint_$h.log 2>&1) & done; wait; tail -n 1 $W/paint_fpv.log; tail -n 1 $W/paint_world.log
