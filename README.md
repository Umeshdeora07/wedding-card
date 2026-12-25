# Umesh weds Taniya

Animated wedding invitation. Open `index.html`.

- **Change dates, times, places or the WhatsApp number:** the `EDIT HERE` block in the script of `index.html`.
- **Date on the front:** it follows the function marked `main:1` (the Barat).
- **Use your own song:** replace `assets/music.mp3` with a file of the same name.
- **Greet a guest by name:** add `#Sharma-Family` to the end of the link and the card opens with "Dear Sharma Family,".
- **Artwork:** `node tools/render.js` redraws it from `tools/art.html`. **Music:** `python3 tools/music.py /tmp/music.wav` (needs numpy, scipy, ffmpeg). Both are original to this card.
- **Letters:** the fonts are built into `assets/fonts.css`. If you change the Hindi or Sanskrit words, add them to `tools/fonts.py` and run it again.
