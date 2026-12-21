"""The hidden family room behind the library's chained case, rebuilt in 3D (16 Dec 2026; Marie: the occult room "needs the same
richer pass"; the family is above all Hermetic and alchemical, with the late-Victorian taste for the East, and a cousin who
went to one of Crowley's parties). Petunia (curator) only.

Ahead: Grandmother's altar under the print of the winged figure (Lévi, 1856), with candles, a chalice, a book, a censer smoking.
Right: the family's grimoires on their shelves (the site's shelf card), Aunt Celandine's case (a spirit trumpet, notebooks, a
black mirror). Behind: the arch back to the library, the zodiac wheel, the chart of salt, sulphur and mercury.
Left: the divination table (cards laid out, a pendulum, a teacup) and a brass orrery whose planets stand where the family says
they must before the linen cupboard opens. A chalk circle on the floor; the ceiling painted with stars.

Run:  python3 tools/room3d_occult.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py occult
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'occult'
W, D, Hh = 4.6, 4.6, 3.2
EYE = (0, 0, 1.55)
ART = os.path.join(HERE, 'room3d-art')

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.1, .05, .14), rough=.85, tex=T['damask'], scale=.75, amt=.45, sheen=.4, bump=.12)
    wood = mat('wood', (.08, .04, .03), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.55)
    floor = mat('floor', (.12, .07, .04), rough=.35, tex=T['planks'], scale=.32, amt=.55, coat=.5, bump=.15)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    black = mat('blackcloth', (.02, .015, .02), rough=.9, sheen=.8)
    wax = mat('wax', (.85, .8, .7), rough=.5); flame = mat('flame', (1, .7, .3), emit=((1, .6, .2), 30))
    chalk = mat('chalk', (.85, .84, .8), rough=.9, emit=((.6, .6, .7), .3))
    room_shell(W, D, Hh, wall, wood, floor, mat('ceil', (.04, .04, .09), rough=.9), wood, dado=.9, rail=2.4)
    rnd = random.Random(4)
    for k in range(160):                                                                     # painted stars on the ceiling
        sph(.012 + .01 * rnd.random(), (rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.2), Hh - .005), mat('star', (1, .9, .6), emit=((1, .9, .6), 3)))
    # the chalk circle and its star
    bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=.012, major_segments=96, location=(0, 0, .003)); c = bpy.context.active_object; c.scale = (1, 1, .1); c.data.materials.append(chalk)
    for k in range(5):
        a0 = math.pi / 2 + k * 4 * math.pi / 5; a1 = a0 + 4 * math.pi / 5
        x0, y0, x1, y1 = 1.05 * math.cos(a0), 1.05 * math.sin(a0), 1.05 * math.cos(a1), 1.05 * math.sin(a1)
        L = math.hypot(x1 - x0, y1 - y0); box((L, .02, .004), ((x0 + x1) / 2, (y0 + y1) / 2, .004), chalk, 0, rot=(0, 0, math.atan2(y1 - y0, x1 - x0)))
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2
    # ---------------------------------------------------------------- ahead: the altar under the winged figure
    # Éliphas Lévi's Baphomet (1856, public domain, via Wikimedia Commons), aged to a foxed print (21 Dec 2026, Marie: more intricate)
    frame_pic(os.path.join(ART, 'occult-print.png'), .76, 1.0, (0, FY - .06, 2.05), (math.pi / 2, 0, 0), gilt, name='print', border=.06)
    al = [box((1.6, .6, .95), (0, FY - .35, .48), black, .02), box((1.7, .65, .04), (0, FY - .35, .97), wood, .01)]
    for sx in (-.6, .6):
        al += [lathe([(.06, 0), (.04, .03), (.015, .08), (.015, .3), (.035, .33)], (sx, FY - .35, .99), brass), cyl(.02, .3, (sx, FY - .35, 1.47), wax), sph(.012, (sx, FY - .35, 1.64), flame, (1, 1, 2.2))]
        point((sx, FY - .38, 1.66), 4, (1, .6, .28), .01); lamp_at('candle', (sx, FY - .35, 1.64), 1)
    al.append(lathe([(.05, 0), (.012, .04), (.01, .14), (.06, .2), (.065, .27)], (-.15, FY - .3, .99), gilt))
    al.append(box((.3, .22, .06), (.2, FY - .35, 1.02), mat('book', (.25, .05, .05), rough=.5), .01))
    al.append(lathe([(.05, 0), (.07, .05), (.06, .1)], (0, FY - .55, .99), brass))
    for k in range(4): sph(.05 + .03 * k, (.03 * math.sin(k), FY - .55 + .01 * k, 1.16 + .14 * k), mat('smoke%d' % k, (.7, .7, .75), rough=1, alpha=.07 - .012 * k), (1, 1, 1.8))   # a thin haze, not beads
    hot('altar', *al)
    # ---------------------------------------------------------------- right: the grimoires, Celandine's case
    hot('grimoires', *bookcase(-1.9, .2, RX, 'y', .05, 2.5, 5, wood, 101, depth=.34))
    cc = [box((.45, 1.0, 2.0), (RX - .23, 1.4, 1.0), wood, .015), box((.01, .9, 1.8), (RX - .465, 1.4, 1.05), mat('caseglass', (.9, .95, 1), rough=.02, transmission=1), 0)]
    for z in (.6, 1.2): cc.append(box((.4, .9, .02), (RX - .23, 1.4, z), wood, .004))
    cc.append(cyl(.04, .55, (RX - .25, 1.25, 1.5), brass, rot=(math.pi / 2, 0, 0), r2=.1))                       # the spirit trumpet
    cc.append(cyl(.12, .02, (RX - .3, 1.6, 1.4), mat('blackmirror', (.01, .01, .01), metal=.3, rough=.02, coat=1), rot=(0, math.pi / 2, 0)))
    for k in range(4): cc.append(box((.2, .03, .26), (RX - .25, 1.15 + k * .07, .75), mat('nb%d' % k, [(.3, .2, .1), (.1, .15, .3), (.3, .1, .2), (.2, .2, .2)][k], rough=.6), .005))
    hot('celandine', *cc)
    # ---------------------------------------------------------------- behind: the arch, the zodiac wheel, the chart
    for sx in (-1, 1): box((.25, .25, 2.6), (sx * .75, BY + .1, 1.3), wood, .02)
    box((1.75, .25, .3), (0, BY + .1, 2.7), wood, .02)
    hot('arch', box((1.25, .02, 2.55), (0, BY + .02, 1.28), mat('throughcase', (.06, .04, .03), rough=.9), 0))
    hot('zodiac', cyl(.4, .04, (-1.55, BY + .03, 1.9), gilt, rot=(math.pi / 2, 0, 0)), plane_img(os.path.join(ART, 'occult-zodiac.png'), .72, .64, (-1.55, BY + .06, 1.9), (math.pi / 2, 0, math.pi)))
    frame_pic(os.path.join(ART, 'occult-chart.png'), .6, .88, (1.5, BY + .06, 1.8), (math.pi / 2, 0, math.pi), gilt, name='chart', border=.05)
    # ---------------------------------------------------------------- left: the divination table and the orrery
    # a Victorian card table (21 Dec 2026, Marie: it read as a sideways disc with no feet): a square top with a green baize inset and a
    # mahogany rim, a shaped apron, four turned legs on brass castors, set out into the room with the cards dealt on it
    tx, ty, th = LX + .62, .3, .74;   # back near the wall, so its legs show from where you stand
    mah = mat('mahog', (.2, .06, .03), rough=.35, coat=.5, tex=T['woodv'], scale=1.5, amt=.4)
    dt = [box((.86, .86, .035), (tx, ty, th), mah, .01), box((.74, .74, .006), (tx, ty, th + .019), mat('baize', (.02, .12, .055), rough=.95, sheen=.7), 0)]
    for sx, sy in ((-1, 0), (1, 0), (0, -1), (0, 1)): dt.append(box((.78 if sy else .04, .04 if sy else .78, .1), (tx + sx * .37, ty + sy * .37, th - .07), mah, .006))
    for sx in (-1, 1):
        for sy in (-1, 1):
            dt.append(lathe([(.035, 0), (.03, .06), (.022, .25), (.034, .4), (.026, .5), (.03, .62), (.038, .66), (.038, .69)], (tx + sx * .37, ty + sy * .37, .02), mah, segs=20))
            dt.append(sph(.022, (tx + sx * .37, ty + sy * .37, .022), mat('castor', (.75, .55, .22), metal=1, rough=.3)))
    for k in range(7): dt.append(box((.07, .11, .003), (tx - .2 + .09 * (k % 4), ty - .12 + .16 * (k // 4), th + .024), mat('card%d' % k, (.9, .85, .7) if k % 2 else (.6, .1, .1), rough=.7), 0, rot=(0, 0, .1 * k)))
    dt.append(cyl(.003, .3, (tx + .25, ty + .25, th + .35), brass)); dt.append(sph(.025, (tx + .25, ty + .25, th + .19), mat('crystal', (.9, .7, 1), rough=.02, transmission=1), (1, 1, 1.5)))
    dt.append(lathe([(.03, 0), (.05, .05), (.045, .06)], (tx + .2, ty - .25, th + .02), mat('cup', (.9, .9, .92), rough=.2, coat=.6)))
    hot('divination', *dt)
    OX, OY = LX + .55, -1.3   # out of the corner, clear of the wall (21 Dec 2026, Marie: it merged with the wall)
    orr = [lathe([(.24, 0), (.06, .07), (.035, .95), (.06, 1.0)], (OX, OY, 0), brass), sph(.09, (OX, OY, 1.1), mat('sun', (1, .8, .3), emit=((1, .7, .2), 1.2)))]
    for k, (r, c) in enumerate(((.15, (.6, .6, .6)), (.22, (.9, .7, .4)), (.3, (.2, .4, .8)), (.38, (.8, .3, .2)), (.48, (.8, .7, .5)), (.56, (.9, .8, .6)))):
        a = k * 1.7 + .5
        orr.append(cyl(.009, r, (OX + r / 2 * math.cos(a), OY + r / 2 * math.sin(a), 1.1), brass, rot=(0, math.pi / 2, a)))   # arms thick enough to read: the planets were floating (17 Dec)
        orr.append(cyl(.006, .05, (OX + r * math.cos(a), OY + r * math.sin(a), 1.1 - .025), brass))
        orr.append(sph(.03 + .007 * k, (OX + r * math.cos(a), OY + r * math.sin(a), 1.1 + .02 + .007 * k), mat('pl%d' % k, c, rough=.4)))
    hot('orrery', *orr)
    area((0, 0, Hh - .1), 150, 3.6, (.95, .86, 1))   # brighter (21 Dec 2026, Marie: hard to see what's in here)
    area((0, -1.0, 1.4), 45, 2.0, (1, .82, .62), rot=(math.pi / 2, 0, 0))   # warm fill from the arch side
    point((LX + .62, .3, 1.75), 45, (1, .75, .45), .05)   # a lamp low over the card table
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
