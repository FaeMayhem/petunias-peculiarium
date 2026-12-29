"""The landing in the realistic style (29 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_land.py) through roombake.adopt().

4.6 m square (15 ft), 3.3 m high, at the top of the hall's stairs. +y is north: the study and the bathroom. The left wall (-x) faces west: the tall window with its seat, and
Penelope's red door. The right wall: the arch to the Lodger Wing, the linen cupboard. Behind (-y): the stairs down to the hall, the ladder to the attic.

Put right, because you can walk round it now: the stairs start at the landing's edge and go down through an opening in the back wall to a half landing (the banister used to
run straight across the top of them, and the wall across the bottom); the ladder leans on its hatch and not through the wall; the arch really opens, on the passage the house
plan gives it (17 ft).

Light, one bake each: `gas` (a gasolier, the bracket between the doors, the one by the arch and the one down the passage), `lamp` (the oil lamp by the window), `below` (the hall's
light, up the stairs), `sky`. Three and the sky, so that the sun's bounce has the fourth place (step 17). The window's heading is 270.

    python3 tools/land_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library_bake as LB                  # its shelves and loose books (its setup() is overwritten by ours, below)
from roombake import *                     # noqa
import room3d_land as M
import props_furniture as PF
import props_cosy as PC
import props_china as CH

W, D, Hh = 4.6, 4.6, 3.3
SOURCES = ('gas', 'lamp', 'below', 'sky')
WIN = (.95, 1.3, .55, 2.2)                                               # along the left wall: middle, width, sill, height
WELL = (.02, 1.6, -D / 2, -.9)                                           # the stairwell
HATCH = (-1.9, -1.0, -D / 2, -1.45)
AY, AW, AT = 1.4, 1.1, 2.6                                                # the arch: middle, width, top
STANDS = {'door': ((-.72, -1.35, 1.55), (.35, 2.3, 1.35), 60),           # at the head of the stairs, facing the study's door and the bathroom's (the first stand)
          'study': ((-.45, 1.45, 1.5), (.35, -2.3, .95), 62),            # out of the study, looking back at the stairs and the ladder
          'bath': ((1.3, 1.4, 1.5), (-2.3, .35, 1.25), 62),              # out of the bathroom, looking at the window
          'arch': ((1.45, 1.2, 1.5), (-2.3, .5, 1.3), 62),               # in from the Lodger Wing
          'window': ((-.75, .6, 1.5), (2.3, .1, 1.3), 62),               # by the window, looking at the arch and the linen cupboard
          'penny': ((-1.35, -1.2, 1.5), (1.8, 1.3, 1.3), 62)}
TAPS = {'study': [-1.12, .12, D / 2 - .15, D / 2 + .1, 0, 2.45], 'bath': [.9, 2.0, D / 2 - .15, D / 2 + .1, 0, 2.3], 'arch': [W / 2 - .25, W / 2 + 3, AY - AW / 2 - .1, AY + AW / 2 + .1, 0, AT],
        'penny': [-W / 2 - .1, -W / 2 + .13, -1.98, -.82, 0, 2.3], 'stairs': [WELL[0], WELL[1], -D / 2 - 3, WELL[3], -2.5, 2.35], 'window': [-W / 2 - .05, -W / 2 + .06, .3, 1.6, .75, 2.75],
        'gasolier': [-.7, .5, -.2, 1.0, 2.15, 3.2], 'curtain0': [-W / 2 + .02, -W / 2 + .26, -.17, .25, .05, 3.0], 'curtain1': [-W / 2 + .02, -W / 2 + .26, 1.65, 2.1, .05, 3.0]}
SOLID = {'round': [[-W / 2 + .3, -.45, .36]], 'box': [[-.12, 1.75, -D / 2, -.68], [1.75, W / 2, -1.62, -.3], [-W / 2, -1.62, .05, 1.85], [-1.85, -1.05, -D / 2, -1.05]]}        # the lamp's table; the well and its rails, the cupboard, the window seat, the ladder
FINER = (('pic', 2.5), ('label', 2.5), ('carpet', 1.3), ('presscard', 2.), ('cosy', 1.2), ('china', 2.), ('pilebook', 1.6), ('bookmat', 1.3))
setup('land', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'The landing', 'heading': 270, 'strict': True, 'eyes': [(x / 10, y, z) for x in (1, 4, 8, 12, 15) for y in (-.95, -.7, -.5) for z in (1.35, 1.65)] + [(-1.5, y, 1.5) for y in (.2, .7, 1.2)]})
WOOD, TRIM = LB.WOOD, LB.TRIM


def press_png():
    from PIL import ImageDraw, ImageFont
    im = Image.new('RGB', (320, 220), (222, 214, 190)); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', n)
    d.rectangle((0, 0, 320, 64), fill=(120, 20, 24)); d.text((160 - d.textlength('PRESS', font=F(46)) / 2, 6), 'PRESS', font=F(46), fill=(236, 226, 200)); d.text((22, 84), 'P. PICKMAN', font=F(30), fill=(30, 24, 22)); d.line((22, 140, 298, 140), fill=(90, 80, 70), width=3); d.line((22, 175, 220, 175), fill=(90, 80, 70), width=3)
    p = os.path.join(TEX, 'land-press.png'); im.save(p); return p


def stairs(wood, trim, wall, ceil, brass, runner_m):
    """down to the half landing: ten steps, a carpet held by rods, the walls of the well, a rail either side; the hall's light comes up round the turn"""
    x0, x1, _, y0 = WELL; sw = x1 - x0; cx = (x0 + x1) / 2; n = 10; rise, run = .195, .27; o = []; st = []; yb = y0 - n * run; zb = -n * rise; BY = -D / 2
    for k in range(n):
        y, z = y0 - k * run, -(k + 1) * rise                                       # the tread's back edge, and its height
        if k < n - 1 or True: st.append(box((sw, run + .03, .035), (cx, y - run / 2 - .015 if k else y - run / 2, z - .0175), wood, .006))
        st.append(box((sw, .02, rise), (cx, y - .01, z + rise / 2), trim, 0))
        st.append(box((.86, run + .028, .01), (cx, y - run / 2 - .014, z + .005), runner_m, 0)); st.append(box((.86, .012, rise - .03), (cx, y - .026, z + rise / 2), runner_m, 0)); st.append(cyl(.0055, .94, (cx, y - .034, z + .017), brass, rot=(0, math.pi / 2, 0), verts=8, bevel=0))
    st.append(box((sw, .06, .05), (cx, y0 + .02, -.02), wood, .008))                  # the landing's own nosing
    for x, sd in ((x0, 1), (x1, -1)): st.append(box((.024, y0 - BY, .235), (x + sd * .011, (y0 + BY) / 2, -.1175), trim, .004))                  # boards round the well's edge, over the joint of floor and wall (a strip of sky showed through it, 29 Dec)
    # the half landing, the walls, the ceiling over it all
    xw = x0 - 1.7; o.append(box((x1 - xw, 1.25, .06), ((x1 + xw) / 2, yb - .625, zb - .03 - rise * 0), bpy.data.materials['floor'], 0))
    top = 2.7; H = top - zb
    o.append(box((.1, y0 - BY, -zb - .1), (x1 + .05, (y0 + BY) / 2, zb / 2 - .05), wall, 0)); o.append(box((.1, BY - yb + 1.3, H), (x1 + .05, (BY + yb - 1.25) / 2 - .025, zb + H / 2), wall, 0)); o.append(box((x1 - xw, .1, H), ((x1 + xw) / 2, yb - 1.3, zb + H / 2), wall, 0))       # the east wall, all the way down; the far wall
    o.append(box((.1, y0 - yb, -zb + .02 - .1), (x0 - .05, (y0 + yb) / 2, zb / 2 - .05), wall, 0)); o.append(box((.1, BY - yb + .05, top + .1), (x0 - .05, (BY + yb) / 2 - .025, top / 2 - .05), wall, 0))      # the west side: under the landing's floor, then up beyond the back wall
    o.append(box((x1 - xw, BY - yb + 1.3, .1), ((x1 + xw) / 2, (BY + yb - 1.3) / 2 - .1, top + .05), ceil, 0)); o.append(box((.1, 1.35, H), (xw - .05, yb - .65, zb + H / 2), wall, 0))
    for (sz, at) in (((x1 - xw, .03, .85), ((x1 + xw) / 2, yb - 1.235, zb + .42)), ((x1 - xw, .05, .16), ((x1 + xw) / 2, yb - 1.225, zb + .08)), ((x1 - xw, .06, .05), ((x1 + xw) / 2, yb - 1.22, zb + .87))): o.append(box(sz, at, wood if sz[2] > .2 else trim, .003))
    for k in range(5): o.append(box((.5, .02, .52), (xw + .35 + k * .65, yb - 1.215, zb + .46), wood, .01))
    ang = math.atan2(rise, run); L = math.hypot(n * run, n * rise)
    o.append(box((.03, L, .34), (x1 - .012, (y0 + yb) / 2, zb / 2 + .02), trim, .003, rot=(ang, 0, 0))); o.append(box((.03, L, .34), (x0 + .012, (y0 + yb) / 2, zb / 2 + .02), trim, .003, rot=(ang, 0, 0)))    # the strings
    o.append(cyl(.026, L * .97, (x1 - .07, (y0 + yb) / 2, zb / 2 + .88), wood, rot=(math.pi / 2 + ang, 0, 0), verts=14))                                                                              # a rail on the wall
    for t in (.12, .5, .88): o.append(cyl(.008, .07, (x1 - .035, y0 + (yb - y0) * t, zb * t + .86), brass, rot=(0, math.pi / 2, 0), verts=8, bevel=0))
    # round the well: a rail on its west side and on its east, a newel at the head of each; the way down is open
    bal = lambda x, y: lathe([(.021, 0), (.021, .06), (.012, .1), (.022, .24), (.014, .5), (.011, .74), (.019, .8), (.017, .9)], (x, y, 0), wood, segs=12)
    for x in (x0 - .05, x1 + .05):
        ys = [y0 - .1 - k * .125 for k in range(int((y0 - BY - .12) / .125))]; st += [bal(x, y) for y in ys]; st.append(box((.062, y0 - BY, .05), (x, (y0 + BY) / 2, .925), wood, .018)); st.append(box((.05, y0 - BY, .03), (x, (y0 + BY) / 2, .015), trim, .004))
        st.append(box((.1, .1, .96), (x, y0 + .03, .48), wood, .012)); st.append(box((.135, .135, .035), (x, y0 + .03, .975), wood, .01)); st.append(box((.128, .128, .16), (x, y0 + .03, .08), wood, .008)); st.append(lathe([(.03, 0), (.022, .015), (.05, .06), (.052, .085), (.034, .12), (.012, .135), (.0, .14)], (x, y0 + .03, .99), wood, segs=20))
    for x in (x0, x1): o.append(box((.13, .16, 2.42), (x, BY + .02, 1.21), trim, .015))                                                                  # the opening's posts and lintel
    o.append(box((sw + .3, .16, .16), (cx, BY + .02, 2.46), trim, .02))
    l = light('L_below', (x0 - .85, yb - .6, zb + 2.1), 80, (1, .75, .45), .2); l.data['quiet'] = 1
    M.hot('stairs', *st); return o


