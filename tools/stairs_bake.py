"""The main stairs as a place you climb (1 Jan 2027, the stairs chat; Marie: "I would like to be able to see locomotion on the stairs rather than
magically have everything go black and now you're on another floor"). Small test bakes only so far.

A dog-leg stair in its own bay, between the hall's arch and the landing's well, built to the corrected plan (tools/plan_draft.py):
    the lower flight, on the west: ten risers of .2 from the hall's arch south, the hall's own baked steps carried on
    the half-landing, 2.0 m up (6 ft 7), across the south end; a tall window of coloured glass in the south wall, facing you as you climb the lower flight
    the upper flight, on the east: the landing's own ten steps of .195, up through the landing's floor to its edge
A solid wall stands between the flights as far as the half-landing (the landing's baked well has it), then a balustrade.
Numbers below are the PLAN's (x east, y north, metres); the room's own frame is the plan's with y moved by OY.

Light, one bake each: `gas` (three brackets: one on each flight's wall, one on the half-landing), `sky` (the stair window, white; the page tints it).
What is seen of the hall through the arch and of the landing at the top are flat pictures the page hangs (`cards` in house.json, tools/house_cards.js):
the page changes room at either end by a dissolve, not a dark.

`climb` in room.json is the way the eye goes: points on the floor, and where it rests. The page's part is `climbing()` in assets/house3d/house.js.

    python3 tools/stairs_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, json
import bpy, bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa

OY = 5.35                                                                 # the plan's y -5.35 is this room's middle
W, D, Hh = 3.4, 5.1, 6.65
SOURCES = ('gas', 'sky')
X0, XS, X1 = -1.6, .02, 1.6                                               # the west wall, the wall between the flights, the east wall
YA, YS = -4.5, -7.9                                                       # the hall's arch (and the landing's back wall); the south wall
N1, R1, G = 10, .2, .27                                                   # the lower flight: risers, rise, going
Y1 = YA - .05                                                             # its first riser, where the hall's baked steps begin
YP = Y1 - (N1 - 1) * G                                                    # its last riser: the half-landing's edge (-6.98)
HL = N1 * R1                                                              # the half-landing's height
N2, R2 = 10, .195                                                         # the upper flight, as the landing has it
YT = -3.1; YU = YT - (N2 - 1) * G                                         # its top riser (the landing's edge), its first (-5.53)
L = HL + N2 * R2                                                          # the landing's floor (3.95)
YD = -5.8                                                                 # the wall between the flights ends here
WIN = (-.78, 1.1, HL + .9, HL + 3.3)                                        # the stair window in the south wall: middle, width, sill, head
P = lambda x, y, z: (x, y + OY, z)
PATH = [(-.78, -4.15, 0), (-.78, Y1, 0), (-.78, YP, HL), (-.78, -7.45, HL), (.83, -7.45, HL), (.83, YU, HL), (.83, YT, L), (.83, -2.8, L)]
REST = [0, 3.5, 7]                                                         # the foot, the half-landing (between points 3 and 4), the top
STANDS = {'foot': (P(-.78, -4.15, 1.5), P(-.78, -7.0, 2.3), 62), 'half': (P(.75, -6.75, HL + 1.5), P(-.9, -7.9, HL + 1.75), 62), 'top': (P(.83, -2.8, L + 1.5), P(.83, -7.0, HL + 1.0), 62),
          'up': (P(.83, -7.3, HL + 1.5), P(.83, -3.0, L + 1.3), 62)}
TAPS = {'foot': [X0, XS, YA + OY - .1, YA + OY + .15, 0, 2.6], 'top': [XS, X1, YA + OY - .1, YA + OY + .15, L, L + 2.4],      # the two ways out: the hall's arch, the landing's opening
        'window': [WIN[0] - WIN[1] / 2 - .08, WIN[0] + WIN[1] / 2 + .08, YS + OY - .12, YS + OY + .2, WIN[2] - .06, WIN[3] - .62], 'cap': [WIN[0] - WIN[1] / 2 - .08, WIN[0] + WIN[1] / 2 + .08, YS + OY - .12, YS + OY + .2, WIN[3] - .6, WIN[3] + .1],
        'sconce0': [X0, X0 + .36, Y1 - 1.2 + OY - .16, Y1 - 1.2 + OY + .16, 2.75, 3.3], 'sconce1': [X0, X0 + .36, -7.45 + OY - .16, -7.45 + OY + .16, HL + 1.8, HL + 2.35],
        'sconce2': [X1 - .36, X1, YU + 1.5 + OY - .16, YU + 1.5 + OY + .16, HL + 2.8, HL + 3.35]}
SOLID = {'round': [], 'box': []}
EYES = []
for i in range(len(PATH) - 1):
    a, b = PATH[i], PATH[i + 1]; n = max(2, int(math.dist(a, b) / .3))
    for k in range(n + 1):
        t = k / n; q = [a[j] + (b[j] - a[j]) * t for j in range(3)]
        for h in (1.05, 1.5, 1.72):
            for dx, dy in ((0, 0), (.38, 0), (-.38, 0), (0, .3)): EYES.append(P(q[0] + dx, q[1] + dy, q[2] + h))
setup('stairs', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, first='foot', finer=(('pane', 1.5), ('runner', 1.2)),
      extra={'keep_outside': True, 'eyes': EYES, 'name': 'The stairs', 'albq': 80})


def slab(us, vs, keep, at, m, name):
    """a board of any outline, in one piece: the cells of a grid (lines us by vs) that keep(i, j) wants, skin k = 0 and k = 1, closed round every edge"""
    bm = bmesh.new(); V = {}; C = {(i, j) for i in range(len(us) - 1) for j in range(len(vs) - 1) if keep(i, j)}
    def g(i, j, k):
        if (i, j, k) not in V: V[(i, j, k)] = bm.verts.new(at(us[i], vs[j], k))
        return V[(i, j, k)]
    for (i, j) in C:
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        for k in (0, 1): bm.faces.new([g(*c, k) for c in (q if k else q[::-1])])
        for (n, a, b) in (((i, j - 1), q[0], q[1]), ((i + 1, j), q[1], q[2]), ((i, j + 1), q[2], q[3]), ((i - 1, j), q[3], q[0])):
            if n not in C: bm.faces.new([g(*a, 0), g(*b, 0), g(*b, 1), g(*a, 1)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def build():
    s = reset(); T = gen_textures(); sh = []; B = lambda size, at, m, bev=0, **k: box(size, P(*at), m, bev, **k)
    wall = mat('wall', (.3, .055, .055), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.35, bump=.12)      # the hall's crimson damask, all the way up
    wains = mat('wains', (.11, .055, .035), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    trim = mat('trim', (.09, .045, .03), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    boards = mat('boards', (.15, .08, .045), rough=.4, tex=T['wood'], scale=1.1, amt=.5, coat=.4)
    ceil = mat('ceil', (.6, .55, .46), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    brass = mat('brass-polish', (.78, .56, .22), metal=1, rough=.26, tex=T['scratch'], scale=3, amt=.15)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    runner = mat('runner', (.33, .04, .05), rough=.95, sheen=.8, tex=T['nap'], scale=1.4, amt=.35)
    wood = wains; t = .1
    # ---------------------------------------------------------------- the bay: walls one board thick, the ceiling, the floor at the foot
    sh.append(B((t, YA - YS, Hh), (X0 - t / 2, (YA + YS) / 2, Hh / 2), wall))                                      # west
    sh.append(B((t, YA - YS + 1.5, Hh), (X1 + t / 2, (YA + YS) / 2 + .75, Hh / 2), wall))                          # east, on past the landing's back wall, beside the upper flight
    wx, ww, wz0, wz1 = WIN                                                                                         # south, round the window
    sh.append(slab([X0, wx - ww / 2, wx + ww / 2, X1], [0, wz0, wz1, Hh], lambda i, j: (i, j) != (1, 1), lambda u, v, k: P(u, YS - k * t, v), wall, 'southwall'))      # one piece with a hole in it: four boxes showed their joints (2 Jan)
    sh.append(slab([YP, YD, YA, YT + .4], [0, HL, L - .04, Hh], lambda i, j: j == 0 or i == 1 or (i == 2 and j == 1), lambda u, v, k: P(XS - t / 2 + k * t, u, v), wall, 'midwall'))      # between the flights, full height; below the half-landing's open edge; and the well's west side, under the landing's floor: one piece, so no joint shows
    sh.append(B((XS - X0, t, Hh - 2.62), ((X0 + XS) / 2, YA + t / 2, (Hh + 2.62) / 2), wall))                       # over the hall's arch
    sh.append(B((X1 - XS, t, Hh - (L + 2.42)), ((XS + X1) / 2, YA + t / 2, (Hh + L + 2.42) / 2), wall))             # over the landing's opening
    sh.append(B((X1 - X0 + .2, YA - YS + .2, t), ((X0 + X1) / 2, (YA + YS) / 2, Hh + t / 2), ceil))
    sh.append(B((XS - X0, .5, .06), ((X0 + XS) / 2, YA + .2, -.045), boards))                                         # the floor under the arch, where the hall's tiles stop
    for xx in (X0 + .07, XS - .12): B((.14, .16, 2.62), (xx, YA + .04, 1.31), trim, .02)                            # the arch's jambs and lintel, from inside
    B((XS - X0, .16, .16), ((X0 + XS) / 2 - .02, YA + .04, 2.7), trim, .02)
    # ---------------------------------------------------------------- the lower flight
    xa, xb = X0, XS - t / 2; cx = (xa + xb) / 2; sw = xb - xa
    def flight(cx, sw, y0, z0, n, rise, sgn):
        """n risers from (y0, z0); sgn -1 climbs south, +1 north. The last tread is the landing it meets, so n - 1 treads are made"""
        for k in range(n):
            y = y0 + sgn * k * G; z = z0 + k * rise
            B((sw, .02, rise), (cx, y + sgn * .01, z + rise / 2), trim, .002)                                         # the riser
            B((.8, .012, rise - .03), (cx, y - sgn * .008, z + rise / 2), runner)
            cyl(.0055, .88, P(cx, y - sgn * .022, z + .017), brass, rot=(0, math.pi / 2, 0), verts=8, bevel=0)        # a rod in the angle of each step
            if k < n - 1:
                B((sw, G + .03, .035), (cx, y + sgn * (G / 2 - .015), z + rise - .0175), wood, .006)                  # the tread, with its nosing
                B((.8, G + .028, .01), (cx, y + sgn * (G / 2 - .014), z + rise + .005), runner)
        ang = math.atan2(rise, G) * sgn; Lr = math.hypot((n - 1) * G, (n - 1) * rise); ym = y0 + sgn * (n - 1) * G / 2; zm = z0 + (n - 1) * rise / 2
        for sx in (-1, 1): B((.03, Lr - .32, .3), (cx + sx * (sw / 2 - .015), ym, zm + .0), trim, .003, rot=(ang, 0, 0))   # the strings
        return ang, Lr, ym, zm
    a1, L1, ym1, zm1 = flight(cx, sw, Y1, 0, N1, R1, -1)
    cyl(.026, L1 + .1, P(X0 + .075, ym1, zm1 + 1.0), wood, rot=(math.pi / 2 + a1, 0, 0), verts=14)                    # a rail on the west wall
    for tt in (-.4, 0, .4): cyl(.008, .075, P(X0 + .037, ym1 + tt * L1 * math.cos(a1), zm1 + 1.0 + tt * L1 * math.sin(a1)), brass, rot=(0, math.pi / 2, 0), verts=8, bevel=0)
    # ---------------------------------------------------------------- the half-landing
    xc, xd = XS + t / 2, X1; cx2 = (xc + xd) / 2; sw2 = xd - xc
    sh.append(B((X1 - X0, YP - YS, .07), ((X0 + X1) / 2, (YP + YS) / 2, HL - .035), boards))
    sh.append(B((X1 - XS - t / 2, YU - YP, .07), ((XS + t / 2 + X1) / 2, (YU + YP) / 2, HL - .035), boards))
    B((sw, .06, .05), (cx, YP - .02, HL - .025), wood, .008)                                                         # its nosing, at the head of the lower flight
    # the carpet turns the corner in one piece, and stops at the nosing (it hung 8 in out over the top step before, 2 Jan): a strip along the window wall, a tongue to each flight as wide as its runner
    cu = [X0 + .25, cx - .4, cx + .4, cx2 - .4, cx2 + .4, X1 - .25]; cv = [YS + .12, YP - .1, YP + .004, YU - .004]
    slab(cu, cv, lambda i, j: j == 0 or (j == 1 and i in (1, 3)) or (j == 2 and i == 3), lambda u, v, k: P(u, v, HL + .001 + .012 * k), runner, 'turncarpet')
    for (a, b, c, d) in ((X0, X1, YS, YS), (X0, X0, YS, YP), (X1, X1, YS, YU)):                                      # a skirting round it
        B((abs(b - a) + .02 if a != b else .025, abs(d - c) + .02 if c != d else .025, .22), ((a + b) / 2 + (.012 if a == b == X0 else -.012 if a == b == X1 else 0), (c + d) / 2 + (.012 if c == d else 0), HL + .11), trim, .004)
    # the open edge over the lower flight: newels and balusters from the wall's end to the flight's head
    bal = lambda x, y, z: lathe([(.021, 0), (.021, .06), (.012, .1), (.022, .24), (.014, .5), (.011, .74), (.019, .8), (.017, .9)], P(x, y, z), wood, segs=10)
    def newel(x, y, z, h=1.02):
        B((.1, .1, h), (x, y, z + h / 2), wood, .012); B((.135, .135, .035), (x, y, z + h + .015), wood, .01); B((.128, .128, .16), (x, y, z + .08), wood, .008)
        lathe([(.03, 0), (.022, .015), (.05, .06), (.052, .085), (.034, .12), (.012, .135), (.0, .14)], P(x, y, z + h + .03), wood, segs=16)
    newel(XS, YP - .02, HL)
    ys = [YD - .12 - k * .13 for k in range(int((YD - YP - .2) / .13))]
    for y in ys: bal(XS, y, HL)
    B((.062, YD - YP, .05), (XS, (YD + YP) / 2, HL + .925), wood, .018); B((.05, YD - YP, .03), (XS, (YD + YP) / 2, HL + .015), trim, .004)
    # ---------------------------------------------------------------- the upper flight, through the landing's floor to its edge
    a2, L2, ym2, zm2 = flight(cx2, sw2, YU, HL, N2, R2, 1)
    B((sw2, .06, .05), (cx2, YT + .02, L - .025), wood, .008)                                                        # the landing's own nosing
    cyl(.026, L2 - .1, P(X1 - .075, ym2, zm2 + 1.0), wood, rot=(math.pi / 2 + a2, 0, 0), verts=14)                   # a rail on the east wall
    for tt in (-.4, 0, .4): cyl(.008, .075, P(X1 - .037, ym2 + tt * L2 * math.cos(a2), zm2 + 1.0 + tt * L2 * math.sin(a2)), brass, rot=(0, math.pi / 2, 0), verts=8, bevel=0)
    sh.append(B((sw2, YT - YU + .3, .06), (cx2, (YT + YU) / 2, (HL + L) / 2 - .32), ceil, rot=(math.atan2(R2, G), 0, 0)))   # its underside is never seen; it keeps the sky's light out of the hall side
    # the landing's floor round the well, its rail on the well's west side, the posts and lintel of its opening
    sh.append(B((XS + 2.05, YT - YA + .5, .2), ((XS - 2.05) / 2, (YT + YA) / 2 + .25, L - .115), boards))
    B((.014, YT - YA - .1, .24), (XS + t / 2 + .007, (YT + YA) / 2 + .03, L - .1), trim, .003)                      # a fascia where the floor is cut for the stair (the two lay in one plane and flickered)
    sh.append(B((X1 - X0 + 1.4, .6, .2), ((X0 + X1) / 2, YT + .3, L - .115), boards))
    newel(XS - .03, YT + .03, L)
    for y in [YT - .1 - k * .125 for k in range(int((YT - YA - .12) / .125))]: bal(XS - .03, y, L)
    B((.062, YT - YA, .05), (XS - .03, (YT + YA) / 2, L + .925), wood, .018); B((.05, YT - YA, .03), (XS - .03, (YT + YA) / 2, L + .015), trim, .004)
    for x in (XS, X1): B((.13, .16, 2.42), (x, YA + .02, L + 1.21), trim, .015)
    B((X1 - XS + .3, .16, .16), ((XS + X1) / 2, YA + .02, L + 2.46), trim, .02)
    # ---------------------------------------------------------------- the stair window: a deep frame, leaded panes of coloured glass, the sky's light just inside
    panes = [glow('glow_sky_' + n, c, c, e, rough=.2) for (n, c, e) in (('amber', (.95, .5, .08), 1.0), ('straw', (.96, .86, .6), .9), ('ruby', (.5, .03, .05), .9), ('blue', (.08, .17, .5), .9), ('clear', (.88, .9, .84), 1.0))]
    def pane(x0, z0, x1, z1, m):
        me = bpy.data.meshes.new('pane'); me.from_pydata([P(x0, YS - .05, z0), P(x1, YS - .05, z0), P(x1, YS - .05, z1), P(x0, YS - .05, z1)], [], [(0, 1, 2, 3)]); me.update()
        if me.polygons[0].normal.y < 0: me.flip_normals()
        me.materials.append(m); o = bpy.data.objects.new('pane', me); bpy.context.collection.objects.link(o); o.visible_shadow = False
    wh = wz1 - wz0
    for (dx, dz, a_, b_) in ((-ww / 2 - .04, wh / 2, .09, wh + .17), (ww / 2 + .04, wh / 2, .09, wh + .17), (0, -.045, ww + .17, .09), (0, wh + .045, ww + .17, .09)): B((a_, .16, b_), (wx + dx, YS - .02, wz0 + dz), trim, .01)
    B((ww + .3, .22, .05), (wx, YS + .07, wz0 - .03), wood, .01)                                                     # the sill
    # the lower light: pale leaded squares in a border of ruby and blue; over a transom bar, a stained-glass cap, a sunburst (Marie, 1 Jan: "add stained glass caps to windows")
    def poly(pts, m):
        me = bpy.data.meshes.new('pane'); me.from_pydata([P(x, YS - .05, z) for (x, z) in pts], [], [tuple(range(len(pts)))]); me.update()
        if me.polygons[0].normal.y < 0: me.flip_normals()
        me.materials.append(m); o = bpy.data.objects.new('pane', me); bpy.context.collection.objects.link(o); o.visible_shadow = False
    cap = .62; wzc = wz1 - cap; lh = wzc - wz0; cols, rows = 4, 7; cw_, rh = ww / cols, lh / rows
    for r in range(rows):
        for c in range(cols):
            edge = c in (0, cols - 1) or r in (0, rows - 1); corner = c in (0, cols - 1) and r in (0, rows - 1)
            m = panes[0] if corner else panes[(2, 3)[(r + c) % 2]] if edge else panes[4 if (r + c) % 2 else 1]
            pane(wx - ww / 2 + c * cw_, wz0 + r * rh, wx - ww / 2 + (c + 1) * cw_, wz0 + (r + 1) * rh, m)
    for c in range(1, cols): B((.012, .02, lh), (wx - ww / 2 + c * cw_, YS - .035, wz0 + lh / 2), iron, .002)          # the leads
    for r in range(1, rows): B((ww, .02, .012), (wx, YS - .035, wz0 + r * rh), iron, .002)
    B((ww + .02, .12, .06), (wx, YS - .03, wzc), trim, .008)                                                         # the transom bar
    z0c = wzc + .03; hw, hh = ww / 2, cap - .03
    def rim(a): t_ = min(hw / max(1e-6, abs(math.cos(a))), hh / max(1e-6, math.sin(a))) if math.sin(a) > 1e-6 else hw; return (wx + math.cos(a) * t_, z0c + max(0, math.sin(a)) * t_)
    cor = math.atan2(hh, hw); rays = [math.pi * k / 10 for k in range(11)]
    for k in range(10):
        a0, a1 = rays[k], rays[k + 1]; mid = [q for q in (cor, math.pi - cor) if a0 < q < a1]; r0 = .13
        inner = [(wx + math.cos(a) * r0, z0c + math.sin(a) * r0) for a in (a1, a0)]
        poly([rim(a) for a in [a0] + mid + [a1]] + inner, panes[(2, 0, 3, 0, 2, 2, 0, 3, 0, 2)[k]])
        if k: x, z = rim(a0); L_ = math.hypot(x - wx, z - z0c); B((L_, .018, .012), ((x + wx) / 2, YS - .04, (z + z0c) / 2), iron, .002, rot=(0, -a0, 0))
    poly([(wx + math.cos(math.pi * k / 8) * .13, z0c + math.sin(math.pi * k / 8) * .13) for k in range(9)], panes[0])    # the sun at the springing
    sl = sky_light(P(wx, YS + .06, wz0 + wh / 2), (-math.pi / 2, 0, math.pi), ww, wh, 80, 'L_sky0')
    plaster = mat('plaster', (.66, .62, .54), rough=.85, tex=T['plaster'], scale=.5, amt=.2)
    mx, my = (X0 + X1) / 2, (YP + YS) / 2                                                                           # the medallion (Marie, 1 Jan: "those plaster medallions")
    lathe([(.0, 0), (.09, .0), (.12, .018), (.2, .024), (.22, .04), (.36, .046), (.4, .07), (.46, .075)], P(mx, my, Hh - .076), plaster, segs=48)
    for k in range(16):
        a_ = k * math.pi / 8; lathe([(0, 0), (.03, .004), (.034, .02), (0, .03)], P(mx + math.cos(a_) * .29, my + math.sin(a_) * .29, Hh - .06), plaster, segs=10)
    def fret(cx_, cz_, sx_):                                                                                        # a quarter of a wheel, pierced: gingerbread in an opening's corner
        for k in range(5): a_ = math.pi / 2 * k / 4; Lf = .36; B((Lf, .03, .022), (cx_ + sx_ * math.cos(a_) * Lf / 2, YA - .03, cz_ - math.sin(a_) * Lf / 2), trim, .003, rot=(0, sx_ * a_, 0))
        for k in range(8): a_ = math.pi / 2 * (k + .5) / 8; B((.075, .03, .022), (cx_ + sx_ * math.cos(a_) * .36, YA - .03, cz_ - math.sin(a_) * .36), trim, .003, rot=(0, sx_ * (a_ + math.pi / 2), 0))
        lathe([(0, 0), (.03, .0), (.034, .03), (0, .034)], P(cx_, YA - .047, cz_), trim, segs=14, rot=(math.pi / 2, 0, 0))
    fret(XS + .07, L + 2.38, 1); fret(X1 - .07, L + 2.38, -1); fret(X0 + .14, 2.62, 1); fret(XS - .19, 2.62, -1)
    # ---------------------------------------------------------------- gas: a bracket on each flight's wall and one on the half-landing
    sshade = glow('glow_gas_shade', (.95, .8, .6), (1, .72, .4), 6.)
    sconce(P(X0 + .006, Y1 - 1.2, 2.9), (1, 0), brass, sshade, 'L_gas0', watts=46)
    sconce(P(X0 + .006, -7.45, HL + 1.95), (1, 0), brass, sshade, 'L_gas1', watts=46)
    sconce(P(X1 - .006, YU + 1.5, HL + 2.95), (-1, 0), brass, sshade, 'L_gas2', watts=46)
    # what comes in from the rooms at either end: the hall's gas through the arch, the landing's at the top. On the same switch and hours as the brackets, because the hall is kept as the stairs are
    for (n, at, rot, w, h, watts) in (('L_gas3', P((X0 + XS) / 2, YA + .25, 1.7), (math.pi / 2, 0, math.pi), 1.3, 1.5, 26), ('L_gas4', P((XS + X1) / 2, YT + .35, L + 1.7), (math.pi / 2, 0, math.pi), 1.2, 1.2, 16)):
        o = sky_light(at, rot, w, h, watts, n); o = o or bpy.data.objects[n]; o.data.color = (1.0, .78, .5); o['quiet'] = 1; o.data['quiet'] = 1
    bpy.context.scene['info'] = json.dumps({'climb': {'path': [[round(v, 3) for v in P(*p)] for p in PATH], 'rest': REST, 'eye': 1.5, 'tread': G}})
    finish(sh, None, bounds=[])


main(build, __doc__)
