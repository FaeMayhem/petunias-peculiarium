"""The bathroom in the realistic style (29 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_bath.py) through roombake.adopt(). Marie, 16 Dec: "a 1920s style
tiled bathroom, with specific interest in doing homage to the green bathroom in The Shining"; a homage, not a copy.

4.4 m square (14 ft 5), 3.2 m high. +y is north. The left wall (-x) faces west: a small sash window, its lower half frosted, its upper half clear, so the late sun gets in over the frost. The
door to the landing is behind you (-y). Tile, floor and paint are the picture room's. Made again: the claw-foot tub (it was a squashed bowl), its taps and shower, the water closet, the
geyser, the basin, the glass, the botanical plates, the sea picture. New: a stool by the tub with a glass of something green and a book (Petunia's own line has both), a mat, the fern her
label promised.

Light, one bake each: `gas` (the hard white light overhead), `candle` (three on the ledge over the tub, one on the console), `geyser` (its burner, when it is lit), `sky`. Three and the
sky, so that the sun's bounce has the fourth place (step 17). The window's heading is 270.

    python3 tools/bath_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library_bake as LB                  # its loose books (its setup() is overwritten by ours, below)
from roombake import *                     # noqa
import room3d_bath as M
import props_furniture as PF, props_glass as GL, props_china as CH, house_props2 as HP
from PIL import ImageDraw, ImageFont, ImageFilter

W, D, Hh = 4.4, 4.4, 3.2; FY, BY, LX, RX = D / 2, -D / 2, -W / 2, W / 2
SOURCES = ('gas', 'candle', 'geyser', 'sky')
WIN = (0., .7, 1.72, .92)                                                # along the left wall: middle, width, sill, height
TUB = (0., FY - .5, .86, .39, .61)                                        # middle, half length, half width, the rim's height
TAPX = .56                                                                # where the taps and the shower's pipe stand
STANDS = {'door': ((0, -1.6, 1.55), (0, 2.2, 1.2), 62),                  # just inside the door, facing the tub (the first stand)
          'left': ((1.35, -.1, 1.5), (-2.2, .0, 1.35), 62),              # at the window, the water closet and the geyser
          'right': ((-1.1, -.25, 1.5), (2.2, .1, 1.35), 62),             # at the basin and the mirror
          'back': ((-.35, .95, 1.5), (.35, -2.2, 1.2), 62)}              # from the tub, looking back at the door and the console
TAPS = {'door': [-.58, .58, BY - .1, BY + .15, 0, 2.25], 'window': [LX - .05, LX + .12, WIN[0] - .45, WIN[0] + .45, 1.62, 2.72], 'light': [-.25, .25, -.25, .25, 2.4, 3.2]}
SOLID = {'round': [[-1.6, BY + .35, .4], [-1.02, 1.0, .33], [RX - .3, .2, .5]], 'box': [[-1.15, 1.25, 1.05, FY], [LX, LX + .95, -1.8, -1.0], [LX, LX + .6, 1.05, 1.7], [.75, 1.95, BY, BY + .65], [-1.2, -.6, BY, BY + .42]]}
FINER = (('pic', 2.5), ('label', 2.5), ('mat-', 1.6), ('porcelain', 1.2), ('clearglass', .6), ('greenglass', .6), ('brownglass', .6), ('rubyglass', .6), ('china', 2.), ('pilebook', 1.8))
setup('bath', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'The bathroom', 'heading': 270, 'strict': True, 'eyes': [(x, 1.0, z) for x in (-.6, 0, .6) for z in (1.35, 1.65)]})


def ell(u, a, b, n=2.35):
    c, s = math.cos(u), math.sin(u); return a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)

def rings(rows, m, at, segs=56, n=2.35, name='bowl', closed=(True, True), turn=0.):
    """a vessel that is long, not round: a stack of ovals. rows = [(half length, half width, height, slide along its length), ...], from the outside's middle, up over the rim, down the inside"""
    V, F = [], []; R_ = Matrix.Rotation(turn, 3, 'Z')
    for (a, b, z, sh) in rows: V += [tuple(R_ @ Vector((ell(2 * math.pi * i / segs, a, b, n)[0] + sh, ell(2 * math.pi * i / segs, a, b, n)[1], z)) + Vector(at)) for i in range(segs)]
    for k in range(len(rows) - 1): F += [(k * segs + i, k * segs + (i + 1) % segs, (k + 1) * segs + (i + 1) % segs, (k + 1) * segs + i) for i in range(segs)]
    if closed[0]: F.append(tuple(range(segs))[::-1])
    if closed[1]: F.append(tuple((len(rows) - 1) * segs + i for i in range(segs)))
    return GL._mesh([tuple(v) for v in V], F, m, (0, 0, 0), True, name)

def smooth_rows(P, n=4):
    """the same line of ovals drawn finer, through all its points"""
    out = []
    for i in range(len(P) - 1):
        p0, a, b, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * a[q] + (b[q] - p0[q]) * t + (2 * p0[q] - 5 * a[q] + 4 * b[q] - p3[q]) * t * t + (3 * a[q] - p0[q] - 3 * b[q] + p3[q]) * t ** 3) for q in range(4)))
    return out + [P[-1]]

def cross_tap(at, m, china, axis=(0, -1, 0), s=1.):
    """a tap's head: a little china button in a cross of four"""
    a = Vector(axis); q = a.to_track_quat('Z', 'Y').to_euler(); x, y, z = at; o = [cyl(.009 * s, .03 * s, at, m, rot=q, verts=12, bevel=0)]; e = Vector(at) + a * .02 * s; u = a.orthogonal().normalized(); w = a.cross(u)
    for d in (u, w): o.append(cyl(.005 * s, .062 * s, tuple(e), m, rot=d.to_track_quat('Z', 'Y').to_euler(), verts=8, bevel=0)); o += [sph(.0085 * s, tuple(e + d * k * .031 * s), m) for k in (-1, 1)]
    o.append(cyl(.012 * s, .008 * s, tuple(e + a * .004), china, rot=q, verts=16, bevel=.001)); return o


