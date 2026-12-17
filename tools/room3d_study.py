"""The walk-in study (house.js), its three other walls, floor and ceiling, rebuilt in 3D (16 Dec 2026).
The front wall stays the site's own study scene. The study is a cube (the walk-in's walls meet the floor at their bottom edge),
so the room is 3.6 m every way with the eye in the middle, and everything is placed so the taps in house.js still land:
  left  (wall-books):   Petunia's bookcase (x 140-684), the basket of novels (10-134, low), the red book that slipped (700-780, low);
                        bare paper where the Vesalius, Gravedigger, Fiddle and Witches' Flight hang (the site hangs them).
  back  (wall-door):    the study door (296-528, from 178 down) with its fanlight, keyhole and the light under it; the key hook
                        (196-254, 356-497); bare paper for the Premature Burial, Rosine, the Sabbath and Uncle Mortimer.
  right (wall-fire, wall-fire-open): the fireplace (190-634, shelf at 392). Sheeted: the mantel and the mirror over it under
                        dust sheets. Open: the fire lit, the deer skull over the mantel, a ship in a bottle, the pressed rockweed,
                        the oval gilt mirror to the left; bare paper on the right for Fuseli, Böcklin and van Gogh.
  floor, ceiling.
Run:  python3 tools/room3d_study.py [--quick] [--hot-only]   then   python3 tools/rooms_finish.py --others
"""
import sys, os, math, random, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import room3d

S = 3.6; HS = S / 2
EYE = (0, 0, HS)
OUTD = os.path.join(HERE, '..', 'assets', 'house')

def px_t(px, d=HS): return (px - 412) / 412 * d            # image x -> offset along the wall (image right positive)
def px_z(py, d=HS): return HS + (410 - py) / 410 * d        # image y -> height

