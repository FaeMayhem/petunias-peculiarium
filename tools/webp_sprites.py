"""Serve the heaviest study and front-page sprites as WebP (25 Dec 2026).

A phone walking into the study was downloading about 5 MB of PNG sprites. This converts the big ones to WebP (with their
transparency) beside the PNG, and points the site at the .webp wherever the file is named in full in assets/*.js, assets/*.css
or a page. The PNG stays as the source: after re-rendering one of these sprites, RUN THIS AGAIN or the site keeps the old WebP.

    python3 tools/webp_sprites.py            # convert, rewrite references, print the saving
"""
import os, re, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = '''backdrop hearthrug portrait-mortimer armchair gtable seascape-ship crate nightmare stool isle heart-jar sidetable vesalius
gravedigger burial jar-medallion jar-medallion-blink jar-medallion-empty vangogh flight footstool fiddle org-kidney rosine jar-l-front jar-l-back
sabbath tv'''.split()
SCENE = ['backdrop', 'backdrop-weekend', 'stool', 'org-kidney', 'jar-l-back', 'jar-l-front', 'tv']      # named through img() in assets/scene.js: keep its WEBP list in step with this
DIRS = ['assets/scene', 'assets/house', 'assets/img', 'assets/rooms', 'images']

def main():
    files = {}
    for d in DIRS:
        for n in NAMES:
            p = os.path.join(ROOT, d, n + '.png')
            if os.path.exists(p): files[os.path.join(d, n + '.png')] = p
    texts = [f for f in glob.glob(os.path.join(ROOT, 'assets', '*.js')) + glob.glob(os.path.join(ROOT, 'assets', '*.css')) + glob.glob(os.path.join(ROOT, '*.html'))]
    src = {f: open(f, encoding='utf-8').read() for f in texts}
    before = after = 0
    for rel, p in sorted(files.items()):
        base = os.path.basename(rel)                                   # e.g. armchair.png
        tail = '/'.join(rel.split('/')[-2:])                           # e.g. scene/armchair.png
        used = [f for f, t in src.items() if re.search(r'(?<![\w-])' + re.escape(tail) + r'(?![\w])', t)]
        if not used: print('  not named in full anywhere, left as PNG:', rel); continue
        im = Image.open(p); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        w = p[:-4] + '.webp'; im.save(w, 'WEBP', quality=88, method=6, alpha_quality=95)
        if os.path.getsize(w) > .8 * os.path.getsize(p): os.remove(w); print('  no real saving, left as PNG:', rel); continue
        before += os.path.getsize(p); after += os.path.getsize(w)
        for f in used: src[f] = re.sub(r'(?<![\w-])' + re.escape(tail) + r'(?![\w])', tail[:-4] + '.webp', src[f])
    for f, t in src.items():
        if t != open(f, encoding='utf-8').read(): open(f, 'w', encoding='utf-8').write(t); print('  rewrote', os.path.relpath(f, ROOT))
    for n in SCENE:
        p = os.path.join(ROOT, 'assets/scene', n + '.png'); im = Image.open(p); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        im.save(p[:-4] + '.webp', 'WEBP', quality=88, method=6, alpha_quality=95); before += os.path.getsize(p); after += os.path.getsize(p[:-4] + '.webp')
    print('PNG %d KB -> WebP %d KB' % (before // 1024, after // 1024))

if __name__ == '__main__': main()