def tub(china, claw, nickel, black):
    cx, cy, a, b, z1 = TUB; g = .15
    out = [(.5, .2, g, .06), (.62, .275, g + .008, .055), (.735, .325, g + .06, .04), (.8, .355, g + .17, .02), (.835, .372, g + .32, .006), (.848, .381, z1 - .05, 0)]
    rim = [(a + .012, b + .012, z1 - .035, 0), (a + .035, b + .035, z1 - .012, 0), (a + .037, b + .037, z1 + .008, 0), (a + .02, b + .02, z1 + .02, 0), (a - .002, b - .002, z1 + .016, 0), (a - .018, b - .018, z1 - .003, 0)]
    ins = [(.822, .355, z1 - .06, .005), (.79, .335, g + .27, .03), (.735, .3, g + .13, .055), (.66, .245, g + .055, .075), (.45, .14, g + .042, .1)]
    o = [rings(smooth_rows(out + rim + ins, 3), china, (cx, cy, 0), name='tub')]
    for sx in (-1, 1):
        for sy in (-1, 1):                                                  # a claw on a ball under each corner, and the shell it springs from
            x, y = cx + sx * .55 + .04, cy + sy * .235; o.append(CH.tube(CH.smooth([(x + sx * .012, y + sy * .03, g + .072), (x + sx * .032, y + sy * .05, g + .045), (x + sx * .045, y + sy * .062, .105), (x + sx * .032, y + sy * .045, .07)], 4), [.017, .027, .02, .017], claw, 12, 'foot'))
            bx, by = x + sx * .04, y + sy * .054; o.append(sph(.031, (bx, by, .031), claw)); d = Vector((sx * .6, sy * .8, 0)).normalized(); w = Vector((-d.y, d.x, 0))
            for k in (-1, 0, 1): e = (d * .9 + w * k * .75).normalized(); o.append(CH.tube(CH.smooth([(x + sx * .034, y + sy * .047, .078), (bx + e.x * .022, by + e.y * .022, .067), (bx + e.x * .033, by + e.y * .033, .04), (bx + e.x * .031, by + e.y * .031, .012)], 3), [.013, .0105, .009, .003], claw, 8, 'talon'))
    o.append(cyl(.028, .006, (cx + .42, cy, g + .047), nickel, verts=20, bevel=.001)); o.append(cyl(.02, .007, (cx + .42, cy, g + .048), black, verts=16, bevel=0))
    o.append(rings([(.026, .026, 0, 0), (.026, .026, .006, 0)], nickel, (cx + a - .05, cy, z1 - .14), 16, 2)) if False else None
    return [q for q in o if q]

def shower(china, nickel):
    """the bath's taps on the wall, the pipe up, the big rose, the oval rail and its stays"""
    cx, cy, a, b, z1 = TUB; y = FY - .055; o = []
    for sx in (-.085, .085): o += [cyl(.032, .012, (TAPX + sx, FY - .012, .93), nickel, rot=(math.pi / 2, 0, 0), verts=24), cyl(.014, .06, (TAPX + sx, FY - .035, .93), nickel, rot=(math.pi / 2, 0, 0), verts=14, bevel=0)] + cross_tap((TAPX + sx, y - .035, .93), nickel, china)
    o.append(cyl(.019, .23, (TAPX, y, .93), nickel, rot=(0, math.pi / 2, 0), verts=16)); o.append(CH.tube(CH.smooth([(TAPX, y, .93), (TAPX, y - .06, .935), (TAPX, y - .13, .92), (TAPX, y - .155, .875)], 5), [.017, .016, .0145, .015], nickel, 14, 'spout'))
    o.append(cyl(.011, 1.55, (TAPX, y, .945 + .775), nickel, verts=14, bevel=0)); o.append(CH.tube(CH.smooth([(TAPX, y, 2.49), (TAPX, y - .02, 2.56), (TAPX, y - .1, 2.6), (TAPX, y - .3, 2.6), (TAPX, y - .42, 2.585), (TAPX, y - .445, 2.52)], 5), [.011] * 6, nickel, 12, 'arm'))
    for z in (1.35, 2.15): o += [cyl(.022, .01, (TAPX, FY - .008, z), nickel, rot=(math.pi / 2, 0, 0), verts=18), cyl(.007, .05, (TAPX, FY - .03, z), nickel, rot=(math.pi / 2, 0, 0), verts=10, bevel=0)]
    ry = y - .445; o.append(lathe([(0, .0), (.128, .0), (.135, .006), (.135, .016), (.11, .026), (.04, .045), (.02, .06), (.015, .1)], (TAPX, ry, 2.42), nickel, segs=40)); dk = mat('rosehole', (.05, .05, .05), rough=.6)
    for (r, n) in ((.03, 6), (.06, 12), (.09, 18), (.115, 24)): o += [cyl(.0035, .002, (TAPX + r * math.cos(i * 2 * math.pi / n), ry + r * math.sin(i * 2 * math.pi / n), 2.4192), dk, verts=6, bevel=0) for i in range(n)]
    zr = 2.28; N = 72; P = [(cx + ell(2 * math.pi * i / N, .93, .44, 2.6)[0], cy + ell(2 * math.pi * i / N, .93, .44, 2.6)[1], zr) for i in range(N + 1)]; o.append(CH.tube(P, [.011, .011], nickel, 10, 'rail'))
    for x in (-.6, .75): o += [cyl(.008, FY - (cy - .435), (cx + x, (FY + cy - .435) / 2, zr + .017), nickel, rot=(math.pi / 2, 0, 0), verts=10, bevel=0), cyl(.024, .01, (cx + x, FY - .007, zr + .017), nickel, rot=(math.pi / 2, 0, 0), verts=18)]
    return o

def shower_curtain(m, nickel):
    """white cotton duck on rings, gathered at the window's end of the rail, falling outside the tub"""
    cx, cy, *_ = TUB; zr = 2.28; na, nz = 150, 26; V, F = [], []; pleats = 13; o = []; u0, u1 = 1.02 * math.pi, 1.335 * math.pi
    for j in range(nz + 1):
        v = j / nz; z = zr - .045 - v * 1.86
        for i in range(na + 1):
            t = i / na; u = u0 + (u1 - u0) * t; x, y = ell(u, .93, .44, 2.6); nx, ny = ell(u, 1, 1, 2); l = math.hypot(nx, ny); w = math.sin(t * pleats * 2 * math.pi) * (.034 + .014 * v) + math.sin(t * 9 + v * 2.4) * .01 * v; f = .03 * v ** 1.5 + w
            V.append((cx + x + nx / l * f, cy + y + ny / l * f, z - .012 * abs(math.sin(t * pleats * math.pi)) * (1 - v) ** 6))
    F = [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nz) for i in range(na)]
    c = GL._mesh(V, F, m, (0, 0, 0), True, 'curtain'); s = c.modifiers.new('s', 'SOLIDIFY'); s.thickness = .005; s.offset = 0; o.append(c)
    for k in range(pleats + 1):
        u = u0 + (u1 - u0) * min(1, (k + .25) / pleats); x, y = ell(u, .93, .44, 2.6)
        bpy.ops.mesh.primitive_torus_add(major_radius=.02, minor_radius=.0022, major_segments=16, minor_segments=6, location=(cx + x, cy + y, zr - .012), rotation=(math.pi / 2, 0, u)); q = bpy.context.active_object; q.data.materials.append(nickel); bpy.ops.object.shade_smooth(); o.append(q)
    return o


