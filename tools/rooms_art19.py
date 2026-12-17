# Penelope's door on the landing said "P. P.", which reads as Petunia Pickman (16 Dec 2026, Marie): the plate now says PENELOPE.
# Works on a copy (land-left-base19.png). Run: python3 tools/rooms_art19.py && python3 tools/rooms_finish.py land
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 15)
b = os.path.join(OUT, 'land-left-base19.png')
if not os.path.exists(b): shutil.copy(os.path.join(OUT, 'land-left.png'), b)
im = Image.open(b).convert('RGBA')
x0, y0, x1, y1 = 166, 158, 290, 188
shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BRASS, vert=True, spec=.6, amb=.7); d = ImageDraw.Draw(im)
d.rectangle((x0, y0, x1, y1), outline=BRASS_D + (A,), width=2)
t = 'PENELOPE'; d.text(((x0 + x1) / 2 - d.textlength(t, font=F) / 2, y0 + 6), t, font=F, fill=(50, 30, 10, A))
save(im, 'land-left')
