"""The music room in the realistic style (28 Dec 2026, segment 4 of the rebuild): the first room made from the written recipe, and the first
to use a picture room's own script (tools/room3d_music.py) as it stands, through roombake.adopt().

The room is 4.8 m square, off the hall's right (east) wall, so its door (behind you as you come in, -y) is on the room's west side, +y is east. No window.
Light, one bake each: `gas` (a gasolier over the rug, new: the pictures were lit by a soft light that wasn't there), `sconce` (a gas bracket each side of the
gramophone's wall), `candle` (the two candlesticks on the piano).

    python3 tools/music_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_music as M

W, D, Hh = 4.8, 4.8, 3.3
SOURCES = ('gas', 'sconce', 'candle')
DOOR = (0, .95, 2.2)
STANDS = {'door': ((0, -1.75, 1.5), (0, 2.4, 1.05), 54),                # just inside the door, facing the piano (the first stand)
          'piano': ((.35, .75, 1.5), (-.6, -2.4, 1.1), 60),              # by the piano, looking back at the door and the harp
          'wall': ((1.2, .2, 1.5), (-2.4, -.1, 1.45), 60)}               # by the gramophone, looking at the wall of instruments
TAPS = {'door': [-.6, .6, -D / 2 - .1, -D / 2 + .15, 0, 2.3], 'gasolier': [-.5, .5, -.5, .5, 2.25, 3.2]}
SOLID = {'round': [[0, 1.25, .36], [-1.7, 1.9, .3]],                      # the stool, the music stand
         'box': [[-1.0, 1.0, 1.35, 2.4], [1.7, 2.4, -.8, .4], [-2.2, -.85, -2.4, -1.45], [-2.4, -1.85, -1.4, 1.4]]}   # the piano, the record cabinet, the harp, under the instrument shelves
FINER = (('pic', 2.5), ('sheetm', 2.), ('score', 2.6), ('carpet', 1.2), ('ivory', 1.3), ('spruce', 1.4), ('cpaper', 1.5), ('terracotta', 2.), ('nickel', 1.3))
setup('music', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', extra={'name': 'The music room'})
WOOD = {'col': (.11, .055, .035), 'rough': .35, 'amt': .45, 'coat': .5}; TRIM = {'col': (.09, .045, .03), 'rough': .35, 'amt': .4, 'coat': .5}      # the hall's and the parlor's woodwork, so the rooms match


def carpet_png():
    """a bordered carpet in the paper's teal: a figured field, a claret band of stars, gold lines, drawn in code"""
    import numpy as np, cv2
    w, h = 1560, 1440; im = np.zeros((h, w, 3), np.uint8); im[:] = (70, 58, 20); A = cv2.LINE_AA
    for y in range(-1, h // 90 + 1):
        for x in range(-1, w // 120 + 1):
            c = (int((x + (y % 2) * .5) * 120 + 60), int(y * 90 + 45))
            for k in range(4): cv2.ellipse(im, (c[0] + int(16 * math.sin(k * 1.571)), c[1] - int(16 * math.cos(k * 1.571))), (7, 15), k * 90, 0, 360, (92, 80, 34), -1, A)
            cv2.circle(im, c, 5, (60, 110, 150), -1, A)
    for (i, t, c) in ((0, 34, (34, 26, 10)), (34, 6, (70, 130, 172)), (40, 96, (42, 20, 84)), (136, 6, (70, 130, 172)), (150, 3, (70, 130, 172))): cv2.rectangle(im, (i + t // 2, i + t // 2), (w - i - t // 2, h - i - t // 2), c, t)
    for (n, fn) in ((14, lambda k: (88 + k * (w - 176) // 14, 88)), (14, lambda k: (88 + k * (w - 176) // 14, h - 88)), (13, lambda k: (88, 88 + k * (h - 176) // 13)), (13, lambda k: (w - 88, 88 + k * (h - 176) // 13))):
        for k in range(n + 1):
            x, y = fn(k)
            for q in range(8): a = q * math.pi / 4; cv2.ellipse(im, (int(x + 13 * math.cos(a)), int(y + 13 * math.sin(a))), (12, 5), math.degrees(a), 0, 360, (70, 130, 172) if q % 2 else (120, 160, 186), -1, A)
            cv2.circle(im, (x, y), 5, (42, 20, 84), -1, A)
    im = im * (1 + np.random.default_rng(4).normal(0, .07, (h, w, 1))); p = os.path.join(TEX, 'music-carpet.png'); cv2.imwrite(p, np.clip(im, 0, 255).astype(np.uint8)); return p

def score_png(name, title, seed, w=900, h=640):
    """a page of printed music: a title, staves with clefs' curls, bars, and notes with stems and beams, drawn in code"""
    from PIL import ImageDraw, ImageFont
    import random; r = random.Random(seed); im = Image.new('RGB', (w, h), (232, 224, 200)); d = ImageDraw.Draw(im); ink = (38, 28, 22)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', int(w / 26)); d.text((w / 2 - d.textlength(title, font=f) / 2, h * .035), title, font=f, fill=ink); g = h * .0155
    n = 5
    for s_ in range(n):
        y0 = h * (.17 + s_ * .165)
        for k in range(5): d.line((w * .06, y0 + k * g, w * .94, y0 + k * g), fill=(110, 96, 80), width=2)
        for q in range(5): d.line((w * (.06 + q * .22), y0, w * (.06 + q * .22), y0 + 4 * g), fill=ink, width=3 if q in (0, 4) else 2)
        d.arc((w * .068, y0 - g, w * .068 + 2.4 * g, y0 + 3 * g), 40, 330, fill=ink, width=3); d.line((w * .068 + 1.3 * g, y0 - 1.6 * g, w * .068 + 1.1 * g, y0 + 5.2 * g), fill=ink, width=3)
        last = None
        for i in range(17):
            x = w * (.125 + i * .0475); st = r.randint(0, 8); y = y0 + 4 * g - st * g / 2; hollow = r.random() < .18
            d.ellipse((x - .62 * g, y - .46 * g, x + .62 * g, y + .46 * g), fill=None if hollow else ink, outline=ink, width=2); up = st < 4; sx = x + (.58 if up else -.58) * g; sy = y - (3.2 if up else -3.2) * g; d.line((sx, y, sx, sy), fill=ink, width=2)
            if last and last[2] == up and r.random() < .6: d.line((last[0], last[1], sx, sy), fill=ink, width=5); last = None
            else: last = (sx, sy, up)
    p = os.path.join(TEX, 'music-%s.png' % name); im.save(p); return p


def build():
    shell, brass = adopt(M, {'back': [(-.575, .575, 2.32)]}, dado=1.0, rail=2.5, look={'wood': WOOD, 'trim': TRIM})
    # what the pictures had plain: the carpet, and the printed music (the pages were blank)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'rug']: bpy.data.objects.remove(o)
    M.hot('carpet', plane_img(carpet_png(), 2.6, 2.4, (0, 0, .012), (0, 0, 0), name='carpet', rough=.95))
    FY, LX = D / 2, -W / 2
    M.hot('sheet', plane_img(score_png('cradle', 'Rocked in the Cradle of the Deep', 3), .44, .293, (0, FY - .5925, 1.45), (math.pi / 2 + .2, 0, 0), name='score', rough=.9))
    M.hot('stand', plane_img(score_png('stand', 'Andante', 8, 900, 620), .37, .25, (LX + .7175, 1.9, 1.322), (math.pi / 2, -.0, math.pi / 2), name='score', rough=.9))
    globe = glow('glow_gas_globe', (.95, .9, .78), (1, .78, .5), 2.5)
    gasolier((0, 0, 2.42), brass, globe, Hh)
    sshade = bpy.data.materials['glow_sconce_shade']; M.hot('sconce1', *sconce((W / 2 - .006, -1.5, 2.0), (-1, 0), brass, sshade, 'L_sconce1'))
    boxes_from_hot(M, skip=('door', 'carpet')); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
