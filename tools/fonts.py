"""Builds a small fonts.css with the card's fonts inside it, trimmed to the letters used.

  pip install fonttools brotli uharfbuzz
  python3 fonts.py            -> ../assets/fonts.css

If you change the Hindi or Sanskrit words on a card, add them to HINDI below and run this again.
All fonts are open (SIL Open Font License) and come from Google Fonts."""
import base64, re, subprocess, sys, tempfile, os
import uharfbuzz as hb
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
LATIN = 'U+0020-007E,U+00A0,U+00B7,U+00D7,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2026'
HINDI = ['शुभ विवाह', '॥ श्री गणेशाय नमः ॥', 'मङ्गलं भगवान् विष्णुः', 'मङ्गलं गरुडध्वजः।', 'मङ्गलं पुण्डरीकाक्षः', 'मङ्गलाय तनो हरिः॥']
# family, Google Fonts query, script, weight range, style
FONTS = [('Bodoni Moda', 'Bodoni+Moda:opsz,wght@6..96,400..500', 'latin', '400 500', 'normal'),
         ('EB Garamond', 'EB+Garamond:wght@400..500', 'latin', '400 500', 'normal'),
         ('EB Garamond', 'EB+Garamond:ital,wght@1,400..500', 'latin', '400 500', 'italic'),
         ('Pinyon Script', 'Pinyon+Script', 'latin', '400', 'normal'),
         ('Tiro Devanagari Hindi', 'Tiro+Devanagari+Hindi', 'devanagari', '400', 'normal')]

def get(url, ua=UA):
    return subprocess.run(['curl', '-sf', '-A', ua, url], capture_output=True, check=True).stdout

def shape(path, words, seen=None):
    """glyph names of each word; with seen, also every glyph met on the way there"""
    face = hb.Face(hb.Blob.from_file_path(path)); font = hb.Font(face); out = []
    for w in words:
        buf = hb.Buffer(); buf.add_str(w); buf.guess_segment_properties()
        if seen is not None:
            def note(msg): seen.update(i.codepoint for i in buf.glyph_infos); return True
            buf.set_message_func(note)
        hb.shape(font, buf); out.append([(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)])
        if seen is not None: seen.update(i.codepoint for i in buf.glyph_infos)
    return out

def build(fonts, hindi, target):
    css, tmp = '/* The card\'s own fonts, trimmed to the letters it uses and built in, so they show on every phone.\n   Made by tools/fonts.py. All are open fonts (SIL Open Font License). */\n', tempfile.mkdtemp()
    for n, (fam, q, script, weight, style) in enumerate(fonts):
        sheet = get(f'https://fonts.googleapis.com/css2?family={q}&display=swap').decode()
        raw, small = f'{tmp}/{n}.woff2', f'{tmp}/{n}s.woff2'
        open(raw, 'wb').write(get(re.search(r'/\*\s*%s\s*\*/.*?url\((https://[^)]+)\)' % script, sheet, re.S)[1]))
        args = ['pyftsubset', raw, '--flavor=woff2', f'--output-file={small}', '--desubroutinize']
        if script == 'latin': args += [f'--unicodes={LATIN}', '--layout-features=kern,liga,ccmp,mark,mkmk,locl']
        else:
            plain, seen = f'{tmp}/{n}.ttf', set()
            subprocess.run(['fonttools', 'ttLib.woff2', 'decompress', raw, '-o', plain], check=True, capture_output=True)
            before = shape(plain, hindi, seen)
            seen = {g for g in seen if g < hb.Face(hb.Blob.from_file_path(plain)).glyph_count}
            args += ['--text=' + ''.join(hindi) + ' ', '--gids=' + ','.join(map(str, sorted(seen))), '--layout-features=*', '--no-layout-closure', '--retain-gids']
        subprocess.run(args, check=True)
        if script != 'latin':
            check = f'{tmp}/{n}c.ttf'; subprocess.run(['fonttools', 'ttLib.woff2', 'decompress', small, '-o', check], check=True, capture_output=True)
            assert shape(check, hindi) == before, 'the trimmed Hindi font shapes a word differently'
        print(f'{fam} {style}: {os.path.getsize(raw)} -> {os.path.getsize(small)}')
        css += f'@font-face{{font-family:"{fam}";font-weight:{weight};font-style:{style};font-display:block;src:url(data:font/woff2;base64,{base64.b64encode(open(small, "rb").read()).decode()}) format("woff2")}}\n'
    open(target, 'w').write(css); print(target, len(css))

if __name__ == '__main__':
    build(FONTS, HINDI, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/fonts.css'))
