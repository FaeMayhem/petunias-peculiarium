"""The Lodger Wing in the realistic style (29 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_wing.py) through roombake.adopt().

5 m square (16 ft 5), 3.3 m high, off the landing. In the house +y here is EAST: the corridor runs on that way. Left (-x) is north, right is south: two lodgers' doors each. Behind (-y): the
arch and the passage back to the landing, 17 ft of it, with the landing's west window at its far end, brighter or darker as the day is.
The corridor's far end has no door: Petunia moved it (her line). There is a door's shape in newer paper where it was.

Light, one bake each: `gas` (the gasolier under the coffered ceiling), `sconce` (a bracket each side, and the one in the passage), `far` (the corridor's own lamps, fewer as it goes).
No window.

    python3 tools/wing_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_wing as M
import props_china as CH

W, D, Hh = 5.0, 5.0, 3.3
SOURCES = ('gas', 'sconce', 'far')
AW, AT, CW, CT, CL = 1.1, 2.6, 1.6, 3.0, 14.                              # the arch: width, top; the corridor: width, top, length
DY = 1.25                                                                # the lodgers' doors, this far either side of the middle
STANDS = {'arch': ((0, -1.85, 1.55), (0, 2.5, 1.5), 60),                 # in from the landing, looking down the corridor (the first stand)
          'left': ((1.25, -.35, 1.5), (-2.5, .1, 1.5), 62),              # at the doors on the left
          'right': ((-1.25, .35, 1.5), (2.5, -.1, 1.4), 62),             # at the doors on the right, and the hydrangeas
          'corridor': ((0, 1.6, 1.5), (0, -2.5, 1.5), 60)}               # from the corridor's mouth, looking back at the landing
TAPS = {'arch': [-AW / 2 - .1, AW / 2 + .1, -D / 2 - 3, -D / 2 + .25, 0, AT], 'corridor': [-CW / 2, CW / 2, D / 2 - .1, D / 2 + 13, 0, CT], 'gasolier': [-.6, .6, -.6, .6, 2.15, 3.2]}
for (n_, x_) in (('left', -W / 2), ('right', W / 2)):
    for k_, y_ in enumerate((-DY, DY)): TAPS['door-%s-%d' % (n_, k_)] = [min(x_, x_ * .95), max(x_, x_ * .95), y_ - .6, y_ + .6, 0, 2.6]
SOLID = {'round': [], 'box': [[1.85, 2.5, -.72, .72]]}                    # the console
FINER = (('pic', 2.5), ('label', 2.5), ('carpet', 1.2), ('china', 2.), ('far', .45))
setup('wing', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='arch', extra={'name': 'The Lodger Wing', 'strict': True, 'eyes': [(x, 2.15, z) for x in (-.5, 0, .5) for z in (1.35, 1.65)] + [(x, -2.15, 1.55) for x in (-.3, 0, .3)]})
WOOD = {'col': (.11, .055, .035), 'rough': .35, 'amt': .45, 'coat': .5}; TRIM = {'col': (.09, .045, .03), 'rough': .35, 'amt': .4, 'coat': .5}
RUN = ((58, 14, 34), (92, 30, 52), (24, 30, 48))                          # the runner's colours: its field, its figures, its band


def hydrangeas(at, ware, seed=5):
    """a jar of dried hydrangeas: round heads of small four-petalled florets gone dusky blue, mauve and tea, a few curled leaves"""
    x, y, z = at; r = random.Random(seed); o = CH.ginger_jar(at, ware, .27); [bpy.data.objects.remove(q) for q in o[1:]]; o = o[:1]
    ms = [mat('petal%d' % k, c, rough=.95, sheen=.3) for k, c in enumerate(((.24, .27, .42), (.34, .24, .4), (.44, .36, .3)))]; stem = mat('drystem', (.16, .11, .05), rough=.95); leaf = mat('dryleaf', (.17, .18, .07), rough=.9)
    heads = [((0, 0, .56), .098, 0), ((.105, .06, .47), .088, 1), ((-.1, .07, .485), .09, 0), ((.05, -.12, .455), .086, 2), ((-.075, -.1, .44), .08, 1), ((.12, -.055, .4), .066, 0), ((-.13, -.01, .41), .066, 2)]
    for (c, R_, mi) in heads:
        V, F, S = [], [], []; n = int(150 * (R_ / .09) ** 2)
        for i in range(n):                                                          # florets spread evenly over the ball
            h = 1 - 2 * (i + .5) / n; t = i * 2.39996; q = Vector((math.sqrt(1 - h * h) * math.cos(t), math.sqrt(1 - h * h) * math.sin(t), h * .86))
            if q.z < -.62: continue
            nrm = (q + Vector((r.uniform(-.35, .35), r.uniform(-.35, .35), r.uniform(-.25, .35)))).normalized(); u = nrm.orthogonal().normalized(); u.rotate(Matrix.Rotation(r.uniform(0, 1.6), 3, nrm)); w = nrm.cross(u); p = Vector(c) + q * R_ * r.uniform(.94, 1.04); s = r.uniform(.0095, .0125); b = len(V)
            V.append(p + nrm * .001)
            for k in range(8): a = k * math.pi / 4; d = s if k % 2 == 0 else s * .55; V.append(p + (u * math.cos(a) + w * math.sin(a)) * d + nrm * (.0035 if k % 2 == 0 else 0))
            F += [(b, b + 1 + k, b + 1 + (k + 1) % 8) for k in range(8)]; S += [min(2, max(0, mi + r.choice((0, 0, 0, 0, 1, -1))))] * 8
        me = bpy.data.meshes.new('head'); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(m) for m in ms]
        for p_, s_ in zip(me.polygons, S): p_.material_index = s_
        ob = bpy.data.objects.new('head', me); bpy.context.collection.objects.link(ob); ob.location = at; o.append(ob)
        o.append(sph(R_ * .86, (x + c[0], y + c[1], z + c[2]), stem, (1, 1, .84))); o.append(CH.tube(CH.smooth([(x + c[0] * .15, y + c[1] * .15, z + .2), (x + c[0] * .7, y + c[1] * .7, z + c[2] * .72), (x + c[0], y + c[1], z + c[2])], 3), [.004, .004, .003], stem, 6, 'stem'))
    for k in range(5):
        a = k * 1.26 + .4; V = []; F = []
        for i in range(7):
            t = i / 6; w = .032 * math.sin(math.pi * min(1, t * 1.02)) ** .8 + .002; p = Vector((math.cos(a), math.sin(a), 0)) * (.045 + .12 * t) + Vector((0, 0, .275 + .05 * math.sin(t * 2.6) - .05 * t * t)); q = Vector((-math.sin(a), math.cos(a), 0)) * w; V += [p - q + Vector((0, 0, .01)), p, p + q + Vector((0, 0, .01))]
        for i in range(6):
            for j in (0, 1): F += [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j), (i * 3 + 1 + j, i * 3 + 4 + j, i * 3 + 3 + j, i * 3 + j)][:1]
        me = bpy.data.meshes.new('leaf'); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(leaf); ob = bpy.data.objects.new('leaf', me); bpy.context.collection.objects.link(ob); ob.location = at; s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0016; o.append(ob)
    return o


def build():
    backed(M); T = gen_textures()
    G = {'front': [(-CW / 2, CW / 2, CT)], 'back': [(-AW / 2, AW / 2, AT)], 'left': [(y - .575, y + .575, 2.27) for y in (-DY, DY)], 'right': [(y - .575, y + .575, 2.27) for y in (-DY, DY)]}
    shell, brass = adopt(M, G, dado=1.0, rail=2.5, look={'wood': WOOD, 'trim': TRIM, 'ctrim': WOOD, 'wall': {'col': (.115, .075, .24)}, 'transom': {'emit': None, 'col': (.03, .025, .022)}, 'floor': {'col': (.17, .085, .04)}}, place=lambda loc, e: None, rose=False)
    B = bpy.data.materials; wall, wood, trim, floor, ceil = (B[k] for k in ('wall', 'wood', 'trim', 'floor', 'ceil')); FY, BY, RX = D / 2, -D / 2, W / 2; names = {o.name for o in shell}
    # out: the corridor and the arch as the pictures had them, their lamps, the console
    drop(M, lambda o, lo, hi: o.name not in names and (hi[1] > FY + .2 or lo[1] < BY - .06 or (hi[1] < BY + .27 and hi[0] - lo[0] < .3 and hi[2] - lo[2] > 2.6) or (hi[1] < BY + .27 and hi[0] - lo[0] > 1.9 and lo[2] > 2.5 and hi[2] < 2.95)), keys=['sconce%d' % k for k in range(10)] + ['corridor', 'arch', 'console'])
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    drop(M, lambda o, lo, hi: o.name not in names and hi[1] > FY and lo[1] < FY and lo[1] > FY - .2 and hi[2] > 3.25 and o.data.materials[0].name == 'trim')      # the opening's old posts and lintel
    [M.HOT.pop(k, None) for k in list(M.HOT) if k.startswith('sconce') or k.startswith('cdoor') or k == 'enddoor']
    drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'glow_sconce_shade'); drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'brass' and abs(lo[1]) < .3 and lo[2] > 2.1)
    shade = B.get('glow_sconce_shade') or glow('glow_sconce_shade', (.95, .9, .78), (1, .78, .5), 2.2)

    # ---------------------------------------------------------------- ahead: the corridor
    fw = mat('farwood', WOOD['col'], rough=.4, tex=T['woodv'], scale=.9, amt=.45, coat=.3); ft = mat('fartrim', TRIM['col'], rough=.4, tex=T['woodv'], scale=1.2, amt=.4, coat=.3); c = FY + CL / 2 + .05; h = CW / 2; fshade = glow('glow_far_shade', (.95, .9, .78), (1, .78, .5), 2.2)
    box((CW + .2, CL, .1), (0, c, -.05), floor, 0); box((CW + .2, CL, .1), (0, c, CT + .05), ceil, 0); lamps = 0
    for s in (-1, 1):
        box((.1, CL, CT), (s * (h + .05), c, CT / 2), wall, 0); box((.05, CL, .18), (s * (h - .025), c, .09), ft, 0); box((.03, CL, 1.0), (s * (h - .015), c, .5), fw, 0); box((.06, CL, .05), (s * (h - .03), c, 1.0), ft, 0); box((.1, CL, .1), (s * (h - .05), c, CT - .05), ft, .012); box((.03, CL, .035), (s * (h - .015), c, 2.4), ft, 0)
        for k in range(4): door(s * h, 'y', FY + 1.75 + k * 3.3 + (.0 if s < 0 else .55), .8, 2.05, fw, ft, brass, 'cdoor%d%d' % (k, s > 0))
        for k in range(17): box((.02, .62, .6), (s * (h - .035), FY + .46 + k * .82, .54), fw, 0)
    for k in range(5):                                                               # a bracket at a time, on this side and then on that, each turned lower than the last
        y = FY + (.95 if not k else .1 + k * 2.75); s = -1 if k % 2 else 1; sconce((s * (h - .03), y, 1.95), (-s, 0), brass, fshade, 'L_far%d' % k, 15 * .8 ** k); bpy.data.objects['L_far%d' % k].data['quiet'] = 1
    box((CW, .1, CT), (0, FY + CL + .05, CT / 2), wall, 0); box((CW, .03, 1.0), (0, FY + CL - .015, .5), fw, 0); box((CW, .06, .05), (0, FY + CL - .03, 1.0), ft, 0)
    box((.92, .034, 2.12), (0, FY + CL - .019, 1.06), mat('newpaper', (.16, .11, .32), rough=.8, tex=T['damask'], scale=.75, amt=.5), 0)                  # where there was a door
    for s in (-1, 1): box((.18, .18, CT), (s * (h + .06), FY - .02, CT / 2), trim, .02)
    box((CW + .46, .18, .2), (0, FY - .02, CT + .06), trim, .02); box((CW + .54, .22, .05), (0, FY - .02, CT + .17), trim, .012)
    plane_img(carpet('wingfar', .92, CL - .1, *RUN, px=220),   .92, CL - .1, (0, c, .006), (0, 0, 0), name='carpetfar', rough=.95); plane_img(carpet('wing', .98, D - .14, *RUN), .98, D - .14, (0, 0, .007), (0, 0, 0), name='carpet', rough=.95)

    # ---------------------------------------------------------------- behind: the arch, the passage, and the landing at the end of it with its window
    L = 5.3; c = BY - L / 2; a = AW / 2
    for s in (-1, 1):
        box((.1, L, AT + .15), (s * (a + .05), c, (AT + .15) / 2), wall, 0); box((.03, L, 1.0), (s * (a - .015), c, .5), fw, 0); box((.05, L, .18), (s * (a - .025), c, .09), ft, 0); box((.06, L, .05), (s * (a - .03), c, 1.0), ft, 0); box((.1, L, .1), (s * (a - .05), c, AT + .1), ft, .01)
        for k in range(8): box((.02, L / 8 - .13, .6), (s * (a - .035), BY - (k + .5) * L / 8, .54), fw, 0)
        box((.2, .16, 2.72), (s * (a + .1), BY + .02, 1.36), trim, .02); box((.2, .2, AT), (s * (a + .02), BY - L, AT / 2), ft, .012)
    box((AW, L, .1), (0, c, -.05), floor, 0); box((AW, L, .1), (0, c, AT + .2), ceil, 0); box((AW + .52, .2, .2), (0, BY + .02, 2.76), trim, .02); box((AW + .6, .24, .05), (0, BY + .02, 2.88), trim, .015); box((AW + .3, .2, .25), (0, BY - L, AT + .02), ft, .012)
    plane_img(carpet('landpass', .72, 4.9, *RUN), .72, 4.9, (0, c - .1, .006), (0, 0, 0), name='carpetr', rough=.95)
    Y = BY - L - 4.6; box((4.6, 4.7, .1), (0, BY - L - 2.35, -.05), floor, 0); box((4.6, .1, 3.3), (0, Y - .05, 1.65), wall, 0); box((4.6, 4.7, .1), (0, BY - L - 2.35, 3.35), ceil, 0); box((4.6, .03, .55), (0, Y + .015, .27), fw, 0)          # the landing, dim, from here
    pane = glow('glow_sky_pane', (.8, .85, .9), (.86, .92, 1.), 1.1, rough=.2); wx, ww, sl, wh = .45, 1.3, .55, 2.2; box((ww, .02, wh), (wx, Y + .02, sl + wh / 2), pane, 0)
    for (sx, sz, x, z) in ((ww + .16, .08, 0, wh + .04), (ww + .16, .1, 0, -.05), (.08, wh, -ww / 2 - .04, wh / 2), (.08, wh, ww / 2 + .04, wh / 2), (ww, .05, 0, wh / 2), (.04, wh, 0, wh / 2), (ww, .03, 0, wh * .25), (ww, .03, 0, wh * .75)): box((sx, .08, sz), (wx + x, Y + .05, sl + z), ft, 0)
    cu = mat('farcurt', (.26, .022, .05), rough=.85, sheen=.6); [box((.36, .1, 2.9), (wx + s * (ww / 2 + .22), Y + .12, 1.5), cu, .04) for s in (-1, 1)]

    # ---------------------------------------------------------------- the console and its dried hydrangeas
    px, pz = RX - .235, .82; ct = [box((.42, 1.16, .03), (px, 0, pz - .015), wood, .008), box((.36, 1.06, .09), (px, 0, pz - .075), wood, .004), box((.34, 1.0, .025), (px, 0, .2), wood, .006)]
    for sx in (-.14, .13):
        for sy in (-.48, .48): ct += [lathe([(.02, 0), (.026, .02), (.018, .05), (.024, .12), (.024, .2), (.016, .24), (.026, .36), (.015, .56), (.024, .66), (.024, pz - .12)], (px + sx, sy, 0), wood, segs=16)]
    M.hot('console', *ct); M.hot('flowers', *hydrangeas((px + .02, 0, pz), CH.ware()))

    # ---------------------------------------------------------------- the lights
    globe = glow('glow_gas_globe', (.95, .9, .78), (1, .78, .5), 2.5); gasolier((0, 0, 2.5), brass, globe, Hh, watts=36, reach=.42)
    M.hot('sconce0', *sconce((-RX + .006, 0, 2.28), (1, 0), brass, shade, 'L_sconce0', 17)); M.hot('sconce1', *sconce((RX - .006, 0, 2.38), (-1, 0), brass, shade, 'L_sconce1', 17)); sconce((a - .032, BY - 2.65, 2.0), (-1, 0), brass, shade, 'L_sconce2', 16); bpy.data.objects['L_sconce2'].data['quiet'] = 1
    boxes_from_hot(M, skip=tuple(TAPS) + tuple('cdoor%d%d' % (k, j) for k in range(5) for j in (0, 1))); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
