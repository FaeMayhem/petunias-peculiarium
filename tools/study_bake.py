"""Petunia's study, where every visitor starts (2 Jan 2027). The drawing at the top of the front page stays as it is; this is the room you step into.

13 ft 5 (north to south) by 14 ft 5, 10 ft 6 high, upstairs at the front (the plan's box x -2.3 to 2.1, y 1.4 to 5.5). What stands where is what the picture room had:
    -x  NORTH  the workbench and its shelf, the jar with the ghost, the window on the street           +x  SOUTH  the door to the landing, the keys, Uncle Mortimer, the Society's shelf
    -y  WEST   the bookcase, the gaming table before it                                                  +y  EAST   the fire, the deer's skull, the oval mirror; her armchair

Light, one bake each: `electric` (three pearl bulbs on a brass arm fitting, 1911, its flex on porcelain), `lamp` (the kerosene lamp by the chair, the candle on the bench), `fire`, `sky`.

    python3 tools/study_bake.py build | albedo | light <src> <shell|things|loose> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props_medium as PM
BOOKS = PM.bound_books(); import map_bake as MP                                # (each calls setup() for itself, so they come before this room's own)
from roombake import *                     # noqa
import library_bake as LB
import props_wunder as PW
import props_private as PV
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import props_hearth as H
import props_vault as V
import props_lab as PL
import props_kitchen as PK
import papers as PA
import rugs as RU
from PIL import Image, ImageDraw
PI = math.pi
W, D, Hh = 4.1, 4.4, 3.2; LX, RX, BY, FY = -2.05, 2.05, -2.2, 2.2
SOURCES = ('electric', 'lamp', 'fire', 'sky'); WIN = (1.02, 1.3, .98, 1.72); WT, WW, WS, WH = WIN
DW, DH = .96, 2.2; DY = -.4; BX, BT = LX + .36, .8                            # the door to the landing; the workbench's middle and its top
STANDS = {'door': ((1.3, -.35, 1.55), (-2.0, .15, 1.2), 74), 'bench': ((-.75, .15, 1.5), (-2.05, .05, 1.25), 74), 'window': ((-.75, .85, 1.5), (-2.05, 1.05, 1.5), 66), 'fire': ((.0, .25, 1.5), (.0, 2.2, 1.2), 76), 'books': ((-.1, .15, 1.5), (-.1, -2.2, 1.3), 76), 'landingdoor': ((.1, -.1, 1.55), (2.05, -.45, 1.45), 74), 'table': ((-.35, -.5, 1.45), (.75, -1.35, .7), 62)}
TAPS = {'door': [RX - .15, RX + .1, DY - DW / 2 - .1, DY + DW / 2 + .1, 0, 2.3], 'window': [LX - .1, LX + .1, WT - WW / 2, WT + WW / 2, WS + .35, WS + WH]}
SOLID = {'round': [[.78, -1.28, .42], [-1.22, 1.5, .26], [1.3, 1.36, .5], [-1.28, .02, .2], [.6, 1.22, .2]], 'box': [[LX, LX + .74, -1.95, 1.75], [-1.15, .95, 1.75, 2.2], [-1.35, 1.25, -2.2, -1.82], [1.4, 2.05, .3, 1.0], [1.4, 2.05, -2.2, -1.75]]}
FINER = (('picture', 2.2), ('pic-', 2.), ('label', 2.6), ('carpet', 1.1), ('glasseye', 2.), ('hidden', .2))
EYES = [(1.2, -.3, 1.5), (-.7, .1, 1.5), (-.7, .9, 1.5), (0, .2, 1.5), (0, -.6, 1.5), (.1, -1.2, 1.5), (1.4, .4, 1.5), (-.8, -1.2, 1.5), (-.6, 1.3, 1.5), (1.5, -1.2, 1.5)]
setup('study', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'Petunia’s study', 'thrift': True, 'heading': 0, 'eyes': EYES, 'sheets': PM.SHEETS})
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'house3d', 'paintings')


def _save(s, name): return PV._save(s, 'study-' + name) if hasattr(PV, '_save') else None

def paper():
    """the wall: a raven in a wreath of ivy, a quill between each, on the black-green the front page's wall has always been"""
    s = PA.Sheet('#1f2a22', 1, 1); PA.ground(s, '#263329', 'leaf', 1.1); au, iv, iv2, bk, pale = '#8a7440', '#42583c', '#33472f', '#0e1210', '#a59a72'
    def wreath(c):
        for k in range(22): a = k * 2 * PI / 22; r = .158 + .008 * (k % 2); PA.leaf(c, r * math.cos(a), r * math.sin(a) * 1.14, .05, .021, a + PI / 2 + (.55 if k % 2 else -.55), iv if k % 3 else iv2, '#5d7350', .2)
        c.save(); c.scale(1, 1.14); c.arc(0, 0, .156, 0, 2 * PI); c.restore(); PA.line(c, au, .003)
    def raven(c):
        c.move_to(-.088, -.05); c.curve_to(-.05, -.045, -.03, -.03, -.012, .0); c.curve_to(.0, .035, .01, .052, .034, .056); c.curve_to(.05, .057, .058, .05, .066, .04); c.line_to(.1, .032); c.line_to(.068, .027); c.curve_to(.064, .005, .066, -.02, .046, -.045); c.curve_to(.03, -.064, .005, -.07, -.02, -.066); c.line_to(-.1, -.088); c.close_path(); PA.fill(c, bk)
        for k in range(4): c.move_to(-.006 + .008 * k, -.006 - .012 * k); c.curve_to(-.03, -.03 - .008 * k, -.05, -.04 - .008 * k, -.08 + .006 * k, -.056 - .006 * k); PA.line(c, '#2f3d3a', .0028)
        [(c.move_to(x, -.06), c.line_to(x + .004, -.094), PA.line(c, bk, .004)) for x in (.008, .026)]; c.arc(.045, .044, .0042, 0, 2 * PI); PA.fill(c, '#c9a24a'); c.move_to(-.07, -.096); c.curve_to(-.02, -.088, .03, -.1, .085, -.092); PA.line(c, '#5a4630', .006)
    def quill(c):
        c.move_to(-.012, -.13); c.curve_to(0, -.06, .004, .04, .022, .13); PA.line(c, pale, .0032)
        for k in range(13): t = k / 12.; y = -.03 + .155 * t; x = .0 + .02 * t; L = .034 * math.sin(PI * min(1, .18 + t * .85)) + .006; [(c.move_to(x, y), c.line_to(x + sg * L, y + .016), PA.line(c, '#6f6a50' if sg > 0 else '#5b5842', .0055)) for sg in (-1, 1)]
    for x, y in ((.25, .25), (.75, .75)): s.put(wreath, x, y); s.put(raven, x, y, 0, 1, y > .5)
    for x, y in ((.75, .25), (.25, .75)): s.put(quill, x, y, .35 if y > .5 else -.35); [s.put(lambda c: PA.star(c, 0, 0, .012, 5, au, .42), x + dx, y + dy) for dx, dy in ((-.1, .11), (.1, -.11))]
    return PM.put(Image.fromarray((np.clip(s.array(), 0, 1) * 255).astype(np.uint8)), 'study-paper')

def rug(w, l):
    """the carpet: claret, a border of keys and ivy, a great moth's-eye rosette in the middle"""
    s = RU.Rug(w, l, '#3d1014'); s.rim(.05, '#b08a44', .012); s.box(.08, '#1b2a22')
    def leafy(c): [PA.leaf(c, 0, 0, .07, .03, a, '#4f6a46', '#2c3d2a', .2) for a in (.5, 2.6, -PI / 2)]
    def key(c): c.arc(-.05, 0, .022, 0, 2 * PI); PA.line(c, '#b08a44', .01); c.move_to(-.028, 0); c.line_to(.06, 0); PA.line(c, '#b08a44', .01); [(c.move_to(x, 0), c.line_to(x, -.024), PA.line(c, '#b08a44', .009)) for x in (.04, .056)]
    s.round(.17, .2, lambda c, i: key(c) if i % 2 else leafy(c), lambda c: PA.flower(c, 0, 0, .06, 8, '#8c2f2a', '#b08a44')); s.box(.27, '#b08a44'); s.box(.283, '#4a1318')
    for i in range(int(w * 3)):
        for j in range(int(l * 3)): x, y = (i + .5 + (j % 2) / 2) / 3 - w / 2, (j + .5) / 3 - l / 2; (abs(x) < w / 2 - .4 and abs(y) < l / 2 - .4 and math.hypot(x, y) > .52) and s.at(lambda c: PA.flower(c, 0, 0, .034, 5, '#6a1f22', '#8a6c38'), x, y)
    s.at(lambda c: [PA.leaf(c, .2 * math.cos(a), .2 * math.sin(a), .24, .09, a, '#1b2a22' if k % 2 else '#7a2622', '#b08a44', .0) for k, a in enumerate(np.linspace(0, 2 * PI, 17)[:-1])] + [PA.flower(c, 0, 0, .21, 12, '#8c2f2a', '#1b2a22'), PA.flower(c, 0, 0, .1, 8, '#b08a44', '#3d1014')], 0, 0); s.fringe('#a59a72')
    return PM.put(Image.fromarray((np.clip(s.array(), 0, 1) * 255).astype(np.uint8)), 'study-rug')


