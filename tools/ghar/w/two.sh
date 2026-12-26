#!/bin/bash
# close pictures of two people side by side: two.sh out who1:angle:pose who2:angle:pose
cd /tmp/ghar/w; o=$1; shift; i=0
for q in "$@"; do IFS=: read a b c z <<< "$q"; (OMP_NUM_THREADS=2 ../tools/bl/bin/python bust.py $a tw_$i.png ${SPP:-10} $b $c ${z:-.62} 480 560 2>&1 | grep -E "Error|line [0-9]" ) & i=$((i+1)); done; wait
python3 - $o $i <<'P'
from PIL import Image;import sys,os
n=int(sys.argv[2]);W=Image.new('RGB',(480*n,560))
for i in range(n):
    if os.path.exists(f'tw_{i}.png'):W.paste(Image.open(f'tw_{i}.png').convert('RGB'),(i*480,0))
W.save(sys.argv[1])
P
