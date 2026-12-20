"""The Lodger Wing, rebuilt in 3D (16 Dec 2026). A gallery of lodgers' doors off the landing, with the family on the walls
(Marie: "generated ancestor and family portraits are fine; they don't all have to be famous works": here, cut-paper silhouettes
of the Pickmans in gilt ovals, each named).

Ahead: the corridor runs on through an opening, further than the house is wide, lit by gas, to a door at the end (the
experiment room). Left and right: two lodgers' doors each, with name-card holders and transoms; silhouettes between them;
a console table with a vase of dried hydrangeas. Behind: the arch back to the landing.

Run:  python3 tools/room3d_wing.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py wing
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'wing'
W, D, Hh = 5.0, 5.0, 3.3
EYE = (0, 0, 1.55)
FAMILY = [('celandine', 'f', 'Great-Aunt Celandine'), ('ambrose', 'm', 'Uncle Ambrose'), ('delphine', 'f', 'Delphine, Mother'), ('obadiah', 'm', 'Capt. Obadiah Pickman'),
          ('hieronymus', 'm', 'Cousin Hieronymus'), ('prudence', 'f', 'Great-Grandmother Prudence'), ('lucretia', 'f', 'Aunt Lucretia'), ('josiah', 'm', 'Josiah Pickman, 1692')]

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.12, .1, .2), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.35, bump=.12)
    wood = mat('wood', (.18, .1, .05), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    trim = mat('trim', (.13, .07, .035), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.2, .11, .05), rough=.5, tex=T['planks'], scale=.32, amt=.55, coat=.18, bump=.2)   # duller varnish: the wall lamps made white blobs on the boards (20 Dec)
    ceil = mat('ceil', (.45, .4, .36), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    runner = mat('runner', (.3, .05, .2), rough=.95, sheen=.6, tex=T['nap'], scale=1.4, amt=.35)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    globe = mat('globe', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4))
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=1.0, rail=2.5, gaps={'front': (-.8, .8, Hh - .3), 'back': (-.72, .72, 2.6)})
    coffered(W, D, Hh, mat('ctrim', (.25, .2, .22), rough=.6, tex=T['plaster'], scale=.8, amt=.2), step=1.25, rose_at=(0, 0), rose_m=mat('rose', (.5, .45, .44), rough=.8))
    # ---------------------------------------------------------------- ahead: the corridor running on, beyond the house
    FY = D / 2; cw = 1.6; L = 14
    hold = []
    for sx in (-1, 1): box((.1, L, Hh - .3), (sx * cw / 2, FY + L / 2, (Hh - .3) / 2), wall, 0)
    box((cw, L, .1), (0, FY + L / 2, -.05), floor, 0); box((cw, L, .1), (0, FY + L / 2, Hh - .25), ceil, 0)
    box((.9, L, .012), (0, FY + L / 2, .006), runner, 0)
    for sx in (-1, 1):
        box((.03, L, 1.0), (sx * (cw / 2 - .05), FY + L / 2, .5), wood, .004)
    for k in range(5):
        y = FY + 1.5 + k * 2.6
        for sx in (-1, 1):
            gas_sconce((sx * (cw / 2 - .06), y, 1.95), (-sx, 0), brass, globe)
            door(sx * (cw / 2 - .05), 'y', y + 1.0, .8, 2.0, wood, trim, brass, 'cdoor%d%d' % (k, sx > 0))
    end = door(FY + L, 'x', 0, .9, 2.1, mat('enddoor', (.1, .15, .12), rough=.4, coat=.5), trim, brass, 'enddoor')
    point((0, FY + L - .5, 2.2), 6, (.6, 1, .8), .2)
    for k in range(5): point((0, FY + 1.5 + k * 2.6, Hh - .6), 10, (1, .75, .45), .2)
    for sx in (-1, 1): box((.25, .2, Hh), (sx * (cw / 2 + .12), FY - .05, Hh / 2), trim, .02)
    box((cw + .5, .2, .3), (0, FY - .05, Hh - .15), trim, .02)
    hot('corridor', ghost(box((cw, .02, Hh - .4), (0, FY + 1, (Hh - .4) / 2), mat('nothing', (0, 0, 0)), 0)))
    # silhouettes either side of the opening
    for k, sx in enumerate((-1.6, 1.6)):
        n, sex, label = FAMILY[k]
        frame_pic(silhouette_png(n, k, sex, label), .42, .56, (sx, FY - .06, 1.85), (math.pi / 2, 0, 0), gilt, name='sil-' + n, border=.05)
    # ---------------------------------------------------------------- the lodgers' doors: two a side, with name-card holders and transoms
    for side, X in (('left', -W / 2), ('right', W / 2)):
        for k, y in enumerate((-1.25, 1.25)):
            key = 'door-%s-%d' % (side, k)
            door(X, 'y', y, .95, 2.15, wood, trim, brass, key)
            sg = 1 if X < 0 else -1
            hot('card-%s-%d' % (side, k), box((.01, .32, .09), (X + sg * .1, y, 1.62), brass, .004))
            box((.04, .95, .32), (X + sg * .03, y, 2.42), mat('transom', (.12, .09, .06), rough=.15, coat=1, emit=((1, .7, .4), .12)), .004)
            for j in range(4): box((.05, .025, .32), (X + sg * .045, y - .36 + j * .24, 2.42), trim, .003)
            box((.05, .95, .03), (X + sg * .045, y, 2.42), trim, .003)
        # silhouettes between and beyond the doors
        for k, y in enumerate((-2.15, 0, 2.15)):
            n, sex, label = FAMILY[2 + (k + (3 if side == 'right' else 0)) % 6]
            frame_pic(silhouette_png(n, 10 + k + (3 if side == 'right' else 0), sex, label), .36 if y else .42, .48 if y else .56, (X + (1 if X < 0 else -1) * .03, y, 1.85),
                      (math.pi / 2, 0, math.pi / 2 if X < 0 else -math.pi / 2), gilt, name='sil-' + n, border=.045)
        gas_sconce((X + (1 if X < 0 else -1) * .02, 0, 2.35), (1 if X < 0 else -1, 0), brass, globe)
    # a console table with dried hydrangeas under the middle silhouette on the right
    ct = [box((.35, 1.0, .04), (W / 2 - .2, 0, .82), wood, .01)] + [lathe([(.02, 0), (.025, .4), (.018, .8)], (W / 2 - .3, sy, 0), wood) for sy in (-.42, .42)]
    ct.append(lathe([(.06, 0), (.09, .08), (.06, .2), (.08, .26)], (W / 2 - .22, 0, .84), mat('vase', (.15, .25, .35), rough=.2, coat=.8)))
    for k in range(9): ct.append(sph(.07, (W / 2 - .22 + .08 * math.cos(k), .08 * math.sin(k * 1.3), 1.2 + .05 * (k % 3)), mat('hyd', (.55, .45, .6), rough=.95, sheen=.5)))
    hot('console', *ct)
    # ---------------------------------------------------------------- behind: the arch to the landing
    BY = -D / 2
    for sx in (-1, 1): box((.25, .3, 2.7), (sx * .85, BY + .1, 1.35), trim, .02)
    box((1.95, .3, .3), (0, BY + .1, 2.75), trim, .02)
    ar = box((1.45, .02, 2.6), (0, BY - 3, 1.3), mat('landingdark', (.06, .04, .03), rough=.9), 0); hot('arch', ar)
    for sx in (-1, 1): box((.1, 3, 2.6), (sx * .75, BY - 1.5, 1.3), wall, 0)
    point((0, BY - 1, 1.8), 25, (1, .75, .5), .3)
    box((1.45, 3, .01), (0, BY - 1.5, 0), floor, 0); box((1.45, 3, .05), (0, BY - 1.5, 2.62), ceil, 0)
    plane_img(label_png('THE LODGERS', bg=(176, 136, 64), fg=(50, 30, 10), w=360, h=70), .5, .1, (0, BY + .07, 3.0), (math.pi / 2, 0, math.pi))
    area((0, 0, Hh - .1), 120, 3.5, (1, .82, .62))
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