def closet(china, wood, copper, nickel, iron):
    """the water closet: a pedestal bowl, a mahogany seat with its lid up, a panelled cistern on brackets overhead, the pipe between, the chain"""
    x, y = LX + .46, -1.4; o = []
    P = [(.15, .115, 0, -.05), (.155, .118, .02, -.05), (.118, .088, .07, -.05), (.105, .08, .16, -.045), (.13, .1, .25, -.03), (.19, .15, .335, -.005), (.225, .175, .395, .0), (.232, .182, .405, 0), (.226, .176, .412, 0), (.198, .148, .408, 0), (.185, .138, .37, 0), (.14, .105, .28, -.01), (.06, .05, .2, -.03)]
    o.append(rings(smooth_rows(P, 3), china, (x, y, 0), 44, 2.15)); o.append(CH.tube(CH.smooth([(x - .17, y, .33), (x - .27, y, .36), (x - .3, y, .44), (x - .3, y, .56)], 4), [.05, .045, .04, .032], china, 16, 'horn'))
    o.append(rings([(.236, .186, .414, 0), (.243, .193, .424, 0), (.238, .188, .438, 0), (.165, .115, .438, .012), (.158, .108, .43, .012), (.162, .112, .414, .012), (.236, .186, .414, 0)], wood, (x, y, 0), 44, 2.15, 'seat', (False, False)))
    lid = rings([(.225, .188, 0, 0), (.236, .194, .005, 0), (.236, .194, .017, 0), (.222, .18, .022, 0)], wood, (0, 0, 0), 44, 2.3, 'lid'); lid.matrix_world = Matrix.Translation((x - .245, y, .67)) @ Matrix.Rotation(math.radians(-97), 4, 'Y'); o.append(lid)
    for s in (-1, 1): o.append(cyl(.012, .05, (x - .2, y + s * .085, .437), nickel, rot=(math.pi / 2, 0, 0), verts=12))
    o += PF.panel_case((.54, .23, .36), (LX + .125, y, 2.06), math.pi / 2, wood, cols=2, rows=1, pull_m=nickel, cornice=.05, plinth=.03); o = [q for q in o if not (q.data.materials and q.data.materials[0].name == nickel.name and q.dimensions.x < .04 and q.location.z > 2)] if False else o
    for s in (-1, 1): o.append(CH.tube(CH.smooth([(LX + .006, y + s * .19, 1.84), (LX + .05, y + s * .19, 1.9), (LX + .12, y + s * .19, 2.0), (LX + .22, y + s * .19, 2.05)], 4), [.012, .011, .01, .009], iron, 8, 'bracket')); o.append(box((.012, .035, .3), (LX + .008, y + s * .19, 1.91), iron, .003))
    o.append(cyl(.02, 1.5, (x - .3, y, 1.31), copper, verts=16, bevel=0)); o.append(cyl(.027, .03, (x - .3, y, .57), nickel, verts=16)); o.append(cyl(.027, .03, (x - .3, y, 2.05), nickel, verts=16)); o.append(box((.05, .02, .012), (x - .33, y, 1.3), nickel, .002))
    o.append(cyl(.005, .2, (LX + .3, y + .2, 2.36), iron, rot=(0, math.pi / 2, 0), verts=8, bevel=0)); cx_, cy_ = LX + .4, y + .2
    ch = [cyl(.0032, .92, (cx_, cy_, 1.9), nickel, verts=6, bevel=0), lathe([(0, 0), (.011, .004), (.017, .02), (.017, .05), (.012, .075), (.016, .09), (.008, .1), (0, .101)], (cx_, cy_, 1.345), china, segs=18)]
    for k in range(23): ch.append(cyl(.0062, .022, (cx_, cy_, 1.46 + k * .04), nickel, verts=6, bevel=0))
    return o, ch, (cx_, cy_, 1.35, 2.36), (x, y, .41)

def geyser(copper, brass, iron):
    """the gas water heater: a copper drum with brass bands under a domed top and a flue, a burner behind a little mica window, its taps, the hot pipe round to the bath"""
    x, y = LX + .27, 1.36; o = [lathe([(.155, 0), (.175, .012), (.178, .03), (.17, .045), (.17, .75), (.178, .765), (.178, .79), (.165, .8), (.13, .86), (.075, .9), (.055, .915), (.055, .95)], (x, y, 1.24), copper, segs=44), cyl(.048, Hh - 2.17, (x, y, (Hh + 2.17) / 2), copper, verts=28, bevel=0), lathe([(.048, .05), (.085, .02), (.095, 0)][::-1], (x, y, Hh - .05), brass, segs=28)]
    for z in (1.31, 1.5, 1.86, 1.99): o.append(lathe([(.171, 0), (.1765, .004), (.1765, .014), (.171, .018)], (x, y, z), brass, segs=44))
    o.append(lathe([(.05, 0), (.12, .015), (.15, .05), (.155, .09)], (x, y, 1.15), iron, segs=36))                     # the burner's pan
    fx = x + .168; o.append(cyl(.062, .02, (fx + .002, y, 1.4), brass, rot=(0, math.pi / 2, 0), verts=36, bevel=.004)); g = glow('glow_geyser_mica', (.36, .27, .16), (1, .42, .12), 2.2, rough=.2); o.append(cyl(.046, .006, (fx + .013, y, 1.4), g, rot=(0, math.pi / 2, 0), verts=32, bevel=0))
    o += [cyl(.0025, .1, (fx + .018, y + d, 1.4), brass, verts=6, bevel=0) for d in (-.02, .02)]
    im = label_png('LIGHT WITH', 'CAUTION', bg=(200, 180, 120), fg=(90, 20, 10), w=240, h=110); lb = GL.wrap(im, .1705, 1.68, .1, .2, 0., (x, y, 0), 'caution', .5); o.append(lb)
    o += [cyl(.012, .16, (x + .02, y - .1, 1.12), brass, verts=12, bevel=0), cyl(.012, .16, (x + .02, y + .1, 1.12), copper, verts=12, bevel=0)] + cross_tap((x + .02, y - .1, 1.07), brass, bpy.data.materials['porcelain'], (1, 0, 0), .9)
    z = 1.03; o.append(CH.tube(CH.smooth([(x + .02, y + .1, 1.07), (x + .02, y + .1, z + .012), (x + .008, y + .108, z), (x - .06, y + .15, z), (LX + .1, y + .225, z), (LX + .062, y + .28, z), (LX + .06, FY - .3, z), (LX + .06, FY - .1, z), (LX + .11, FY - .045, z), (LX + .3, FY - .045, z)], 5), [.012, .012], copper, 12, 'pipe')); xe = TAPX - .1
    o.append(cyl(.012, xe - (LX + .3), ((xe + LX + .3) / 2, FY - .045, z), copper, rot=(0, math.pi / 2, 0), verts=12, bevel=0)); o.append(CH.tube(CH.smooth([(xe - .005, FY - .045, z), (xe + .012, FY - .045, z - .02), (xe + .015, FY - .045, .95)], 4), [.012, .012], copper, 12, 'pipe'))
    for t in (.15, .5, .85): o.append(cyl(.02, .008, (LX + .3 + (xe - LX - .3) * t, FY - .008, z), brass, rot=(math.pi / 2, 0, 0), verts=16)); o.append(cyl(.006, .035, (LX + .3 + (xe - LX - .3) * t, FY - .025, z), brass, rot=(math.pi / 2, 0, 0), verts=8, bevel=0))
    o.append(box((.02, .3, .03), (LX + .012, y, 1.95), iron, .003)); o.append(box((.02, .3, .03), (LX + .012, y, 1.42), iron, .003)); [o.append(box((.12, .02, .02), (LX + .06, y + s * .1, zz), iron, .002)) for s in (-1, 1) for zz in (1.42, 1.95)]
    light('L_geyser', (fx + .09, y, 1.4), 5.5, (1, .45, .16), .05); return o

