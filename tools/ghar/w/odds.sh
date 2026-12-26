#!/bin/bash
# odds.sh limit name... : when every second picture of an act is there, draws the in-between ones where things move fast
cd /tmp/ghar/w; lim=$1; shift
for n in "$@"; do
  while :; do k=$(ls ../film/acts/$n 2>/dev/null | grep -c exr); q=$(pgrep -fc "[a]ct.py $n 0 2"); [ "$k" -ge ${MIN:-18} ] && [ "$q" = 0 ] && break; sleep 4; done
  L=$(OMP_NUM_THREADS=1 ../tools/bl/bin/python need.py $n 2>/dev/null | python3 -c "
import sys,ast;l=sys.stdin.read().strip().split('\n')[-1];R=ast.literal_eval(l[l.index('['):]);print(','.join(str(r[0]) for r in R if r[1]>$lim))")
  echo "$n needs $L"; while [ "$(free -m | awk 'NR==2{print $7}')" -lt ${MEM:-2600} ]; do sleep 3; done; [ -z "$L" ] || OMP_NUM_THREADS=1 nice -n 10 ../tools/bl/bin/python act.py $n 0 1 .92 7 $L 2>&1 | grep --line-buffered -E "Error|line [0-9]| s$" | grep --line-buffered -v CUEW
  echo "$n READY"
done
echo ODDSDONE