def ladder(wood, brass):
    """a fixed ladder with turned rungs, hooked on the hatch's edge; above it, the attic's dark and a few rafters"""
    y0, y1, z1 = -1.2, -1.86, Hh + .28; lean = math.atan2(y0 - y1, z1); L = math.hypot(y0 - y1, z1); o = []
    for x in (-1.68, -1.22): o.append(box((.04, .075, L), (x, (y0 + y1) / 2, z1 / 2), wood, .008, rot=(lean, 0, 0)))
    for k in range(11): z = .28 + k * .3; o.append(cyl(.017, .46, (-1.45, y0 + (y1 - y0) * z / z1, z), wood, rot=(0, math.pi / 2, 0), verts=12, bevel=0))
    a0, a1, b0, b1 = HATCH; mx, my = (a0 + a1) / 2, (b0 + b1) / 2; dk = bpy.data.materials['hatchdark']; tr = bpy.data.materials['trim']; o2 = []
    for (sz, at) in (((a1 - a0 + .16, .08, .05), (mx, b1 + .04, Hh - .02)), ((.08, b1 - b0 + .08, .05), (a0 - .04, my, Hh - .02)), ((.08, b1 - b0 + .08, .05), (a1 + .04, my, Hh - .02))): o2.append(box(sz, at, tr, .008))      # a moulding round the hatch
    for (sz, at) in (((.04, b1 - b0, .4), (a0 - .02, my, Hh + .2)), ((.04, b1 - b0, .4), (a1 + .02, my, Hh + .2)), ((a1 - a0, .04, .4), (mx, b1 + .02, Hh + .2)), ((a1 - a0, .04, .4), (mx, b0 - .02, Hh + .2))): o2.append(box(sz, at, wood, 0))
    o2.append(box((3.2, 3.2, .05), (mx, my, Hh + 1.7), dk, 0)); [o2.append(box((.09, 3.2, .16), (mx - .75 + k * .5, my, Hh + 1.55), wood, 0)) for k in range(4)]
    for (sz, at) in (((.05, 3.2, 1.8), (mx - 1.6, my, Hh + .9)), ((.05, 3.2, 1.8), (mx + 1.6, my, Hh + .9)), ((3.2, .05, 1.8), (mx, my - 1.6, Hh + .9)), ((3.2, .05, 1.8), (mx, my + 1.6, Hh + .9)), ((3.2 / 2 - (a1 - a0) / 2, 3.2, .04), (mx + .8 + (a1 - a0) / 4, my, Hh + .13))): o2.append(box(sz, at, dk, 0))      # the attic closed in, so no sky shows
    o2.append(box((a1 - a0 - .02, .035, b1 - b0), (mx, b1 + .06, Hh + .4 + (b1 - b0) / 2 - .05), wood, .004, rot=(-.12, 0, 0)))                      # its trap, thrown back
    M.hot('ladder', *o); return o2


