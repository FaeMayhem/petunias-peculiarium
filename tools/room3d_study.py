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


# ---------------------------------------------------------------- the deer skull and the oval mirror (19 Dec 2026)
def _tube(pts, radii, m, name='tube'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = sp.bezier_points[k]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = radii[k]
    cu.bevel_depth = 1.; cu.bevel_resolution = 4; cu.resolution_u = 10
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o

def deer_skull(wx, wy, ztop, zbot):
    """a whitetail skull with its antlers, European mount on a walnut shield, facing the room (-x). Built facing -y, then turned."""
    import sdf3d as D
    def f(P):
        d = D.ell(P, (0, .02, .06), (.062, .07, .058))
        d = D.U(d, D.ell(P, (0, -.005, .02), (.074, .05, .045)), .02)
        d = D.U(d, D.cap(P, (0, -.012, .0), (0, -.028, -.17), .046, .019), .025)
        d = D.U(d, D.cap(P, (0, -.035, .03), (0, -.048, -.16), .012, .008), .01)          # the nasal ridge
        for sx in (-1, 1):
            d = D.U(d, D.cap(P, (sx * .03, .0, .08), (sx * .048, .0, .1), .015), .01)      # pedicles
            d = D.S(d, D.ell(P, (sx * .058, -.03, .018), (.02, .024, .022)), .006)        # eye sockets
            d = D.S(d, D.ell(P, (sx * .009, -.05, -.163), (.007, .02, .018)), .004)       # nostrils
            d = D.S(d, D.ell(P, (sx * .03, -.03, -.06), (.006, .02, .03)), .006)          # the openings in front of the eyes
        return d
    v, fc = D.mesh(f, (-.1, -.09, -.2), (.1, .1, .14), .0025)
    bone = mat('deerbone', (.84, .79, .66), rough=.55, tex=T['stone'], scale=6, amt=.15, bump=.04)
    ant = mat('antler', (.42, .32, .2), rough=.6, tex=T['woodv'], scale=8, amt=.3, bump=.08)
    tip = mat('antlertip', (.86, .82, .72), rough=.5)
    parts = [D.to_blender(v, fc, 'deerskull')]; parts[0].data.materials.append(bone)
    for sx in (-1, 1):
        beam = [(sx * .048, 0, .1), (sx * .1, .02, .13), (sx * .16, .03, .19), (sx * .19, .0, .27), (sx * .18, -.04, .35), (sx * .14, -.07, .41)]
        parts.append(_tube(beam, [.016, .014, .012, .01, .008, .004], ant, 'beam'))
        for (p0, p1) in (((sx * .09, .015, .125), (sx * .085, -.04, .2)), ((sx * .17, .02, .22), (sx * .15, .0, .33)), ((sx * .19, -.01, .3), (sx * .225, -.03, .38))):
            mid = tuple((a + b) / 2 + (.006 * sx if i == 0 else 0) for i, (a, b) in enumerate(zip(p0, p1)))
            parts.append(_tube([p0, mid, p1], [.009, .006, .003], tip if p1[2] > .3 else ant, 'tine'))
        parts.append(sph(.019, (sx * .046, 0, .1), mat('burr', (.3, .22, .14), rough=.8), (1, 1, .6)))
    # the walnut shield behind it
    shield = box((.24, .03, .3), (0, .1, .0), mat('shield', (.15, .08, .04), rough=.4, coat=.6), .03)
    parts.append(shield)
    e = bpy.data.objects.new('deer', None); bpy.context.collection.objects.link(e)
    for o in parts: o.parent = e
    sc = (ztop - zbot) / .62; e.scale = (sc, sc, sc)
    e.rotation_euler = (0, 0, -math.pi / 2); e.location = (wx - .12 * sc, wy, zbot + .21 * sc)
    bpy.context.view_layer.update()
    return parts

def oval_mirror(wx, wy, wz, hy, hz, gilt):
    """an oval gilt frame and its old silvered glass, in the wall's plane, facing -x"""
    N = 64; ring = [(wx - .075, wy + hy * .92 * math.cos(2 * math.pi * k / N), wz + hz * .92 * math.sin(2 * math.pi * k / N)) for k in range(N)]
    cu = bpy.data.curves.new('frame', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(N - 1)
    for k, p in enumerate(ring): sp.points[k].co = (*p, 1)
    sp.use_cyclic_u = True; cu.bevel_depth = hy * .09; cu.bevel_resolution = 4
    fr = bpy.data.objects.new('frame', cu); bpy.context.collection.objects.link(fr); fr.data.materials.append(gilt)
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new((wx - .07, wy + hy * .88 * math.cos(2 * math.pi * k / N), wz + hz * .88 * math.sin(2 * math.pi * k / N))) for k in range(N)]
    bm.faces.new(vs); me = bpy.data.meshes.new('glass'); bm.to_mesh(me); g = bpy.data.objects.new('glass', me); bpy.context.collection.objects.link(g)
    g.data.materials.append(mat('oldmirror', (.66, .68, .66), metal=.75, rough=.32, tex=T['stone'], scale=3, amt=.35, bump=.0, emit=((.55, .58, .6), .08)))
    for p in g.data.polygons: p.use_smooth = True
    return [fr, g]


def ship_in_bottle(x, y, z, glass):
    """a three-masted ship inside a bottle lying on its side on a little wooden cradle, the bottle along the wall (y);
    her mainmast snapped (Petunia: \"I didn't break it. The sea did\")"""
    out = []
    L = .26; r = .045
    out.append(lathe([(.0, 0), (r * .95, 0), (r, .015), (r, L * .7), (r * .55, L * .82), (r * .3, L * .9), (r * .32, L)], (x, y - L / 2, z + r + .022), glass, segs=48, rot=(-math.pi / 2, 0, 0)))
    out.append(cyl(r * .3, .03, (x, y + L / 2 + .01, z + r + .022), mat('cork', (.55, .38, .2), rough=.9), rot=(math.pi / 2, 0, 0), verts=20))
    wd = mat('cradle', (.2, .1, .05), rough=.4, coat=.4)
    for dy in (-.07, .06): out.append(box((.05, .015, .03), (x, y + dy, z + .015), wd, .004))
    # inside: a blue-green sea of putty, the hull, three masts (the main broken), sails
    out.append(box((.06, .16, .012), (x, y - .02, z + .03), mat('sea', (.12, .3, .3), rough=.5), .005))
    hull = mat('hull', (.18, .09, .04), rough=.5); sail = mat('sail', (.88, .84, .72), rough=.8)
    out.append(box((.026, .13, .022), (x, y - .02, z + .045), hull, .009))
    out.append(box((.03, .03, .012), (x, y - .075, z + .06), hull, .004))                       # the stern castle
    for k, (dy, h, brk) in enumerate(((-.06, .055, 0), (-.015, .075, 1), (.03, .06, 0))):
        m = cyl(.0022, h * (.55 if brk else 1), (x, y + dy, z + .056 + h * (.55 if brk else 1) / 2), mat('mast', (.3, .2, .1), rough=.6), verts=8); out.append(m)
        if brk:
            out.append(cyl(.0018, h * .45, (x - .004, y + dy + .016, z + .056 + h * .55 + .004), mat('mast', (.3, .2, .1), rough=.6), rot=(1.25, 0, 0), verts=8))
            out.append(box((.002, .03, .022), (x - .002, y + dy, z + .072), sail, .002))
        else:
            for j in range(2): out.append(box((.002, .034 - j * .008, .02 - j * .004), (x - .002, y + dy, z + .068 + j * .024), sail, .002))
    out.append(cyl(.0015, .05, (x, y + .07, z + .064), mat('mast', (.3, .2, .1), rough=.6), rot=(-1.1, 0, 0), verts=6))     # the bowsprit
    return out

def rockweed_png():
    """a pressed sprig of rockweed (bladder wrack) on cream paper, drawn branch by branch, with its label"""
    from PIL import Image, ImageDraw, ImageFont
    import random as rnd
    rnd.seed(11); W = 600
    im = Image.new('RGB', (W, W), (232, 224, 200)); d = ImageDraw.Draw(im)
    for _ in range(900):                                                       # foxing in the paper
        x0, y0 = rnd.randrange(W), rnd.randrange(W); c = rnd.randrange(205, 228); d.point((x0, y0), (c, c - 8, c - 30))
    def frond(x, y, ang, ln, wd, depth):
        x1, y1 = x + math.cos(ang) * ln, y - math.sin(ang) * ln
        col = (88 - depth * 6, 74 - depth * 4, 30)
        d.line((x, y, x1, y1), fill=col, width=int(wd)); d.ellipse((x1 - wd / 2, y1 - wd / 2, x1 + wd / 2, y1 + wd / 2), fill=col)
        if depth > 0 and rnd.random() < .8:                                    # the paired air bladders
            mx, my = (x + x1) / 2, (y + y1) / 2; br = wd * .9
            d.ellipse((mx - br * 1.2, my - br * 1.6, mx + br * 1.2, my + br * 1.6), fill=(110, 92, 40), outline=col, width=2)
        if depth < 5:
            sp = .32 + rnd.random() * .18
            frond(x1, y1, ang + sp, ln * .78, wd * .82, depth + 1); frond(x1, y1, ang - sp, ln * .78, wd * .82, depth + 1)
    frond(W / 2, W - 105, math.pi / 2 + .05, 118, 17, 0)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 26)
    t = 'Fucus vesiculosus. Boon Island.'
    d.text((W / 2 - d.textlength(t, font=F) / 2, W - 70), t, font=F, fill=(60, 45, 30))
    p = os.path.join(room3d.TEX, 'rockweed-pressed.png'); im.save(p); return p

