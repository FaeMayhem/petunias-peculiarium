"""The library, rebuilt in 3D (16 Dec 2026, Marie: "remodel everything in Blender"). The first room off the hall.

Ahead: a wall of books to the ceiling with the rolling ladder on its brass rail, and the lectern with the great book of Footnotes.
Right: the wing chair and its lamp, Petunia's Victorian bar cart beside it (Marie, 16 Dec), and the card catalogue with the
reference drawers. Behind: the double doors back to the hall, and the bookcase that swings through to the séance parlor.
Left: the tall window onto the street (the live sky shows through it) and the glass case, chained.

Run:  python3 tools/room3d_library.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py library
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_furniture as PF          # 25 Dec 2026: furniture that had been plain boxes
import props_blender as PB
from PIL import Image, ImageDraw, ImageFont

ROOM = 'library'
W, D, Hh = 6.0, 6.4, 3.8
EYE = (0, -.3, 1.55)

def build():
    s = reset(); T = gen_textures()
    # ---------------------------------------------------------------- materials
    wall = mat('wall', (.3, .08, .06), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.35, bump=.12)       # oxblood flock
    wood = mat('wood', (.17, .08, .04), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5, bump=.06)
    trim = mat('trim', (.13, .06, .03), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.2, .11, .05), rough=.5, tex=T['planks'], scale=.32, amt=.55, coat=.18, bump=.2)   # duller varnish: the wall lamps made white blobs on the boards (20 Dec)
    ceil = mat('ceil', (.5, .44, .36), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    rug = mat('rug', (.12, .14, .26), rough=.95, sheen=.6, tex=T['nap'], scale=1.2, amt=.35)
    rugb = mat('rugb', (.45, .28, .1), rough=.9, sheen=.4, tex=T['nap'], scale=1.2, amt=.3)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15, bump=.02)
    leather = mat('leather', (.32, .05, .04), rough=.45, sheen=.3, tex=T['nap'], scale=3, amt=.2, coat=.2)
    paper = mat('paper', (.86, .8, .66), rough=.9)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    crystal = mat('crystal', (.95, .97, 1), rough=.02, transmission=1)
    green_glass = mat('ggl', (.25, .55, .3), rough=.03, transmission=1)
    brown_glass = mat('bgl', (.45, .25, .1), rough=.03, transmission=1)
    stoneware = mat('stoneware', (.62, .55, .42), rough=.55, coat=.4)
    def liquid(c): return mat('liq%d' % int(sum(c) * 1000), c, rough=.02, transmission=.95)
    curtain = mat('curtain', (.28, .04, .06), rough=.9, sheen=.8, tex=T['nap'], scale=2, amt=.3)
    # ---------------------------------------------------------------- the room
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=.95, rail=2.6)
    coffered(W, D, Hh, mat('ctrim', (.25, .14, .07), rough=.5, tex=T['woodv'], scale=1, amt=.4, coat=.3), step=1.2, rose_at=(0, 0), rose_m=mat('rose', (.6, .53, .42), rough=.8))
    box((3.6, 3.0, .012), (0, .2, .006), rugb, 0); box((3.3, 2.7, .016), (0, .2, .009), rug, 0)
    # ---------------------------------------------------------------- ahead: the wall of books, the ladder, the lectern
    FY = D / 2
    shelves = bookcase(-W / 2 + .05, W / 2 - .05, FY, 'x', .1, Hh - .25, 7, wood, 11)
    hot('shelves', *shelves)
    rail = cyl(.02, W - .2, (0, FY - .5, Hh - .45), brass, rot=(0, math.pi / 2, 0))
    lad = [rail]
    lx = .55
    for sx in (-.22, .22): lad.append(box((.05, .05, 3.6), (lx + sx, FY - .62, 1.65), wood, .008, rot=(-.16, 0, 0)))
    for k in range(12):
        z = .25 + k * .28; y = FY - .62 - (1.65 - z) * math.tan(.16)
        lad.append(cyl(.018, .46, (lx, y, z), wood, rot=(0, math.pi / 2, 0)))
    for sx in (-.22, .22): lad.append(cyl(.04, .03, (lx + sx, FY - .9, .04), brass, rot=(0, math.pi / 2, 0)))
    hot('ladder', *lad)
    lec = [lathe([(.25, 0), (.18, .05), (.05, .14), (.045, .95), (.08, 1.0)], (-1.4, FY - 1.0, 0), wood)]
    lec.append(box((.6, .45, .05), (-1.4, FY - 1.0, 1.05), wood, .01, rot=(.35, 0, 0)))
    for sx in (-1, 1):
        lec.append(box((.27, .36, .03), (-1.4 + sx * .14, FY - 1.0, 1.1), paper, .01, rot=(.35, sx * .08, 0)))
    lec.append(box((.012, .3, .004), (-1.33, FY - 1.03, 1.125), mat('ribbon', (.5, .03, .03)), 0, rot=(.35, 0, 0)))
    hot('lectern', *lec)
    # ---------------------------------------------------------------- right (x = +3): the chair, the lamp, the bar cart, the catalogue
    RX = W / 2
    hot('shelves-r', *bookcase(-D / 2 + .05, D / 2 - .4, RX, 'y', 1.75, Hh - .25, 3, wood, 21, depth=.3))
    chair = PF.wing_chair((RX - .9, -1.5, 0), math.radians(60) + math.pi, wood, leather); hot('chair', *chair)
    floor_lamp((RX - .45, -2.2, 0), brass, (.7, .45, .22), name='lamp')
    # the bar cart: a brass trolley with two glass-edged mahogany trays, turned brass posts, castors, a handle
    cx, cy = RX - 1.05, -.45; bar = []   # out from the wall beside the chair, where you can see it
    for (tz, th) in ((.32, .03), (.78, .03)):
        bar.append(box((.42, .78, th), (cx, cy, tz), wood, .008))
        for (gx, gy, lx_, ly_) in ((0, -.39, .42, .012), (0, .39, .42, .012), (-.21, 0, .012, .78), (.21, 0, .012, .78)):
            bar.append(box((lx_, ly_, .05), (cx + gx, cy + gy, tz + .04), brass, .002))
    for sx in (-.2, .2):
        for sy in (-.37, .37):
            bar.append(lathe([(.012, 0), (.016, .05), (.011, .3), (.018, .34), (.011, .6), (.018, .8), (.025, .84)], (cx + sx, cy + sy, .05), brass))
            bar.append(cyl(.045, .02, (cx + sx, cy + sy, .045), iron, rot=(0, math.pi / 2, 0)))
    bar.append(cyl(.014, .42, (cx, cy + .45, .92), brass, rot=(0, math.pi / 2, 0)))
    for sx in (-.2, .2): bar.append(box((.014, .1, .014), (cx + sx, cy + .41, .92), brass, .002))
    hot('barcart', *bar)
    T0 = .815; B0 = .355
    L_port = label_png('PORT', 'tawny, 1871'); L_amo = label_png('AMONTILLADO', 'for Fortunato'); L_mad = label_png('MADEIRA', '1820')
    L_abs = label_png('ABSINTHE', 'Pontarlier'); L_gin = label_png('OLD TOM', 'gin'); L_cher = label_png('CHERRY\nBRANDY')
    L_char = label_png('CHARTREUSE'); L_eth = label_png('SPIRITS\nOF WINE', '190 proof', skull=True, bg=(240, 236, 226), fg=(90, 10, 10))
    L_res = label_png('THE\nRESURRECTIONIST', 'P. P.', bg=(30, 20, 26), fg=(214, 190, 140)); L_dust = label_png('GRAVEYARD\nDUST', 'P. P.', bg=(30, 20, 26), fg=(214, 190, 140))
    # top tray: the decanters and the absinthe service
    bottle((cx - .1, cy - .26, T0), [(.07, 0), (.085, .05), (.085, .14), (.03, .2), (.022, .27), (.032, .28), (0, .28)], crystal, liquid((.35, .02, .06)), .5, L_port, (.07, .06), name='port')
    sph(.035, (cx - .1, cy - .26, T0 + .31), crystal)
    bottle((cx + .1, cy - .1, T0), [(.075, 0), (.08, .03), (.06, .12), (.03, .18), (.02, .25), (.03, .26), (0, .26)], crystal, liquid((.6, .38, .1)), .55, L_amo, (.08, .07), name='amontillado')
    sph(.03, (cx + .1, cy - .1, T0 + .29), crystal)
    bottle((cx - .1, cy + .08, T0), [(.04, 0), (.042, .2), (.016, .26), (.014, .32), (0, .32)], green_glass, liquid((.3, .7, .25)), .7, L_abs, (.07, .06), name='absinthe')
    hot('absinthe', lathe([(.025, 0), (.004, .01), (.004, .05), (.032, .07), (.04, .14), (0, .14)], (cx + .1, cy + .14, T0), crystal),
        box((.13, .025, .003), (cx + .1, cy + .14, T0 + .145), mat('silver', (.8, .8, .78), metal=1, rough=.2), .001),
        box((.018, .018, .018), (cx + .1, cy + .14, T0 + .158), mat('sugar', (.95, .94, .9), rough=.8), .002))
    bottle((cx + .1, cy + .3, T0), [(.035, 0), (.035, .17), (.012, .2), (.012, .27), (0, .27)], brown_glass, liquid((.5, .1, .06)), .6, L_res, (.06, .07), name='resurrect')
    # bottom tray: the bottles, and the ethanol at the back
    bottle((cx - .1, cy - .28, B0), [(.04, 0), (.042, .2), (.018, .25), (.015, .32), (0, .32)], brown_glass, liquid((.4, .2, .08)), .7, L_mad, (.07, .06), name='madeira')
    bottle((cx + .1, cy - .2, B0), [(.05, 0), (.052, .17), (.03, .21), (.015, .25), (0, .25)], stoneware, None, 0, L_gin, (.07, .06), name='gin')
    bottle((cx - .1, cy + .02, B0), [(.04, 0), (.04, .19), (.014, .25), (.012, .3), (0, .3)], crystal, liquid((.45, .02, .08)), .65, L_cher, (.06, .06), name='cherry')
    bottle((cx + .1, cy + .06, B0), [(.04, 0), (.044, .16), (.018, .22), (.014, .28), (0, .28)], crystal, liquid((.5, .75, .15)), .6, L_char, (.07, .05), name='chartreuse')
    bottle((cx - .1, cy + .28, B0), [(.045, 0), (.045, .2), (.03, .23), (.022, .26), (0, .26)], crystal, liquid((.92, .95, .95)), .8, L_eth, (.075, .08), name='ethanol')
    bottle((cx + .1, cy + .3, B0), [(.05, 0), (.06, .06), (.06, .14), (.02, .2), (0, .2)], crystal, liquid((.3, .22, .35)), .6, L_dust, (.07, .06), name='dust')
    # the card catalogue and reference drawers
    cc = [box((.5, 1.3, 1.2), (RX - .27, 1.85, .6), wood, .01)]
    for r in range(6):
        for c in range(5):
            cc.append(box((.02, .22, .15), (RX - .53, 1.33 + c * .26, .15 + r * .19), wood, .004))
            cc.append(box((.004, .06, .025), (RX - .545, 1.33 + c * .26, .19 + r * .19), brass, .001))
            cc.append(sph(.012, (RX - .55, 1.33 + c * .26, .15 + r * .19), brass))
    hot('catalogue', *[o for o in cc if o.location.z > .6 or o is cc[0]])
    hot('drawers', *[o for o in cc if o.location.z <= .6 and o is not cc[0]])
    # ---------------------------------------------------------------- behind (y = -3.2): doors to the hall, the swinging bookcase
    BY = -D / 2
    door(BY, 'x', .7, 1.3, 2.5, mat('dbl', (.15, .07, .035), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.5), trim, brass, 'doors')
    sw = bookcase(-2.9, -.6, BY, 'x', .1, Hh - .25, 6, wood, 31)
    sw.append(box((.06, .06, .3), (-.66, BY + .3, 1.2), iron, .01))                                 # the hinge
    hot('swing', *sw)
    gas_sconce((2.2, BY + .02, 2.1), (0, 1), brass, mat('globe', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4)))
    # ---------------------------------------------------------------- left (x = -3): the tall window, the chained case
    LX = -W / 2
    window(LX, 'y', -1.3, 1.3, 2.4, .7, trim, curtain, name='window')
    seat = box((.5, 1.4, .45), (LX + .28, -1.3, .23), wood, .01); cush = box((.45, 1.3, .1), (LX + .3, -1.3, .5), leather, .04); hot('window', seat, cush)
    case = [box((.45, .05, 2.6), (LX + .24, .6, 1.35), wood, .008), box((.45, .05, 2.6), (LX + .24, 1.9, 1.35), wood, .008),
            box((.48, 1.36, .08), (LX + .25, 1.25, 2.68), wood, .012), box((.45, 1.3, .25), (LX + .24, 1.25, .125), wood, .01)]   # open-fronted, so the books show through the glass
    case += bookcase(.65, 1.85, LX + .02, 'y', .25, 2.5, 4, mat('dark', (.08, .05, .04), rough=.5), 41, depth=.36)
    case.append(box((.01, 1.2, 2.3), (LX + .48, 1.25, 1.38), crystal, 0))
    # the chain across the glass, and its padlock
    pts = [(LX + .5, .62, 2.3), (LX + .52, 1.0, 1.4), (LX + .52, 1.5, 1.4), (LX + .5, 1.88, 2.3)]
    before = set(bpy.data.objects)
    PB.chain(iron, pts, R=.03, r=.008)
    case += [o for o in bpy.data.objects if o not in before]
    case.append(box((.08, .03, .1), (LX + .55, 1.25, 1.32), brass, .01))
    hot('case', *case)
    # ---------------------------------------------------------------- light: the lamp, the sconce, a fire's glow, and a soft fill
    area((0, 0, Hh - .1), 220, 5, (1, .82, .62))
    area((0, -2.5, 2.2), 50, 3, (1, .8, .6), rot=(math.pi / 2, 0, 0))
    pl_ = point((-1.4, FY - 1.6, 2.2), 20, (1, .8, .55), .3); pl_.visible_glossy = False
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