def basin(china, nickel):
    x, y = RX - .33, .2; P = [(.13, .15, 0, .0), (.135, .155, .03, 0), (.09, .1, .08, 0), (.068, .075, .2, 0), (.062, .068, .45, 0), (.075, .085, .62, 0), (.13, .17, .7, 0), (.2, .27, .77, 0), (.235, .315, .82, 0), (.243, .325, .845, 0), (.238, .32, .858, 0), (.215, .295, .857, 0), (.195, .265, .83, -.01), (.16, .215, .765, -.015), (.05, .06, .725, -.015)]
    o = [rings(smooth_rows(P, 3), china, (x, y, 0), 52, 2.7, 'basin'), box((.12, .6, .075), (RX - .065, y, .895), china, .016), cyl(.02, .005, (x - .015, y, .728), nickel, verts=18, bevel=0)]
    for s in (-1, 1): o += [cyl(.016, .05, (RX - .13, y + s * .13, .875), nickel, verts=16), CH.tube(CH.smooth([(RX - .13, y + s * .13, .89), (RX - .16, y + s * .125, .91), (RX - .215, y + s * .115, .905), (RX - .23, y + s * .112, .88)], 4), [.012, .011, .01, .0095], nickel, 12, 'spout')] + cross_tap((RX - .13, y + s * .13, .905), nickel, china, (0, 0, 1), .85)
    return o, (x - .015, y, .82, .19, .26)


# ---------------------------------------------------------------- drawn in code
def botanical(name, latin, common):
    """a plate from a herbal: ink outlines washed with colour on old paper, its Latin and its plain name underneath"""
    S = 3; w, h = 300 * S, 420 * S; im = Image.new('RGB', (w, h), (228, 218, 190)); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(len(name)); ink = (46, 36, 30, 255)
    def blob(P, fill, lw=2): d.polygon([(x * S, y * S) for x, y in P], fill=fill); d.line([(x * S, y * S) for x, y in P + [P[0]]], fill=ink, width=lw * S // 2)
    def leaf(x, y, a, L, wd, col):
        c, s = math.cos(a), math.sin(a); f = lambda t, k: (x + c * L * t - s * wd * k * math.sin(math.pi * min(1, t ** .8)) ** .9, y + s * L * t + c * wd * k * math.sin(math.pi * min(1, t ** .8)) ** .9); n = 18
        blob([f(i / n, 1) for i in range(n + 1)] + [f(i / n, -1) for i in range(n, -1, -1)], col); d.line([(p[0] * S, p[1] * S) for p in (f(0, 0), f(1, 0))], fill=ink, width=S)
        for k in range(1, 7):
            for q in (-1, 1): a0, a1 = f(k / 8, 0), f(min(1, k / 8 + .14), q * .8); d.line((a0[0] * S, a0[1] * S, a1[0] * S, a1[1] * S), fill=(46, 36, 30, 130), width=S // 2)
    g1, g2 = (86, 116, 62, 255), (112, 138, 78, 255)
    if name == 'foxglove':
        for (a, L) in ((.35, 88), (2.8, 92), (.05, 74), (3.1, 78), (-.35, 62), (3.5, 60)): leaf(150, 332 - 8 * abs(math.sin(a * 3)), a, L, 15, g1 if L > 80 else g2)
        d.line([(150 * S, 345 * S), (149 * S, 220 * S), (153 * S, 40 * S)], fill=g1, width=5 * S)
        for k in range(17):
            y = 48 + k * 13.5; s = 1 if k % 2 else -1; z = .3 + .7 * min(1, k / 9); x = 151; L, wd = 44 * z, 13 * z; dx, dy = s * .72, .7; nx, ny = -dy, dx
            P = [(x + nx * wd * .35, y + ny * wd * .35), (x + dx * L * .4 + nx * wd * .8, y + dy * L * .4 + ny * wd * .8), (x + dx * L * .85 + nx * wd, y + dy * L * .85 + ny * wd), (x + dx * L + nx * wd * 1.25, y + dy * L + ny * wd * 1.25), (x + dx * L * 1.1, y + dy * L * 1.1), (x + dx * L - nx * wd * 1.25, y + dy * L - ny * wd * 1.25), (x + dx * L * .85 - nx * wd, y + dy * L * .85 - ny * wd), (x + dx * L * .4 - nx * wd * .8, y + dy * L * .4 - ny * wd * .8), (x - nx * wd * .35, y - ny * wd * .35)]
            blob(P, (164, 74, 138, 255) if k % 3 else (182, 96, 154, 255))
            if k > 5: e = (x + dx * L * .98, y + dy * L * .98); d.ellipse(((e[0] - wd * .9) * S, (e[1] - wd * .55) * S, (e[0] + wd * .9) * S, (e[1] + wd * .55) * S), fill=(236, 206, 222, 255), outline=ink, width=S); [d.ellipse(((e[0] + q * wd * .3 - 1.4) * S, (e[1] - 1.4) * S, (e[0] + q * wd * .3 + 1.4) * S, (e[1] + 1.4) * S), fill=(96, 24, 66, 255)) for q in (-1, 0, 1)]
    else:
        st = [(150, 350), (146, 280), (156, 210), (148, 140), (152, 60)]; d.line([(x * S, y * S) for x, y in st], fill=(104, 84, 74, 255), width=6 * S, joint='curve')
        for (x, y, a, L) in ((148, 300, .3, 86), (148, 290, 2.85, 88), (154, 220, -.25, 84), (153, 212, 3.4, 80), (149, 150, .2, 72), (149, 140, 2.95, 74), (151, 84, -.5, 56), (151, 76, 3.7, 54)):
            leaf(x, y, a, L, 22 * L / 86, g1 if L > 78 else g2); s = 1 if math.cos(a) > 0 else -1; bx, by = x + s * 26, y + 26
            d.line((x * S, y * S, bx * S, by * S), fill=(104, 84, 74, 255), width=2 * S)
            if L in (86, 80, 74, 54): [d.polygon([((bx + 0) * S, by * S), ((bx + 17 * math.cos(q - .3)) * S, (by + 17 * math.sin(q - .3)) * S), ((bx + 21 * math.cos(q)) * S, (by + 21 * math.sin(q)) * S), ((bx + 17 * math.cos(q + .3)) * S, (by + 17 * math.sin(q + .3)) * S)], fill=g2, outline=ink) for q in [k * 1.257 + .3 for k in range(5)]]; d.ellipse(((bx - 11) * S, (by - 11) * S, (bx + 11) * S, (by + 11) * S), fill=(26, 18, 34, 255), outline=ink); d.ellipse(((bx - 6) * S, (by - 7) * S, (bx - 1) * S, (by - 2) * S), fill=(150, 140, 170, 255))
            else: blob([(bx - 6, by), (bx - 9, by + 16), (bx - 13, by + 27), (bx - 5, by + 24), (bx, by + 30), (bx + 5, by + 24), (bx + 13, by + 27), (bx + 9, by + 16), (bx + 6, by)], (118, 78, 104, 255))
    f = GL.FELL('i', 17 * S); d.text((w / 2 - f.getlength(latin) / 2, 368 * S), latin, font=f, fill=ink); f = GL.FELL('c', 13 * S); d.text((w / 2 - f.getlength(common) / 2, 390 * S), common, font=f, fill=ink)
    a = np.asarray(im).astype(np.float32); n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 30); a *= (1 + n / abs(n).max() * .09)[..., None]; p = os.path.join(TEX, 'bath-%s.png' % name); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p); return p