def flat_(o): return [x for q in o for x in flat_(q)] if isinstance(o, (list, tuple)) and not isinstance(o, Vector) else [o] if isinstance(o, bpy.types.Object) else []

def label(name, rows, w, h, bg=(226, 216, 188), ink=(40, 28, 32), rule=True):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); rule and d.rectangle((w * .02, w * .02, w * .98, h - w * .02), outline=tuple(int(c * .6) for c in bg), width=max(2, w // 130))
    for t, y, s, k in rows: d.text((w / 2, y), t, font=GL.FELL(k, s), fill=ink, anchor='mm')
    return PM.put(PM.old(im, 3) if sum(bg) > 450 else im, name)

def oval(at, wall_n, ry, rz, t, m, name='ovalframe', seg=56):
    """an oval moulding flat on a wall; wall_n: (dx, dy), the way it faces"""
    n = Vector((*wall_n, 0)); al = Vector((-n.y, n.x, 0)); c = Vector(at); return CH.tube([tuple(c + al * ry * math.cos(a) + Vector((0, 0, rz * math.sin(a))) + n * t * .9) for a in np.linspace(0, 2 * PI, seg)], [t] * seg, m, 10, name)

def oval_face(at, wall_n, ry, rz, m, off, name, uv=None):
    n = Vector((*wall_n, 0)); al = Vector((-n.y, n.x, 0)); c = Vector(at) + n * off; f = lambda u, v: c + al * ry * v * math.cos(u * 2 * PI) + Vector((0, 0, rz * v * math.sin(u * 2 * PI))); g = PC._grid(name, 44, 2, f, m, uv=uv or (lambda u, v: (.5 + .5 * v * math.cos(u * 2 * PI), .5 + .5 * v * math.sin(u * 2 * PI))), out=tuple(n)); return g

def televisor(at, wood, gilt, brass, black):
    """the Televisor: a walnut cabinet, a ground-glass screen in a gilt frame, two knobs and a speaking slot. Faces +x"""
    x, y, z = at; scr = mat('tvglass', (.035, .045, .042), rough=.12, coat=.8); o = [box((.27, .31, .42), (x, y, z + .225), wood, .014), box((.3, .34, .022), (x, y, z + .011), wood, .006), box((.29, .33, .02), (x, y, z + .44), wood, .008), PC._grid('screen', 14, 14, lambda u, v: Vector((x + .137 + .012 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), y + (u - .5) * .215, z + .165 + .225 * v)), scr, out=(1, 0, 0))]
    o += [box((.02, .25, .018), (x + .141, y, z + q), gilt, .006) for q in (.157, .398)] + [box((.02, .018, .25), (x + .141, y + q * .117, z + .278), gilt, .006) for q in (-1, 1)]
    for q in (-1, 1): o += [PM.place(flat_([GL.turn([(.024, 0, 1), (.026, .006), (.02, .016), (.014, .026, 1), (0, .027, 1)], (0, 0, 0), black, 20, 2, 'knob')]), (x + .135, y + q * .085, z + .085), 0, (0, PI / 2, 0))]
    o += [box((.008, .07, .008), (x + .137, y, z + .085 + .014 * k), brass, .002) for k in (-1, 0, 1)]; return flat_(o)

def wireless(at, wood, fret, clothm, brass, dialm):
    """the cathedral wireless. Faces +x"""
    x, y, z = at; r = .15; prof = lambda k, zz, ww: [(-ww, zz), (ww, zz)] + [(ww * math.cos(a), zz + k + ww * 1.12 * math.sin(a)) for a in np.linspace(0, PI, 25)]
    ex = lambda P, x0, x1, m, nm: (lambda me: (me.from_pydata([(x0, y + p, q) for p, q in P] + [(x1, y + p, q) for p, q in P], [], [tuple(range(len(P)))[::-1], tuple(range(len(P), 2 * len(P)))] + [(i, (i + 1) % len(P), (i + 1) % len(P) + len(P), i + len(P)) for i in range(len(P))]), me.materials.append(m), (lambda ob: (bpy.context.collection.objects.link(ob), ob)[1])(bpy.data.objects.new(nm, me)))[2])(bpy.data.meshes.new(nm))
    o = [ex(prof(.2, z + .018, r), x - .09, x + .09, wood, 'case'), box((.21, .34, .02), (x, y, z + .01), fret, .005), ex(prof(.1, z + .15, .108), x + .0905, x + .0935, clothm, 'cloth')]; b = o[0].modifiers.new('b', 'BEVEL'); b.width = .006; b.segments = 2; b.limit_method = 'ANGLE'
    zt = lambda q: z + .25 + .121 * math.sqrt(max(0, 1 - (q / .108) ** 2)); o += [box((.006, .007, zt(q) - z - .15), (x + .096, y + q, (zt(q) + z + .15) / 2), fret, .001) for q in np.linspace(-.085, .085, 7)] + [CH.tube([(x + .096, y + .108 * math.cos(a), z + .25 + .121 * math.sin(a)) for a in np.linspace(0, PI, 22)], [.005] * 22, fret, 8, 'rim'), box((.008, .22, .008), (x + .095, y, z + .15), fret, .002)]
    for q in (-.085, .085): o += PM.place(flat_([GL.turn([(.018, 0, 1), (.019, .005), (.014, .018, 1), (0, .019, 1)], (0, 0, 0), fret, 18, 2, 'knob')]), (x + .09, y + q, z + .09), 0, (0, PI / 2, 0))
    o += PM.place(flat_([GL.turn([(.03, 0, 1), (.032, .004), (.028, .007, 1)], (0, 0, 0), brass, 30, 2, 'bezel'), GL.turn([(.027, .0055, 1), (0, .006, 1)], (0, 0, 0), dialm, 26, 1, 'dial')]), (x + .09, y, z + .1), 0, (0, PI / 2, 0)); return o

def carriage_clock(at, brass, dial, glassm):
    """a brass carriage clock: four pillars, bevelled glass, a handle. Faces +x"""
    x, y, z = at; o = [box((.1, .13, .018), (x, y, z + .009), brass, .005), box((.1, .13, .016), (x, y, z + .182), brass, .005), box((.085, .115, .012), (x, y, z + .196), brass, .004), box((.06, .092, .142), (x - .006, y, z + .094), mat('clockbody', (.09, .05, .03), rough=.4), .003)] + [GL.turn([(.008, 0, 1), (.0055, .01), (.0055, .145), (.008, .158, 1)], (x + a * .042, y + b * .056, z + .018), brass, 12, 1, 'pillar') for a in (-1, 1) for b in (-1, 1)]
    o.append(plane_img(dial, .084, .084, (x + .0255, y, z + .104), (PI / 2, 0, PI / 2), name='label-carriage', rough=.4)); o.append(CH.tube(CH.smooth([(x, y - .04, z + .2), (x, y - .044, z + .235), (x, y, z + .252), (x, y + .044, z + .235), (x, y + .04, z + .2)], 6), [.0045] * 3, brass, 9, 'handle')); return o

def frog(at, tin, waxm, skin, belly, red, steel, lean_):
    """a leopard frog on her back in the wax tray, opened down the middle and pinned at hand and foot. Her head toward -y"""
    import sdf3d as SD
    x, y, z = at; o = [box((.24, .36, .008), (x, y, z + .004), tin, .003)] + [box((.008, .36, .03), (x + q * .118, y, z + .018), tin, .003) for q in (-1, 1)] + [box((.24, .008, .03), (x, y + q * .178, z + .018), tin, .003) for q in (-1, 1)] + [box((.224, .344, .012), (x, y, z + .012), waxm, .002)]
    L = lambda P, q: [(q * a, b, c) for a, b, c in P]
    def f(P):
        d = SD.ell(P, (0, .006, .016), (.031, .046, .014)); d = SD.U(d, SD.ell(P, (0, -.05, .013), (.026, .026, .011)), .012); d = SD.U(d, SD.ell(P, (0, .05, .013), (.021, .02, .011)), .01)
        for q in (-1, 1):
            for ch, r0, r1 in ((L(((.024, -.026, .012), (.053, -.016, .01), (.05, -.046, .008), (.063, -.06, .006)), q), .0075, .0032), (L(((.014, .056, .013), (.056, .05, .013), (.062, .098, .01), (.046, .13, .007), (.066, .15, .005)), q), .0125, .003)):
                n = len(ch) - 1
                for k in range(n): a, b = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n; d = SD.U(d, SD.cap(P, ch[k], ch[k + 1], a * (1.05 if k else 1), b), .004)
            for k in range(-1, 2): d = SD.U(d, SD.cap(P, (q * .063, -.06, .006), (q * (.071 + .004 * abs(k)), -.068 + .009 * k, .004), .0019, .0012), .0015)
            for k in range(-2, 3): d = SD.U(d, SD.cap(P, (q * .066, .15, .005), (q * (.083 - .004 * abs(k)), .162 + .0085 * k, .004), .0017, .001), .0015)
        return SD.S(d, SD.ell(P, (0, .004, .032), (.014, .036, .011)), .003)
    v, fc = SD.mesh(f, (-.1, -.09, -.002), (.1, .19, .036), .0017); b = SD.to_blender(v, fc, 'frog'); b.data.materials.append(skin); [setattr(p, 'use_smooth', True) for p in b.data.polygons]; lean_([b], 5200, 'frog'); O = [b]
    O += [PM.ico(.0078, (.0, -.017, .022), red, 2, (.9, 1.1, .75)), *[PM.ico(.0095, (q * .0068, .0, .0205), mat('frogliver', (.16, .03, .02), rough=.25, coat=.6), 2, (.75, 1.35, .6), .1, 3) for q in (-1, 1)], CH.tube(CH.smooth([(-.006, .014, .0195), (.007, .018, .021), (-.007, .023, .021), (.006, .028, .021), (-.005, .032, .02), (.003, .037, .018)], 5), [.0032] * 3, mat('froggut', (.55, .3, .2), rough=.3, coat=.5), 8, 'gut')]
    for q in (-1, 1): O += [PC._grid('flap', 6, 14, lambda u, v, q=q: Vector((q * (.012 * math.sin(PI * (.1 + .8 * v)) ** .5 + .017 * u * math.sin(PI * (.06 + .88 * v)) ** .6), -.03 + .068 * v, .0275 - .011 * u ** 1.6 + .002 * math.sin(v * 19 + q))), belly, thick=.0012, out=(0, 0, 1))]
    PM.place(O, (x, y - .025, z + .0175), 0); o += O
    for px, py in ((-.07, -.066), (.07, -.066), (-.078, .158), (.078, .158), (-.034, -.0), (.034, -.0)): q = Vector((x + px, y - .025 + py, z + .018)); t = q + Vector((px * .12, 0, .03)); o += [PM.rod(tuple(q), tuple(t), .0007, steel, 5), PM.ico(.0032, tuple(t), red, 1)]
    o += [PM.rod((x + .1, y + .06, z + .03), (x + .1, y + .15, z + .03), .0028, steel, 8), H.extrude([(0, -.003), (.03, -.001), (.036, .003), (0, .004)], .001, steel, (x + .1, y + .03, z + .03), 'xy', 'blade', .0003), plane_img(label('label-rana', [('Rana', 62, 76, 'i')], 220, 120), .05, .027, (x - .09, y + .155, z + .0186), (0, 0, PI / 2), name='label-rana', rough=.9)]; return o

def ghostjar(y, z, gilt, black, velvet, brass, frost):
    """the jar with the small ghost in it, in its oval: the thing on the front page, for real. A niche of black velvet, a brass bracket, a jar of something cold that glows a little"""
    at = (LX, y, z); o = [oval_face(at, (1, 0), .36, .45, velvet, .012, 'ovalback'), oval(at, (1, 0), .375, .465, .026, black), oval(at, (1, 0), .345, .435, .007, gilt, 'bead'), PM.rod((LX + .01, y, z + .45), (LX + .012, y - .12, z + .6), .003, gilt, 6), PM.rod((LX + .01, y, z + .45), (LX + .012, y + .12, z + .6), .003, gilt, 6)] if False else [oval_face(at, (1, 0), .36, .45, velvet, .012, 'ovalback'), oval(at, (1, 0), .375, .465, .026, black), oval(at, (1, 0), .345, .435, .007, gilt, 'bead'), PM.rod((LX + .03, y - .12, z + .46), (LX + .012, y, z + .66), .0028, gilt, 6), PM.rod((LX + .03, y + .12, z + .46), (LX + .012, y, z + .66), .0028, gilt, 6), PM.ico(.014, (LX + .016, y, z + .665), brass, 2)]
    jx, jz = LX + .17, z - .27; o += [GL.turn([(.13, 0, 1), (.136, .006), (.13, .012, 1), (0, .012, 1)], (jx, y, jz - .013), brass, 34, 1, 'bracket'), CH.tube(CH.smooth([(LX + .02, y, jz - .11), (LX + .08, y, jz - .1), (LX + .14, y, jz - .016)], 6), [.009, .008, .009], brass, 9, 'arm')]
    for q in PW.jar((jx, y, jz), .135, .5, mat('jarcork', (.42, .28, .15), rough=.9)): o.append(q)
    gm = glow('glow_lamp_ghost', (.62, .8, .74), (.35, .8, .68), .55); N = 44
    def sheet(u, v): a = u * 2 * PI; r = .072 * (math.sin(min(1, v * 2.2) * PI / 2) ** .7) * (1 + .18 * max(0, v - .5)); w_ = .014 * max(0, v - .55) * 2.2 * math.sin(a * 5); hz = .225 - .2 * v ** 1.15 + (.014 * math.sin(a * 5) if v > .93 else 0); return Vector((jx + (r + w_) * math.cos(a), y + (r + w_) * math.sin(a), jz + .065 + hz))
    o.append(PC._grid('ghost', N, 22, sheet, gm, thick=.0, out=(0, 0, 1))); dk = mat('ghosteye', (.01, .02, .02), rough=.4); o += [PM.ico(.0115, (jx + .066, y + q * .026, jz + .235), dk, 2, (.5, .9, 1.25)) for q in (-1, 1)] + [PM.ico(.01, (jx + .0705, y, jz + .198), dk, 2, (.45, .9, 1.35))]; [setattr(q, 'visible_shadow', False) for q in o if q.name.startswith('ghost')]
    o.append(plane_img(label('label-no1', [('No. 1', 62, 82, 'i')], 220, 130), .05, .03, (jx + .137, y + .05, jz + .38), (PI / 2, .12, PI / 2), name='label-no1', rough=.9)); return o


def build():
    s = reset(); T = gen_textures(); PC.textures(T); HOT.clear(); rn = random.Random(1852)
    wal = mat('walnut', (.1, .05, .026), rough=.36, tex=T['wood'], scale=1.1, amt=.5, coat=.4); walv = mat('walnutv', (.1, .05, .026), rough=.38, tex=T['woodv'], scale=1.1, amt=.5, coat=.4); bench = mat('benchtop', (.21, .125, .068), rough=.5, tex=T['wood'], scale=1.3, amt=.65, coat=.12); mah = mat('mahogany', (.14, .045, .026), rough=.3, tex=T['wood'], scale=1.1, amt=.42, coat=.6); mahv = mat('mahoganyv', (.14, .045, .026), rough=.3, tex=T['woodv'], scale=1.1, amt=.42, coat=.6); carve = mat('mahcarved', (.115, .036, .02), rough=.36, tex=T['woodv'], scale=2.5, amt=.3, coat=.5)
    brass = mat('brass', (.5, .35, .15), rough=.4, metal=.8, tex=T['scratch'], scale=4, amt=.3); gilt = mat('giltframe', (.5, .34, .1), rough=.34, metal=.6, tex=T['plaster'], scale=5, amt=.3); iron = mat('iron', (.05, .048, .047), rough=.5, metal=.45); steel = mat('steel', (.55, .55, .56), metal=.85, rough=.25); black = mat('blackbase', (.015, .012, .012), rough=.2, coat=.7); ebony = mat('ebonyframe', (.03, .02, .018), rough=.3, coat=.5); oakf = mat('oakframe', (.16, .09, .045), rough=.45, tex=T['wood'], scale=2, amt=.5); porc = mat('porcelain', (.72, .7, .64), rough=.15, coat=.8); flex = mat('flexcord', (.11, .075, .04), rough=.9); wax = mat('wax', (.76, .7, .55), rough=.45); bone = mat('bonem', (.66, .6, .46), rough=.6); velvet = mat('blackvelvet', (.02, .018, .022), rough=.95, sheen=.4, tex=T['nap'], scale=4, amt=.3)
    ox = mat('oxblood', (.13, .008, .016), rough=.85, sheen=.12, tex=T['nap'], scale=4, amt=.4); grn = mat('greencurtain', (.02, .1, .065), rough=.95, sheen=.4, tex=T['nap'], scale=4, amt=.35); glass_ = GL.glass_m('clearglass', (.66, .7, .68)); lin = mat('linen', (.66, .62, .54), rough=.95, sheen=.2, tex=T['nap'], scale=5, amt=.15)
    def solo(fn): col = bpy.context.collection; was = list(col.objects); [col.objects.unlink(o) for o in was]; r = fn(); [col.objects.link(o) for o in was]; return r
    M_ = type('M', (), {'HOT': HOT, 'hot': staticmethod(hot)}); MP.M = M_
    # ---- the room
    wall = img_wall_mat(paper(), 1 / .95, rough=.85); ceil = mat('studyceil', (.17, .145, .1), rough=.9, tex=T['plaster'], scale=1.2, amt=.25); floor = mat('studyfloor', (.15, .085, .048), rough=.38, tex=T['planks'], scale=.32, amt=.55, coat=.35)
    shell0 = set(bpy.data.objects); room_shell_gaps(W, D, Hh, wall, walv, floor, ceil, wal, dado=.95, rail=2.72, gaps={'right': [(DY - DW / 2 - .09, DY + DW / 2 + .09, DH + .11)], 'left': [(WT - WW / 2, WT + WW / 2, WS + WH)]}); sh = [o for o in bpy.data.objects if o not in shell0]
    sh += under_window(LX, WIN, wall, walv, wal, .95); sh += [box((.1, D, .11), (x, 0, Hh - .055), wal, .012) for x in (-1.02, 0, 1.02)] + [box((W, .1, .11), (0, y, Hh - .056), wal, .012) for y in (-1.1, 0, 1.1)]
    hot('doorleaf', *door(RX, 'y', DY, DW, DH, walv, wal, brass, 'door_')); HOT.pop('door_', None); hot('windowframe', *open_window(M_, LX, WIN, wal, brass, grn, cw=.3, floor=.98))
    hot('carpet', plane_img(rug(2.3, 2.5), 2.3, 2.5, (.12, -.28, .006), (0, 0, 0), name='carpet', rough=.95)); br = plane_img(H.braid_png(), 1.3, .84, (-.05, 1.36, .012), (0, 0, 0), name='carpetbraid', rough=1.); hot('hearthrug', br)
    # ---- north: the workbench the length of the wall under the shelf and the window
    y0, y1 = -1.93, 1.72; yc = (y0 + y1) / 2; hot('bench', box((.72, y1 - y0, .05), (BX, yc, BT - .025), bench, .008), box((.025, y1 - y0 - .06, .1), (BX + .32, yc, BT - .1), walv, .004)); hot('bench', *[box((.05, .05, BT - .05), (BX + .3, y, (BT - .05) / 2), walv, .006) for y in (y0 + .05, -.42, .42, y1 - .05)], *[box((.6, .02, .62), (BX, y, .41), walv, .003) for y in (y0 + .03, -.45, .45, y1 - .03)])
    for (a, b) in ((y0 + .05, -.45), (.45, y1 - .05)): hot('bench', box((.02, b - a, .6), (BX + .28, (a + b) / 2, .4), walv, .003), *[x for k in range(3) for x in (box((.022, (b - a) / 3 - .03, .54), (BX + .293, a + (b - a) * (k + .5) / 3, .4), wal, .008), PM.ico(.014, (BX + .32, a + (b - a) * (k + .5) / 3 + (b - a) / 6 - .05, .46), brass, 2))])
    hot('drawer', box((.024, .74, .085), (BX + .336, 0, BT - .098), wal, .006), *[CH.tube(CH.smooth([(BX + .348, q * .2 - .045, BT - .09), (BX + .376, q * .2 - .04, BT - .1), (BX + .376, q * .2 + .04, BT - .1), (BX + .348, q * .2 + .045, BT - .09)], 5), [.005] * 3, brass, 8, 'pull') for q in (-1, 1)])
    hot('stool', GL.turn([(0, .55, 1), (.155, .55, 1), (.17, .562), (.17, .585), (.155, .6, 1), (.1, .592), (0, .59, 1)], (-1.28, .02, 0), mat('stoolhide', (.2, .035, .025), rough=.4, coat=.4), 34, 3, 'seat'), *[CH.tube([(-1.28 + .1 * math.cos(a), .02 + .1 * math.sin(a), .555), (-1.28 + .16 * math.cos(a), .02 + .16 * math.sin(a), .01)], [.017, .013], walv, 10, 'leg') for a in (.79, 2.36, 3.93, 5.5)], PM.torus(.14, .008, (-1.28, .02, .2), walv, seg=30, minor=7), *[PM.ico(.006, (-1.28 + .169 * math.cos(a), .02 + .169 * math.sin(a), .575), brass, 1) for a in np.linspace(0, 2 * PI, 25)[:-1]])
    tv = (BX - .08, -1.62, BT); hot('televisor', *televisor(tv, wal, gilt, brass, black))
    og = solo(lambda: PL.organs({'eyes': (BX - .02, -1.22, BT + .001, PI / 2), 'heart': (BX - .12, -.99, BT + .001, PI / 2), 'kidneys': (BX - .02, -.75, BT + .001, PI / 2)}, .095, .3, lean))
    for k, (r_, h_, nm) in {'eyes': (.085, .25, 'Eye'), 'heart': (.105, .35, 'Heart'), 'kidneys': (.085, .25, 'Kidney')}.items():
        p = {'eyes': (BX - .02, -1.22, BT + .001), 'heart': (BX - .12, -.99, BT + .001), 'kidneys': (BX - .02, -.75, BT + .001)}[k]; hot('jar-' + k, *PW.jar(p, r_, h_, mat('jarlid', (.09, .07, .05), rough=.5)), *og[k], plane_img(label('label-' + k, [(nm, 62, 78, 'i')], 260, 130), .062, .031, (p[0] + r_ + .0015, p[1], p[2] + h_ * .62), (PI / 2, 0, PI / 2), name='label-' + k, rough=.9))
    hot('frog', *frog((BX + .1, -.33, BT), mat('traytin', (.4, .4, .41), rough=.35, metal=.8), mat('dissectwax', (.05, .048, .042), rough=.6), mat('frogskin', (.13, .17, .055), rough=.3, coat=.5, tex=T['plaster'], scale=14, amt=.5), mat('frogbelly', (.42, .27, .19), rough=.35, coat=.4), mat('frogred', (.4, .02, .02), rough=.2, coat=.6), steel, lean))
    hot('wireless', *wireless((BX - .12, .17, BT), wal, mat('radiofret', (.055, .028, .018), rough=.35, coat=.5), mat('radiocloth', (.42, .3, .13), rough=.95, sheen=.4, tex=T['nap'], scale=9, amt=.5), brass, mat('dialcream', (.66, .55, .33), rough=.5)))
    fl = glow('glow_lamp_flame', (1, .74, .36), (1, .62, .26), 9.); cs, cf = PM.candlestick((BX + .12, .1, BT), brass, wax, fl, .14, .12); cs = flat_(cs); hot('candle', *cs); light('L_lamp1', tuple(Vector(cf) + Vector((.03, 0, .05))) if not isinstance(cf, bpy.types.Object) else (BX + .12, .1, BT + .32), 13, (1, .62, .28), .04)
    hot('clock', *carriage_clock((BX + .03, .46, BT), brass, PM.dial_png('studyclock', 11, 50), glass_)); hot('microscope', *V.microscope((BX + .06, .74, BT), -PI / 2 + .25, mat('scopebrass', (.55, .36, .12), rough=.3, metal=.8), black))
    pages = H.receipt_pages(); hot('notebook', *PM.open_book((BX + .1, 1.1, BT), PI / 2 + .12, pages, .16, .22), *PM.quill((BX - .12, 1.34, BT), 2.2)); hot('plants', *flat_(plants(brass, rn)))
    fur = mat('vesaliusfur', (.05, .034, .026), rough=.5, sheen=.6, tex=T['nap'], scale=30, amt=.3); loose('cat-sill', PK.cat_asleep((LX + .2, 1.48, BT + .0), PI / 2 + .3, fur), 'cat', True)
    # the shelf over the bench, and the wall above it
    sz = 1.42; hot('shelf', box((.21, 1.84, .028), (LX + .105, -.98, sz), wal, .006), *[H.extrude([(0, 0), (.17, 0), (.15, -.03), (.06, -.07), (.025, -.17), (0, -.18)], .024, walv, (LX, y, sz - .014), 'xz', 'shelfbracket', .004) for y in (-1.72, -.98, -.24)])
    hot('phreno', *PW.phrenology((LX + .11, -1.66, sz + .014), PI / 2, mat('glazehead', (.66, .63, .55), rough=.12, coat=.9), mat('glazeblue', (.04, .09, .26), rough=.2, coat=.6)))
    C = (((.34, .1, .02), (.7, .35, .12)), ((.02, .07, .3), (.25, .4, .85)), ((.03, .22, .07), (.25, .65, .32))); ck = mat('corkm', (.42, .28, .15), rough=.9)
    for k, (w_, c) in enumerate(zip(('Laudanum', 'Arsenic', 'Tonic'), C)): hot('bottles', *V.phial(('tall', 'squat', 'tall')[k], (LX + .11, -.52 + .13 * k, sz + .014), GL.liquid_m('liq-st%d' % k, *c), ck, w_, PI / 2))
    tk = mat('trunkhide', (.17, .03, .03), rough=.5, tex=T['nap'], scale=5, amt=.4, coat=.2); ty, tz = -.98, sz + .014; hot('weathertrunk', box((.16, .36, .11), (LX + .11, ty, tz + .055), tk, .006), *flat_([H.extrude([(.08 * math.cos(a), .055 * math.sin(a)) for a in np.linspace(0, PI, 14)], .36, tk, (LX + .11, ty, tz + .112), 'xz', 'lid', .004)]), *[box((.168, .022, .115), (LX + .11, ty + q * .11, tz + .056), mat('trunkstrap', (.07, .04, .025), rough=.5), .003) for q in (-1, 1)], box((.012, .05, .04), (LX + .193, ty, tz + .1), brass, .003), plane_img(label('label-weather', [('For cold days', 60, 62, 'i')], 420, 120), .13, .037, (LX + .1915, ty, tz + .045), (PI / 2, 0, PI / 2), name='label-weather', rough=.9))
    gy, gz = -1.0, 2.14; hot('ghostjar', *ghostjar(gy, gz, gilt, black, velvet, brass, None)); hot('numberplate', plane_img(label('label-plate1', [('No. 1', 56, 84, 'r')], 420, 110, (150, 112, 48), (36, 22, 10)), .15, .04, (LX + .008, -.34, 1.64), (PI / 2, 0, PI / 2), name='label-plate1', rough=.35), box((.006, .16, .048), (LX + .003, -.34, 1.64), brass, .002)) if False else None
    for k, (z_, who) in enumerate(((2.34, 'petunia'), (1.98, 'atticus'))): hot('sil-' + who, *silhouette((LX, -.32, z_), who, gilt, velvet))
    wr = imgmat('picture-hairwreath', PM.wreath_png(), .6, 0.); hot('hairwreath', box((.05, .36, .44), (LX + .025, -1.7, 2.06), ebony, .012), plane_img(PM.wreath_png(), .28, .28, (LX + .0515, -1.7, 2.1), (PI / 2, 0, PI / 2), name='picture-hairwreath', rough=.5), plane_img(label('label-memoriam', [('In Memoriam', 58, 56, 'i')], 420, 110, (30, 22, 20), (176, 148, 92)), .17, .044, (LX + .0515, -1.7, 1.895), (PI / 2, 0, PI / 2), name='label-memoriam', rough=.5))
    # ---- east: the fire under the deer, the ship and the rockweed on the shelf, the oval mirror, three paintings; her chair
    mx = -.1; marb = mat('studymarble', (.3, .29, .27), rough=.2, tex=T['marble'], scale=1.1, amt=.5, coat=.5); tile = mat('studytile', (.03, .09, .07), rough=.1, coat=.9); hot('mantel', *PF.mantelpiece((mx, FY - .17, 0), 0, marb, 1.7, 1.18, .34, (.76, .74), tile, iron, brass)); em = glow('glow_fire_embers', (1, .34, .07), (1, .34, .07), 4.); r_ = random.Random(6)
    co = [PM.ico(r_.uniform(.03, .05), (mx + r_.uniform(-.25, .25), FY - .2 + r_.uniform(-.05, .05), .2 + r_.uniform(0, .07)), em if k % 3 else mat('coal', (.02, .018, .017), rough=.8), 1, (1, .8, .7), .3, k) for k in range(28)]; [setattr(o, 'visible_shadow', False) for o in co]; hot('fire_', *co); HOT.pop('fire_'); light('L_fire', (mx, FY - .32, .38), 46, (1, .45, .16), .1); HOT.setdefault('mantel', [])
    import room3d_study as OS; OS.T = T; zs = 1.21; sk = solo(lambda: OS.deer_skull(0, 0, .62, 0)); bpy.context.view_layer.update(); [settle_(o) for o in sk]; lean(sk, 5200, 'deer'); P = [o.matrix_world @ v.co for o in sk for v in o.data.vertices]; zl = min(p.z for p in P); PM.place(sk, (mx, FY + .004, 1.62 - zl), PI / 2); hot('deer', *sk)
    shp = solo(lambda: OS.ship_in_bottle(0, 0, 0, glass_)); [settle_(o) for o in shp]; PM.place(shp, (mx - .5, FY - .2, zs), PI / 2); hot('ship', *shp); rk = plane_img(OS.rockweed_png(), .19, .19, (mx + .5, FY - .188, zs + .118), (PI / 2 - .16, 0, 0), name='picture-rockweed', rough=.9); fr = box((.235, .016, .235), (mx + .5, FY - .176, zs + .117), gilt, .006, rot=(-.16, 0, 0)); hot('rockweed', fr, rk)
    for q in (-1, 1): hot('mantel', *flat_(PM.candlestick((mx + q * .74, FY - .2, zs), brass, wax, mat('wick', (.02, .015, .012), rough=1), .2, .1)))
    mir = mat('ovalsilver', (.4, .39, .41), metal=1, rough=.14); ma = (-1.52, FY, 1.8); hot('mirrorframe', oval(ma, (0, -1), .27, .38, .03, gilt), oval(ma, (0, -1), .235, .345, .008, gilt, 'bead'), oval_face(ma, (0, -1), .25, .36, mir, .014, 'ovalglass'), *[PM.ico(.022, (ma[0] + .27 * math.cos(a), FY - .05, ma[2] + .38 * math.sin(a)), gilt, 1, (1, .6, 1)) for a in (PI / 2, 0, PI, -PI / 2)])
    def hung(k, path, w, h, at, wl, m, b=.05): o = MP.picture(k, path, w, h, at, wl, m, b); o[-1].data.materials[0].name = 'pic-' + k; HOT.pop(k, None); hot(k, *o)
    A = lambda n: os.path.join(ART, n + '.webp'); A = (lambda f: lambda n: png_(f(n), n))(A)
    hung('nightmare', A('nightmare'), .72, .577, (1.42, FY, 2.3), 'front', gilt, .06); hung('isle', A('isle'), .6, .428, (1.42, FY, 1.7), 'front', ebony); hung('vangogh', A('vangogh'), .3, .398, (RX, 1.62, 1.66), 'right', ebony); hung('burial', A('burial'), .42, .285, (RX, 1.62, 2.18), 'right', oakf, .045)
    hot('armchair', *PF.wing_chair((1.3, 1.36, 0), -1.72, carve, ox)); hot('armchair', *throw((1.3, 1.36, 0), -1.72, T)); hot('footstool', *flat_(footstool((.6, 1.22, 0), .3, carve, ox, brass)))
    st = (-1.22, 1.5); hot('sidetable', *PM.tripod_table((*st, 0), .24, .66, mah)); hot('yarn', *H.basket((st[0] - .05, st[1] + .07, .672), mat('willow', (.3, .2, .1), rough=.85, tex=T['nap'], scale=6, amt=.4), .115, .09, .4), *[PM.ico(.04, (st[0] - .05 + .05 * math.cos(a), st[1] + .07 + .05 * math.sin(a), .735), mat('yarn%d' % k, c, rough=1., sheen=.5, tex=T['nap'], scale=18, amt=.5), 3) for k, (a, c) in enumerate(((.5, (.35, .03, .05)), (2.5, (.06, .2, .1)), (4.6, (.5, .42, .25))))], *[PM.rod((st[0] - .08 + .05 * q, st[1] + .05, .72), (st[0] - .1 + .12 * q, st[1] - .02, .93), .0032, bone, 7) for q in (-1, 1)])
    lp = (st[0] + .12, st[1] - .1, .67); hot('kerosene', GL.turn([(.05, 0, 1), (.055, .008), (.028, .025), (.022, .05), (.05, .075), (.056, .1), (.04, .125), (.024, .135, 1)], lp, brass, 28, 3, 'font'), GL.turn([(.026, .134, 1), (.034, .15), (.036, .175), (.022, .22), (.0185, .29, 1)], lp, glass_, 26, 3, 'chimney'), GL.turn([(.004, 0, 1), (.011, .012), (.008, .03), (0, .05, 1)], (lp[0], lp[1], lp[2] + .148), fl, 12, 2, 'flame')); light('L_lamp0', (lp[0], lp[1], lp[2] + .2), 30, (1, .68, .34), .04)
    hot('crate', *crate((1.72, .68, 0), T))
    # ---- west: the bookcase, four paintings, the gaming table, the basket of novels and the red book
    for o in BOOKS(-1.32, 1.2, BY, 'x', .1, 2.5, 6, walv, 177, .34): hot('bookcase', o)
    hung('vesalius', A('vesalius'), .32, .553, (1.66, BY, 2.14), 'back', oakf); hung('gravedigger', A('gravedigger'), .32, .451, (1.66, BY, 1.46), 'back', ebony); hung('fiddle', A('fiddle'), .32, .397, (-1.7, BY, 2.26), 'back', gilt); hung('flight', A('flight'), .28, .4, (-1.7, BY, 1.68), 'back', ebony)
    nb = (1.68, -1.95, 0); hot('novels', *H.basket(nb, mat('willow', (.3, .2, .1), rough=.85), .19, .22, .0)); nov = [(Matrix.Translation((nb[0] - .12 + .05 * k, nb[1], .12)) @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Rotation(.05 * k, 4, 'X'), .2, .135, .034, k % 5, k % 4) for k in range(5)]
    hot('novels', *[box((.032, .135, .2), (nb[0] - .1 + .045 * k, nb[1] - .01 * (k % 2), .17), mat('novel%d' % k, ((.3, .04, .06), (.06, .15, .2), (.4, .33, .14), (.1, .17, .09), (.24, .13, .24))[k], rough=.55), .003, rot=(.06 * (k % 3 - 1), .1 * (k - 2), 0)) for k in range(5)], *[box((.026, .128, .194), (nb[0] - .1 + .045 * k, nb[1] - .01 * (k % 2) + .004, .172), mat('pageedge', (.6, .54, .4), rough=.95), .001, rot=(.06 * (k % 3 - 1), .1 * (k - 2), 0)) for k in range(5)])
    hot('redbook', box((.04, .17, .25), (1.02, BY + .44, .128), mat('redbook', (.4, .02, .03), rough=.4, coat=.3), .004, rot=(0, -.25, .5)), box((.033, .165, .242), (1.022, BY + .444, .129), mat('pageedge', (.6, .54, .4), rough=.95), .001, rot=(0, -.25, .5)))
    hot('gamestable', *gamestable((.78, -1.28, 0), mahv, mah, T, bone))
    # ---- south: the door to the landing with its letter slot; keys, paintings, Uncle Mortimer, the Society's cups
    hot('letterslot', box((.012, .3, .075), (RX - .098, DY, 1.12), brass, .004), box((.006, .22, .022), (RX - .1045, DY, 1.12), mat('slotdark', (.01, .008, .008), rough=.9), .001)); ky = DY + DW / 2 + .24
    hot('keys', box((.016, .09, .05), (RX - .008, ky, 1.66), brass, .004), CH.tube(CH.smooth([(RX - .012, ky, 1.66), (RX - .05, ky, 1.645), (RX - .055, ky, 1.67)], 5), [.005] * 3, brass, 8, 'hook'), PM.torus(.045, .0035, (RX - .04, ky, 1.61), iron, rot=(0, PI / 2, 0), seg=30, minor=7), *[o for k in range(6) for o in key((RX - .04 - .004 * (k % 3), ky + .04 * math.sin(-.9 + .36 * k), 1.61 - .043 * math.cos(-.9 + .36 * k)), (-.5 + .2 * k), (.09, .12, .075, .13, .1, .085)[k], iron if k % 3 else brass)])
    hung('sabbath', A('sabbath'), .82, .26, (RX, DY, 2.5), 'right', gilt, .045); hung('lighthouse', lighthouse(), .42, .3, (RX, .98, 2.2), 'right', gilt, .045); hung('rosine', A('rosine'), .3, .42, (RX, .98, 1.68), 'right', gilt, .05)
    my, mz = -1.52, 2.1; mm = imgmat('picture-mortimer', A('mortimer'), .5, 0.); hot('mortimer', oval((RX, my, mz), (-1, 0), .27, .34, .032, gilt), oval((RX, my, mz), (-1, 0), .232, .302, .008, gilt, 'bead'), oval_face((RX, my, mz), (-1, 0), .25, .32, mm, .016, 'mortimer'), plane_img(label('label-mortimer', [('Mortimer', 56, 70, 'i')], 420, 110, (150, 112, 48), (36, 22, 10)), .15, .04, (RX - .034, my, mz - .415), (PI / 2, 0, -PI / 2), name='label-mortimer', rough=.35), box((.03, .16, .048), (RX - .016, my, mz - .415), gilt, .004))
    hot('cupshelf', box((.17, .84, .024), (RX - .085, my, 1.3), wal, .005), *[H.extrude([(0, 0), (-.14, 0), (-.12, -.03), (-.05, -.06), (-.02, -.13), (0, -.14)], .02, walv, (RX, my + q * .33, 1.288), 'xz', 'shelfbracket', .003) for q in (-1, 1)], plane_img(label('label-society', [('L & L', 56, 78, 'r')], 300, 110, (150, 112, 48), (36, 22, 10)), .11, .04, (RX - .172, my, 1.3), (PI / 2, 0, -PI / 2), name='label-society', rough=.35)); w_ = CH.ware(); hot('cupshelf', *[o for k, q in enumerate((-.3, -.1, .1, .3)) for o in flat_(CH.cup((RX - .09, my + q, 1.312), w_, k * 1.1, True, .9))])
    # ---- the electric light of 1911: a brass fitting with three arms, run in cloth flex over porcelain
    pb = glow('glow_electric_pearl', (.9, .82, .66), (1, .82, .55), 3.4); zc = 2.52; hot('pendant', PM.rod((0, 0, zc + .03), (0, 0, Hh - .11), .009, brass, 10), GL.turn([(.0, -.07, 1), (.02, -.06), (.045, -.02), (.05, .01), (.025, .045), (.012, .06, 1)], (0, 0, zc), brass, 26, 3, 'body'), GL.turn([(.07, 0, 1), (.06, .03), (.02, .045, 1)], (0, 0, Hh - .155), brass, 26, 2, 'rosecap'))
    for k in range(3):
        a = PI / 6 + k * 2 * PI / 3; c, s_ = math.cos(a), math.sin(a); hot('pendant', CH.tube(CH.smooth([(.03 * c, .03 * s_, zc), (.15 * c, .15 * s_, zc - .05), (.27 * c, .27 * s_, zc + .02), (.3 * c, .3 * s_, zc - .05)], 7), [.0075] * 4, brass, 9, 'arm'), GL.turn([(.022, .0, 1), (.024, .02), (.014, .035, 1)], (.3 * c, .3 * s_, zc - .085), brass, 18, 2, 'cap'), (lambda q: (setattr(q, 'visible_shadow', False), q)[1])(GL.turn([(.018, 0, 1), (.026, -.014), (.072, -.05), (.082, -.085), (.076, -.088, 1), (.066, -.052), (.022, -.014)], (.3 * c, .3 * s_, zc - .07), pb, 30, 3, 'tulip'))); light('L_electric%d' % k, (.3 * c, .3 * s_, zc - .17), 30, (1, .8, .52), .07)
    hot('pendant', *V.knob_line([(x, .12, Hh - .001, (0, 0, -1)) for x in (.1, .9)] + [(1.06, .12, Hh - .11, (0, 0, -1))] + [(x, .12, Hh - .001, (0, 0, -1)) for x in (1.3, 2.0)] + [(RX - .001, .12, z, (-1, 0, 0)) for z in (3.0, 2.85)], porc, flex)) if False else None; hot('switch', PM.place(flat_([GL.turn([(.03, 0, 1), (.032, .006), (.03, .016), (.022, .022, 1), (0, .022, 1)], (0, 0, 0), porc, 26, 2, 'switch')]), (RX, DY - DW / 2 - .2, 1.35), 0, (0, -PI / 2, 0))[0], box((.022, .008, .018), (RX - .03, DY - DW / 2 - .2, 1.355), brass, .002, rot=(0, .4, 0)))
    s['info'] = json.dumps({'spots': {}}); boxes_from_hot(M_, skip=('doorleaf', 'windowframe')); finish(sh, None)


def settle_(o):
    """a borrowed piece as a plain mesh in the room's own metres"""
    bpy.context.view_layer.objects.active = o; [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True); bpy.ops.object.make_single_user(object=True, obdata=True)
    if o.type != 'MESH' or o.modifiers: bpy.ops.object.convert(target='MESH')
    o = bpy.context.view_layer.objects.active; M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix.Identity(4); return o

def png_(path, name):
    """(the page keeps the paintings as webp; the bakes want png)"""
    p = os.path.join(PM.TEX, 'study-%s.png' % name); Image.open(path).convert('RGB').save(p); return p

def silhouette(at, who, gilt, velvet):
    """a cut-paper profile in an oval: hers with the hat, his with the long hair of a poet"""
    im = Image.new('RGB', (600, 760), (214, 202, 168)); d = ImageDraw.Draw(im); k = (20, 16, 18)
    face = [(230, 300), (222, 340), (214, 372), (196, 404), (192, 416), (210, 424), (208, 440), (200, 450), (208, 462), (204, 476), (212, 492), (214, 520), (236, 536), (276, 530), (292, 560), (280, 620), (200, 690), (170, 760), (470, 760), (440, 680), (392, 620), (380, 540), (404, 460), (412, 380), (390, 300), (320, 262), (262, 270)]
    d.polygon(face, fill=k)
    if who == 'petunia': d.ellipse((300, 330, 452, 480), fill=k); d.ellipse((160, 250, 486, 306), fill=k); d.polygon([(232, 280), (244, 150), (388, 140), (414, 280)], fill=k); d.ellipse((240, 126, 392, 168), fill=k); [d.ellipse((380 + 16 * i, 110 + 22 * i, 440 + 16 * i, 190 + 22 * i), fill=k) for i in range(4)]; [d.ellipse((232 + 24 * i, 556 + 8 * (i % 2), 262 + 24 * i, 588 + 8 * (i % 2)), fill=k) for i in range(6)]
    else: [d.ellipse((246 + 34 * math.cos(a) * (1 + i * .1) + 60, 300 + 90 * math.sin(a) - 40, 346 + 34 * math.cos(a) + 70, 420 + 90 * math.sin(a) - 30), fill=k) for i, a in enumerate(np.linspace(-1.4, 1.7, 9))]; d.ellipse((232, 236, 420, 400), fill=k); d.polygon([(252, 560), (392, 560), (440, 640), (240, 640)], fill=k); d.polygon([(230, 600), (300, 560), (310, 640)], fill=(150, 138, 112))
    m = imgmat('picture-sil-' + who, PM.put(PM.old(im, 8), 'sil-' + who), .7, 0.); return [oval(at, (1, 0), .105, .135, .014, gilt), oval_face(at, (1, 0), .1, .13, m, .01, 'sil'), PM.ico(.01, (at[0] + .014, at[1], at[2] + .155), gilt, 2)]

def lighthouse():
    """the Boon Island light, in oils: a tower on a bare ledge, weather coming"""
    w, h = 1000, 714; g = np.random.default_rng(5); yy, xx = np.mgrid[0:h, 0:w]; a = np.zeros((h, w, 3)); t = yy / h; a[:] = (np.array((.2, .24, .26)) * (1 - t)[..., None] + np.array((.52, .5, .42)) * t[..., None]); import cv2
    cl = sum(cv2.resize(g.random((4 * 2 ** k, 6 * 2 ** k)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .5 ** k for k in range(6)) / 2; a = a * (.55 + .75 * cl[..., None]); hz = int(h * .62); sea = yy > hz; d_ = (yy - hz) / (h - hz); wv = np.sin(yy * .55 / (.25 + np.clip(d_, 0, 1)) + 3 * cl * 6 + xx * .012); a[sea] = (np.array((.1, .16, .17)) * (1 + .35 * np.clip(wv, -1, 1))[..., None] + .05 * cl[..., None])[sea]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.polygon([(470, 470), (520, 452), (600, 442), (760, 440), (850, 456), (930, 486), (880, 510), (640, 520), (500, 500)], fill=(46, 42, 38)); d.polygon([(600, 448), (640, 440), (760, 440), (820, 462), (700, 470)], fill=(82, 74, 62)); d.polygon([(664, 448), (676, 190), (724, 190), (738, 448)], fill=(150, 146, 134)); d.polygon([(706, 448), (706, 190), (724, 190), (738, 448)], fill=(92, 90, 84)); d.rectangle((668, 176, 732, 192), fill=(40, 38, 38)); d.rectangle((682, 138, 718, 178), fill=(236, 206, 128)); d.polygon([(676, 140), (700, 112), (724, 140)], fill=(40, 36, 36)); d.polygon([(740, 448), (740, 408), (772, 392), (804, 408), (804, 448)], fill=(104, 98, 86)); [d.rectangle((694, y, 704, y + 16), fill=(40, 40, 42)) for y in (230, 300, 370)]
    L = Image.new('L', (w, h), 0); ImageDraw.Draw(L).polygon([(700, 156), (0, 40), (0, 210)], fill=70); L = L.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(16)); im = Image.composite(Image.new('RGB', (w, h), (240, 220, 160)), im, L); [d.line([(int(x), int(y)), (int(x + g.uniform(8, 30)), int(y - g.uniform(0, 6)))], fill=(206, 208, 198), width=3) for x, y in zip(g.uniform(470, 930, 60), g.uniform(486, 520, 60))] if False else None
    im = im.filter(__import__('PIL.ImageFilter', fromlist=['x']).ModeFilter(9)); return PM.put(PM.old(im, 12, False), 'study-lighthouse')

def key(at, tilt, L, m):
    x, y, z = at; dy, dz = math.sin(tilt) * .5, -math.cos(tilt); P = lambda t, o=0.: (x, y + dy * t + o * -dz, z + dz * t + o * dy); return [PM.torus(.013, .003, P(.013), m, rot=(0, PI / 2, 0), seg=18, minor=6), PM.rod(P(.026), P(L), .003, m, 7), *[box((.0035, .018, .01), P(L - .008 - .014 * k, .01), m, .0008, rot=(tilt * .5, 0, 0)) for k in range(2)]]

def throw(loc, ang, T):
    """a green knitted throw over one arm of the chair"""
    kn = mat('throwknit', (.05, .15, .07), rough=.95, sheen=.5, tex=T['nap'], scale=14, amt=.5); path = [Vector(p) for p in ((.2, .0, .64), (.29, 0, .735), (.37, 0, .765), (.45, 0, .735), (.475, 0, .6), (.47, 0, .42), (.48, 0, .26))]
    def f(u, v): t = v * (len(path) - 1); i = min(int(t), len(path) - 2); p = path[i].lerp(path[i + 1], t - i); return p + Vector((.006 * math.sin(u * 22) * (v > .5), -.24 + .36 * u + .012 * math.sin(v * 9), .004 * math.sin(u * 40)))
    g = PC._grid('throw', 34, 34, f, kn, thick=.009, out=(0, 0, 1)); fr = [PM.rod(tuple(f(u, 1.)), tuple(f(u, 1.) + Vector((0, 0, -.05))), .0028, kn, 5) for u in np.linspace(.02, .98, 17)]; return PM.place([g] + fr, loc, ang)

def footstool(loc, ang, wood, uph, brass):
    o = [GL.turn([(.0, .2, 1), (.165, .2, 1), (.18, .225), (.18, .25), (.15, .3), (.08, .325), (0, .33, 1)], (0, 0, 0), uph, 34, 4, 'stooltop')] + [PM.ico(.011, (.1 * math.cos(a), .1 * math.sin(a), .315), wood, 1, (1, 1, .5)) for a in np.linspace(0, 2 * PI, 7)[:-1]] + [PM.ico(.0055, (.18 * math.cos(a), .18 * math.sin(a), .212), brass, 1) for a in np.linspace(0, 2 * PI, 31)[:-1]]
    for k in range(4): a = PI / 4 + k * PI / 2; o.append(GL.turn([(.016, 0, 1), (.022, .02), (.013, .05), (.024, .1), (.02, .14), (.026, .2, 1)], (.125 * math.cos(a), .125 * math.sin(a), 0), wood, 14, 2, 'leg'))
    return PM.place(o, loc, ang)

def plants(brass, rn):
    """two small pots of spiky air-plants, hung in the window on cords"""
    o = []; clay = mat('claypot', (.3, .12, .06), rough=.9); lf = mat('airleaf', (.1, .2, .09), rough=.6); cord = mat('cordm', (.3, .24, .15), rough=.95)
    for y, z in ((WT - .34, 2.0), (WT + .36, 2.1)):
        x = LX + .3; o += [GL.turn([(.032, 0, 1), (.05, .07), (.056, .072), (.056, .09, 1), (.046, .088), (0, .08, 1)], (x, y, z), clay, 22, 2, 'pot')] + [PM.rod((x + .052 * math.cos(a), y + .052 * math.sin(a), z + .085), (x, y, z + .4), .0014, cord, 5) for a in (.3, 2.4, 4.5)] + [PM.rod((x, y, z + .4), (x, y, Hh - .01), .0018, cord, 5), PM.ico(.01, (x, y, Hh - .01), brass, 1)]
        for k in range(18): a = k * 2.4; L = rn.uniform(.09, .15); up = rn.uniform(.3, 1.2); o.append(CH.tube(CH.smooth([(x, y, z + .085), (x + .5 * L * math.cos(a) * math.cos(up), y + .5 * L * math.sin(a) * math.cos(up), z + .09 + .6 * L * math.sin(up)), (x + L * math.cos(a), y + L * math.sin(a), z + .085 + .55 * L * math.sin(up))], 4), [.006, .0045, .0008], lf, 5, 'blade'))
    return o

def crate(loc, T):
    """THE SUBJECT, parts to follow: a slatted pine crate for the cellar, its tag on a string"""
    pine = mat('pine', (.3, .19, .09), rough=.8, tex=T['wood'], scale=1.6, amt=.6); dk = mat('pine2', (.23, .14, .065), rough=.85, tex=T['wood'], scale=1.8, amt=.6); w, d, h = .58, .42, .4; o = []
    for k in range(4): z = .055 + k * (h - .03) / 4; o += [box((w, .016, .082), (0, q * d / 2, z), pine if k % 2 else dk, .003) for q in (-1, 1)] + [box((.016, d, .082), (q * w / 2, 0, z), dk if k % 2 else pine, .003) for q in (-1, 1)]
    o += [box((.04, .014, h), (a * (w / 2 - .02), b * (d / 2 + .013), h / 2), dk, .003) for a in (-1, 1) for b in (-1, 1)] + [box((w + .03, d / 5 - .006, .018), (0, -d / 2 + d / 10 + k * d / 5, h + .01), pine, .003) for k in range(5)]
    im = Image.new('RGB', (1000, 520), (146, 104, 58)); g = Image.fromarray((np.random.default_rng(3).random((520, 1000)) * 255).astype(np.uint8)); d_ = ImageDraw.Draw(im); d_.text((500, 170), 'THE SUBJECT', font=GL.FELL('r', 140), fill=(26, 16, 10), anchor='mm'); d_.text((500, 330), 'parts to follow', font=GL.FELL('i', 96), fill=(30, 18, 12), anchor='mm'); im = Image.blend(im, Image.merge('RGB', (g, g, g)), .05); o.append(plane_img(PM.put(im, 'study-stencil'), .42, .218, (0, -d / 2 - .0215, h * .5), (PI / 2, 0, 0), name='label-subject', rough=.85)); o.append(box((.43, .012, .228), (0, -d / 2 - .0145, h * .5), pine, .002))
    o.append(plane_img(label('label-tobasement', [('To the basement', 64, 52, 'i')], 420, 130), .12, .037, (.2, -d / 2 - .031, h - .02), (PI / 2, .15, 0), name='label-tobasement', rough=.95)); return PM.place(o, loc, -PI / 2 + .12)

def gamestable(loc, wood, top, T, bone):
    """an oval card table in green baize: three books stacked (the games of the house), a fanned pack, a bone die"""
    bz = mat('baize', (.03, .11, .045), rough=1., sheen=.4, tex=T['nap'], scale=10, amt=.35); z = .72; e = lambda o: (setattr(o, 'scale', (1, .72, 1)), settle_(o))[1]; o = [e(GL.turn([(0, 0, 1), (.35, 0, 1), (.385, .012), (.385, .034), (.36, .044), (.345, .04, 1)], (0, 0, z), top, 54, 2, 'rim')), e(GL.turn([(.35, .0405, 1), (0, .041, 1)], (0, 0, z), bz, 50, 1, 'baize')), box((.5, .3, .07), (0, 0, z - .035), wood, .01)]
    o += [GL.turn([(.012, 0, 1), (.016, .03), (.011, .06), (.022, .3), (.026, .5), (.018, .58), (.026, .62), (.026, .69, 1)], (a * .21, b * .12, 0), wood, 16, 3, 'leg') for a in (-1, 1) for b in (-1, 1)]; zz = z + .041; pe = mat('pageedge', (.6, .54, .4), rough=.95)
    for c, t, r_, n in (((.05, .09, .15), .046, .06, 'gamebooka'), ((.28, .025, .03), .04, -.14, 'gamebookb'), ((.07, .12, .05), .036, .16, 'gamebookc')): m = mat(n, c, rough=.5, coat=.1); o += [box((.21, .15, .005), (-.13, .02, zz + .0025), m, .001, rot=(0, 0, r_)), box((.2, .142, t - .01), (-.13, .02, zz + t / 2), pe, .001, rot=(0, 0, r_)), box((.21, .15, .005), (-.13, .02, zz + t - .0025), m, .001, rot=(0, 0, r_)), box((.212, .006, t), (-.13 + .075 * math.sin(r_), .02 - .075 * math.cos(r_), zz + t / 2), m, .002, rot=(0, 0, r_))]; zz += t
    im = Image.new('RGB', (250, 350), (232, 222, 196)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 241, 341), outline=(120, 40, 36), width=4); d.polygon([(125, 90), (185, 190), (150, 215), (131, 200), (142, 255), (108, 255), (119, 200), (100, 215), (65, 190)], fill=(25, 18, 20)); cm = PM.put(im, 'study-ace')
    o += [box((.063, .088, .0011), (.14 + .012 * k, .004 * k, z + .0418 + .0012 * k), mat('cardback', (.3, .05, .05), rough=.5), .0003, rot=(0, 0, math.radians(-26 + 7 * k))) for k in range(6)] + [plane_img(cm, .061, .086, (.14 + .06, .02, z + .0418 + .0012 * 6), (0, 0, math.radians(9)), name='picture-ace', rough=.5), box((.022, .022, .022), (.16, -.11, z + .052), bone, .004, rot=(0, 0, .4))]; return PM.place(o, loc, .35)


if __name__ == '__main__':
    main(build, __doc__)
