# Umesh weds Taniya

Animated wedding invitation. Open `index.html`.

- **Change dates, times, places or the WhatsApp number:** the `EDIT HERE` block in the script of `index.html`.
- **Date on the front:** it follows the function marked `main:1` (the Barat).
- **Use your own song:** replace `assets/music.mp3` with a file of the same name.
- **Greet a guest by name:** add `#Sharma-Family` to the end of the link and the card opens with "Dear Sharma Family,".
- **Artwork:** `node tools/render.js` redraws it from `tools/art.html`. **Music:** `python3 tools/music.py /tmp/music.wav` (needs numpy, scipy, ffmpeg). Both are original to this card.
- **Letters:** the fonts are built into `assets/fonts.css`. If you change the Hindi or Sanskrit words, add them to `tools/fonts.py` and run it again.

## The house card (`house/`)

A second invitation: a cartoon walk from the street, through the family's own gate and hall, past every function, to the lit house at night. It plays by itself with music; guests can also swipe, pause or open all dates.

- **Change dates, times, places or the WhatsApp number:** the `CHANGE DETAILS HERE` block in the script of `house/index.html`.
- **Greet a guest by name:** add `#Sharma-Family` to the end of the link, as on the first card.
- **Artwork:** drawn by code in `tools/house/*.js`. `cd tools/house && node render.js` redraws every picture and packs it into `house/assets`.
- **Music:** `python3 tools/house/score.py /tmp/story.wav` composes it again (needs numpy, scipy, ffmpeg). It follows the story second by second, so a different song needs the same scene times.
- **Video:** serve this folder, then `node tools/house/film.js http://localhost:8000/house/index.html 0 86 part.mp4` saves the pictures; add `house/assets/story.mp3` with ffmpeg.

## The mirror palace film (`tools/mahal/`)

A third invitation, for now only as an upright video of 90 seconds with music: one small lamp lights a palace of mirrors, the same mirrors fly from picture to picture, and two flames walk the seven circles and become one. The video files are not kept here; these are the sources that draw it.

- **Change words or dates:** the `DAYS` and `ROOMS` blocks at the top of `tools/mahal/story.js`.
- **Look at one moment:** serve this folder and open `tools/mahal/film.html?t=61` (61 = second).
- **Pictures:** `python3 tools/mahal/pictures.py` cuts the drawings into glass again and saves `mosaic.js` (needs numpy, scipy, shapely, fonttools, uharfbuzz).
- **Music:** `python3 tools/mahal/score.py song.wav` composes it (100 beats a minute, raga Yaman). Each round of the seven circles sounds one note of the scale, so scene lengths in `story.js` and `score.py` belong together.
- **Video:** `node tools/mahal/film.js http://localhost:8000/tools/mahal/film.html picture.mp4` draws every picture (about ten minutes, needs playwright and ffmpeg). Then join it with the music, a little shorter than 90 seconds so that it fits a WhatsApp Status: `ffmpeg -i picture.mp4 -i song.wav -t 89.8 -vf scale=720:-2 -c:v libx264 -b:v 1230k -c:a aac -aac_coder fast -b:a 160k -movflags +faststart film.mp4`.
