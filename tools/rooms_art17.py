# The library moves to the front (16 Dec 2026, Marie): the hall's double doors open into the library, and the séance parlor is
# beyond it, through a bookcase that swings. Repaints the door plates: hall-left says THE LIBRARY, séance parlor beyond;
# library-back's doors say THE HALL and the left bookcase gets a SÉANCE PARLOR plate; the parlor's single door becomes the
# astrology room's (not open yet). Works on copies (*-base.png). Run: python3 tools/rooms_art17.py
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms_art import *            # noqa
from rooms_art9 import shaded
from PIL import Image, ImageDraw, ImageFont
F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 15); F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 12)
def base(name):
    b = os.path.join(OUT, name + '-base.png')
    if not os.path.exists(b): shutil.copy(os.path.join(OUT, name + '.png'), b)
    return Image.open(b).convert('RGBA')
def plate(im, box, t1, t2=None):
    x0, y0, x1, y1 = box; shaded(im, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BRASS, vert=True, spec=.6, amb=.7); d = ImageDraw.Draw(im)
    d.rectangle(box, outline=BRASS_D + (A,), width=2); cx = (x0 + x1) / 2
    d.text((cx - d.textlength(t1, font=F1) / 2, y0 + 3), t1, font=F1, fill=(50, 30, 10, A))
    if t2: d.text((cx - d.textlength(t2, font=F2) / 2, y0 + 21), t2, font=F2, fill=(80, 30, 20, A))
im = base('hall-left'); plate(im, (282, 104, 542, 144), 'THE LIBRARY', 'and the séance parlor beyond'); save(im, 'hall-left')
im = base('library-back'); plate(im, (330, 112, 494, 140), 'THE HALL'); plate(im, (50, 2, 250, 40), 'SÉANCE PARLOR', 'through the bookcase'); save(im, 'library-back')
im = base('parlor-back'); plate(im, (330, 44, 520, 76), 'ASTROLOGY', 'not yet'); save(im, 'parlor-back')
