#!/bin/bash
cd /tmp/ghar/w
cat $1 | xargs -P $2 -L 1 bash -c 'OMP_NUM_THREADS=1 nice -n 10 ../tools/bl/bin/python act.py $0 $1 $2 2>&1 | grep --line-buffered -E "Error|line |ready| s$" | grep --line-buffered -v CUEW'
echo ALLDONE $1