def passage(wall, wood, trim, floor, ceil, brass, shade):
    """through the arch: the way to the Lodger Wing, 17 ft of it, and the dark of the wing beyond"""
    RX = W / 2; L = 5.3; c = RX + L / 2; y0, y1 = AY - AW / 2, AY + AW / 2; o = []
    for y, s in ((y0, -1), (y1, 1)):
        o.append(box((L, .1, AT + .15), (c, y + s * .05, (AT + .15) / 2), wall, 0)); o.append(box((L, .03, 1.0), (c, y - s * .015, .5), wood, 0)); o.append(box((L, .05, .18), (c, y - s * .025, .09), trim, 0)); o.append(box((L, .06, .05), (c, y - s * .03, 1.0), trim, 0)); o.append(box((L, .1, .1), (c, y - s * .05, AT + .1), trim, .01))
        for k in range(8): o.append(box((L / 8 - .13, .02, .6), (RX + (k + .5) * L / 8, y - s * .035, .54), wood, .01))
    o += [box((L, AW, .1), (c, AY, -.05), floor, 0), box((L, AW, .1), (c, AY, AT + .2), ceil, 0)]
    r = plane_img(carpet('landpass', .72, 4.9, (58, 14, 34), (92, 30, 52), (24, 30, 48)), .72, 4.9, (c + .1, AY, .006), (0, 0, math.pi / 2), name='carpetr', rough=.95); o.append(r)
    X = RX + L
    for y in (y0 - .02, y1 + .02): o.append(box((.2, .2, AT), (X, y, AT / 2), trim, .015))
    o += [box((.2, AW + .3, .25), (X, AY, AT + .02), trim, .015), box((5, 2.4, .1), (X + 2.5, AY, -.05), floor, 0), box((.1, 5, 3.3), (X + 5, AY, 1.65), wall, 0), box((5, 5, .1), (X + 2.5, AY, 3.3), ceil, 0)]
    g = sconce((RX + 2.65, y0 + .032, 2.0), (0, 1), brass, shade, 'L_gas5', 18); bpy.data.objects['L_gas5'].data['quiet'] = 1; return o + g


