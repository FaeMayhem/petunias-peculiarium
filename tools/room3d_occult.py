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
import props_furniture as PF          # 25 Dec 2026: furniture that had been plain boxes
from mathutils import Vector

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
    al = PF.panel_case((1.6, .6, .95), (0, FY - .35, 0), 0, black, cols=3, rows=1, pull_m=gilt, cornice=.05, plinth=.1) + [box((1.7, .65, .04), (0, FY - .35, .97), wood, .01)]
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
    cc += [box((.52, 1.08, .07), (RX - .25, 1.4, 2.03), wood, .02), box((.5, 1.05, .12), (RX - .24, 1.4, .06), wood, .015)]        # cornice and plinth
    for q in (.92, 1.4, 1.88): cc.append(box((.03, .03, 1.8), (RX - .47, q, 1.05), wood, .006))                              # glazing bars
    for z in (.16, 1.94): cc.append(box((.03, .96, .04), (RX - .47, 1.4, z), wood, .006))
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
    # a real orrery (23 Dec 2026, Marie: scan for anything that escaped the upgrade; it was balls on sticks): a turned mahogany stand on
    # three legs; a brass drum with the zodiac ring round its rim and the gear train showing through a glazed top; a gilt sun on the
    # central column; each planet on its own collar round the column, its arm running out flat and turning up, the higher collars
    # carrying the outer planets; Saturn with its ring, Jupiter banded, the Earth with its moon on a little arm of its own
    oz = .95
    orr = [lathe([(.05, 0), (.04, .1), (.06, .2), (.035, .55), (.05, .62), (.06, oz - .12)], (OX, OY, 0), mah, segs=32)]
    for k in range(3):
        a = k * 2 * math.pi / 3 + .4; k0 = (OX + .04 * math.cos(a), OY + .04 * math.sin(a), .16); k1 = (OX + .26 * math.cos(a), OY + .26 * math.sin(a), .02)
        lg = cyl(.022, math.dist(k0, k1), (0, 0, 0), mah, verts=12); lg.location = [(p + q) / 2 for p, q in zip(k0, k1)]
        lg.rotation_mode = 'QUATERNION'; lg.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(k1) - Vector(k0)); orr.append(lg)
        orr.append(sph(.026, k1, brass, (1.2, 1.2, .7)))
    orr.append(lathe([(.0, 0), (.3, 0), (.31, .01), (.31, .07), (.3, .08), (.0, .08)], (OX, OY, oz - .12), brass, segs=72))            # the drum
    zod = mat('zodiacring', (.82, .74, .56), rough=.6)
    orr.append(lathe([(.305, .0), (.315, .0), (.315, .05), (.305, .05)], (OX, OY, oz - .105), zod, segs=72))
    for k in range(12):                                                                                                            # the twelve signs' dividers
        a = k * math.pi / 6; orr.append(box((.012, .004, .052), (OX + .316 * math.cos(a), OY + .316 * math.sin(a), oz - .08), brass, .001, rot=(0, 0, a + math.pi / 2)))
    orr.append(cyl(.296, .006, (OX, OY, oz - .036), mat('dialenamel', (.02, .03, .08), rough=.35, coat=.6), verts=72))   # a dark enamel dial under the wheels (the bare brass top glared white)
    gear = mat('gearbrass', (.62, .45, .18), metal=1, rough=.3)
    for k, (gx, gy, gr) in enumerate(((0, 0, .1), (.15, .05, .06), (-.12, .1, .07), (.05, -.16, .05), (-.08, -.12, .045))):            # wheels under the glass
        orr.append(cyl(gr, .008, (OX + gx, OY + gy, oz - .028), gear, verts=40))
        for t in range(int(gr * 260)):
            a = t / int(gr * 260) * 2 * math.pi; orr.append(box((.006, .004, .008), (OX + gx + (gr + .002) * math.cos(a), OY + gy + (gr + .002) * math.sin(a), oz - .028), gear, 0, rot=(0, 0, a)))
    orr.append(cyl(.3, .004, (OX, OY, oz - .016), mat('drumglass', (.9, .95, 1), rough=.05, alpha=.12), verts=72))
    orr.append(cyl(.012, .5, (OX, OY, oz + .2), brass, verts=16))                                                                 # the column
    orr.append(sph(.075, (OX, OY, oz + .46), mat('sun', (1, .8, .3), metal=.6, rough=.25, emit=((1, .7, .2), .8))))               # the gilt sun
    for k in range(8): orr.append(cyl(.004, .05, (OX + .085 * math.cos(k * math.pi / 4), OY + .085 * math.sin(k * math.pi / 4), oz + .46), brass, rot=(0, math.pi / 2, k * math.pi / 4), verts=6))   # its rays
    planets = [(.13, .016, (.6, .6, .6), 'plain'), (.19, .02, (.9, .75, .45), 'plain'), (.26, .022, (.2, .4, .75), 'earth'), (.33, .018, (.75, .3, .18), 'plain'),
               (.42, .045, (.8, .62, .42), 'bands'), (.52, .038, (.85, .75, .5), 'ring')]
    for k, (r, pr, c, kind) in enumerate(planets):
        a = k * 1.9 + .5; zc = oz + .03 + .045 * k; zt = oz + .3 + .02 * k
        orr.append(cyl(.022, .02, (OX, OY, zc), brass, verts=24))                                                                   # its collar
        orr.append(cyl(.005, r, (OX + r / 2 * math.cos(a), OY + r / 2 * math.sin(a), zc), brass, rot=(0, math.pi / 2, a), verts=8))   # the arm out
        orr.append(cyl(.005, zt - zc, (OX + r * math.cos(a), OY + r * math.sin(a), (zc + zt) / 2), brass, verts=8))                   # and up
        px_, py_ = OX + r * math.cos(a), OY + r * math.sin(a)
        pm = mat('pl%d' % k, c, rough=.35, coat=.4)
        orr.append(sph(pr, (px_, py_, zt + pr), pm))
        if kind == 'bands':
            for b_ in (-.4, 0, .4): orr.append(cyl(pr * math.sqrt(1 - b_ * b_) + .001, pr * .18, (px_, py_, zt + pr + b_ * pr), mat('jband', (.55, .35, .22), rough=.4), verts=32))
        if kind == 'ring':
            bpy.ops.mesh.primitive_torus_add(major_radius=pr * 1.75, minor_radius=pr * .28, major_segments=48, location=(px_, py_, zt + pr), rotation=(.45, 0, a)); rg = bpy.context.active_object
            rg.scale = (1, 1, .12); rg.data.materials.append(mat('sring', (.8, .72, .5), rough=.4)); orr.append(rg)
        if kind == 'earth':
            orr.append(cyl(.003, .05, (px_ + .025 * math.cos(a + 1.2), py_ + .025 * math.sin(a + 1.2), zt + pr), brass, rot=(0, math.pi / 2, a + 1.2), verts=6))
            orr.append(sph(.008, (px_ + .05 * math.cos(a + 1.2), py_ + .05 * math.sin(a + 1.2), zt + pr), mat('moonb', (.85, .85, .82), rough=.5)))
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