def build(open_fire):
    s = reset(); T = gen_textures(); globals()['T'] = T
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
    # the rug's centre medallion, woven: a dark border ring, a red damask field, a small dull-gold boss (19 Dec: the flat gold disc read as an egg)
    cyl(.32, .02, (0, -.2, .012), mat('medal', (.1, .06, .08), rough=1, sheen=.6, tex=T['nap'], scale=3, amt=.3), verts=64)
    cyl(.27, .021, (0, -.2, .0125), mat('medal2', (.32, .07, .06), rough=1, sheen=.7, tex=T['damask'], scale=3, amt=.5), verts=64)
    cyl(.09, .022, (0, -.2, .013), mat('medal3', (.36, .26, .12), rough=1, sheen=.6, tex=T['damask'], scale=6, amt=.5), verts=48)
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
        for k in range(4): fp.append(cyl(.05, .42, (RX - .13, .045 * k - .07, .09 + .05 * (k % 2)), mat('log', (.18, .1, .05), rough=.9, tex=T['woodv'], scale=3, amt=.6), rot=(math.pi / 2, 0, .3 * (k - 1.5))))
        fp.append(sph(.15, (RX - .12, 0, .07), mat('embers', (1, .35, .08), emit=((1, .3, .06), 2.2)), (.8, 1.6, .3)))
        point((RX - .6, 0, .5), 90, (1, .5, .2), .3); lamp_at('fire', (RX - .3, 0, .4), 1.5)
        hot('fire', *fp)
        # over the mantel: the deer skull; on it: the ship in a bottle and the pressed rockweed; to the left: the oval mirror
        sk = deer_skull(RX, Y(412), px_z(92), px_z(350))      # a real deer skull now, sculpted (19 Dec, Marie: the old one read as a modern sculpture)
        hot('skull', *sk)
        ms = px_z(392, HS - .3)
        sh = ship_in_bottle(RX - .16, Y(287, HS - .25), ms, jar)           # the Nottingham Galley in her bottle (19 Dec: it was a stand-in box)
        hot('ship', *sh)
        rw = (RX - .25, Y(545, HS - .25), px_z(341, HS - .25))
        hot('rockweed', box((.03, .22, .22), rw, gilt, .006),
            plane_img(rockweed_png(), .17, .17, (rw[0] - .017, rw[1], rw[2]), (math.pi / 2, 0, -math.pi / 2)),
            plane_img(rockweed_png(), .17, .17, (rw[0] - .02, rw[1], rw[2]), (math.pi / 2, 0, -math.pi / 2)) if False else box((.002, .17, .17), (rw[0] - .021, rw[1], rw[2]), mat('frameglass', (.95, .97, 1), rough=.02, transmission=1), 0))
        # the oval mirror: a gilt oval frame facing the room, old silvered glass in it (19 Dec: it rendered as an empty tilted ring)
        mr = oval_mirror(RX, (Y(50) + Y(198)) / 2, (px_z(104) + px_z(334)) / 2, abs(Y(50) - Y(198)) / 2, abs(px_z(104) - px_z(334)) / 2, gilt)
        hot('mirror', *mr)
    else:
        # sheeted: the mantel under one dust sheet, the mirror over it under another
        sc = [box((.42, mw + .14, px_z(392, HS - .3) + .02), (RX - .2, 0, (px_z(392, HS - .3) + .02) / 2), sheet, .06)]
        for k in range(7): sc.append(box((.06, .03, px_z(392, HS - .3) - .2), (RX - .42, -mw / 2 + .15 + k * (mw - .3) / 6, (px_z(392, HS - .3) - .2) / 2 + .05), sheet, .015, rot=(0, .03 * (k % 3 - 1), 0)))
        hot('mantel', *sc)
        hot('mirror', box((.12, Y(296) - Y(528), px_z(104) - px_z(330)), (RX - .07, 0, (px_z(104) + px_z(330)) / 2), sheet, .04),
            *[box((.03, .025, px_z(104) - px_z(330) - .05), (RX - .14, Y(310 + 30 * k), (px_z(104) + px_z(330)) / 2 - .03), sheet, .01) for k in range(7)])
    # light: the fire (or a dim glow), a lamp, the gasolier over the rug
    point((0, 0, S - .6), 45, (1, .75, .45), .1); lamp_at('gas', (0, 0, S - .6), .6)
    cyl(.01, .5, (0, 0, S - .25), brass); g_ = sph(.07, (0, 0, S - .55), mat('globe', (1, .9, .7), emit=((1, .8, .5), 5))); g_.visible_glossy = False   # its reflection in the varnished floor read as an egg on the rug (19 Dec)
    area((0, 0, S - .1), 130, 2.5, (1, .85, .7))
    area((0, 0, 1.0), 35, 1.5, (1, .85, .7), rot=(math.pi, 0, 0))
    if not open_fire: point((RX - .8, 0, .9), 25, (1, .6, .3), .3)
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv
    tmp = '/home/claude/scratch/study'; os.makedirs(tmp, exist_ok=True); room3d.OUT = tmp
    for variant in ((True,) if '--open-only' in sys.argv else (False,) if '--floor-only' in sys.argv else (False, True)):
        room3d.HOT.clear(); del room3d.LAMPS[:]
        s = build(variant)
        if quick: room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
        faces = ['right'] if variant else (['floor'] if '--floor-only' in sys.argv else ['left', 'back', 'right', 'floor', 'ceiling'])
        name = 'study-open' if variant else 'study'
        if '--hot-only' in sys.argv: hot_only(name, EYE); continue
        render_room(name, EYE, faces, samples=16 if quick else 40)
    if '--hot-only' in sys.argv or quick: sys.exit()
    for src, dst in ((('study-open-right', 'wall-fire-open'),) if '--open-only' in sys.argv else (('study-floor', 'floor'),) if '--floor-only' in sys.argv else ()) or (('study-left', 'wall-books'), ('study-back', 'wall-door'), ('study-right', 'wall-fire'), ('study-open-right', 'wall-fire-open'), ('study-floor', 'floor'), ('study-ceiling', 'ceiling')):
        shutil.copy(os.path.join(tmp, src + '.png'), os.path.join(OUTD, dst + '.png'))
    print('study walls written')