def build():
    backed(M); keep = {}
    M.window = lambda LX, axis, wt, ww, wh, sill, trim_, curt=None, name=None: keep.update(curt=curt, trim=trim_)
    G = {'front': [(-.5 - .625, -.5 + .625, 2.42), (1.45 - .55, 1.45 + .55, 2.27)], 'left': [(-1.4 - .575, -1.4 + .575, 2.27), (WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])], 'right': [(AY - AW / 2, AY + AW / 2, AT)], 'back': [(WELL[0], WELL[1], 2.4)]}
    look = {'wood': WOOD, 'trim': TRIM, 'studydoor': {**WOOD, 'col': (.08, .035, .022)}, 'wall': {'col': (.15, .105, .27)}, 'curt': {'col': (.26, .022, .05), 'rough': .85, 'sheen': .6}, 'reddoor': {'col': (.3, .02, .026), 'rough': .3}, 'floor': {'col': (.17, .085, .04)}}
    shell, brass = adopt(M, G, dado=1.0, rail=2.5, look=look, place=lambda loc, e: None, rose=False)
    B = bpy.data.materials; wall, wood, trim, floor, ceil = (B[k] for k in ('wall', 'wood', 'trim', 'floor', 'ceil')); LX, RX, FY, BY = -W / 2, W / 2, D / 2, -D / 2
    names = {o.name for o in shell}
    # out with what is remade: the stairs and their well, the ladder, the stand-in behind the arch, the cupboard, the lamp and its table, the seat
    drop(M, lambda o, lo, hi: o.name not in names and (lo[0] > RX - .001 or hi[1] < BY + .001 or lo[2] < -.3), keys=('stairs', 'ladder', 'linen', 'lamptable', 'seat', 'sconce0', 'sconce1', 'lamp'))
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'trim' and lo[0] > 2.0 and hi[1] - lo[1] < .3 and lo[1] > .5 and hi[2] > 2.6 and hi[2] - lo[2] > 2)      # the old posts, moved in to the opening
    drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'trim' and lo[0] > 2.0 and abs(hi[1] - lo[1] - 1.55) < .1 and lo[2] > 2.5); M.HOT.pop('arch', None)
    lab = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('label-linen-m',)]; [bpy.data.objects.remove(o) for o in lab]
    drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'platebrass' and lo[0] > 1.7 and lo[1] < 0)
    shell += under_window(LX, WIN, wall, wood, trim, 1.0)
    for y in (AY - AW / 2 - .1, AY + AW / 2 + .1): box((.16, .2, 2.72), (RX - .02, y, 1.36), trim, .02)
    box((.2, AW + .52, .2), (RX - .02, AY, 2.76), trim, .02); box((.24, AW + .6, .05), (RX - .02, AY, 2.88), trim, .015)
    door_plate('THE LODGERS', 'right', AY, z=2.755, w=.46, px=360, h=70)
    globe = glow('glow_gas_globe', (.95, .9, .78), (1, .78, .5), 2.5); shade = glow('glow_gas_shade', (.95, .9, .78), (1, .78, .5), 2.2)
    stairs(wood, trim, wall, ceil, brass, mat('stairrunner', (.17, .015, .035), rough=.95, sheen=.5, tex=gen_textures()['nap'], scale=1.6, amt=.35))
    ladder(wood, brass); passage(wall, wood, trim, floor, ceil, brass, shade)

    # ---------------------------------------------------------------- the window and its seat
    M.hot('sash', *open_window(M, LX, WIN, trim, brass, keep['curt'], cw=.4, floor=.03)); T = gen_textures(); PC.textures(T)
    y0, y1 = WIN[0] - .72, WIN[0] + .72; dp = .52
    LB.shelving(LX, 'y', y0, y1, [.075, .4], wood, 77, dp - .1, ups=2); seat = [box((dp, y1 - y0 + .06, .04), (LX + dp / 2 + .01, WIN[0], .432), wood, .01), box((dp - .06, y1 - y0, .07), (LX + dp / 2 - .02, WIN[0], .035), trim, .005)]
    seat += PF.cushion((y1 - y0 - .02, dp - .06, .11), (LX + dp / 2 + .015, WIN[0], .5), math.pi / 2, mat('seatpad', (.12, .035, .15), rough=.85, sheen=.7, tex=T['nap'], scale=2.4, amt=.3), .3)
    gold = mat('cordgold', (.55, .36, .1), rough=.6, sheen=.3)
    for k, (pr, sz, y, lean, turn) in enumerate((('roses', .4, .5, .3, .5), ('peacock', .42, 1.42, .3, -.55), ('morris', .34, 1.14, .42, -.2))):
        M_ = Matrix.Translation((LX + (.2 if k < 2 else .3), y, .55 + sz * .47)) @ Matrix.Rotation(math.pi / 2 + turn, 4, 'Z') @ Matrix.Rotation(-lean, 4, 'X') @ Matrix.Rotation(.05 * (k - 1), 4, 'Y')
        seat += PC.pillow(sz, M_, PC.cloth('cosy-' + pr, getattr(PC, pr)()), gold, thick=.15, seed=k + 2, tass=k < 2)
    M.hot('seat', *seat); M.hot('seatbook', *LB.spread(LX + .36, .82, 1.25, .13, .2, 9))
    # the oil lamp, on its little round table under the portrait
    tx, ty, tz = LX + .27, -.45, .7; tb = [lathe([(0, tz - .025), (.2, tz - .025), (.215, tz - .015), (.215, tz - .006), (.205, tz), (0, tz)], (tx, ty, 0), wood, segs=36), lathe([(.05, .2), (.06, .23), (.03, .27), (.022, .32), (.034, .4), (.02, .5), (.018, .6), (.05, tz - .025)], (tx, ty, 0), wood, segs=20)]
    for k in range(3):
        a = k * 2.094 + .5; tb.append(CH.tube(CH.smooth([(tx + r * math.cos(a), ty + r * math.sin(a), z) for r, z in ((.03, .24), (.09, .2), (.14, .1), (.185, .025), (.205, .018))], 4), [.02, .017, .014, .013, .016], wood, 10, 'leg'))
    tb += [lathe([(.07, 0), (.075, .012), (.03, .03), (.02, .08), (.05, .11), (.066, .15), (.05, .19), (.02, .2), (.024, .23)], (tx, ty, tz), brass, segs=28), lathe([(.03, .235), (.12, .238), (.122, .245), (.03, .246)], (tx, ty, tz), brass, segs=28)]
    sh = glow('glow_lamp_shade', (.95, .88, .7), (1, .72, .4), 1.9, rough=.4); g = lathe([(.118, .245), (.128, .27), (.12, .32), (.09, .37), (.055, .4), (.05, .405)], (tx, ty, tz), sh, segs=32); g.visible_shadow = False
    tb += [g, cyl(.024, .16, (tx, ty, tz + .46), mat('clearglass', (.62, .68, .66), rough=.03, transmission=1., coat=1.), verts=18, bevel=0)]; tb[-1].visible_shadow = False
    M.hot('lamptable', *tb); light('L_lamp', (tx, ty, tz + .32), 15, (1, .7, .4), .06)
    LB_pic = plane_img(press_png(), .1, .069, (LX + .131, -1.12, 1.5), (math.pi / 2, .06, math.pi / 2), name='presscard', rough=.8); drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'presscard' and o.name != LB_pic.name)

    # ---------------------------------------------------------------- the linen cupboard, made as one is made
    lc = PF.panel_case((1.16, .44, 2.42), (RX - .235, -.97, 0), -math.pi / 2, wood, cols=2, rows=1, pull_m=brass, cornice=.1, plinth=.12); M.hot('linen', *lc)
    im = label_png('LINEN', bg=(176, 136, 64), fg=(50, 30, 10), w=240, h=70); M.hot('linen', M.plane_img(im, .22, .064, (RX - .5, -.97, 2.352), (math.pi / 2, 0, -math.pi / 2)))
    plane_img(carpet('land', 1.75, 2.35, (24, 26, 52), (52, 48, 92), (84, 20, 36)), 1.75, 2.35, (-.32, .62, .008), (0, 0, 0), name='carpet', rough=.95)

    # ---------------------------------------------------------------- the lights
    gasolier((-.1, .4, 2.42), brass, globe, Hh, watts=36); lathe([(.36, 0), (.34, -.015), (.26, -.03), (.2, -.02), (.12, -.045), (.05, -.06), (.0, -.06)][::-1], (-.1, .4, Hh - .003), mat('rose', (.6, .55, .46), rough=.85), segs=48)
    M.hot('sconce0', *sconce((.5, FY - .006, 2.0), (0, -1), brass, shade, 'L_gas3', 17)); M.hot('sconce1', *sconce((RX - .006, .32, 2.1), (-1, 0), brass, shade, 'L_gas4', 17))
    boxes_from_hot(M, skip=('study', 'bath', 'penny', 'arch', 'stairs', 'sash', 'window')); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