def sea_png(w=1000, h=720):
    """the sea at dusk from Nahant, in short strokes, with a ship on the horizon that wasn't there"""
    r = np.random.default_rng(8); hz = int(h * .5); im = np.zeros((h, w, 3), np.float32); sky = np.array([(54, 50, 82), (96, 72, 104), (164, 98, 104), (214, 146, 104), (232, 184, 128)], np.float32)
    for y in range(h):
        if y < hz: t = y / hz * 4; i = min(3, int(t)); im[y] = sky[i] + (sky[i + 1] - sky[i]) * (t - i)
        else: t = (y - hz) / (h - hz); im[y] = np.array((118, 92, 102)) * (1 - t) + np.array((22, 30, 46)) * t
    for k in range(5200):                                                   # the strokes
        x, y = int(r.uniform(0, w)), int(r.uniform(0, h)); c = im[min(h - 1, max(0, y + int(r.normal(0, 7)))), x] * r.uniform(.86, 1.14); sea = y > hz + 4; L = int(r.uniform(14, 46) * (1 if sea else 1.3)); q = r.uniform(-.06, .06) if sea else r.uniform(-.35, .1); cv2.line(im, (x - L // 2, int(y - q * L / 2)), (x + L // 2, int(y + q * L / 2)), tuple(float(v) for v in c), int(r.integers(2, 7)), cv2.LINE_AA)
    for k in range(260): y = hz + 6 + int(abs(r.normal(0, .4)) * (h - hz)); x = int(w * .36 + r.normal(0, 26 + (y - hz) * .28)); L = int(8 + (y - hz) * .08); cv2.line(im, (x - L, y), (x + L, y), (236, 186, 130), int(r.integers(1, 4)), cv2.LINE_AA) if y < h else None
    s = (30, 24, 32); X = int(w * .72); cv2.fillPoly(im, [np.array([(X - 44, hz - 9), (X + 46, hz - 11), (X + 34, hz + 5), (X - 34, hz + 5)])], s)
    for (dx, H) in ((-24, 62), (4, 74), (30, 54)):
        cv2.line(im, (X + dx, hz - 8), (X + dx, hz - H), s, 3, cv2.LINE_AA); [cv2.fillPoly(im, [np.array([(X + dx - 13 + k * 3, hz - 14 - k * H // 4), (X + dx + 13 - k * 3, hz - 14 - k * H // 4), (X + dx + 11 - k * 3, hz - 10 - (k + 1) * H // 4 + 4), (X + dx - 11 + k * 3, hz - 10 - (k + 1) * H // 4 + 4)])], (58, 46, 56)) for k in range(3)]
    im = cv2.GaussianBlur(im, (0, 0), .9); P = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); ImageDraw.Draw(P).text((w - 120, h - 66), 'P. P.', font=GL.FELL('i', 46), fill=(196, 60, 44)); p = os.path.join(TEX, 'bath-sea.png'); P.save(p); return p

def mat_png(w=900, h=600):
    im = np.full((h, w, 3), (206, 214, 208), np.uint8); g = (92, 128, 74)
    cv2.rectangle(im, (36, 36), (w - 37, h - 37), g, 18); cv2.rectangle(im, (66, 66), (w - 67, h - 67), g, 4)
    n = np.random.default_rng(2).normal(0, 1, (h, w)).astype(np.float32); y = np.arange(h)[:, None]; t = 1 + .07 * np.sin(y * .9) + .05 * n; im = np.clip(im * t[..., None], 0, 255).astype(np.uint8); p = os.path.join(TEX, 'bath-mat.png'); cv2.imwrite(p, im); return p

def fern(at, m, seed=3, n=15, L=.26):
    x, y, z = at; r = random.Random(seed); V, F = [], []
    for k in range(n):
        a = k * 2.4 + r.uniform(-.2, .2); lf = L * r.uniform(.65, 1.); up = r.uniform(.5, 1.25); p = Vector((0, 0, .0)); e = up
        if math.sin(a) > .25: a = -a                                            # none into the wall behind
        for i in range(15):
            t = i / 14; d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); q = p + d * lf / 14; s = Vector((-math.sin(a), math.cos(a), 0)); wd = .034 * math.sin(math.pi * min(1, .12 + t * .9)) ** .8 * lf / L; up_ = d.cross(s) * -.004
            for sg in (-1, 1): b = len(V); V += [p, p + s * sg * wd * .6 + d * .012 + up_, p + s * sg * wd + d * .02 - Vector((0, 0, wd * .3)), q - d * .003]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]
            p = q; e -= .12 + .05 * t
    return GL._mesh([tuple(v) for v in V], F, m, at, False, 'fern')


def build():
    place = lambda loc, e: None; M.window = lambda *a, **k: []
    G = {'back': [(-.55, .55, 2.22)], 'left': [(WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])]}
    shell, _ = adopt(M, G, dado=1.6, rail=2.72, place=place, rose=False, look={'ceil': {'col': (.62, .64, .55)}, 'wood': {'col': (.13, .055, .03)}})
    B = bpy.data.materials; names = {o.name for o in shell}; T = gen_textures(); M.HOT.setdefault('sconce', []); M.HOT.pop('sconce')
    drop(M, None, keys=('tub', 'shower', 'candles', 'oils', 'wc', 'a-chain2', 'geyser', 'washstand', 'mirror', 'mirrorframe', 'shelf', 'console', 'painting', 'plate1', 'plate2', 'light', 'window', 'basket')); [M.HOT.pop(k) for k in list(M.HOT) if k.startswith('a-')]
    sl = [o for o in bpy.data.objects if o.name.startswith('sleeve')]; far = min(sl, key=lambda o: sum((o.matrix_world @ v.co).x for v in o.data.vertices) / len(o.data.vertices)).name; drop(M, lambda o, lo, hi: o.name == far)      # the gown's far sleeve hung in the air beside it
    drop(M, lambda o, lo, hi: o.name not in names and o.hide_render and not o.modifiers)                                   # the anchors
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    china, nickel, wood, copper, upper, black = (B[k] for k in ('porcelain', 'nickel', 'wood', 'copper', 'upper', 'blacktile')); tile = shell[3].data.materials[0]; tile = next(o.data.materials[0] for o in shell if o.data.materials[0].name.startswith('imgwall'))
    brass = B.get('brassfoot') or mat('brassfoot', (.6, .42, .16), metal=1, rough=.3); brass.name = 'brass'; iron = mat('iron', (.03, .03, .032), metal=.6, rough=.5); info = {}
    shell += under_window(LX, WIN, upper, tile, black, 1.6)

    # ---------------------------------------------------------------- the window: frosted below, clear above
    fr = mat('wframe', (.78, .79, .74), rough=.35, coat=.4) if not B.get('wframe') else B['wframe']; wt, ww, sl, wh = WIN; M.hot('sash', *open_window(M, LX, WIN, fr, energy=70))
    ice = glow('glow_sky_frost', (.8, .86, .82), (.84, .92, .88), .95, rough=.6); box((.006, ww, wh / 2), (LX - .012, wt, sl + wh / 4), ice, 0)
    # ---------------------------------------------------------------- the tub's wall
    M.hot('tub', *tub(china, brass, nickel, black)); M.hot('shower', *shower(china, nickel)); M.hot('curtain', *shower_curtain(mat('duck', (.74, .8, .72), rough=.8, sheen=.3, tex=T['nap'], scale=3, amt=.18), nickel))
    cx, cy, a, b, z1 = TUB; info['tub'] = [cx, cy, .505, .8, .342]; info['spout'] = [TAPX, FY - .21, .87]; info['drain'] = [cx + .42, cy, .2]; info['jarin'] = [cx + .1, cy, .2]; info['steam'] = [cx, cy, .52]
    lz = .72; led = [box((1.5, .13, .03), (-.29, FY - .065, lz - .015), china, .006)] + [box((.03, .1, .07), (x, FY - .055, lz - .065), china, .008) for x in (-.9, -.3, .3)]; wax = mat('wax', (.86, .8, .64), rough=.5); fl = glow('glow_candle_flame', (1, .7, .3), (1, .6, .2), 3.); cd = []
    def candle(x, y, z, h, n, w=2.6):
        cd.extend([lathe([(0, 0), (.042, 0), (.052, .006), (.05, .009), (.024, .007), (.024, .02), (.019, .02)], (x, y, z), china, segs=24), lathe([(.017, 0), (.0172, h * .9), (.0155, h), (.006, h - .004), (0, h - .004)], (x, y, z + .008), wax, segs=18), cyl(.0012, .012, (x, y, z + h + .01), iron, verts=5, bevel=0)])
        cd.append(lathe([(0, 0), (.0045, .005), (.0058, .012), (.0035, .024), (.0, .036)], (x, y, z + h + .012), fl, segs=12)); light('L_candle%d' % n, (x, y - .012, z + h + .032), w, (1, .6, .28), .012); bpy.data.objects['L_candle%d' % n].data['quiet'] = 1 if n in (1, 3) else 0
    candle(-.22, FY - .07, lz, .16, 0); candle(-.1, FY - .068, lz, .1, 1); candle(.36, FY - .07, lz, .13, 2); M.hot('candles', *cd); M.hot('ledge', *led)
    M.hot('soapdish', lathe([(0, .004), (.05, .006), (.062, .02), (.058, .021), (.046, .01), (0, .008)], (.13, FY - .07, lz), china, segs=26)); bpy.context.active_object
    sp = PF.cushion((.075, .05, .03), (.13, FY - .07, lz + .024), .3, mat('soap', (.6, .4, .3), rough=.5), .5)
    for (x, n, l, c) in ((-1.48, 'foxglove', 'Digitalis purpurea', 'Foxglove'), (1.5, 'nightshade', 'Atropa belladonna', 'Deadly Nightshade')): M.hot('plate1' if x < 0 else 'plate2', *frame_pic(botanical(n, l, c), .45, .63, (x, FY - .03, 2.16), (math.pi / 2, 0, 0), wood, name='plate-' + n, border=.045))
    # the shelf of oils: clear stoppered bottles, each its own colour of oil; the brown one at the end; the fern
    sz = 1.78; ol = [box((1.16, .16, .028), (-.28 + .1, FY - .08, sz - .014), wood, .006)] + [CH.tube(CH.smooth([(x, FY - .008, sz - .15), (x, FY - .03, sz - .09), (x, FY - .09, sz - .04), (x, FY - .14, sz - .032)], 4), [.009, .008, .007, .007], nickel, 8, 'bracket') for x in (-.62, .26)]; clear = GL.glass_m('clearglass', (.62, .68, .66)); brown = GL.glass_m('brownglass', (.13, .05, .015)); ck = mat('corkm', (.42, .26, .13), rough=.9)
    for k, (nm, dp, ed, ht, rr) in enumerate((('rose', (.42, .05, .09), (.75, .2, .25), 1.0, 1.), ('lavender', (.2, .13, .42), (.42, .32, .7), 1.25, .85), ('bergamot', (.42, .32, .03), (.75, .62, .14), .85, 1.15), ('mint', (.04, .3, .16), (.2, .6, .36), 1.1, .9), ('neroli', (.5, .2, .03), (.85, .46, .12), .95, 1.05), ('last', None, None, .8, .8))):
        x = -.66 + k * .135; L = [(.026 * rr, 0, 1), (.031 * rr, .003), (.032 * rr, .02), (.031 * rr, .06 * ht), (.022 * rr, .084 * ht), (.0085, .098 * ht), (.008, .118 * ht, 1), (.0125, .12 * ht, 1), (.012, .124 * ht, 1), (.007, .123 * ht, 1)]; at = (x, FY - .085, sz)
        ol.append(GL.turn(L, at, clear if dp else brown, 22, 3, 'phial'))
        if dp: ol.append(GL.drink(L, .066 * ht * (.75 + .25 * (k % 2)), at, GL.liquid_m('liq-' + nm, dp, ed), .003, .005, 2, 20)); ol += GL.stopper(('ball', 'mushroom', 'disc')[k % 3], .012, (x, FY - .085, sz + .12 * ht), clear)
        else: ol.append(GL.cork(.0075, (x, FY - .085, sz + .118 * ht), ck)); ol.append(GL.wrap(GL.paper_label('bathlast', [('NOT', 'r', 60), ('THIS ONE', 'r', 44)]), .0255, .032, .03, .04, -math.pi / 2, at, 'bathlast'))
    pot = lathe([(.03, 0), (.036, .004), (.045, .06), (.05, .064), (.05, .078), (.043, .078), (.04, .066), (0, .064)], (.3, FY - .085, sz), mat('fernpot', (.62, .66, .58), rough=.25, coat=.6), segs=28); ol.append(pot); ol.append(fern((.3, FY - .085, sz + .066), mat('fernleaf', (.045, .13, .03), rough=.6))); M.hot('oils', *ol)
    # the stool by the tub: something green, and a book you're not supposed to get wet
    sx, sy, sh = -1.02, 1.0, .46; st = [lathe([(0, sh - .035), (.15, sh - .035), (.165, sh - .025), (.165, sh - .008), (.15, sh), (0, sh)], (sx, sy, 0), B['wframe'], segs=36)]; white = B['wframe']
    for k in range(3): a_ = k * 2.094 + .3; p0, p1 = Vector((sx + .1 * math.cos(a_), sy + .1 * math.sin(a_), sh - .03)), Vector((sx + .17 * math.cos(a_), sy + .17 * math.sin(a_), .012)); d_ = p0 - p1; st.append(lathe([(.012, 0), (.018, .05), (.014, .12), (.02, d_.length * .55), (.015, d_.length * .8), (.019, d_.length)], tuple(p1), white, segs=14, rot=d_.to_track_quat('Z', 'Y').to_euler()))
    st.append(cyl(.1, .012, (sx, sy, .2), white, verts=28)); M.hot('stool', *st); M.hot('book', LB.pile(sx - .045, sy + .02, 1, 14, .6, .72, z=sh)[0]); M.hot('green', *GL.wineglass((sx + .085, sy - .035, sh), clear, .15, .034, GL.liquid_m('liq-absinthe', (.1, .2, .03), (.3, .5, .1)), 'rummer', True, 20))
    plane_img(mat_png(), .95, .62, (.12, .78, .009), (0, 0, .04), name='mat-bath', rough=.98); [setattr(m, 'name', 'mat-bath') for m in bpy.data.materials if m.name == 'mat-bath-m']

    # ---------------------------------------------------------------- left, right
    w_, ch, cinfo, bowl = closet(china, wood, copper, nickel, iron); M.hot('wc', *w_, *ch); info['chain'] = list(cinfo); info['bowl'] = list(bowl); M.hot('geyser', *geyser(copper, brass, iron))
    bs, binfo = basin(china, nickel); info['basin'] = list(binfo); w = CH.ware(); info['pour'] = [RX - .3, .46, .98]; M.hot('washstand', *bs); M.hot('jug', *CH.jug((RX - .075, .47, .9325), w, math.pi * .0, .19))
    my, mz, mw, mh = .2, 1.62, .84, 1.0; mr = [box((.066, mw + .08, mh + .08), (RX - .033, my, mz), nickel, 0)]                      # stood off the wall, clear of the black border it crosses
    for (sy_, sz_, dy, dz) in ((mw + .09, .045, 0, mh / 2 + .0225), (mw + .09, .045, 0, -mh / 2 - .0225), (.045, mh, mw / 2 + .0225, 0), (.045, mh, -mw / 2 - .0225, 0)): mr.append(box((.034, sy_, sz_), (RX - .074, my + dy, mz + dz), nickel, .009))
    M.hot('mirror', *mr); glass = box((.004, mw, mh), (RX - .0695, my, mz), mat('mirrorglass', (.85, .87, .88), metal=1, rough=.02), 0); glass.name = 'mirror'
    ry = 1.42; rz = 1.3; razor = [box((.004, .13, .016), (RX - .1, ry + .02, rz + .012), nickel, .001, rot=(0, .3, .12)), box((.012, .13, .02), (RX - .125, ry - .1, rz + .01), black, .004, rot=(0, 0, -.35))]
    sf = [box((.17, .74, .024), (RX - .085, ry, rz - .012), china, .006)] + [CH.tube(CH.smooth([(RX - .008, ry + s * .28, rz - .13), (RX - .03, ry + s * .28, rz - .08), (RX - .1, ry + s * .28, rz - .035), (RX - .15, ry + s * .28, rz - .028)], 4), [.009, .008, .007, .007], nickel, 8, 'bracket') for s in (-1, 1)] + razor
    sf += [lathe([(0, .004), (.045, .006), (.056, .02), (.052, .021), (.04, .01), (0, .008)], (RX - .09, ry - .24, rz), china, segs=26)] + PF.cushion((.07, .045, .028), (RX - .09, ry - .24, rz + .022), 1.2, mat('soapc', (.5, .16, .09), rough=.5), .5)
    L = [(.026, 0, 1), (.03, .003), (.0305, .018), (.03, .06), (.022, .078), (.0095, .09), (.0088, .108, 1), (.013, .11, 1), (.013, .115, 1), (.007, .1145, 1)]; at = (RX - .085, ry + .23, rz); sf += [GL.turn(L, at, brown, 22, 3, 'phial'), GL.drink(L, .055, at, GL.liquid_m('liq-laud', (.16, .05, .012), (.36, .14, .04)), .003, .005, 2, 20), GL.cork(.0085, (at[0], at[1], rz + .11), ck), GL.wrap(GL.paper_label('laudanum', [('LAUDANUM', 'r', 40), ('-', 'r', 18), ('Poison', 'i', 38)], skull=True), .0305, .036, .042, .05, math.pi, at, 'laudanum')]; M.hot('shelf', *sf)

    # ---------------------------------------------------------------- behind: the console, the sea, the basket
    qx, qy, qz = 1.35, BY + .26, .82; cs = PF.turned_table((qx, qy, 0), math.pi, wood, w=1.06, d=.42, h=qz, drawer=True, pull_m=nickel)
    cs.append(box((.9, .32, .02), (qx, qy, .2), wood, .004)); tw = [(.8, .78, .74), (.3, .5, .34), (.8, .78, .74), (.5, .06, .08)]
    for k, c in enumerate(tw): tm = mat('fold%d' % k, c, rough=.96, sheen=.5, tex=T['nap'], scale=5, amt=.4, bump=.4) if k != 2 else B['fold0']; cs += PF.cushion((.36, .28, .062), (qx - .22, qy, .238 + k * .052), .03 * (k - 1), tm, .2)
    M.hot('console', *cs); vx = qx + .3; L = [(.035, 0, 1), (.04, .003), (.046, .04), (.04, .1), (.026, .14), (.03, .17), (.042, .19, 1), (.0405, .191, 1), (.028, .17, 1)]; vs = [GL.turn(L, (vx, qy, qz), clear, 26, 3, 'vase'), GL.drink(L, .1, (vx, qy, qz), GL.liquid_m('liq-water', (.3, .36, .32), (.55, .62, .58)), .003, .006, 2, 22)]
    rnd = random.Random(6); stem = mat('stem', (.05, .12, .03), rough=.7); heart = mat('poppyheart', (.03, .03, .02), rough=.8); pm = [mat('petal-a', (.5, .02, .025), rough=.75, sheen=.4), mat('petal-b', (.42, .16, .3), rough=.75, sheen=.4)]
    for k, (dx, dy, dz) in enumerate(((-.07, .02, .34), (.06, .05, .37), (.01, -.05, .3), (.1, -.03, .29))):
        hd = Vector((vx + dx, qy + dy, qz + dz)); q_ = HP.poppy(Vector((vx + dx * .1, qy + dy * .1, qz + .02)), hd, pm[k % 2], heart, stem, rnd); vs += q_; bpy.context.view_layer.update()
        for o in q_:                                                          # the glasshouse's poppies, cut down to a vase's, each cup half shut
            if o.name.startswith('petal'):
                mw = o.matrix_world.copy(); inv = mw.inverted()
                for v in o.data.vertices: e = mw @ v.co - hd; r_ = math.hypot(e.x, e.y); f = .034 * math.sin(min(1.5, r_ * 19)) / max(r_, 1e-4); v.co = inv @ (hd + Vector((e.x * f, e.y * f, .004 + .042 * min(1, r_ / .065) ** 1.7 + e.z * .15)))
    M.hot('vase', *vs); pb = [GL.turn([(.045, 0, 1), (.05, .004), (.051, .035), (.049, .04, 1)], (qx + .02, qy + .05, qz), w['jar'], 28, 2, 'box', uv=(0, .04)), GL.turn([(.052, .04, 1), (.052, .05), (.035, .06), (.01, .063), (.008, .07), (.011, .077), (0, .082, 1)], (qx + .02, qy + .05, qz), w['glaze'], 28, 2, 'lid')]; M.hot('powder', *pb)
    n0 = len(cd); candle(qx - .3, qy, qz, .11, 3, 2.2); M.hot('consolecandle', *cd[n0:]); info['jarout'] = [qx - .12, qy + .03, qz]
    M.hot('painting', *frame_pic(sea_png(), .56, .4, (qx, BY + .03, 1.92), (math.pi / 2, 0, math.pi), mat('gilt', (.7, .5, .2), metal=.9, rough=.3), name='sea', border=.055))
    wk = mat('wicker', (.42, .31, .19), rough=.9); wk2 = mat('wicker2', (.29, .2, .115), rough=.85); bk = []                # the linen basket: hoops of willow over stakes, a lid
    hx, hy = -1.62, BY + .33; bk.append(lathe([(.17, 0), (.2, .25), (.215, .5)], (hx, hy, 0), wk2, segs=30))
    for k in range(21): z = .014 + k * .0245; bpy.ops.mesh.primitive_torus_add(major_radius=.174 + z * .088, minor_radius=.0125, major_segments=36, minor_segments=7, location=(hx, hy, z)); q = bpy.context.active_object; q.data.materials.append(wk if k % 2 else wk2); bpy.ops.object.shade_smooth(); bk.append(q); [setattr(v.co, 'x', v.co.x * (1 + .03 * (1 if (int((math.atan2(v.co.y, v.co.x) + math.pi) / (2 * math.pi) * 36) + k) % 2 else -1))) for v in q.data.vertices]
    bk.append(lathe([(.232, .52), (.236, .535), (.225, .55), (.12, .572), (.03, .58), (.03, .6), (.0, .604)], (hx, hy, 0), wk, segs=36)); M.hot('basket', *bk)
    bpy.context.scene['info'] = json.dumps({'spots': info, 'mirrorwall': 'right'})

    # ---------------------------------------------------------------- the light overhead: hard and white
    op = glow('glow_gas_opal', (.93, .93, .88), (1, .95, .84), 2.6, rough=.3); zc = Hh - .02
    lm = [lathe([(.08, 0), (.08, -.012), (.03, -.03), (.012, -.04)][::-1], (0, 0, zc), nickel, segs=28), cyl(.007, .42, (0, 0, zc - .23), nickel, verts=10, bevel=0), lathe([(.05, 0), (.062, .015), (.058, .05), (.02, .075), (.012, .09)], (0, 0, 2.7), nickel, segs=28)]
    g = lathe([(0, 0), (.08, .008), (.14, .04), (.165, .09), (.15, .14), (.1, .18), (.056, .205)], (0, 0, 2.5), op, segs=40); g.visible_shadow = False; M.hot('light', *lm, g); light('L_gas', (0, 0, 2.6), 88, (1, .965, .87), .11)
    settle_cloth(70)
    boxes_from_hot(M, skip=('door', 'window', 'sash', 'light', 'ledge')); finish(shell, glass)


if __name__ == '__main__':
    main(build, __doc__)