def build(open_fire):
    s = reset(); T = gen_textures()
    wall = mat('paper', (.1, .09, .14), rough=.85, tex=T['damask'], scale=.7, amt=.4, sheen=.35, bump=.12)
    wood = mat('wains', (.14, .07, .04), rough=.4, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    floor = mat('floor', (.17, .1, .06), rough=.4, tex=T['planks'], scale=.32, amt=.55, coat=.45, bump=.15)
    ceil = mat('ceil', (.08, .07, .09), rough=.9, tex=T['plaster'], scale=1, amt=.3)
    trim = mat('trim', (.12, .06, .035), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.6)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    sheet = mat('dustsheet', (.72, .7, .64), rough=1, sheen=.5, tex=T['nap'], scale=2, amt=.25)
    marble = mat('marble', (.55, .54, .52), rough=.25, tex=T['marble'], scale=1, amt=.5, coat=.4)
    room_shell(S, S, S, wall, wood, floor, ceil, trim, dado=.95, rail=2.75)
    coffered(S, S, S, trim, step=.9, rose_at=(0, 0), rose_m=mat('rose', (.2, .18, .2), rough=.6))
    # the rug, under where the gaming table stands
    box((1.7, 1.7, .012), (0, -.2, .006), mat('rugb', (.35, .08, .06), rough=1, sheen=.6, tex=T['nap'], scale=3, amt=.3), 0)
    box((1.5, 1.5, .016), (0, -.2, .009), mat('rug', (.5, .1, .08), rough=1, sheen=.7, tex=T['damask'], scale=1.5, amt=.4), 0)
    cyl(.32, .02, (0, -.2, .012), mat('medal', (.7, .45, .2), rough=.9, sheen=.6), verts=48)
    # ---------------------------------------------------------------- left: the bookcase (image right = +y)
    LX = -HS
    hot('bookcase', *bookcase(px_t(150, HS - .5), px_t(674, HS - .5), LX, 'y', .05, px_z(88, HS - .38), 6, trim, 77, depth=.38))
    jar = mat('jarglass', (.9, .95, 1), rough=.03, transmission=1); brine = mat('brine', (.75, .8, .55), rough=.1, transmission=.6)
    for k, y in enumerate((-.75, -.2, .55)):                                                  # specimen jars and two skulls on the shelves
        bottle((LX + .2, y, 1.42), [(.05, 0), (.06, .03), (.06, .17), (.05, .19), (.05, .21)], jar, brine, .85)
    for y in (-.95, .3): sph(.07, (LX + .2, y, .98), mat('skull', (.82, .78, .66), rough=.5), (.9, 1.1, .95))
    bk = [lathe([(0, 0), (.2, 0), (.22, .22), (.21, .24)], (LX + .25, -HS + .3, 0), mat('wicker', (.55, .4, .22), rough=.9, tex=T['nap'], scale=5, amt=.5))]
    for k in range(5): bk.append(box((.04, .14, .2), (LX + .18 + .07 * k, -HS + .3, .3), mat('nov%d' % k, [(.6, .1, .15), (.15, .3, .4), (.7, .6, .3), (.2, .4, .2), (.5, .3, .5)][k], rough=.5), .005, rot=(0, .15 * (k - 2), 0)))
    hot('basket', *bk)
    hot('redbook', box((.05, .17, .25), (LX + .25, px_t(740, HS - .25), .14), mat('redbook', (.5, .04, .05), rough=.45, coat=.3), .006, rot=(.35, 0, 0)))
    # ---------------------------------------------------------------- back: the door (image right = -x)
    BY = -HS
    door(BY, 'x', 0, px_t(528) - px_t(296), px_z(178), mat('door', (.12, .06, .035), rough=.55, tex=T['woodv'], scale=1, amt=.4, coat=.15), trim, brass, 'door')
    box((px_t(528) - px_t(296), .04, px_z(160) - px_z(178)), (0, BY + .04, (px_z(160) + px_z(178)) / 2), mat('fanlight', (.9, .75, .45), rough=.1, emit=((1, .75, .4), .9)), 0)
    hot('keyhole', box((.04, .02, .07), (-px_t(494), BY + .08, px_z(570)), mat('escutcheon', (.75, .52, .2), metal=1, rough=.25), .01))
    hk = [box((.12, .03, .04), (-px_t(225), BY + .03, px_z(370)), brass, .01), cyl(.008, .08, (-px_t(225), BY + .06, px_z(372)), brass, rot=(math.pi / 2, 0, 0))]
    hot('hook', *hk)
    # ---------------------------------------------------------------- right: the fireplace (image right = -y)
    RX = HS
    def Y(px, d=HS): return -px_t(px, d)
    mw = Y(205, HS - .45) - Y(619, HS - .45)
    fp = [box((.3, mw, .12), (RX - .15, 0, px_z(392, HS - .3) - .06), marble, .02)]                     # the shelf
    for sy in (-1, 1): fp.append(box((.22, .3, px_z(392, HS - .3) - .12), (RX - .11, sy * (mw / 2 - .15), (px_z(392, HS - .3) - .12) / 2), marble, .02))
    fp.append(box((.2, mw - .6, .25), (RX - .1, 0, px_z(392, HS - .3) - .25), marble, .02))
    ow = Y(264, HS - .05) - Y(560, HS - .05); ot = px_z(440, HS - .05)
    fp.append(box((.06, ow, ot), (RX - .03, 0, ot / 2), mat('firebox', (.03, .02, .015), rough=.9), 0))
    fp.append(box((.35, mw + .1, .06), (RX - .17, 0, .03), mat('hearth', (.3, .29, .28), rough=.5, tex=T['stone'], scale=2, amt=.4), .01))
    if open_fire:
        for k in range(4): fp.append(cyl(.06, .7, (RX - .25, .05 * k - .1, .12 + .06 * (k % 2)), mat('log', (.18, .1, .05), rough=.9, tex=T['woodv'], scale=3, amt=.6), rot=(math.pi / 2, 0, .3 * (k - 1.5))))
        fp.append(sph(.2, (RX - .25, 0, .1), mat('embers', (1, .35, .08), emit=((1, .3, .06), 2.2)), (.8, 1.6, .3)))
        point((RX - .6, 0, .5), 90, (1, .5, .2), .3); lamp_at('fire', (RX - .3, 0, .4), 1.5)
        hot('fire', *fp)
        # over the mantel: the deer skull; on it: the ship in a bottle and the pressed rockweed; to the left: the oval mirror
        sk = [box((.04, .35, .45), (RX - .02, Y(412), px_z(240)), mat('shield', (.15, .08, .04), rough=.4, coat=.6), .03),
              sph(.11, (RX - .12, Y(412), px_z(250)), mat('bone', (.85, .8, .68), rough=.5), (1.1, .7, 1.4))]
        for sy in (-1, 1):
            a = [(RX - .15, Y(412) + sy * .05, px_z(195))]
            for k in range(5): a.append((RX - .2, Y(412) + sy * (.1 + .09 * k), px_z(190) + .12 * k + .05 * math.sin(k * 2)))
            for k in range(4):
                p0, p1 = Vector(a[k]), Vector(a[k + 1]); d = p1 - p0; o = cyl(.018 - .003 * k, d.length, tuple((p0 + p1) / 2), mat('antler', (.85, .8, .7), rough=.5), verts=8)
                o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); sk.append(o)
        hot('skull', *sk)
        ms = px_z(392, HS - .3)
        sh = [lathe([(.0, 0), (.04, 0), (.045, .02), (.045, .2), (.02, .24), (.012, .28)], (RX - .18, Y(287, HS - .25), ms), jar, rot=(0, math.pi / 2, 0))]
        sh.append(box((.03, .2, .06), (RX - .18, Y(287, HS - .25) + .02, ms + .045), mat('hull', (.3, .15, .08), rough=.5), .005))
        sh.append(box((.004, .004, .1), (RX - .18, Y(287, HS - .25) + .02, ms + .09), mat('mast', (.9, .9, .85)), 0))
        hot('ship', *sh)
        hot('rockweed', *[
            box((.03, .22, .22), (RX - .25, Y(545, HS - .25), px_z(341, HS - .25)), gilt, .006),
            plane_img(label_png('rockweed', 'Marblehead, 1889', bg=(232, 225, 205), fg=(60, 70, 30)), .16, .16, (RX - .27, Y(545, HS - .25), px_z(341, HS - .25)), (math.pi / 2, 0, math.pi / 2))])
        # the oval mirror
        bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.025, major_segments=48, location=(RX - .03, Y(124), px_z(219)))
        t = bpy.context.active_object; t.scale = (1, .65, 1); t.rotation_euler = (0, math.pi / 2, 0); t.data.materials.append(gilt)
        m = cyl(.3, .01, (RX - .03, Y(124), px_z(219)), mat('mirror', (.8, .82, .85), metal=1, rough=.04), rot=(0, math.pi / 2, 0), verts=48); m.scale = (1, .65, 1)
        hot('mirror', t, m)
    else:
        # sheeted: the mantel under one dust sheet, the mirror over it under another
        sc = [box((.42, mw + .14, px_z(392, HS - .3) + .02), (RX - .2, 0, (px_z(392, HS - .3) + .02) / 2), sheet, .06)]
        for k in range(7): sc.append(box((.06, .03, px_z(392, HS - .3) - .2), (RX - .42, -mw / 2 + .15 + k * (mw - .3) / 6, (px_z(392, HS - .3) - .2) / 2 + .05), sheet, .015, rot=(0, .03 * (k % 3 - 1), 0)))
        hot('mantel', *sc)
        hot('mirror', box((.12, Y(296) - Y(528), px_z(104) - px_z(330)), (RX - .07, 0, (px_z(104) + px_z(330)) / 2), sheet, .04),
            *[box((.03, .025, px_z(104) - px_z(330) - .05), (RX - .14, Y(310 + 30 * k), (px_z(104) + px_z(330)) / 2 - .03), sheet, .01) for k in range(7)])
    # light: the fire (or a dim glow), a lamp, the gasolier over the rug
    point((0, 0, S - .6), 45, (1, .75, .45), .1); lamp_at('gas', (0, 0, S - .6), .6)
    cyl(.01, .5, (0, 0, S - .25), brass); sph(.07, (0, 0, S - .55), mat('globe', (1, .9, .7), emit=((1, .8, .5), 5)))
    area((0, 0, S - .1), 130, 2.5, (1, .85, .7))
    area((0, 0, 1.0), 35, 1.5, (1, .85, .7), rot=(math.pi, 0, 0))
    if not open_fire: point((RX - .8, 0, .9), 25, (1, .6, .3), .3)
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv
    tmp = '/home/claude/scratch/study'; os.makedirs(tmp, exist_ok=True); room3d.OUT = tmp
    for variant in (False, True):
        room3d.HOT.clear(); del room3d.LAMPS[:]
        s = build(variant)
        if quick: room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
        faces = ['right'] if variant else ['left', 'back', 'right', 'floor', 'ceiling']
        name = 'study-open' if variant else 'study'
        if '--hot-only' in sys.argv: hot_only(name, EYE); continue
        render_room(name, EYE, faces, samples=16 if quick else 40)
    if '--hot-only' in sys.argv or quick: sys.exit()
    for src, dst in (('study-left', 'wall-books'), ('study-back', 'wall-door'), ('study-right', 'wall-fire'), ('study-open-right', 'wall-fire-open'), ('study-floor', 'floor'), ('study-ceiling', 'ceiling')):
        shutil.copy(os.path.join(tmp, src + '.png'), os.path.join(OUTD, dst + '.png'))
    print('study walls written')
