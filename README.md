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
