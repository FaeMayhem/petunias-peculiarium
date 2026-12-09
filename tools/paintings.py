# Frames the public-domain paintings Marie downloaded (Wikimedia Commons, 9 Dec 2026) for the walk-in study.
# Sources live outside the repo; run: python3 tools/paintings.py SRC_DIR
# Output: assets/house/paintings/<id>.png at 2x design px (house.js places them).
import os, sys
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'house', 'paintings'); os.makedirs(OUT, exist_ok=True)
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads'
# id: (source file, width in design px incl. frame, frame style)
P = {
  'nightmare':   ('53b553d8-image.jpg', 210, 'gilt'),
  'isle':        ('0d6a57d3-image.jpg', 190, 'ebony'),
  'fiddle':      ('13550f43-image.jpg', 104, 'gilt'),
  'gravedigger': ('a9d97aa4-image.jpg', 104, 'ebony'),
  'rosine':      ('9a1b6ae1-image.jpg', 104, 'gilt'),
  'burial':      ('c8992950-image.jpg', 170, 'oak'),
  'flight':      ('ecab7fac-image.jpg', 104, 'ebony'),
  'sabbath':     ('05ec6879-image.jpg', 150, 'gilt'),
  'vesalius':    ('59aaf742-image.jpg', 104, 'oak'),
  'vangogh':     ('18d0851e-image.jpg', 110, 'ebony'),
}
STY = {'gilt': ((120, 88, 36), (204, 164, 82), (92, 64, 26)), 'ebony': ((14, 10, 10), (58, 46, 40), (26, 20, 18)), 'oak': ((60, 38, 20), (128, 88, 50), (48, 30, 16))}
for pid, (fn, wd, sty) in P.items():
    src = Image.open(os.path.join(SRC, fn)).convert('RGB')
    W = wd * 2; fr = max(8, W // 16)                       # frame thickness
    iw = W - 2 * fr; ih = round(iw * src.height / src.width); H = ih + 2 * fr
    pic = src.resize((iw, ih), Image.LANCZOS)
    # a little age: warm varnish and darker edges
    tint = Image.new('RGB', pic.size, (60, 40, 10)); pic = Image.blend(pic, tint, .08)
    vig = Image.new('L', pic.size, 0); ImageDraw.Draw(vig).rectangle((0, 0, iw, ih), outline=120, width=max(2, iw // 30)); vig = vig.filter(ImageFilter.GaussianBlur(iw // 25))
    pic = Image.composite(Image.new('RGB', pic.size, (0, 0, 0)), pic, vig)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    dk, mid, lin = STY[sty]
    d.rectangle((0, 0, W - 1, H - 1), fill=dk + (255,))
    d.rectangle((2, 2, W - 3, H - 3), fill=mid + (255,))
    d.rectangle((fr // 2, fr // 2, W - 1 - fr // 2, H - 1 - fr // 2), fill=dk + (255,))
    d.rectangle((fr - 3, fr - 3, W - fr + 2, H - fr + 2), fill=lin + (255,))
    # bevel light on the top/left edges
    d.line((2, 2, W - 3, 2), fill=tuple(min(255, c + 50) for c in mid) + (255,), width=2); d.line((2, 2, 2, H - 3), fill=tuple(min(255, c + 30) for c in mid) + (255,), width=2)
    out.paste(pic, (fr, fr))
    out.save(os.path.join(OUT, pid + '.png'), optimize=True)
    print(pid, out.size, 'design', (wd, round(H / 2)))
