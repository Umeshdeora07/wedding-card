#!/bin/bash
# waits for all 35 pieces, then makes the six files: small ones for WhatsApp first, then the large ones
cd /tmp/ghar; S=$PWD/film/seg
while [ $(ls film/seg/en_??.mkv film/seg/hi_??.mkv 2>/dev/null | wc -l) -lt 70 ]; do sleep 2; done; sleep 1
for Z in small hd; do
  x=$([ $Z = small ] && echo "" || echo "-HD"); r=$([ $Z = small ] && echo 160k || echo 224k)
  ./join.sh $S en $Z out/en-$Z.mp4 & ./join.sh $S hi $Z out/hi-$Z.mp4 & wait
  ./mux.sh out/en-$Z.mp4 music/m2.wav out/Umesh-weds-Taniya-1-English$x.mp4 "Umesh weds Taniya (English)" $r
  ./mux.sh out/hi-$Z.mp4 music/m2.wav out/Umesh-weds-Taniya-2-Hindi$x.mp4 "Umesh weds Taniya (Hindi)" $r
  ./mux.sh out/hi-$Z.mp4 music/v2.wav out/Umesh-weds-Taniya-3-Hindi-Voice$x.mp4 "Umesh weds Taniya (Hindi, voice)" $r
  echo "$Z DONE"
done
