#!/bin/bash
# mux.sh picture.mp4 sound.wav film.mp4 "title" [sound rate] : puts the sound to the pictures
cd /tmp/ghar
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -c:a aac -aac_coder fast -ar 44100 -b:a ${5:-160k} -shortest -movflags +faststart -metadata title="$4" "$3" && ls -la "$3"
