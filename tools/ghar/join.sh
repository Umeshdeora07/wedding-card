#!/bin/bash
# join.sh pieces_folder lang size out.mp4 : joins the 35 picture pieces (no sound). size: hd (1080x1920) or small (720x1280, under 16 MB for WhatsApp)
# then: mux.sh picture.mp4 sound.wav film.mp4 title [sound rate]
set -e; cd /tmp/ghar; D=$1 L=$2 Z=$3 O=$4
for i in $(seq -f %02g 0 34); do echo "file '$D/${L}_$i.mkv'"; done > $O.txt
C="-pix_fmt yuv420p -c:v libx264 -profile:v high -bf 3 -refs 4 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
if [ "$Z" = hd ]; then V="$C -preset medium -b:v 5200k -maxrate 16000k -bufsize 24000k -g 90"; else V="-vf scale=720:1280:flags=lanczos $C -preset slow -b:v 1300k -maxrate 5000k -bufsize 7500k -g 120"; fi
nice -n 5 ffmpeg -v error -y -f concat -safe 0 -i $O.txt $V -pass 1 -passlogfile $O.p -an -f null /dev/null
nice -n 5 ffmpeg -v error -y -f concat -safe 0 -i $O.txt $V -pass 2 -passlogfile $O.p -an $O
rm -f $O.p*log* $O.txt; echo "$O ready"
