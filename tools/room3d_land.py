"""The landing, rebuilt in 3D (16 Dec 2026). Upstairs, at the top of the hall stairs.

Ahead: the study door (back into the study), the bathroom door. Right: the archway to the Lodger Wing, a gas lamp, the linen
cupboard (it opens; the portal at the back is "not yet"). Behind: the stairwell going down to the hall, with its balustrade,
and the ladder up through a hatch to the attic. Left: Penelope's red door (its plate says PENELOPE), an oval portrait over a
little lamp table, and the long window with its window seat, cushions and books in the base (the live sky shows through).

Run:  python3 tools/room3d_land.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py land
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'land'
W, D, Hh = 4.6, 4.6, 3.3
EYE = (0, .2, 1.55)

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.16, .14, .22), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.35, bump=.12)
    wood = mat('wood', (.18, .1, .05), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    trim = mat('trim', (.13, .07, .035), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.2, .11, .05), rough=.5, tex=T['planks'], scale=.32, amt=.55, coat=.18, bump=.2)   # duller varnish: the wall lamps made white blobs on the boards (20 Dec)
    ceil = mat('ceil', (.45, .4, .38), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15)
    globe = mat('globe', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4))
    runner = mat('runner', (.35, .04, .05), rough=.95, sheen=.6, tex=T['nap'], scale=1.4, amt=.35)
    hole = (.0, 1.6, -D / 2, -.9)                                                              # the stairwell, going down
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=1.0, rail=2.5, floor_hole=hole, ceil_hole=(-1.9, -1.0, -D / 2, -1.4))
    # the stairs down into the hall
    st = []; n = 12
    for k in range(n):
        z = -k * .27; y = -.95 - k * .26
        if y < -D / 2 - 2: break
        st.append(box((1.5, .28, .05), (.8, y, z - .03), wood, .006)); st.append(box((1.5, .02, .27), (.8, y - .13, z - .17), trim, .002))
        st.append(box((.7, .28, .01), (.8, y, z), runner, 0))
    for xx in (-.05, 1.65): st.append(box((.1, 3.5, 4), (xx, -2.6, -1.6), wall, 0))
    st.append(box((1.8, .1, 4), (.8, -D / 2 - 1.6, -1.6), wall, 0)); point((.8, -D / 2 - .5, -2.0), 30, (1, .75, .45), .3)
    for k in range(10):                                                                        # the balustrade round the well
        st.append(lathe([(.025, 0), (.03, .1), (.018, .45), (.028, .8), (.022, .9)], (.05 + k * .17, -.88, 0), wood))
    st.append(box((1.7, .08, .07), (.8, -.88, .93), wood, .02)); st.append(lathe([(.06, 0), (.05, 1.0), (.08, 1.05), (.0, 1.15)], (-.0, -.88, 0), wood))
    for k in range(5): st.append(lathe([(.025, 0), (.03, .1), (.018, .45), (.028, .8), (.022, .9)], (-.0, -.88 - k * .3, 0), wood))
    hot('stairs', *st)
    # the attic ladder, up through its hatch
    ld = [box((.05, .05, 3.6), (sx, -1.95, 1.65), wood, .008, rot=(-.25, 0, 0)) for sx in (-1.7, -1.2)]
    for k in range(11): ld.append(cyl(.018, .5, (-1.45, -1.95 + (1.65 - (.2 + k * .3)) * math.tan(.25), .2 + k * .3), wood, rot=(0, math.pi / 2, 0)))
    ld.append(box((1.0, .7, .05), (-1.45, -1.9, Hh + .2), mat('hatchdark', (.03, .02, .02), rough=.9), 0)); point((-1.45, -1.9, Hh + .4), 8, (1, .75, .5), .3)
    hot('ladder', *ld)
    # ---------------------------------------------------------------- ahead: the study door, the bathroom door
    FY = D / 2
    door(FY, 'x', -.5, 1.05, 2.3, mat('studydoor', (.1, .05, .03), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.6), trim, brass, 'study')
    plane_img(label_png('THE STUDY', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=70), .4, .09, (-.5, FY - .07, 2.55), (math.pi / 2, 0, 0))
    door(FY, 'x', 1.45, .9, 2.15, mat('bathdoor', (.8, .82, .76), rough=.4, coat=.4), trim, brass, 'bath')
    plane_img(label_png('BATH', bg=(176, 136, 64), fg=(50, 30, 10), w=240, h=70), .3, .08, (1.45, FY - .07, 2.38), (math.pi / 2, 0, 0))
    gas_sconce((.5, FY - .02, 2.0), (0, -1), brass, globe)
    # ---------------------------------------------------------------- right: the archway to the wing, the lamp, the linen cupboard
    RX = W / 2
    for sy in (.75, 2.05): box((.3, .25, 2.7), (RX - .08, sy, 1.35), trim, .02)
    box((.3, 1.55, .3), (RX - .08, 1.4, 2.75), trim, .02)
    hot('arch', box((.02, 1.1, 2.55), (RX + .9, 1.4, 1.28), mat('wingdark', (.07, .05, .06), rough=.9), 0), box((.3, 1.55, .3), (RX - .08, 1.4, 2.75), trim, .02))
    for sx in (-1, 1): box((1.0, .1, 2.6), (RX + .5, 1.4 + sx * .6, 1.3), wall, 0)
    box((1.0, 1.2, .1), (RX + .5, 1.4, 2.65), ceil, 0); box((1.0, 1.2, .1), (RX + .5, 1.4, -.05), floor, 0); point((RX + .8, 1.4, 2.0), 15, (1, .75, .45), .2)
    hot('lamp', *gas_sconce((RX - .02, .3, 2.25), (-1, 0), brass, globe))
    lc = [box((.4, 1.1, 2.4), (RX - .2, -1.0, 1.2), wood, .015), box((.02, .5, 2.2), (RX - .41, -1.27, 1.15), wood, .015), box((.02, .5, 2.2), (RX - .41, -.73, 1.15), wood, .015)]
    for sy in (-1.07, -.93): lc.append(sph(.02, (RX - .43, sy, 1.15), brass))
    plane_img(label_png('LINEN', bg=(176, 136, 64), fg=(50, 30, 10), w=240, h=70), .25, .07, (RX - .42, -1.0, 2.33), (math.pi / 2, 0, -math.pi / 2))
    hot('linen', *lc)
    # ---------------------------------------------------------------- left: Penelope's door, the portrait, the lamp table, the window seat
    LX = -W / 2
    door(LX, 'y', -1.4, .95, 2.15, mat('reddoor', (.4, .05, .06), rough=.35, coat=.5), trim, brass, 'penny')
    hot('penny', plane_img(label_png('PENELOPE', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=70), .36, .08, (LX + .07, -1.4, 2.35), (math.pi / 2, 0, math.pi / 2)),
        box((.01, .08, .05), (LX + .08, -1.05, 1.45), mat('presscard', (.95, .92, .85), rough=.9), 0))
    frame_pic(silhouette_png('prudence', 5, 'f', 'Prudence, on her wedding day'), .34, .45, (LX + .03, -.45, 1.9), (math.pi / 2, 0, math.pi / 2), mat('gilt', (.7, .5, .2), metal=.9, rough=.3), name='portrait', border=.05)
    lt = [box((.35, .35, .03), (LX + .22, -.45, .72), wood, .006), lathe([(.02, 0), (.03, .7)], (LX + .22, -.45, 0), wood),
          lathe([(.08, 0), (.02, .05), (.015, .3)], (LX + .22, -.45, .735), brass), lathe([(.13, 0), (.07, .15)], (LX + .22, -.45, 1.0), mat('shade', (.8, .5, .3), rough=.8, transmission=.3, emit=((1, .7, .4), 3)))]
    point((LX + .22, -.45, 1.05), 15, (1, .7, .4), .05); lamp_at('lamp', (LX + .22, -.45, 1.07), .9); hot('lamptable', *lt)
    window(LX, 'y', .95, 1.3, 2.2, .55, trim, mat('curt', (.3, .03, .06), rough=.9, sheen=.9, tex=T['nap'], scale=2, amt=.3), name='window')
    seat = [box((.55, 1.6, .45), (LX + .3, .95, .23), wood, .015), box((.5, 1.5, .1), (LX + .32, .95, .5), mat('cushion', (.3, .1, .3), rough=.85, sheen=.8), .05)]
    for k in range(3): seat.append(box((.15, .35, .3), (LX + .12, .5 + k * .45, .7), mat('pillow%d' % k, [(.6, .2, .3), (.2, .3, .5), (.7, .55, .2)][k], rough=.85, sheen=.6), .07, rot=(0, -.3, .2 * k)))
    seat.append(books_mesh(.3, 1.6, LX + .06, .03, .25, .18, .3, 91, axis='y', facing=-1))
    hot('seat', *seat)
    area((0, 0, Hh - .1), 130, 3.6, (1, .82, .62))
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
