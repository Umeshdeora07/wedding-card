#!/bin/bash
# renderall.sh folder workers [pieces]
cd /tmp/ghar/w; mkdir -p $1; rm -f $1/*.lock $1/_*
for w in $(seq 0 $(($2-1))); do (OMP_NUM_THREADS=1 ../tools/bl/bin/python render.py $1 $w $2 $3 2>&1 | grep --line-buffered -v CUEW) & sleep .4; done; wait; echo ALLDONE
