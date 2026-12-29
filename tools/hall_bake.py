"""The front hall in the realistic style (28 Dec 2026, segment 3 of the rebuild): the second room after the parlor, and the first to
use the shared machinery in tools/roombake.py.

The plan is the hall's (tools/room3d_hall.py): a long ground-floor hall, 3.8 by 9 m, on an encaustic tiled floor, the front door with
its fanlight and leaded side lights at +y (north), the hall stand with Petunia's coat and cape, the house rules, the visitors' book,
the umbrella stand; the music room and map room doors and the china cupboard under the Lantern & Lancet plate on the right (east);
the stairs up through an arch and the cellar door behind (south); the baize door, the library's double doors, the front parlor's
door, the longcase clock, the telephone and the speaking tube on the left (west). Every door is where the neighbouring room's
plan has it, so both sides agree (the parlor's door is 3.05 m back from the front of the house).

Light, one bake each: `gas` (the hall lantern), `sconce` (three gas brackets), `stair` (the landing's lamp, down the stairwell),
`sky` (daylight through the fanlight and the side lights, white; the page tints it by the hour). The hall keeps a dim light at all
hours (Petunia's hours, assets/hours.js).

    python3 tools/hall_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_glass as GL, props_china as CH
import props_furniture as PF
from room3d_hall import rules_png

W, D, Hh = 3.8, 9.0, 3.7
FY, BY, RX, LX = D / 2, -D / 2, W / 2, -W / 2
SOURCES = ('gas', 'sconce', 'stair', 'sky')
# the doors, by the plan: (wall, along, width, height). The parlor's door is 3.05 m back from the front: FY - 3.05 = 1.45
DOORS = {'frontdoor': ('front', 0, 1.15, 2.45), 'musicdoor': ('right', -2.9, .95, 2.2), 'mapdoor': ('right', 2.9, .95, 2.2), 'cellar': ('back', 1.15, .8, 1.9),
         'baize': ('left', -3.0, .95, 2.2), 'diningdoor': ('left', -1.55, .95, 2.2), 'libdoors': ('left', 0, 1.5, 2.5), 'parlordoor': ('left', 1.45, .95, 2.2)}
ARCH = (-1.6, .1, 2.62)                                                  # the stair arch in the back wall: from, to, top
STANDS = {'door': ((0, 3.5, 1.5), (0, -4.5, 1.1), 52),                   # just inside the front door, looking down the hall (the first stand)
          'parlordoor': ((LX + .95, 1.45, 1.5), (1.0, 4.5, 1.15), 60),    # just inside the parlor's door, looking up the hall to the front door
          'musicdoor': ((RX - .95, -2.9, 1.5), (-1.2, 4.5, 1.15), 60),    # just inside the music room's door, looking up the hall
          'stairs': ((-.75, -3.5, 1.5), (0, 4.5, 1.2), 52),              # at the foot of the stairs, looking to the front door
          'middle': ((.4, -.5, 1.5), (-1.9, 1.3, 1.3), 60)}              # by the cupboard, looking at the parlor door and the clock
def dbox(k, depth=.15):
    wall, t, w, h = DOORS[k]
    if wall == 'front': return [t - w / 2 - .1, t + w / 2 + .1, FY - depth, FY + .1, 0, h + .1]
    if wall == 'back': return [t - w / 2 - .1, t + w / 2 + .1, BY - .1, BY + depth, 0, h + .1]
    if wall == 'right': return [RX - depth, RX + .1, t - w / 2 - .1, t + w / 2 + .1, 0, h + .1]
    return [LX - .1, LX + depth, t - w / 2 - .1, t + w / 2 + .1, 0, h + .1]
TAPS = {k: dbox(k) for k in DOORS}
TAPS.update({'stairs': [ARCH[0] - .1, ARCH[1] + .1, BY - 1.2, BY + .1, 0, ARCH[2]], 'coats': [-1.75, -.95, FY - .55, FY, 0, 2.25], 'rules': [.95, 1.55, FY - .12, FY, 1.35, 2.15],
             'book': [.85, 1.45, FY - .75, FY - .15, 0, 1.15], 'umbrella': [.6, .98, FY - .5, FY - .1, 0, .95], 'cupboard': [RX - .5, RX, -.9, .9, 0, 2.42], 'plate': [RX - .55, RX - .45, -.36, .36, 2.44, 2.56],
             'clock': [LX, LX + .42, 2.28, 2.82, 0, 2.3], 'phone': [LX, LX + .3, 3.15, 3.65, 1.05, 1.7], 'tube': [LX, LX + .16, 3.8, 4.0, 1.2, 2.75], 'lantern': [-.2, .2, -.2, .2, Hh - 1.45, Hh - .4],
             'sconce0': [RX - .3, RX, -1.65, -1.35, 1.9, 2.25], 'sconce1': [RX - .3, RX, 1.35, 1.65, 1.9, 2.25], 'sconce2': [LX, LX + .3, -2.4, -2.1, 1.9, 2.25]})
SOLID = {'round': [[.78, FY - .3, .18], [1.15, FY - .45, .22]],          # the umbrella stand, the book's stand
         'box': [[-1.75, -.95, FY - .55, FY], [RX - .55, RX, -.95, .95], [LX, LX + .45, 2.25, 2.85], [LX, LX + .35, 3.15, 3.65]]}   # the hall stand, the cupboard, the clock, the telephone's shelf
FINER = (('rules', 2.5), ('pic', 2.5), ('dial', 3.), ('tiles', 1.3), ('china', 2.6), ('clearglass', .6), ('label', 2.), ('plate', 2.), ('etched', 1.6))
setup('hall', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door',
      extra={'name': 'The front hall', 'eyes': [(x, FY - .4, z) for x in (-.4, 0, .4) for z in (1.2, 1.6)] + [(-.75, BY + .3, 1.5)]})


def etched_png():
    """etched glass with a dark library behind it: a frosted field with a clear border, corner stars and a tall urn of ferns, drawn in code"""
    import numpy as np, cv2
    w, h = 500, 1500; im = np.full((h, w), 118, np.uint8); clear, frost = 46, 118; A = cv2.LINE_AA
    cv2.rectangle(im, (0, 0), (w, h), clear, 34); cv2.rectangle(im, (44, 44), (w - 45, h - 45), clear, 5); cv2.rectangle(im, (62, 62), (w - 63, h - 63), 150, 2)
    for (x, y) in ((95, 95), (w - 95, 95), (95, h - 95), (w - 95, h - 95)):
        for k in range(8): a = k * math.pi / 4; cv2.line(im, (x, y), (int(x + 26 * math.cos(a)), int(y + 26 * math.sin(a))), clear, 4, A)
    cx = w // 2
    def frond(x, y, a, L):                                                              # a fern: a bent stem with leaflets either side
        for i in range(26):
            t = i / 25; aa = a + t * t * (.9 if a > -math.pi / 2 else -.9); x += math.cos(aa) * L / 26; y += math.sin(aa) * L / 26; r = 30 * math.sin(math.pi * min(1, t * 1.05)) ** .7 + 3
            for sd in (-1, 1): b = aa + sd * 1.05; cv2.ellipse(im, (int(x + math.cos(b) * r / 2), int(y + math.sin(b) * r / 2)), (int(r / 2), 4), math.degrees(b), 0, 360, 176 if (i + (sd > 0)) % 2 else 156, -1, A)
    for (a, L) in ((-1.57, 560), (-1.25, 520), (-1.89, 520), (-.95, 430), (-2.19, 430), (-.6, 330), (-2.54, 330)): frond(cx, 960, a, L)
    prof = [(70, 960), (86, 975), (60, 1000), (92, 1060), (88, 1120), (48, 1190), (26, 1220), (26, 1260), (74, 1290), (74, 1310)]
    P = np.array([(cx - r, y) for r, y in prof] + [(cx + r, y) for r, y in reversed(prof)], np.int32); cv2.fillPoly(im, [P], 168, A); cv2.polylines(im, [P], True, clear, 4, A)
    for y in (1040, 1100): cv2.line(im, (cx - 84, y), (cx + 84, y), clear, 3, A)
    im = cv2.GaussianBlur(im, (0, 0), 1.2).astype(np.float32) * (1 + np.random.default_rng(3).normal(0, .03, (h, w))); g = im * np.linspace(1.08, .86, h)[:, None]
    out = np.clip(np.stack([g * .8, g * .92, g], -1), 0, 255).astype(np.uint8); p = os.path.join(TEX, 'hall-etched.png'); cv2.imwrite(p, out); return p


def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.3, .055, .055), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.35, bump=.12)      # the hall's crimson damask
    wains = mat('wains', (.11, .055, .035), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5)              # the parlor's woodwork, so the rooms match
    trim = mat('trim', (.09, .045, .03), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = img_floor_mat(tiles_png('pb-hall-tiles'), 1.6, rough=.22, coat=.7, bump=.08); floor.name = 'tiles'
    ceil = mat('ceil', (.6, .55, .46), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    brass = mat('brass-polish', (.78, .56, .22), metal=1, rough=.26, tex=T['scratch'], scale=3, amt=.15)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    runner = mat('runner', (.33, .04, .05), rough=.95, sheen=.8, tex=T['nap'], scale=1.4, amt=.35)
    runb = mat('runb', (.12, .1, .2), rough=.9, sheen=.4, tex=T['nap'], scale=1.4, amt=.3)
    baize = mat('baize', (.05, .2, .08), rough=.95, sheen=.7, tex=T['nap'], scale=2, amt=.3)
    china = mat('china', (.92, .9, .85), rough=.2, coat=.6)
    paper = mat('paper', (.86, .8, .66), rough=.9)
    wood = wains
    # ---------------------------------------------------------------- the shell, with an opening for every door and the stair arch
    gaps = {}
    for k, (w_, t, w, h) in DOORS.items(): gaps.setdefault(w_, []).append((t - w / 2 - .1, t + w / 2 + .1, h + .12))
    gaps['back'].append(ARCH)
    room_shell_gaps(W, D, Hh, wall, wains, floor, ceil, trim, dado=1.0, rail=2.5, gaps=gaps)
    lathe([(.0, -.06), (.05, -.06), (.12, -.045), (.2, -.02), (.26, -.03), (.34, -.015), (.36, 0)], (0, 0, Hh - .005), mat('rose', (.6, .55, .46), rough=.85), segs=48)
    shell = [o for o in bpy.data.objects if o.type == 'MESH']
    # the runner down the hall
    box((1.3, D - .6, .012), (0, 0, .006), runb, 0); box((1.15, D - .8, .016), (0, 0, .009), runner, 0)
    # ---------------------------------------------------------------- ahead (north): the front door, fanlight and side lights
    frontdoor = mat('frontdoor', (.08, .05, .04), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.7)
    door(FY, 'x', 0, 1.15, 2.45, frontdoor, trim, brass, 'frontdoor')
    # the fanlight and the side lights: open frames with panes of coloured glass set back in them (28 Dec, Marie's phone: the pane and the solid board behind it
    # were in the same plane, and the two fought; nothing may share a plane). Each colour is its own glowing material, lit by the sky source.
    panes = [glow('glow_sky_' + n, c, c, e, rough=.2) for (n, c, e) in (('amber', (1, .66, .3), 1.05), ('straw', (1, .86, .58), 1.2), ('rose', (.95, .42, .36), .8), ('sea', (.5, .78, .7), .85), ('clear', (.95, .95, .92), 1.35))]
    def pane(pts, m, y):
        me = bpy.data.meshes.new('pane'); me.from_pydata([(x, y, z) for (x, z) in pts], [], [tuple(range(len(pts)))]); me.update()
        if me.polygons[0].normal.y > 0: me.flip_normals()
        me.materials.append(m); o = bpy.data.objects.new('pane', me); bpy.context.collection.objects.link(o); o.visible_shadow = False
    fz, fw, fh = 2.655, .65, .4                                               # the fan springs from (0, fz) and fills a frame 2 fw wide, fh high
    for (dx, dz, a_, b_) in ((0, -.0375, 1.5, .075), (0, fh + .0375, 1.5, .075), (-fw - .0375, fh / 2, .075, fh), (fw + .0375, fh / 2, .075, fh)): box((a_, .1, b_), (dx, FY - .03, fz + dz), trim, .008)
    def edge(a): t = min(fw / max(1e-6, abs(math.cos(a))), fh / max(1e-6, math.sin(a))) if math.sin(a) > 1e-6 else fw; return (math.cos(a) * t, fz + max(0, math.sin(a)) * t)
    corner = math.atan2(fh, fw); rays = [math.pi * k / 8 for k in range(9)]
    for k in range(8):
        a0, a1 = rays[k], rays[k + 1]; mid = [c for c in (corner, math.pi - corner) if a0 < c < a1]
        pane([(0, fz)] + [edge(a) for a in [a0] + mid + [a1]], panes[(1, 0, 4, 1, 1, 4, 0, 1)[k]], FY - .035)
        if k:
            x, z = edge(a0); L_ = math.hypot(x, z - fz); box((L_, .018, .016), (x / 2, FY - .05, (z + fz) / 2), brass, .002, rot=(0, -a0, 0))
    for (r_, y_) in ((.07, FY - .056),): lathe([(0, 0), (r_, .0), (r_ * .8, .014), (0, .02)], (0, y_, fz + .002), brass, segs=28, rot=(math.pi / 2, 0, 0))   # the boss at the springing
    for sx in (-1, 1):
        cx = sx * .83; w2 = .13                                              # a side light: ten leaded panes, two by five, with a jewel at each crossing
        for (dx, dz, a_, b_) in ((-w2 - .02, 0, .04, 2.24), (w2 + .02, 0, .04, 2.24), (0, 1.1, .26, .04), (0, -1.1, .26, .04)): box((a_, .1, b_), (cx + dx, FY - .05, 1.2 + dz), trim, .006)
        for r in range(5):
            for c in range(2):
                x0, z0 = cx - w2 + c * w2, .12 + r * .432; pane([(x0, z0), (x0 + w2, z0), (x0 + w2, z0 + .432), (x0, z0 + .432)], panes[(1, 0, 1, 3, 1, 2, 0, 1, 3, 1)[(r * 2 + c + (sx > 0)) % 10]], FY - .066)
        box((.012, .02, 2.16), (cx, FY - .076, 1.2), iron, .002)
        for r in range(1, 5):
            z = .12 + r * .432; box((.26, .02, .012), (cx, FY - .076, z), iron, .002)
            box((.036, .026, .036), (cx, FY - .08, z), mat('jewel%d' % (r % 2), (.6, .05, .08) if r % 2 else (.1, .2, .5), rough=.1, coat=1), .01, rot=(0, math.pi / 4, 0))
    sky_light((0, FY - .16, 2.72), (-math.pi / 2, 0, 0), 1.3, .42, 90, 'L_sky0')                  # the sky's light, just inside each pane, facing down the hall
    for (i, sx) in enumerate((-1, 1)): sky_light((sx * .82, FY - .16, 1.2), (-math.pi / 2, 0, 0), .3, 2.2, 45, 'L_sky%d' % (i + 1))
    # the hall stand: a mirror, hooks, a seat; Petunia's coat and her opera cape, hung by their loops; her hat on the peg
    hx = -1.35
    box((.7, .3, .45), (hx, FY - .2, .25), wood, .015); box((.08, .08, 2.1), (hx - .32, FY - .1, 1.05), wood, .01); box((.08, .08, 2.1), (hx + .32, FY - .1, 1.05), wood, .01)
    box((.72, .05, .08), (hx, FY - .1, 2.12), wood, .01); box((.5, .02, .7), (hx, FY - .06, 1.55), mat('standmirror', (.85, .86, .88), metal=1, rough=.05), .004)
    for sx in (-.25, .25): sph(.03, (hx + sx, FY - .16, 1.98), brass)
    hung_coat((hx - .25, FY - .3, 1.98), (.012, .01, .014), length=1.15, sheen=.12)
    hung_coat((hx + .25, FY - .3, 1.98), (.18, .03, .12), length=.95, flare=.3, sleeves=False, lining=(.7, .6, .4))
    hatm = mat('hat', (.02, .02, .022), rough=.55, sheen=.5, tex=T['nap'], scale=6, amt=.3)
    lathe([(.0, 0), (.165, .012), (.172, .02), (.165, .026), (.098, .03), (.09, .06), (.088, .13), (.096, .185), (.092, .192), (.0, .194)], (hx + .25, FY - .3, 2.0), hatm, segs=48)     # a tall crown and a curled brim
    lathe([(.0935, 0), (.0935, .034)], (hx + .25, FY - .3, 2.034), mat('hatband', (.2, .02, .04), rough=.5, sheen=.6), segs=48)
    for k, (a_, t_) in enumerate(((.5, .1), (-.7, -.15))):
        cyl(.0015, .26, (hx + .25, FY - .3, 2.07 + .01 * k), brass, rot=(math.pi / 2 + t_, 0, a_), verts=8)
        sph(.009, (hx + .25 - .12 * math.sin(a_), FY - .3 + .12 * math.cos(a_), 2.07 + .01 * k + .12 * math.sin(t_)), mat('pinhead%d' % k, (.02, .02, .02) if k else (.85, .8, .7), rough=.1, coat=1))
    # the house rules, framed; the visitors' book on its stand; an umbrella stand
    frame_pic(rules_png(), .5, .66, (1.25, FY - .06, 1.75), (math.pi / 2, 0, 0), brass, name='rules')
    lathe([(.18, 0), (.12, .05), (.035, .1), (.03, .9), (.05, .94)], (1.15, FY - .45, 0), wood); box((.46, .34, .04), (1.15, FY - .45, .98), wood, .01, rot=(-.3, 0, 0))
    for sx in (-1, 1): box((.21, .28, .025), (1.15 + sx * .11, FY - .45, 1.02), paper, .006, rot=(-.3, sx * .06, 0))
    cyl(.004, .18, (1.32, FY - .4, 1.07), mat('quill', (.9, .88, .84), rough=.7), rot=(.6, .3, 0))
    cyl(.14, .55, (.78, FY - .3, .28), mat('umb', (.3, .35, .3), rough=.3, coat=.6))
    cyl(.012, .9, (.74, FY - .3, .7), mat('cane', (.05, .03, .02)), rot=(.1, -.08, 0)); cyl(.015, .85, (.82, FY - .32, .68), mat('ub', (.02, .02, .02)), rot=(-.08, .1, 0))
    # ---------------------------------------------------------------- right (east): music room, the china cupboard, map room
    door(RX, 'y', -2.9, .95, 2.2, wood, trim, brass, 'musicdoor')
    door_plate('MUSIC ROOM', 'right', -2.9)
    door(RX, 'y', 2.9, .95, 2.2, wood, trim, brass, 'mapdoor')
    door_plate('MAP ROOM', 'right', 2.9)
    box((.45, 1.7, .84), (RX - .23, 0, .42), wood, .015)                                                          # the cupboard is hollow above, so the cups show (it had been one solid block)
    for sy in (-1, 1): box((.45, .05, 1.48), (RX - .23, sy * .825, 1.57), wood, .006)
    box((.03, 1.62, 1.46), (RX - .02, 0, 1.57), wood, 0); box((.43, 1.62, .03), (RX - .23, 0, 2.29), wood, 0)
    for (dy, dz, a_, b_) in ((0, .885, 1.7, .07), (0, 2.265, 1.7, .07)): box((.03, a_, b_), (RX - .46, dy, dz), wood, .006)
    for sy in (-.82, .82): box((.03, .06, 1.42), (RX - .46, sy, 1.57), wood, .006)
    box((.5, 1.8, .12), (RX - .25, 0, 2.36), trim, .02)
    cream = mat('cupback', (.8, .74, .58), rough=.8, tex=T['plaster'], scale=.5, amt=.2)                      # the cupboard is lined cream inside, so the cups show through the glass
    box((.02, 1.6, 1.4), (RX - .06, 0, 1.6), cream, 0)
    for k, z in enumerate((1.05, 1.5, 1.95)): box((.4, 1.6, .025), (RX - .24, 0, z), cream if k else wood, .004)
    cupglass = mat('clearglass-pane', (.55, .6, .6), rough=.02, transmission=1); cupglass.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05
    box((.006, 1.56, 1.36), (RX - .47, 0, 1.55), cupglass, 0)
    for sy in (-.4, .4): box((.02, .02, 1.36), (RX - .47, sy, 1.55), wood, .002)
    for k in range(2): box((.02, .78, .7), (RX - .465, -.4 + k * .8, .42), wood, .01)
    # the good china, and the members' cups on the middle shelf (remade 28 Dec: tools/props_china.py)
    ware = CH.ware(); cg = GL.glass_m('clearglass', (.62, .68, .66)); ruby = GL.glass_m('rubyglass', (.42, .02, .045)); f_ = math.pi; xb, xf, up = RX - .125, RX - .27, math.radians(76)
    z = 1.0627; CH.ginger_jar((xf + .04, -.57, z), ware, .27); CH.teapot((xf, 0, z), ware, 1.9, .165); CH.jug((xf, .56, z), ware, 1.3, .175); [CH.plate((xb, y, z + .125), .125, ware, up, f_) for y in (-.29, .3)]
    z = 1.5127; [CH.plate((xb, y, z + .112), .112, ware, up, f_) for y in (-.4, 0, .4)]; [CH.cup((xf - .02, y, z), ware, a, True, 1.12) for (y, a) in ((-.61, 2.2), (-.2, 1.9), (.2, 2.5), (.61, 2.1))]
    z = 1.9627; [CH.cup((xf, y, z), ware, a, True, 1.12) for (y, a) in ((-.6, 2.0), (.58, 2.3))]
    for (dx, y, kind, h, r) in ((0, -.3, 'coupe', .15, .036), (.09, -.2, 'coupe', .15, .036), (0, -.1, 'coupe', .15, .036), (.09, .03, 'sherry', .135, .029), (0, .12, 'sherry', .135, .029), (.09, .2, 'sherry', .135, .029), (0, .3, 'sherry', .135, .029)): GL.wineglass((xf + dx, y, z), cg, h, r, None, kind, bowl_m=ruby if kind == 'coupe' else None, gilt=ware['gilt'])
    box((.02, .7, .1), (RX - .5, 0, 2.5), brass, .004)
    plane_img(label_png('LANTERN & LANCET', bg=(176, 136, 64), fg=(50, 30, 10), w=420, h=60), .66, .09, (RX - .515, 0, 2.5), (math.pi / 2, 0, -math.pi / 2), name='plate')
    # ---------------------------------------------------------------- behind (south): the stairs up, through the arch; the cellar door
    sx0, sx1, atop = ARCH; sw = sx1 - sx0; scx = (sx0 + sx1) / 2
    nst = 16; rise = 3.2 / nst; run = .27
    for k in range(nst):
        y = BY - .05 - k * run; z = k * rise
        box((sw, run + .02, .04), (scx, y - run / 2, z + rise), wood, .006)
        box((sw, .02, rise), (scx, y, z + rise / 2), trim, .002)
        box((.75, run + .02, .012), (scx, y - run / 2, z + rise + .025), runner, 0)
        box((.75, .015, rise), (scx, y - .012, z + rise / 2), runner, 0)
        cyl(.004, .8, (scx, y - .02, z + rise + .04), brass, rot=(0, math.pi / 2, 0))
        lathe([(.02, 0), (.025, .1), (.015, .4), (.022, .75), (.02, .85)], (sx1 - .08, y - run / 2, z + rise), wood)
    box((.08, nst * run + .3, .08), (sx1 - .08, BY - nst * run / 2, 1.9), wood, .02, rot=(math.atan2(rise, run), 0, 0))
    for xx in (sx0 - .05, sx1 + .05): box((.1, nst * run + 1, 4.5), (xx, BY - nst * run / 2 - .3, 2.25), wall, 0)          # the stairwell's walls
    box((sw + .2, .1, 4), (scx, BY - nst * run - .45, 5.2), wall, 0)
    box((sw + .2, nst * run + 1, .1), (scx, BY - nst * run / 2 - .3, 6.2), ceil, 0)
    light('L_stair', (scx, BY - nst * run + .2, 4.6), 140, (1, .75, .45), .3)                                          # the landing's lamp, down the well
    for xx in (sx0 - .07, sx1 + .07): box((.14, .16, 2.6), (xx, BY + .04, 1.3), trim, .02)                            # the arch's jambs and lintel
    box((sw + .3, .16, .16), (scx, BY + .04, 2.7), trim, .02)
    door(BY, 'x', 1.15, .8, 1.9, mat('cellardoor', (.12, .08, .06), rough=.5, tex=T['woodv'], scale=1, amt=.5), trim, brass, 'cellar')
    box((.6, .02, .05), (1.15, BY + .1, 1.0), iron, .004); box((.6, .02, .05), (1.15, BY + .1, .5), iron, .004)
    door_plate('CELLAR', 'back', 1.15, z=2.1, w=.3)
    # ---------------------------------------------------------------- left (west): baize door, library doors, the parlor door, the clock, the telephone
    door(LX, 'y', -3.0, .95, 2.2, baize, trim, brass, 'baize')
    for zz in (.6, 1.1, 1.6, 2.0):
        for yy in (-3.38, -3.0, -2.62): sph(.012, (LX + .085, yy, zz), brass)
    door(LX, 'y', -1.55, .95, 2.2, wood, trim, brass, 'diningdoor')                                                  # the dining room (Marie, 28 Dec): locked until the room is built
    door_plate('DINING ROOM', 'left', -1.55)
    door(LX, 'y', 0, 1.5, 2.5, mat('libdoor', (.15, .07, .035), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.5), trim, brass, 'libdoors')
    for sy in (-.34, .34):                                                                                         # tall etched panes in moulded frames, one to a door
        plane_img(etched_png(), .5, 1.5, (LX + .112, sy, 1.48), (math.pi / 2, 0, math.pi / 2), name='etched', rough=.28)
        box((.02, .52, 1.52), (LX + .1, sy, 1.48), wood, 0)
        for (dy, dz, a_, b_) in ((-.27, 0, .05, 1.6), (.27, 0, .05, 1.6), (0, -.775, .59, .05), (0, .775, .59, .05)): box((.045, a_, b_), (LX + .1, sy + dy, 1.48 + dz), wood, .012)
    door_plate('THE LIBRARY', 'left', 0, z=2.8, w=.7, sub='and the séance parlor beyond', px=420, h=100)
    door(LX, 'y', 1.45, .95, 2.2, mat('parlordoor', (.13, .06, .03), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.5), trim, brass, 'parlordoor')   # the parlor's own door material, so both sides agree
    door_plate('FRONT PARLOR', 'left', 1.45)
    cy_ = 2.55                                                                                                      # the longcase clock
    box((.3, .5, .5), (LX + .2, cy_, .25), wood, .015); box((.24, .38, 1.1), (LX + .17, cy_, 1.05), wood, .01); box((.32, .5, .55), (LX + .2, cy_, 1.88), wood, .015)
    cyl(.18, .01, (LX + .37, cy_, 1.88), mat('dial', (.92, .88, .78), rough=.4), rot=(0, math.pi / 2, 0))
    for h in range(12): a = h * math.pi / 6; box((.005, .012, .03), (LX + .38, cy_ + .15 * math.sin(a), 1.88 + .15 * math.cos(a)), mat('ink', (.05, .03, .02)), 0)
    box((.005, .01, .12), (LX + .385, cy_ + .02, 1.92), iron, 0, rot=(.4, 0, 0)); box((.005, .01, .08), (LX + .385, cy_ - .02, 1.86), iron, 0, rot=(-1.2, 0, 0))
    cyl(.06, .01, (LX + .3, cy_, .95), brass, rot=(0, math.pi / 2, 0)); box((.004, .006, .5), (LX + .3, cy_, 1.25), brass, 0)
    lathe([(.0, 0), (.06, .04), (.04, .12), (.0, .16)], (LX + .2, cy_, 2.16), wood)
    box((.25, .4, .03), (LX + .13, 3.4, 1.12), wood, .006)                                                          # the telephone on its shelf
    lathe([(.06, 0), (.05, .02), (.015, .05), (.013, .28), (.03, .3), (.035, .33)], (LX + .13, 3.35, 1.135), mat('bakelite', (.02, .02, .02), rough=.3, coat=.8))
    cyl(.025, .1, (LX + .16, 3.52, 1.3), mat('rec', (.03, .03, .03), rough=.3), rot=(0, .3, 0))
    box((.06, .16, .22), (LX + .03, 3.4, 1.55), wood, .01)
    for sy in (-.04, .04): sph(.03, (LX + .07, 3.4 + sy, 1.6), brass)
    cyl(.018, 1.5, (LX + .05, 3.9, 2.0), brass); cyl(.04, .05, (LX + .08, 3.9, 1.3), brass, rot=(0, math.pi / 2, 0), r2=.025)   # the speaking tube
    cyl(.01, .03, (LX + .12, 3.9, 1.3), mat('whistle', (.8, .8, .78), metal=1, rough=.2), rot=(0, math.pi / 2, 0))
    plane_img(label_png('TUNNELS', bg=(176, 136, 64), fg=(50, 30, 10), w=240, h=60), .14, .035, (LX + .03, 3.9, 1.42), (math.pi / 2, 0, math.pi / 2), name='label-tube')
    # ---------------------------------------------------------------- the light: the hall lantern (gas), three gas brackets, the sky and the landing's lamp above
    cyl(.01, .9, (0, 0, Hh - .45), brass)
    langlass = glow('glow_gas_lantern', (.95, .9, .75), (1, .72, .42), 1.7, rough=.15)
    box((.32, .32, .45), (0, 0, Hh - 1.15), langlass, .01).visible_shadow = False
    for sx in (-1, 1):
        for sy in (-1, 1): box((.03, .03, .5), (sx * .16, sy * .16, Hh - 1.15), brass, .004)
    for (a_, b_, dx, dy) in ((.35, .02, 0, .165), (.35, .02, 0, -.165), (.02, .35, .165, 0), (.02, .35, -.165, 0)):                            # glazing bars round it, and an upright in the middle of each pane
        for zz in (Hh - 1.38, Hh - 1.24, Hh - .93): box((a_, b_, .018), (dx, dy, zz), brass, .003)
        box((min(a_, .014), min(b_, .014), .45), (dx, dy, Hh - 1.15), brass, .002)
    lathe([(.0, 0), (.03, .02), (.05, .05), (.19, .08)], (0, 0, Hh - 1.47), brass); lathe([(.22, 0), (.12, .06), (.06, .13), (.0, .15)], (0, 0, Hh - .92), brass)
    light('L_gas', (0, 0, Hh - 1.15), 48, (1, .76, .48), .1)
    sshade = glow('glow_sconce_shade', (.95, .9, .78), (1, .78, .5), 2.2)
    sconce((RX - .006, -1.5, 1.95), (-1, 0), brass, sshade, 'L_sconce0'); sconce((RX - .006, 1.5, 1.95), (-1, 0), brass, sshade, 'L_sconce1'); sconce((LX + .006, -2.25, 1.95), (1, 0), brass, sshade, 'L_sconce2')
    settle_cloth(70)
    s.render.use_freestyle = False
    finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
