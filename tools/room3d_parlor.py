"""The séance parlor, rebuilt in 3D (16 Dec 2026). Through the swinging bookcase from the library.

Ahead: the round séance table under a fringed velvet cloth (the spirit board is the site's own piece, laid on top), two chairs
drawn up, two candlesticks, and spirit photographs either side on the wall. Right: the veiled portrait, the whatnot of séance
things, the necrophone cabinet with its brass horn. Behind: the ASTROLOGY door (not yet), the way back to the library, the
crystal ball on its little table (the ball is the site's own piece), the hair wreath in its shadow box. Left: the black marble
fireplace with a low fire, the stopped clock and the dark mirror over it, cabinet photographs and shelves either side, the owl.

Anchors: a-board (on the table), a-ball, a-ballans (where the ball's answer rises).
Run:  python3 tools/room3d_parlor.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py parlor
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
from PIL import Image, ImageDraw

ROOM = 'parlor'
W, D, Hh = 5.0, 5.0, 3.3
EYE = (0, -.3, 1.55)

def anchor(key, size, loc):
    o = box(size, loc, None, 0); o.hide_render = True; hot(key, o); return o
def spirit_png(seed):
    rnd = random.Random(seed); im = Image.new('RGB', (300, 400), (60, 52, 44)); d = ImageDraw.Draw(im)
    for y in range(400): c = 70 + int(30 * math.sin(y / 60)); d.line((0, y, 300, y), fill=(c, c - 8, c - 18))
    d.ellipse((110, 110, 190, 200), fill=(150, 136, 118)); d.polygon([(70, 400), (90, 230), (150, 200), (210, 230), (230, 400)], fill=(40, 34, 30))
    g = Image.new('L', (300, 400), 0); gd = ImageDraw.Draw(g); gd.ellipse((140 + rnd.randint(-40, 40), 40, 260, 170), fill=110); gd.ellipse((150, 150, 270, 330), fill=70)
    from PIL import ImageFilter
    im.paste((225, 220, 210), (0, 0), g.filter(ImageFilter.GaussianBlur(18)))
    p = os.path.join(TEX, 'spirit%d.png' % seed); im.save(p); return p


def folded_cloth(cx, cy, top, r_top, r_floor, m):
    """a round tablecloth: flat on the top, rounding over the edge, then falling to the floor in soft vertical folds that
    open out as they reach the floor (20 Dec: the straight cylinder read as a drum)"""
    import bmesh
    bm = bmesh.new(); na, nz = 144, 40; rows = []
    for j in range(nz + 1):
        t = j / nz; z = top - t * (top - .02)
        row = []
        for i in range(na):
            a = i / na * 2 * math.pi
            fold = math.sin(a * 12) * .5 + math.sin(a * 7 + 1.3) * .3
            r = r_top + .02 + (r_floor - r_top) * t ** 1.6 + fold * (.012 + .07 * t)
            row.append(bm.verts.new((cx + r * math.cos(a), cy + r * math.sin(a), z)))
        rows.append(row)
    for j in range(nz):
        for i in range(na): bm.faces.new((rows[j][i], rows[j][(i + 1) % na], rows[j + 1][(i + 1) % na], rows[j + 1][i]))
    c = bm.verts.new((cx, cy, top + .015)); ring = [bm.verts.new((cx + (r_top + .01) * math.cos(i / na * 2 * math.pi), cy + (r_top + .01) * math.sin(i / na * 2 * math.pi), top + .012)) for i in range(na)]
    for i in range(na): bm.faces.new((c, ring[i], ring[(i + 1) % na]))
    for i in range(na): bm.faces.new((ring[i], rows[0][i], rows[0][(i + 1) % na], ring[(i + 1) % na]))
    me = bpy.data.meshes.new('cloth'); bm.to_mesh(me); o = bpy.data.objects.new('cloth', me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return o

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.2, .07, .22), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.4, bump=.12)
    wood = mat('wood', (.12, .06, .04), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.55)
    trim = mat('trim', (.09, .045, .03), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.16, .08, .04), rough=.3, tex=T['planks'], scale=.32, amt=.55, coat=.6, bump=.15)
    ceil = mat('ceil', (.3, .24, .3), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    velvet = mat('velvet', (.12, .02, .1), rough=.9, sheen=1, tex=T['nap'], scale=2, amt=.25)
    redv = mat('redv', (.35, .03, .06), rough=.9, sheen=1, tex=T['nap'], scale=2, amt=.25)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    marble = mat('marble', (.04, .04, .045), rough=.15, coat=1, tex=T['marble'], scale=1, amt=.6)
    wax = mat('wax', (.9, .86, .74), rough=.5); flame = mat('flame', (1, .7, .3), emit=((1, .6, .2), 30))
    rug = mat('rug', (.3, .05, .08), rough=.95, sheen=.6, tex=T['nap'], scale=1.2, amt=.35)
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=.9, rail=2.4)
    coffered(W, D, Hh, mat('ctrim', (.15, .08, .1), rough=.6, tex=T['plaster'], scale=.8, amt=.2), step=1.25, rose_at=(0, 0), rose_m=mat('rose', (.35, .28, .32), rough=.8))
    box((3.2, 3.0, .016), (0, .5, .008), rug, 0)
    # ---------------------------------------------------------------- ahead: the séance table
    FY = D / 2; ty = 1.55
    tb = [folded_cloth(0, ty, .78, .62, .78, velvet), cyl(.62, .04, (0, ty, .76), wood, verts=64), cyl(.4, .006, (0, ty, .8), mat('doily', (.78, .72, .6), rough=.9, sheen=.6, tex=T['damask'], scale=6, amt=.5), verts=64)]
    point((0, ty - .2, 2.3), 60, (1, .7, .4), .2)
    for k in range(64): a = k * 2 * math.pi / 64; rr = .79 + .025 * math.sin(a * 12); tb.append(sph(.012, (rr * math.cos(a), ty + rr * math.sin(a), .03), mat('fringe', (.6, .45, .15), metal=.5, rough=.4)))
    hot('table', *tb); anchor('a-board', (.6, .4, .01), (0, ty - .05, .8))
    for k, sx in enumerate((-1, 1)):
        hot('chair%d' % (k + 1), *chair((sx * .95, ty + .1, 0), math.pi / 2 * sx, wood, redv))
        cs = [lathe([(.05, 0), (.04, .02), (.012, .05), (.012, .2), (.03, .22)], (sx * .4, ty - .25, .8), brass), cyl(.012, .16, (sx * .4, ty - .25, 1.1), wax), sph(.009, (sx * .4, ty - .25, 1.2), flame, (1, 1, 2.2))]
        point((sx * .4, ty - .25, 1.22), 3, (1, .6, .28), .01); lamp_at('candle', (sx * .4, ty - .25, 1.2), 1); hot('candle%d' % (k + 1), *cs)
        frame_pic(spirit_png(k), .5, .66, (sx * 1.65, FY - .06, 1.9), (math.pi / 2, 0, 0), gilt, name='sp%d' % (k + 1), border=.05)
    # ---------------------------------------------------------------- right: the veiled portrait, the whatnot, the necrophone
    RX = W / 2
    vp = frame_pic(spirit_png(5), .8, 1.0, (RX - .03, -1.6, 1.85), (math.pi / 2, 0, -math.pi / 2), gilt, border=.08)
    vp.append(box((.05, 1.0, 1.3), (RX - .12, -1.6, 1.8), mat('veil', (.02, .02, .02), rough=.9, sheen=.6, transmission=.15), .03))
    hot('veil', *vp)
    wn = [box((.35, .6, .03), (RX - .2, -.3, z), wood, .005) for z in (.3, .75, 1.2, 1.65)] + [lathe([(.02, 0), (.025, 1.7)], (RX - .2 + sx, -.3 + sy, 0), wood) for sx in (-.15, .15) for sy in (-.28, .28)]
    wn += [cyl(.06, .35, (RX - .2, -.45, .95), brass, r2=.015), box((.25, .18, .015), (RX - .2, -.15, .77), mat('slate', (.1, .1, .1), rough=.7), .004),
           sph(.1, (RX - .2, -.3, 1.33), mat('belljar', (.9, .95, 1), rough=.02, transmission=1)), sph(.07, (RX - .2, -.3, 1.75), mat('bone', (.82, .76, .62), rough=.5), (1, 1.15, 1.1))]
    hot('whatnot', *wn)
    nc = [box((.5, .7, 1.0), (RX - .3, 1.3, .5), wood, .02), box((.02, .5, .3), (RX - .56, 1.3, .7), mat('grille', (.5, .4, .25), rough=.6), .004)]
    for k in range(6): nc.append(cyl(.012, .04, (RX - .57, 1.12 + .07 * k, .35), brass, rot=(0, math.pi / 2, 0)))
    # on top, a gramophone in the music room's style (21 Dec 2026, Marie: the old horn didn't look good): a wooden case with its turntable and
    # a record, the tone arm, and a great brass horn turned side-on and tipped up, so it reads as a horn and not a dish
    gy, gz = 1.3, 1.0
    nc += [box((.45, .45, .2), (RX - .3, gy, gz + .1), wood, .02), cyl(.18, .01, (RX - .3, gy, gz + .21), mat('record', (.02, .02, .02), rough=.25, coat=.6)),
           cyl(.05, .012, (RX - .3, gy, gz + .217), mat('label', (.55, .08, .08), rough=.6)), cyl(.012, .3, (RX - .2, gy + .1, gz + .31), brass, rot=(0, .6, 0)),
           cyl(.03, .5, (RX - .25, gy, gz + .48), brass, rot=(0, -.5, 0), r2=.08),
           lathe([(.035, 0), (.06, .2), (.13, .42), (.28, .58), (.34, .62), (.35, .63)], (RX - .38, gy, gz + .55), horn_brass(), rot=(1.05, 0, -.85))]
    hot('necro', *nc)
    # ---------------------------------------------------------------- behind: the ASTROLOGY door, the way back, the crystal ball, the hair wreath
    BY = -D / 2
    door(BY, 'x', -.2, .95, 2.2, mat('astro', (.06, .06, .14), rough=.4, coat=.6), trim, brass, 'astro')
    plane_img(label_png('ASTROLOGY', 'not yet', bg=(176, 136, 64), fg=(50, 30, 10), w=360, h=100), .44, .12, (-.2, BY + .07, 2.45), (math.pi / 2, 0, math.pi))
    bk = bookcase(-1.85, -1.0, BY, 'x', .05, 2.6, 6, wood, 71, depth=.3); hot('libdoors', *bk)
    hot('libdoors', box((.05, .05, .3), (-1.05, BY + .32, 1.2), brass, .01))
    bt = [lathe([(.2, 0), (.15, .04), (.03, .1), (.03, .7), (.22, .74), (.22, .77)], (1.6, BY + .7, 0), wood)]
    bt.append(cyl(.08, .05, (1.6, BY + .7, .8), brass)); hot('balltable', *bt)
    anchor('a-ball', (.3, .02, .3), (1.6, BY + .72, .97)); anchor('a-ballans', (.8, .02, .3), (1.6, BY + .74, 1.45))
    im = Image.new('RGB', (300, 300), (20, 16, 14)); d = ImageDraw.Draw(im); rnd = random.Random(3)
    for k in range(240):
        a = k / 240 * 2 * math.pi; r = 90 + 10 * math.sin(k * .7); c = rnd.choice([(80, 50, 30), (140, 120, 100), (160, 60, 30), (40, 30, 20)])
        d.ellipse((150 + r * math.cos(a) - 10, 150 + r * math.sin(a) - 10, 150 + r * math.cos(a) + 10, 150 + r * math.sin(a) + 10), outline=c, width=2)
    d.text((115, 255), 'In Memory', fill=(200, 180, 140)); p = os.path.join(TEX, 'wreath.png'); im.save(p)
    frame_pic(p, .5, .5, (1.55, BY + .06, 1.9), (math.pi / 2, 0, math.pi), mat('ebony', (.03, .02, .02), rough=.3, coat=.8), name='wreath', border=.06)
    # ---------------------------------------------------------------- left: the fireplace, the clock, the mirror, photographs, shelves, the owl
    LX = -W / 2
    fp = [box((.35, 1.6, 1.2), (LX + .18, 0, .6), marble, .02), box((.45, 1.8, .08), (LX + .22, 0, 1.24), marble, .02), box((.36, .8, .75), (LX + .2, 0, .4), mat('firebox', (.02, .01, .01), rough=.9), .01)]
    fp.append(box((.02, .6, .15), (LX + .35, 0, .12), mat('embers', (1, .3, .05), emit=((1, .3, .05), 6)), .02)); point((LX + .5, 0, .3), 8, (1, .4, .1), .2)
    hot('fire', *fp)
    hot('clock', box((.15, .3, .3), (LX + .2, -.5, 1.43), mat('clockcase', (.03, .02, .02), rough=.3, coat=.8), .03), cyl(.1, .01, (LX + .28, -.5, 1.46), mat('dial', (.9, .86, .76), rough=.4), rot=(0, math.pi / 2, 0)))
    hot('pmirror', box((.03, 1.2, .9), (LX + .04, 0, 1.95), mat('darkmirror', (.25, .25, .27), metal=1, rough=.06), .01), box((.04, 1.3, 1.0), (LX + .02, 0, 1.95), gilt, .02))
    for k, (yc, n) in enumerate(((-1.6, 'cab1'), (1.6, 'cab2'))):
        hot(n, *[frame_pic(spirit_png(10 + k * 3 + j), .2, .27, (LX + .03, yc - .25 + j * .25, 2.0 - .3 * (j % 2)), (math.pi / 2, 0, math.pi / 2), mat('frm%d%d' % (k, j), (.05, .04, .03), rough=.4), border=.025)[0] for j in range(3)])
    hot('shelves', *bookcase(-2.1, -1.1, LX + .02, 'y', .05, 1.5, 4, wood, 81, depth=.28))
    ow = [box((.3, .5, .03), (LX + .15, 1.6, 1.25), wood, .006), sph(.09, (LX + .2, 1.5, 1.4), mat('owl', (.45, .35, .25), rough=.9, sheen=.5), (1, 1, 1.4)), sph(.065, (LX + .2, 1.5, 1.56), mat('owlh', (.5, .4, .3), rough=.9, sheen=.5))]
    for sy in (-.025, .025): ow.append(sph(.015, (LX + .26, 1.5 + sy, 1.57), mat('owleye', (1, .7, .1), rough=.1, coat=1)))
    ow.append(box((.2, .3, .12), (LX + .18, 1.78, 1.33), mat('jet', (.02, .02, .03), rough=.1, coat=1), .02))
    hot('owl', *ow)
    area((0, 0, Hh - .1), 90, 4, (1, .78, .6)); area((0, -2.2, 2.0), 25, 3, (.9, .8, 1), rot=(math.pi / 2, 0, 0))
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
