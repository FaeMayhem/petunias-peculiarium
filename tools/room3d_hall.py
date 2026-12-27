"""The hall, rebuilt in 3D (16 Dec 2026, Marie: "remodel everything in Blender"; "coats on hooks... real fabric folds";
"update the rules card to match the house rules elsewhere"; "telephones, speaking tubes").

You stand in the middle of a long ground-floor hall on an encaustic tiled floor.
Ahead: the front door with its fanlight and side lights; the hall stand with Petunia's black coat and her plum opera cape
(cloth-simulated); the framed house rules; the visitors' book on its stand; an umbrella stand.
Right: the music room door, the china cupboard of members' cups under the brass Lantern & Lancet plate, the map room door.
Behind: the stairs going up through an arch, and the cellar door beside them.
Left: the green baize door to the kitchen, the double doors to the library, the longcase clock, the telephone and a speaking tube.

Run:  python3 tools/room3d_hall.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py hall
"""
import sys, os, math, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
from PIL import Image, ImageDraw, ImageFont

ROOM = 'hall'
W, D, Hh = 3.8, 9.0, 3.7
EYE = (0, 0, 1.55)
ROOT_ = os.path.dirname(HERE)

def rules_png():
    js = open(os.path.join(ROOT_, 'assets', 'rooms.js'), encoding='utf-8').read()
    m = re.search(r"var RULES = \[(.*?)\];", js, re.S); rules = re.findall(r"'((?:[^'\\]|\\.)*)'", m.group(1))
    im = Image.new('RGB', (600, 800), (232, 222, 196)); d = ImageDraw.Draw(im)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 40); F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 19)
    F3 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 22)
    d.rectangle((10, 10, 590, 790), outline=(90, 40, 30), width=4); d.rectangle((20, 20, 580, 780), outline=(90, 40, 30), width=1)
    d.text((300 - d.textlength('HOUSE RULES', font=F) / 2, 40), 'HOUSE RULES', font=F, fill=(90, 30, 24)); y = 110
    for k, r in enumerate(rules):
        words = (str(k + 1) + '.  ' + r).split(); line = ''
        for w in words:
            if d.textlength(line + ' ' + w, font=F2) > 500: d.text((50, y), line.strip(), font=F2, fill=(40, 26, 20)); y += 26; line = '    '
            line += ' ' + w
        d.text((50, y), line.strip(), font=F2, fill=(40, 26, 20)); y += 36
    d.text((330, 730), 'P. Pickman, landlady', font=F3, fill=(90, 30, 24))
    p = os.path.join(TEX, 'rules.png'); im.save(p); return p

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.32, .06, .06), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.4, bump=.12)
    wood = mat('wood', (.2, .11, .05), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5, bump=.06)
    trim = mat('trim', (.14, .07, .035), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = img_floor_mat(tiles_png(), 1.6)
    ceil = mat('ceil', (.62, .56, .46), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15, bump=.02)
    runner = mat('runner', (.35, .04, .05), rough=.95, sheen=.6, tex=T['nap'], scale=1.4, amt=.35)
    runb = mat('runb', (.12, .1, .2), rough=.9, sheen=.4, tex=T['nap'], scale=1.4, amt=.3)
    baize = mat('baize', (.05, .2, .08), rough=.95, sheen=.7, tex=T['nap'], scale=2, amt=.3)
    glass = mat('glass', (.9, .95, 1), rough=.02, transmission=1)
    globe = mat('globe', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4))
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    china = mat('china', (.9, .88, .83), rough=.2, coat=.6)
    paper = mat('paper', (.86, .8, .66), rough=.9)
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=1.0, rail=2.5, gaps={'back': (-1.6, .1, 2.62)})   # the stair arch is open (20 Dec: the wall had sealed the stairs off)
    # the runner down the hall
    box((1.3, D - .6, .012), (0, 0, .006), runb, 0); box((1.15, D - .8, .016), (0, 0, .009), runner, 0)
    # ---------------------------------------------------------------- ahead (y = +4.5): the front door
    FY = D / 2
    door(FY, 'x', 0, 1.15, 2.45, mat('frontdoor', (.08, .05, .04), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.7), trim, brass, 'frontdoor')
    fan = [box((1.5, .1, .55), (0, FY - .03, 2.85), trim, .01)]
    for k in range(7):                                                    # the fanlight: glazing bars like a sunrise
        a = math.pi * (k + .5) / 7; fan.append(box((.02, .02, .45), (math.cos(a) * .2, FY - .09, 2.65 + math.sin(a) * .2), brass, .002, rot=(0, math.pi / 2 - a, 0)))
    fan.append(box((1.3, .02, .4), (0, FY - .07, 2.85), mat('fanglass', (1, .85, .55), rough=.1, transmission=.6, emit=((1, .8, .5), 1.5)), 0))
    for sx in (-1, 1):                                                    # leaded side lights, amber and lit from the porch lamp outside
        fan.append(box((.3, .04, 2.2), (sx * .82, FY - .06, 1.2), mat('side', (.45, .3, .15), rough=.15, coat=1, emit=((1, .7, .35), .28)), .004))
        for z in (.35, .75, 1.15, 1.55, 1.95): fan.append(box((.3, .05, .015), (sx * .82, FY - .08, z), brass, .002))
        fan.append(box((.015, .05, 2.2), (sx * .82, FY - .08, 1.2), brass, .002))
        for k in range(5): fan.append(box((.04, .05, .04), (sx * .82, FY - .085, .55 + .4 * k), mat('jewel%d' % (k % 2), (.6, .05, .08) if k % 2 else (.1, .2, .5), rough=.1, emit=((.8, .1, .1) if k % 2 else (.2, .3, .8), .6)), .01, rot=(0, math.pi / 4, 0)))
    hot('frontdoor', *fan)
    # the hall stand: a mirror, hooks, a seat; Petunia's coat and her opera cape, hung by their loops
    hx = -1.35; stand = [box((.7, .3, .45), (hx, FY - .2, .25), wood, .015), box((.08, .08, 2.1), (hx - .32, FY - .1, 1.05), wood, .01), box((.08, .08, 2.1), (hx + .32, FY - .1, 1.05), wood, .01)]
    stand.append(box((.72, .05, .08), (hx, FY - .1, 2.12), wood, .01)); stand.append(box((.5, .02, .7), (hx, FY - .06, 1.55), mat('mirror', (.85, .86, .88), metal=1, rough=.05), .004))
    for sx in (-.25, .25): stand.append(sph(.03, (hx + sx, FY - .16, 1.98), brass))
    stand += hung_coat((hx - .25, FY - .3, 1.98), (.012, .01, .014), length=1.15, sheen=.12)
    stand += hung_coat((hx + .25, FY - .3, 1.98), (.18, .03, .12), length=.95, flare=.3, sleeves=False, lining=(.7, .6, .4))
    stand.append(lathe([(.0, 0), (.17, .01), (.17, .09), (.05, .12), (.02, .13)], (hx + .25, FY - .3, 2.0), mat('hat', (.02, .02, .02), rough=.6)))   # her hat on the peg
    for k, (a_, t_) in enumerate(((.5, .1), (-.7, -.15))):                                    # her hat pins, through the crown, 9 inches and more (Marie, 16 Dec)
        stand.append(cyl(.0015, .26, (hx + .25, FY - .3, 2.07 + .01 * k), brass, rot=(math.pi / 2 + t_, 0, a_), verts=8))
        stand.append(sph(.009, (hx + .25 - .12 * math.sin(a_), FY - .3 + .12 * math.cos(a_), 2.07 + .01 * k + .12 * math.sin(t_)), mat('pinhead%d' % k, (.02, .02, .02) if k else (.85, .8, .7), rough=.1, coat=1)))
    hot('coats', *stand)
    # the house rules, framed; the visitors' book on its stand; an umbrella stand
    frame_pic(rules_png(), .5, .66, (1.25, FY - .06, 1.75), (math.pi / 2, 0, 0), brass, name='rules')
    bk = [lathe([(.18, 0), (.12, .05), (.035, .1), (.03, .9), (.05, .94)], (1.15, FY - .45, 0), wood), box((.46, .34, .04), (1.15, FY - .45, .98), wood, .01, rot=(-.3, 0, 0))]
    for sx in (-1, 1): bk.append(box((.21, .28, .025), (1.15 + sx * .11, FY - .45, 1.02), paper, .006, rot=(-.3, sx * .06, 0)))
    bk.append(cyl(.004, .18, (1.32, FY - .4, 1.07), mat('quill', (.9, .88, .84), rough=.7), rot=(.6, .3, 0)))
    hot('book', *bk)
    um = [cyl(.14, .55, (.78, FY - .3, .28), mat('umb', (.3, .35, .3), rough=.3, coat=.6))]
    um.append(cyl(.012, .9, (.74, FY - .3, .7), mat('cane', (.05, .03, .02)), rot=(.1, -.08, 0))); um.append(cyl(.015, .85, (.82, FY - .32, .68), mat('ub', (.02, .02, .02)), rot=(-.08, .1, 0)))
    hot('umbrella', *um)
    # ---------------------------------------------------------------- right (x = +1.9): music room, the china cupboard, map room
    RX = W / 2
    door(RX, 'y', -2.9, .95, 2.2, wood, trim, brass, 'musicdoor')
    plane_img(label_png('MUSIC ROOM', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=60), .4, .08, (RX - .05, -2.9, 2.42), (math.pi / 2, 0, -math.pi / 2))
    door(RX, 'y', 2.9, .95, 2.2, wood, trim, brass, 'mapdoor')
    plane_img(label_png('MAP ROOM', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=60), .4, .08, (RX - .05, 2.9, 2.42), (math.pi / 2, 0, -math.pi / 2))
    cb = [box((.45, 1.7, 2.3), (RX - .23, 0, 1.15), wood, .015), box((.5, 1.8, .12), (RX - .25, 0, 2.36), trim, .02)]
    for k, z in enumerate((1.05, 1.5, 1.95)):
        cb.append(box((.4, 1.6, .025), (RX - .24, 0, z), wood, .004))
        o = box((.05, 1.5, .3), (RX - .45, 0, z + .17), glass, 0); o.hide_render = True; hot('cups%d' % (k + 1), o)
    cb.append(box((.01, 1.56, 1.36), (RX - .47, 0, 1.55), glass, 0))
    for sy in (-.4, .4): cb.append(box((.02, .02, 1.36), (RX - .47, sy, 1.55), wood, .002))
    for k in range(2):
        cb.append(box((.02, .78, .7), (RX - .465, -.4 + k * .8, .42), wood, .01))
    cb += [cyl(.09, .012, (RX - .32, -.55 + k * .55, 1.075), china) for k in range(3)]
    hot('cupboard', *cb)
    pl = box((.02, .7, .1), (RX - .5, 0, 2.5), brass, .004)
    pltxt = plane_img(label_png('LANTERN & LANCET', bg=(176, 136, 64), fg=(50, 30, 10), w=420, h=60), .66, .09, (RX - .515, 0, 2.5), (math.pi / 2, 0, -math.pi / 2))
    hot('plate', pl, pltxt)
    # ---------------------------------------------------------------- behind (y = -4.5): the stairs up, through an arch; the cellar door
    BY = -D / 2; sx0, sx1 = -1.6, .1; sw = sx1 - sx0; scx = (sx0 + sx1) / 2
    hold = bpy.data.materials.new('void'); hold.use_nodes = True
    stairs = []
    # the stairwell beyond: walls, treads with risers and a runner, a balustrade, light from the landing above
    nst = 16; rise = 3.2 / nst; run = .27
    for k in range(nst):
        y = BY - .05 - k * run; z = k * rise
        stairs.append(box((sw, run + .02, .04), (scx, y - run / 2, z + rise), wood, .006))
        stairs.append(box((sw, .02, rise), (scx, y, z + rise / 2), trim, .002))
        stairs.append(box((.75, run + .02, .012), (scx, y - run / 2, z + rise + .025), runner, 0))
        stairs.append(box((.75, .015, rise), (scx, y - .012, z + rise / 2), runner, 0))
        stairs.append(cyl(.004, .8, (scx, y - .02, z + rise + .04), brass, rot=(0, math.pi / 2, 0)))       # stair rods
        stairs.append(lathe([(.02, 0), (.025, .1), (.015, .4), (.022, .75), (.02, .85)], (sx1 - .08, y - run / 2, z + rise), wood))
    stairs.append(box((.08, nst * run + .3, .08), (sx1 - .08, BY - nst * run / 2, 1.9), wood, .02, rot=(math.atan2(rise, run), 0, 0)))
    for xx in (sx0 - .05, sx1 + .05): stairs.append(box((.1, nst * run + 1, 4.5), (xx, BY - nst * run / 2 - .3, 2.25), wall, 0))
    stairs.append(box((sw + .2, .1, 4), (scx, BY - nst * run - .45, 5.2), wall, 0))
    stairs.append(box((sw + .2, nst * run + 1, .1), (scx, BY - nst * run / 2 - .3, 6.2), ceil, 0))
    point((scx, BY - nst * run + .2, 4.6), 60, (1, .75, .45), .3)
    # the arch in the hall wall
    for xx in (sx0 - .07, sx1 + .07): stairs.append(box((.14, .16, 2.6), (xx, BY + .04, 1.3), trim, .02))
    stairs.append(box((sw + .3, .16, .16), (scx, BY + .04, 2.7), trim, .02))
    hot('stairs', *stairs)
    door(BY, 'x', 1.15, .8, 1.9, mat('cellardoor', (.12, .08, .06), rough=.5, tex=T['woodv'], scale=1, amt=.5), trim, brass, 'cellar')
    hot('cellar', box((.6, .02, .05), (1.15, BY + .1, 1.0), iron, .004), box((.6, .02, .05), (1.15, BY + .1, .5), iron, .004))
    plane_img(label_png('CELLAR', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=60), .3, .06, (1.15, BY + .06, 2.05), (math.pi / 2, 0, math.pi))
    # ---------------------------------------------------------------- left (x = -1.9): baize door, library doors, the clock, the telephone
    LX = -W / 2
    door(LX, 'y', -3.0, .95, 2.2, baize, trim, brass, 'baize')
    for zz in (.6, 1.1, 1.6, 2.0):
        for yy in (-3.38, -3.0, -2.62): sph(.012, (LX + .085, yy, zz), brass)
    door(LX, 'y', 0, 1.5, 2.5, mat('libdoor', (.15, .07, .035), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.5), trim, brass, 'libdoors')
    for sy in (-.37, .37): hot('libdoors', box((.012, .5, .9), (LX + .09, sy, 1.75), mat('etched', (.85, .87, .85), rough=.35, transmission=.6), .004))
    plane_img(label_png('THE LIBRARY', 'and the séance parlor beyond', bg=(176, 136, 64), fg=(50, 30, 10), w=420, h=100), .7, .17, (LX + .05, 0, 2.8), (math.pi / 2, 0, math.pi / 2))
    # (Marie, 26 Dec: bring the front parlor to the front of the house) the front parlor's door, between the library doors and
    # the clock, which moves a step nearer the front door to make room
    door(LX, 'y', 1.45, .95, 2.2, wood, trim, brass, 'parlordoor')
    plane_img(label_png('FRONT PARLOR', bg=(176, 136, 64), fg=(50, 30, 10), w=300, h=60), .4, .08, (LX + .05, 1.45, 2.42), (math.pi / 2, 0, math.pi / 2))
    # the longcase clock
    cy_ = 2.55; ck = [box((.3, .5, .5), (LX + .2, cy_, .25), wood, .015), box((.24, .38, 1.1), (LX + .17, cy_, 1.05), wood, .01), box((.32, .5, .55), (LX + .2, cy_, 1.88), wood, .015)]
    ck.append(cyl(.18, .01, (LX + .37, cy_, 1.88), mat('dial', (.92, .88, .78), rough=.4), rot=(0, math.pi / 2, 0)))
    for h in range(12): a = h * math.pi / 6; ck.append(box((.005, .012, .03), (LX + .38, cy_ + .15 * math.sin(a), 1.88 + .15 * math.cos(a)), mat('ink', (.05, .03, .02)), 0))
    ck.append(box((.005, .01, .12), (LX + .385, cy_ + .02, 1.92), iron, 0, rot=(.4, 0, 0))); ck.append(box((.005, .01, .08), (LX + .385, cy_ - .02, 1.86), iron, 0, rot=(-1.2, 0, 0)))
    ck.append(cyl(.06, .01, (LX + .3, cy_, .95), brass, rot=(0, math.pi / 2, 0))); ck.append(box((.004, .006, .5), (LX + .3, cy_, 1.25), brass, 0))
    ck.append(lathe([(.0, 0), (.06, .04), (.04, .12), (.0, .16)], (LX + .2, cy_, 2.16), wood))
    hot('clock', *ck)
    # the telephone on a little wall shelf, and the speaking tube with its whistle
    ph = [box((.25, .4, .03), (LX + .13, 3.4, 1.12), wood, .006), lathe([(.06, 0), (.05, .02), (.015, .05), (.013, .28), (.03, .3), (.035, .33)], (LX + .13, 3.35, 1.135), mat('bakelite', (.02, .02, .02), rough=.3, coat=.8))]
    ph.append(cyl(.025, .1, (LX + .16, 3.52, 1.3), mat('rec', (.03, .03, .03), rough=.3), rot=(0, .3, 0)))
    ph.append(box((.06, .16, .22), (LX + .03, 3.4, 1.55), wood, .01))                                  # the bell box
    for sy in (-.04, .04): ph.append(sph(.03, (LX + .07, 3.4 + sy, 1.6), brass))
    hot('phone', *ph)
    tube = [cyl(.018, 1.5, (LX + .05, 3.9, 2.0), brass), cyl(.04, .05, (LX + .08, 3.9, 1.3), brass, rot=(0, math.pi / 2, 0), r2=.025)]
    tube.append(cyl(.01, .03, (LX + .12, 3.9, 1.3), mat('whistle', (.8, .8, .78), metal=1, rough=.2), rot=(0, math.pi / 2, 0)))
    tube.append(plane_img(label_png('TUNNELS', bg=(176, 136, 64), fg=(50, 30, 10), w=240, h=60), .14, .035, (LX + .03, 3.9, 1.42), (math.pi / 2, 0, math.pi / 2)))
    hot('tube', *tube)
    # ---------------------------------------------------------------- light: a hall lantern, sconces, a soft fill
    lan = [cyl(.01, .9, (0, 0, Hh - .45), brass)]
    lan.append(box((.32, .32, .45), (0, 0, Hh - 1.15), mat('langlass', (1, .85, .6), rough=.15, transmission=.6, emit=((1, .78, .5), 3)), .01))
    for sx in (-1, 1):
        for sy in (-1, 1): lan.append(box((.03, .03, .5), (sx * .16, sy * .16, Hh - 1.15), brass, .004))
    lan.append(lathe([(.22, 0), (.0, .15)], (0, 0, Hh - .92), brass))
    point((0, 0, Hh - 1.15), 45, (1, .76, .48), .1); lamp_at('lamp', (0, 0, Hh - 1.15), 1.3)
    hot('lantern', *lan)
    gas_sconce((RX - .02, -1.5, 1.95), (-1, 0), brass, globe); gas_sconce((RX - .02, 1.5, 1.95), (-1, 0), brass, globe)
    gas_sconce((LX + .02, -1.5, 1.95), (1, 0), brass, globe)
    area((0, 0, Hh - .1), 160, 3.5, (1, .82, .62)); area((0, 3.5, 2.6), 40, 2, (1, .8, .6), rot=(-math.pi / 2, 0, 0)); area((0, -3.5, 2.6), 40, 2, (1, .8, .6), rot=(math.pi / 2, 0, 0))
    settle_cloth(70)
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
