"""What Petunia's kitchen is furnished with (31 Dec 2026, segment 6 of the rebuild; used by tools/kitchen_bake.py and tools/pantry_bake.py).

Marie, 30 and 31 Dec: the house shows the decades she has lived in it. So: a black cast-iron range of the 1890s in the old hearth (coal and wood; a Glenwood of Taunton, Mass. is the pattern), with the
three-burner gas side those ranges could have bolted to one end, its splash back in white enamel; a deep roll-rim enamelled sink of about 1915 with two pairs of taps in its high back; a small copper
gas water heater like the bathroom's; a Hoosier cabinet; a bell board of nine bells, each of which can swing by itself; the dumbwaiter's hatch; electric light on flex; and Vesalius, in his two places.
Everything is in the room's own metres, the range against +y, the sink against -y, as tools/room3d_kitchen.py has them.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_glass as GL
import props_china as CH
import props_medium as PM
import props_hearth as H
import props_furniture as PF
import props_sink as PS
import sdf3d as SD

RY = (math.pi / 2, 0, 0)                   # a cylinder turned to lie along y

def cross_tap(at, m, china, axis=(0, 0, 1), s=1.):
    """a tap's head, as the bathroom's: a little china button in a cross of four"""
    a = Vector(axis); q = a.to_track_quat('Z', 'Y').to_euler(); o = [cyl(.009 * s, .03 * s, at, m, rot=q, verts=12, bevel=0)]; e = Vector(at) + a * .02 * s; u = a.orthogonal().normalized(); w = a.cross(u)
    for d in (u, w): o.append(cyl(.005 * s, .062 * s, tuple(e), m, rot=d.to_track_quat('Z', 'Y').to_euler(), verts=8, bevel=0)); o += [PM.ico(.0085 * s, tuple(e + d * k * .031 * s), m, 1) for k in (-1, 1)]
    o.append(cyl(.012 * s, .008 * s, tuple(e + a * .004), china, rot=q, verts=16, bevel=.001)); return o


# ------------------------------------------------------------------------------------------------------------ the range
def breast(FY, Hh, brick, soot, stone, half=1.38, open_=1.08, top=1.78, deep=.5):
    """the old hearth: a chimney breast with one wide opening, where Celandine's fire was and the range now stands. Returns (the boxes for the shell, a hearthstone)"""
    o = [box((half - open_, deep + .05, Hh), (s * (half + open_) / 2, FY - deep / 2 + .025, Hh / 2), brick, 0) for s in (-1, 1)]
    o.append(box((2 * open_, deep + .05, Hh - top), (0, FY - deep / 2 + .025, (Hh + top) / 2), brick, 0)); o.append(box((2 * open_, .04, top), (0, FY - .02, top / 2), soot, 0))
    return o, [box((2 * half + .3, deep + .55, .03), (0, FY - (deep + .55) / 2, .015), stone, .006)]

def range_(cx, FY, iron, top_m, nickel, enamel, brass, mica, dial_m):
    """the range and its gas side. Returns (parts, spots)"""
    yb, yf = FY - .27, FY - .97; ym = (yb + yf) / 2; x0, x1 = cx - .6, cx + .6; o = []; S = {}
    for sx in (x0 + .09, x1 - .09):
        for sy in (yb - .09, yf + .09): o.append(lathe([(.048, 0), (.034, .025), (.028, .09), (.05, .15), (.062, .19)], (sx, sy, 0), iron, segs=14))
    o += [box((1.2, .7, .54), (cx, ym, .46), iron, .014), box((1.23, .72, .035), (cx, ym, .205), iron, .01), box((1.28, .77, .04), (cx, ym, .752), top_m, .009), box((1.285, .012, .028), (cx, yf - .037, .748), nickel, .004)]
    for i, lx in enumerate((cx - .41, cx - .13, cx + .15)):
        for ly in (ym - .17, ym + .17): o += [cyl(.098, .007, (lx, ly, .7735), iron, verts=28, bevel=.002), PM.torus(.1, .003, (lx, ly, .773), top_m, seg=28, minor=5), box((.03, .012, .004), (lx + .06, ly, .778), top_m, 0)]
    # the firebox door, with its mica; the ash door and its slide; the oven, its nickel frame, handle and heat indicator
    fx = cx - .4; S['fire'] = [fx, yf - .03, .57, .26, .16]; o += [box((.3, .024, .2), (fx, yf - .012, .57), iron, .012), box((.3, .024, .13), (fx, yf - .012, .37), iron, .012), box((.13, .008, .026), (fx, yf - .028, .37), nickel, .003), PM.ico(.014, (fx + .12, yf - .034, .57), nickel, 2), PM.ico(.012, (fx + .12, yf - .034, .37), nickel, 2)]
    for dx in (-.085, 0, .085):
        g = box((.06, .006, .09), (fx + dx - .012, yf - .0265, .575), mica, .002); g.visible_shadow = False; o.append(g)
    ox = cx + .2; o += [box((.66, .028, .4), (ox, yf - .014, .46), iron, .014), box((.5, .01, .25), (ox, yf - .031, .45), iron, .02)]
    o += [box((.6, .008, .016), (ox, yf - .03, z), nickel, .003) for z in (.3, .625)] + [box((.016, .008, .32), (ox + s * .3, yf - .03, .4625), nickel, .003) for s in (-1, 1)]
    o += [PM.rod((ox - .2, yf - .075, .61), (ox + .2, yf - .075, .61), .011, nickel, 12)] + [PM.rod((ox + s * .19, yf - .03, .61), (ox + s * .19, yf - .075, .61), .008, nickel, 8) for s in (-1, 1)]
    o += [cyl(.05, .012, (ox, yf - .038, .45), nickel, rot=RY, verts=28, bevel=.003), PM.disc_img(dial_m, .041, (ox, yf - .0445, .45), (math.pi / 2, 0, 0), 'heatdial', .3, 28)]
    o += [PM.rod((x0 + .03, yf - .085, .7), (x1 - .03, yf - .085, .7), .0105, nickel, 12)] + [PM.rod((x, yf - .02, .7), (x, yf - .085, .7), .008, nickel, 8) for x in (x0 + .06, cx, x1 - .06)]     # the towel rail
    # the high back, the shelf on its brackets, the pipe up into the old flue
    o += [box((1.2, .03, .6), (cx, yb + .012, 1.07), iron, .008), box((1.24, .25, .024), (cx, yb - .1, 1.37), iron, .007), PM.rod((x0 + .01, yb - .215, 1.41), (x1 - .01, yb - .215, 1.41), .006, nickel, 8)]
    o += [PM.rod((x, yb - .215, 1.382), (x, yb - .215, 1.41), .005, nickel, 6) for x in np.linspace(x0 + .02, x1 - .02, 7)] + [H.extrude([(0, 0), (.2, 0), (.2, -.03), (.05, -.07), (.03, -.2), (0, -.22)], .018, iron, (x, yb - .003, 1.358), 'yz', 'bracket', .003) for x in (x0 + .05, x1 - .05)]
    for q in o[-2:]: q.rotation_euler = (0, 0, math.pi); q.location.y = yb - .003
    px = cx - .3; o += [cyl(.074, 1.86 - .77, (px, yb - .13, (1.86 + .77) / 2), iron, verts=24, bevel=0), lathe([(.1, 0), (.09, .02), (.076, .035)], (px, yb - .13, .772), iron, segs=24), PM.rod((px - .075, yb - .13, 1.56), (px - .12, yb - .13, 1.56), .005, nickel, 6), PM.torus(.016, .004, (px - .135, yb - .13, 1.56), nickel, rot=(math.pi / 2, 0, 0), seg=14, minor=5)]
    # the warm end: a shelf let down at the right, where a cat can lie
    wx = x1 + .17; o += [box((.3, .56, .02), (wx + .005, ym, .745), iron, .006), H.extrude([(0, 0), (.27, 0), (.27, -.03), (.04, -.22), (0, -.22)], .016, iron, (x1 + .001, ym, .733), 'xz', 'endbracket', .003)]; S['cat'] = [wx + .005, ym, .756]
    # the gas side: three burners in an open top on two legs, a brass rail of cocks along its front, a white enamel back
    g1 = x0 - .012; g0 = g1 - .45; gx = (g0 + g1) / 2; gf = yf + .06; gm = (yb + gf) / 2
    o += [box((.45, .025, .03), (gx, y, .74), iron, .006) for y in (gf + .012, yb - .012)] + [box((.025, yb - gf, .03), (x, gm, .74), iron, .006) for x in (g0 + .012, g1 - .012)] + [box((.43, yb - gf - .03, .012), (gx, gm, .62), iron, .004)]
    o += [PM.rod((g0 + .025, y, 0), (g0 + .025, y, .73), .017, iron, 10, .022) for y in (gf + .03, yb - .03)] + [box((.45, .02, .5), (gx, yb + .008, 1.02), enamel, .008), box((.47, .028, .022), (gx, yb + .008, 1.275), nickel, .006), box((.45, .13, .014), (gx, yb - .06, 1.27), enamel, .005)]
    for k, by in enumerate(np.linspace(gf + .1, yb - .1, 3)):
        o += [lathe([(.012, 0), (.02, .05), (.05, .062), (.052, .075), (.03, .08)], (gx, by, .64), iron, segs=18)] + [box((.15, .012, .012), (gx, by, .752), iron, .002, rot=(0, 0, a)) for a in (0, math.pi / 3, 2 * math.pi / 3)] + [PM.torus(.076, .006, (gx, by, .752), iron, seg=22, minor=5)]
        cxk = g0 + .09 + k * .135; o += [PM.rod((cxk, gf - .018, .69), (cxk, gf - .058, .69), .008, brass, 8), box((.018, .012, .05), (cxk, gf - .064, .69), enamel, .004, rot=(0, .5 * (k - 1), 0))]
    o += [PM.rod((g0 + .01, gf - .018, .69), (g1 - .03, gf - .018, .69), .011, brass, 10), CH.tube(CH.smooth([(g0 + .01, gf - .018, .69), (g0 - .03, gf - .018, .66), (g0 - .035, gf + .1, .1), (g0 - .035, yb - .1, .06), (g0 - .035, FY - .04, .06)], 5), [.011] * 3, iron, 8, 'gaspipe')]
    S['kettle'] = [cx - .13, ym + .17, .777]; S['pot'] = [cx + .15, ym - .17, .777]; S['lightat'] = (fx, yf - .16, .56); S['front'] = yf; S['box'] = [g0 - .05, wx + .16, yf - .1, FY]; return o, S

def kettle(at, copper, ang=2.3):
    return PM.place(H.kettle(0, 0, -.069, copper, copper, 0.)[6:], at, ang)

def stockpot(at, m, r=.115, h=.17):
    x, y, z = at; return [GL.turn([(0, 0, 1), (r * .96, 0, 1), (r, .008), (r, h, 1), (r * .955, h, 1), (r * .95, .012, 1), (0, .01, 1)], at, m, 26, 1, 'pot'), GL.turn([(r * 1.01, h + .001, 1), (r * 1.02, h + .008), (r * .6, h + .024), (.014, h + .03, 1), (.012, h + .045), (.022, h + .055), (0, h + .06, 1)], at, m, 26, 2, 'lid')] + [CH.tube(CH.smooth([(x + s * r, y - .03, z + h * .8), (x + s * (r + .03), y - .02, z + h * .82), (x + s * (r + .03), y + .02, z + h * .82), (x + s * r, y + .03, z + h * .8)], 4), [.006] * 3, m, 6, 'lug') for s in (-1, 1)]

def hung_pan(x, y, z, r, copper, iron):
    """a copper pan hung face to the wall at y (the room is on the -y side of it), its rim at height z"""
    p = GL.turn([(0, 0, 1), (r * .9, 0, 1), (r * .98, .006), (r, .055), (r * 1.03, .058, 1), (r * .97, .058, 1), (r * .94, .008, 1), (0, .006, 1)], (0, 0, 0), copper, 30, 2, 'pan')
    return PM.place([p], (x, y - .07, z - r), 0., (math.pi / 2, 0, 0)) + [H.extrude([(-.011, 0), (.011, 0), (.008, .15), (.013, .19), (0, .205), (-.013, .19), (-.008, .15)], .006, iron, (x, y - .017, z - r * .04), 'xz', 'panhandle', .001), PM.rod((x, y - .002, z + .185), (x, y - .04, z + .19), .004, iron, 7)]

def scuttle(at, iron, coal, seed=3):
    x, y, z = at; r = random.Random(seed); o = [GL.turn([(0, 0, 1), (.1, 0, 1), (.108, .01), (.15, .26), (.158, .27, 1), (.148, .27, 1), (.1, .018, 1), (0, .016, 1)], at, iron, 22, 1, 'scuttle'), CH.tube(CH.smooth([(x - .15, y, z + .25), (x - .13, y, z + .4), (x, y, z + .46), (x + .13, y, z + .4), (x + .15, y, z + .25)], 5), [.006] * 3, iron, 6, 'bail')]
    return o + [PM.ico(r.uniform(.022, .04), (x + r.uniform(-.09, .09), y + r.uniform(-.09, .09), z + .2 + r.uniform(0, .05)), coal, 1, (1, r.uniform(.7, 1), r.uniform(.6, .9)), .35, k) for k in range(16)]

def log_basket(at, wicker, bark, cut, n=6, seed=5):
    x, y, z = at; r = random.Random(seed); o = H.basket((x, y, z + .001), wicker, .2, .2)
    for k in range(n):
        a = r.uniform(-.5, .5); l = r.uniform(.3, .36); q = r.uniform(.035, .05); p = Vector((x + (k % 3 - 1) * .085, y + r.uniform(-.02, .02), z + .16 + (k // 3) * .075)); d = Vector((math.sin(a) * .3, math.cos(a) * .25, .95)).normalized()
        o += [PM.rod(tuple(p - d * l / 2), tuple(p + d * l / 2), q, bark, 9), PM.aim_z(cyl(q * .96, .004, (0, 0, 0), cut, verts=9, bevel=0), tuple(p + d * (l / 2 + .001)), tuple(p + d * (l / 2 + .1)))]
    return o


# ------------------------------------------------------------------------------------------------------------ the sink, its taps and the water heater
def enamel_sink(cx, BY, en, nickel, brass, china, rubber, dark, soap, wood, top=.9):
    """a deep roll-rim sink of enamelled iron, about 1915, in one piece with its high back and its ribbed drainboard, on painted legs; two taps through the back, hot and cold (Marie, 31 Dec: one of each, as such sinks had). Returns (parts, spots)"""
    cy = BY + .325; w, d, dp = .78, .54, .33; o = []; S = {}
    b = box((w, d, dp), (cx, cy, top - dp / 2), en, .035); o.append(PS.carve(b, box((w - .1, d - .1, dp), (cx, cy, top - dp / 2 + .04), None, .06)))
    for i, m in enumerate(b.data.materials): b.data.materials[i] = m or en
    xa, xb = cx - w / 2, cx + w / 2; ya, yb = cy - d / 2, cy + d / 2; da = xa - .6                                                          # the drainboard runs from da to xa
    o += [PM.rod((xa - .005, yb - .012, top - .004), (xb - .02, yb - .012, top - .004), .02, en, 12), PM.rod((xb - .012, ya, top - .004), (xb - .012, yb - .02, top - .004), .02, en, 12), sph(.02, (xb - .012, yb - .012, top - .004), en)]
    o += [box((xb - da, .034, .44), ((xb + da) / 2, BY + .019, top + .2), en, .014), PM.rod((da + .01, BY + .024, top + .418), (xb - .01, BY + .024, top + .418), .021, en, 12)]
    o += [box((.6, d, .028), ((da + xa) / 2 + .003, cy, top - .006), en, .012, rot=(0, -.022, 0)), PM.rod((da + .012, yb - .012, top + .014), (xa, yb - .012, top + .0), .016, en, 10), PM.rod((da + .012, ya, top + .014), (da + .012, yb - .015, top + .014), .016, en, 10), sph(.016, (da + .012, yb - .012, top + .014), en)]
    o += [box((.5, .014, .008), ((da + xa) / 2 + .02, ya + .07 + k * .058, top + .011), en, .003, rot=(0, -.022, 0)) for k in range(8)]
    for lx, ly in ((xb - .06, yb - .06), (xa + .04, yb - .06), (da + .06, yb - .06)): o += [PM.rod((lx, ly, 0), (lx, ly, top - .03), .017, en, 10, .026), lathe([(.03, 0), (.034, .01), (.02, .03)], (lx, ly, 0), en, segs=12)]
    # the waste: a brass strainer, a nickel trap back to the wall; the plug on its chain
    fl = top - dp + .041; S['drain'] = [cx, cy, fl]; o += [cyl(.036, .006, (cx, cy, fl), brass, verts=20, bevel=.001)] + [cyl(.0045, .008, (cx + .017 * math.cos(k * 1.047), cy + .017 * math.sin(k * 1.047), fl + .001), dark, verts=6, bevel=0) for k in range(6)]
    o.append(CH.tube(CH.smooth([(cx, cy, top - dp), (cx, cy, .44), (cx, cy - .05, .38), (cx, cy - .1, .44), (cx, cy - .12, .52), (cx, BY + .02, .54)], 6), [.024] * 3, nickel, 10, 'trap')); o.append(cyl(.034, .03, (cx, cy, top - dp - .02), nickel, verts=14, bevel=.003))
    px, py = xb - .09, ya + .06; S['plug'] = [px, py, top + .0]; o.append(lathe([(.03, 0), (.034, .018), (.008, .026), (.008, .034), (.0, .036)], (px, py, top + .001), rubber, segs=16))
    o.append(PS.tube([(px + (cx + .24 - px) * t, py + (BY + .04 - py) * t, top + .034 + (.19 - .034) * t - .06 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)], .0022, brass, res=2))
    # two pairs of taps: a hot and a cold, twice over
    tz = top + .21; S['spouts'] = []; S['taps'] = []
    for k, tx in enumerate((cx - .14, cx + .14)):
        o += [cyl(.024, .01, (tx, BY + .041, tz), nickel, rot=RY, verts=16, bevel=.002), PM.rod((tx, BY + .04, tz), (tx, BY + .15, tz), .0135, nickel, 10), sph(.0165, (tx, BY + .15, tz), nickel), CH.tube(CH.smooth([(tx, BY + .15, tz), (tx, BY + .19, tz - .012), (tx, BY + .2, tz - .07)], 5), [.012, .0115, .0125], nickel, 9, 'spout')]
        o += cross_tap((tx, BY + .15, tz + .028), nickel, china, (0, 0, 1), 1.); S['spouts'].append([tx, BY + .2, tz - .07]); S['taps'].append([tx, BY + .15, tz + .05])
    S['basin'] = [cx, cy, top - .05, (w - .12) / 2, (d - .12) / 2, fl]; S['top'] = top; S['back'] = top + .42; S['box'] = [da, xb, BY, yb]
    # on the rim and the board: a cake of yellow soap in a wire dish, a scrubbing brush, an enamel jug
    sx, sy = xa + .1, ya + .035; o += [box((.085, .055, .028), (sx, sy, top + .028), soap, .01), box((.11, .07, .004), (sx, sy, top + .012), nickel, .002), box((.13, .05, .026), (da + .2, ya + .12, top + .05), wood, .008)] + [box((.008, .04, .024), (da + .145 + .012 * k, ya + .12, top + .026), dark, 0) for k in range(10)]
    jx, jy = da + .42, cy + .08; o += [GL.turn([(0, 0, 1), (.058, 0, 1), (.064, .01), (.072, .1), (.05, .17), (.046, .2), (.054, .225, 1), (.048, .225, 1), (.041, .2), (.045, .17), (.066, .1), (0, .012, 1)], (jx, jy, top + .012), en, 24, 2, 'jug'), CH.tube(CH.smooth([(jx + .05, jy, top + .2), (jx + .1, jy, top + .18), (jx + .1, jy, top + .09), (jx + .068, jy, top + .06)], 5), [.007] * 3, en, 7, 'handle')]
    return o, S

def supply(xs, z_hot, z_cold, BY, tz, copper, lead, brass, x_from, x_cold):
    """the pipes on the wall over the sink's back: hot (copper) from the heater to the first tap, cold (painted iron) from the main to the second, a drop to each"""
    o = [PM.rod((x_from, BY + .03, z_hot), (xs[0], BY + .03, z_hot), .011, copper, 10), PM.rod((x_cold, BY + .06, z_cold), (xs[1], BY + .06, z_cold), .012, lead, 10)]
    for x, y, z, m in ((xs[0], BY + .03, z_hot, copper), (xs[1], BY + .06, z_cold, lead)): o += [PM.rod((x, y, z), (x, y, tz + .012), .01, m, 9), sph(.013, (x, y, z), m)]
    cl = (xs[1] + .12, x_cold - .08); o += [box((.03, .012, .03), (x, BY + .008, z_cold), brass, .003) for x in cl] + [PM.rod((x, BY + .01, z_cold), (x, BY + .06, z_cold), .005, brass, 6) for x in cl]
    return o

def geyser(x, BY, z0, Hh, copper, brass, iron, mica, china, label, to):
    """a small gas water heater, the bathroom's younger brother: a copper drum on iron brackets, a burner under it behind a mica window, a flue with a draught hood, and the hot pipe round to
    the sink's taps (`to`: where the hot pipe on the wall begins)"""
    y = BY + .165; r = .122; o = [lathe([(.108, 0), (r, .012), (r, .5), (.116, .52), (.09, .57), (.05, .6), (.04, .61), (.04, .66)], (x, y, z0), copper, segs=30)]
    o += [lathe([(r + .001, 0), (r + .005, .004), (r + .005, .014), (r + .001, .018)], (x, y, z0 + z), brass, segs=30) for z in (.035, .24, .47)] + [lathe([(.04, 0), (.085, .012), (.108, .04), (.112, .075)], (x, y, z0 - .085), iron, segs=24)]
    o += [cyl(.036, Hh - z0 - .64, (x, y, (Hh + z0 + .64) / 2), copper, verts=18, bevel=0), lathe([(.037, 0), (.078, .035), (.037, .06)], (x, y, z0 + .7), brass, segs=18), lathe([(.07, 0), (.06, .02), (.037, .03)], (x, y, Hh - .03), brass, segs=18)]
    g = cyl(.036, .006, (x, y + r + .009, z0 + .1), mica, rot=RY, verts=20, bevel=0); g.visible_shadow = False; o += [cyl(.048, .016, (x, y + r, z0 + .1), brass, rot=RY, verts=24, bevel=.003), g, GL.wrap(label, r + .0005, z0 + .33, .075, .15, math.pi / 2, (x, y, 0), 'kcaution', .5)]
    for z in (z0 + .1, z0 + .42): o += [box((.3, .012, .028), (x, BY + .007, z), iron, .003)] + [box((.014, y - BY, .022), (x + s * .128, (y + BY) / 2, z), iron, .003) for s in (-1, 1)]
    o += [PM.rod((x - .05, y + .02, z0 - .08), (x - .05, y + .02, z0 - .2), .008, iron, 8), CH.tube(CH.smooth([(x - .05, y + .02, z0 - .2), (x - .05, BY + .03, z0 - .24), (x - .05, BY + .03, .3), (x - .05, BY + .03, .1)], 4), [.008] * 3, iron, 7, 'gas')] + cross_tap((x - .05, y + .03, z0 - .14), brass, china, (0, 1, 0), .8)
    o.append(CH.tube(CH.smooth([(x + .06, y - .02, z0 + .01), (x + .08, y - .04, z0 - .06), (x + .1, BY + .03, to[2] + .03), tuple(to)], 5), [.011] * 3, copper, 9, 'hotpipe')); return o, [x, y + r + .012, z0 + .1]


# ------------------------------------------------------------------------------------------------------------ the Hoosier cabinet
def hoosier(at, ang, oak, flat, tin, en, nickel, tins, w=1.04):
    """a Hoosier of the 1910s: doors and drawers below on castered legs, a white enamelled top that pulls out, and over it a cupboard with a flour bin and its sifter, a roll front half up, spice jars.
    Built facing -y at the origin, then put in place. tins: [(picture, r, h)] for the canisters on its top"""
    o = []; d = .6; z0 = .14
    for sx in (-1, 1):
        for sy in (-1, 1): o += [lathe([(.012, 0), (.024, .012), (.024, .034), (.012, .04), (.022, .05), (.03, .1), (.034, .14)], (sx * (w / 2 - .05), sy * (d / 2 - .05), 0), oak, segs=10)]
    o += PF.panel_case((w, d, .5), (0, 0, z0), 0, oak, flat, 2, 1, 'doors', nickel, 0, .03) + PF.panel_case((w, d, .2), (0, 0, z0 + .5), 0, oak, flat, 2, 1, 'drawers', nickel, 0, .004)
    zt = z0 + .7 + .014; o += [box((w + .05, d + .06, .024), (0, -.07, zt), en, .008), box((w + .056, .012, .03), (0, -.07 - d / 2 - .03, zt), nickel, .004)]; top = zt + .012
    zu = top + .34; o += [box((w, .02, zu - top + .02), (0, d / 2 - .012, (zu + top) / 2), flat, .002)] + [H.extrude([(0, 0), (.3, 0), (.3, zu - top), (.02, zu - top), (.02, .22), (.0, .2)], .022, oak, (s * (w / 2 - .011), d / 2 - .3, top), 'yz', 'cheek', .003) for s in (-1, 1)]
    o += PF.panel_case((w, .3, .64), (0, d / 2 - .15, zu), 0, oak, flat, 3, 1, 'doors', nickel, .05, .0)
    # the roll front between the cheeks, half up, and what stands behind it; the sifter under the flour bin
    o += [box((w / 3 - .05, .01, .013), (0, d / 2 - .29, zu - .01 - k * .014), flat, .003) for k in range(9)] + [GL.turn([(.006, 0, 1), (.012, .004), (.05, .1), (.075, .13, 1), (.07, .13, 1), (.008, .01, 1)], (-w / 3, d / 2 - .16, zu - .135), tin, 16, 1, 'sifter'), PM.rod((-w / 3 + .07, d / 2 - .16, zu - .03), (-w / 3 + .11, d / 2 - .16, zu - .03), .004, tin, 6)]
    o += [box((w - .08, .09, .012), (0, d / 2 - .07, top + .13), flat, .003)] + [q for k in range(7) for q in (cyl(.021, .062, (-.36 + k * .12, d / 2 - .075, top + .167), GL.glass_m('clearglass-spice', (.62, .68, .66)), verts=12, bevel=.002), cyl(.019, .04, (-.36 + k * .12, d / 2 - .075, top + .157), mat('spice%d' % k, ((.3, .13, .04), (.42, .24, .05), (.12, .09, .05), (.5, .1, .03), (.2, .17, .08), (.36, .28, .14), (.1, .05, .03))[k], rough=.9), verts=10, bevel=0), cyl(.022, .012, (-.36 + k * .12, d / 2 - .075, top + .203), tin, verts=12, bevel=.002))]
    x = -.36
    for k, (pic, r, h) in enumerate(tins):
        o += [GL.turn([(0, 0, 1), (r, 0, 1), (r, h, 1), (r + .003, h + .002), (r + .003, h + .02), (r * .5, h + .03), (.012, h + .032, 1), (.012, h + .04), (.018, h + .05), (0, h + .054, 1)], (x, .05, top), en, 22, 1, 'tin'), GL.wrap(pic, r, h * .52, h * .42, r * 1.5, -math.pi / 2, (x, .05, top), 'tin%d' % k, .3)]; x += r * 2 + .035
    # a rolling pin and the yellow bowl
    o += [PM.rod((.05, -.24, top + .03), (.38, -.2, top + .03), .028, flat, 14)] + [PM.rod(a, b, .011, flat, 8) for a, b in (((-.03, -.25, top + .03), (.05, -.24, top + .03)), ((.38, -.2, top + .03), (.46, -.19, top + .03)))]
    o += [GL.turn([(0, 0, 1), (.06, 0, 1), (.066, .008), (.125, .085), (.135, .1), (.133, .106, 1), (.118, .09), (.058, .014), (0, .012, 1)], (.3, .03, top), mat('yellowware', (.62, .43, .13), rough=.25, coat=.6), 28, 2, 'bowl'), PM.rod((.26, .0, top + .03), (.4, .12, top + .14), .007, flat, 7)]
    bpy.context.view_layer.update(); return PM.place(o, at, ang), top


# ------------------------------------------------------------------------------------------------------------ the bell board, the dumbwaiter
def bell_board(cx, BY, z, names, wood, edge, brass, iron, dull):
    """nine bells on their springs over the baize door, a plaque under each (the ninth painted over). Returns (the board, [(bell parts, pivot)])"""
    n = len(names); step = .168; w = step * n + .12; o = [box((w, .024, .4), (cx, BY + .012, z), wood, .004), box((w + .06, .04, .035), (cx, BY + .02, z + .215), edge, .01), box((w + .04, .034, .028), (cx, BY + .017, z - .212), edge, .008)]; bells = []
    for k, nm in enumerate(names):
        x = cx + (k - (n - 1) / 2) * step; py, pz = BY + .05, z + .13
        o += [box((.028, .03, .028), (x, BY + .036, pz), iron, .004), box((.13, .008, .04), (x, BY + .027, z - .15), brass if nm else dull, .003)]
        if nm: o.append(plane_img(label_png(nm, bg=(176, 136, 64), fg=(50, 30, 10), w=390, h=110), .12, .034, (x, BY + .0316, z - .15), (math.pi / 2, 0, math.pi), name='label-bell%d' % k, rough=.35))
        coil = [(x + (.008 + .0035 * t) * math.sin(t * 1.9), py, pz - (.008 + .0035 * t) * math.cos(t * 1.9) + .008) for t in np.linspace(0, 8, 34)]; end = coil[-1]; by = (x, py + .012, z + .0)
        b = [CH.tube(coil, [.0026] * 3, iron, 5, 'spring'), CH.tube([end, ((end[0] + x) / 2, py + .006, (end[2] + z + .06) / 2), (x, py + .012, z + .062)], [.0028] * 3, iron, 5, 'arm')]
        bl = GL.turn([(.058, 0, 1), (.061, .005), (.048, .024), (.036, .06), (.027, .08), (.01, .09), (.007, .104, 1), (0, .105, 1)], (0, 0, 0), brass, 20, 2, 'bell'); bl.scale = (.78, .78, .78); bl.location = (x, py + .012, z); b += [bl, PM.ico(.008, (x, py + .012, z + .004), iron, 1)]
        bells.append((b, (x, py, pz + .008)))
    return o, bells

def dumbwaiter(cx, BY, z0, z1, wood, panel, dark, brass, rope, w=.62):
    """the hatch in the wall: a moulded case, a sash that slides up (half open on the dark shaft), the ropes inside. Returns (parts, the opening's middle)"""
    zm = (z0 + z1) / 2; h = z1 - z0; o = [box((w + .16, .05, .09), (cx, BY + .025, z1 + .045), wood, .008), box((w + .2, .09, .04), (cx, BY + .045, z0 - .02), wood, .01)] + [box((.08, .05, h), (cx + s * (w / 2 + .04), BY + .025, zm), wood, .008) for s in (-1, 1)]
    o += [box((w, .012, h), (cx, BY + .003, zm), dark, 0), box((w - .01, .024, h * .52), (cx, BY + .036, z1 - h * .26), panel, .004), box((w - .14, .01, h * .34), (cx, BY + .05, z1 - h * .27), wood, .01), box((.12, .014, .02), (cx, BY + .056, z1 - h * .5 + .03), brass, .004)]
    o += [PM.rod((cx + s * .09, BY + .018, z0), (cx + s * .09, BY + .018, z1 - h * .5), .006, rope, 6) for s in (-1, 1)] + [box((w - .06, .02, .02), (cx, BY + .02, z0 + .06), wood, .004)]
    o.append(plane_img(label_png('DUMBWAITER', bg=(176, 136, 64), fg=(50, 30, 10), w=360, h=70), .34, .06, (cx, BY + .0512, z1 + .045), (math.pi / 2, 0, math.pi), name='label-dumbwaiter', rough=.35)); return o, [cx, BY + .03, z0 + h * .25, w - .04, h * .46]


# ------------------------------------------------------------------------------------------------------------ electric light
def shade_lamp(x, y, z0, z, bulb, white, flex, brass, green):
    """a bulb on its flex under an enamelled iron shade, green outside and white within"""
    import props_vault as V
    o = V.bulb_drop(x, y, z0, z, bulb, white, flex, brass); zs = z + .1
    o += [lathe([(.175, 0), (.17, .012), (.06, .085), (.03, .1), (.024, .125)], (x, y, zs), green, segs=30), lathe([(.024, .124), (.028, .099), (.057, .083), (.166, .012), (.172, .001)], (x, y, zs), white, segs=30), PM.torus(.174, .004, (x, y, zs), green, seg=30, minor=5)]; return o

def switch(at, n, white, brass):
    """a round porcelain switch with a brass key. n: the way it faces"""
    o = [GL.turn([(0, 0, 1), (.032, 0, 1), (.034, .004), (.03, .022), (.014, .03, 1), (0, .03, 1)], (0, 0, 0), white, 18, 2, 'switch'), box((.007, .024, .016), (0, 0, .036), brass, .002)]
    for q in o: PM.aim_z(q, at, tuple(Vector(at) + Vector(n))) if q is o[0] else None
    o[1].location = tuple(Vector(at) + Vector(n).normalized() * .036); o[1].rotation_euler = Vector(n).to_track_quat('Z', 'Y').to_euler(); return o


# ------------------------------------------------------------------------------------------------------------ Vesalius
def _head(P, c, look):
    cx, cy, cz = c; lx, ly = look; d = SD.ell(P, c, (.06, .055, .052)); d = SD.U(d, SD.ell(P, (cx + lx * .035, cy + ly * .035, cz - .018), (.032, .03, .024)), .015)
    for sx in (-1, 1):
        px, py = -ly * sx, lx * sx; d = SD.U(d, SD.ell(P, (cx + px * .03 + lx * .01, cy + py * .03 + ly * .01, cz - .015), (.03, .03, .025)), .015)
        d = SD.U(d, SD.cap(P, (cx + px * .035 - lx * .005, cy + py * .035 - ly * .005, cz + .03), (cx + px * .045, cy + py * .045, cz + .085), .022, .003), .008)
    return d

def _sculpt(fn, lo, hi, m, name, keep=.22):
    v, f = SD.mesh(fn, lo, hi, .005); o = SD.to_blender(v, f, name); o.data.materials.append(m); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = keep
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    return o

def cat_asleep(at, ang, fur):
    """Vesalius asleep, curled into a loaf with his tail round his nose (the sculpt of tools/props_creatures.py)"""
    def body(P):
        d = SD.ell(P, (0, 0, .06), (.15, .11, .06)); d = SD.U(d, SD.ell(P, (-.05, .02, .08), (.1, .09, .055)), .03); d = SD.U(d, _head(P, (.1, -.03, .09), (.29, -.957)), .025); tail = [(-.14, .06, .03), (-.12, -.08, .025), (.0, -.11, .03), (.09, -.08, .05)]
        for a, b in zip(tail, tail[1:]): d = SD.U(d, SD.cap(P, a, b, .022, .018), .01)
        return d
    return PM.place([_sculpt(body, (-.2, -.16, -.004), (.2, .16, .22), fur, 'cat')], at, ang)

def cat_sitting(at, ang, fur, eye, pupil):
    """Vesalius put down off the range, sitting up and looking at whoever did it. He faces -y before he is turned"""
    def body(P):
        d = SD.ell(P, (0, 0, .085), (.1, .11, .09)); d = SD.U(d, SD.ell(P, (0, .02, .045), (.115, .13, .05)), .03); d = SD.U(d, SD.ell(P, (0, -.02, .17), (.062, .06, .07)), .04); d = SD.U(d, _head(P, (0, -.035, .255), (0, -1)), .03)
        for sx in (-1, 1): d = SD.U(d, SD.cap(P, (sx * .035, -.06, .12), (sx * .035, -.085, .012), .022, .02), .012)
        tail = [(.06, .12, .025), (.14, .08, .02), (.16, -.02, .02), (.12, -.1, .02)]
        for a, b in zip(tail, tail[1:]): d = SD.U(d, SD.cap(P, a, b, .02, .016), .01)
        return d
    o = [_sculpt(body, (-.16, -.16, -.004), (.2, .18, .36), fur, 'cat')]
    for sx in (-1, 1): o += [sph(.011, (sx * .024, -.08, .261), eye, (1, .7, 1)), sph(.0045, (sx * .024, -.088, .261), pupil, (.5, .5, 1.5))]
    return PM.place(o, at, ang)


# ------------------------------------------------------------------------------------------------------------ on the table
def draped(at, r, top, rim, m, drop=.1, seed=3):
    """a tea cloth laid over a bowl of rising dough: domed over the dough, down to the rim, and hanging off it in soft flutes"""
    n = 44; x, y, z = at; rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(3)]; V_ = [(0, 0, top)]; R_ = [(.3 * r, top - .004, 0), (.62 * r, top - .02, 0), (.9 * r, rim + .012, 0), (1.03 * r, rim + .004, 0), (1.1 * r, rim - .03, .4), (1.16 * r, rim - drop * .6, .8), (1.2 * r, rim - drop, 1.)]
    for rr, zz, f in R_: V_ += [(rr * (1 + f * (.06 * math.sin(a * 7 + ph[0]) + .04 * math.sin(a * 4 + ph[1]))) * math.cos(a), rr * (1 + f * (.06 * math.sin(a * 7 + ph[0]) + .04 * math.sin(a * 4 + ph[1]))) * math.sin(a), zz + f * .014 * math.sin(a * 4 + ph[2])) for a in [2 * math.pi * i / n for i in range(n)]]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for k in range(len(R_) - 1) for i in range(n)]
    o = GL._mesh(V_, F, m, at, True, 'turned-cloth'); o.modifiers.new('s', 'SOLIDIFY').thickness = .003; return o

def coffee_pot(at, ang, m, knob):
    """a graniteware coffee pot: a tapering body, a lid with a knob, a spout from low on its side, an ear of a handle"""
    o = [GL.turn([(0, 0, 1), (.082, 0, 1), (.086, .008), (.066, .19), (.062, .21, 1), (.066, .214, 1)], (0, 0, 0), m, 26, 2, 'turned-pot'), GL.turn([(.068, .214, 1), (.066, .222), (.04, .245), (.012, .252, 1), (.01, .262), (.018, .272), (0, .28, 1)], (0, 0, 0), m, 22, 2, 'turned-lid')]
    o += [CH.tube(CH.smooth([(.074, 0, .06), (.12, 0, .1), (.14, 0, .17), (.165, 0, .2)], 5), [.02, .014, .011, .01], m, 9, 'tube-spout'), CH.tube(CH.smooth([(-.066, 0, .18), (-.13, 0, .19), (-.14, 0, .1), (-.082, 0, .05)], 6), [.009, .011, .009], m, 8, 'tube-handle')]; return PM.place(o, at, ang)

def spread_morning(tx, ty, T0, bowl_m, dough, cloth, granite, china, egg):
    """the first spread, as the picture room has it: bread rising under a cloth, the coffee pot, a bowl of eggs"""
    r = .17; bx, by = tx + .05, ty - .4; o = [GL.turn([(0, 0, 1), (r * .5, 0, 1), (r * .54, .01), (r * .94, r * .7), (r * 1.02, r * .84), (r, r * .88, 1), (r * .9, r * .8), (r * .5, .02), (0, .018, 1)], (bx, by, T0), bowl_m, 34, 2, 'turned-bowl')]
    o += [GL.turn([(r * .9, r * .7, 1), (r * .82, r * .95), (r * .5, r * 1.16), (0, r * 1.22, 1)], (bx, by, T0), dough, 26, 2, 'turned-dough'), draped((bx, by, T0), r, r * 1.26, r * .89, cloth, .05)]
    o += coffee_pot((tx + .2, ty + .38, T0), 2.2, granite, granite); ex, ey = tx - .2, ty + .72; q = .12
    o.append(GL.turn([(0, 0, 1), (q * .5, 0, 1), (q * .55, .008), (q * .98, q * .5), (q * 1.02, q * .56), (q, q * .58, 1), (q * .9, q * .5), (q * .5, .016), (0, .014, 1)], (ex, ey, T0), china, 28, 2, 'turned-eggbowl'))
    o += [PM.ico(.026, (ex + .045 * math.cos(k * 1.5), ey + .045 * math.sin(k * 1.5), T0 + .042 + (.03 if k == 4 else 0)), egg, 2, (1, 1, 1.28)) for k in range(4)] + [PM.ico(.026, (ex, ey, T0 + .075), egg, 2, (1.28, 1, 1))]; return o


# ------------------------------------------------------------------------------------------------------------ the electric icebox
def refrigerator(at, ang, en, nickel, dark, flex):
    """an electric refrigerator of about 1930 (Marie, 31 Dec: she still calls it the icebox): a white enamelled cabinet on four legs, one door with nickel hinges and a lever latch, and the round
    works on top, ringed with cooling fins. 2 ft wide, 5 ft 3 to the top of the works. Built facing -y at the origin, then put in place. Returns (parts, the height of its top)"""
    w, d, z0, z1 = .62, .56, .3, 1.3; o = [box((w, d, z1 - z0), (0, 0, (z0 + z1) / 2), en, .03), box((w - .07, .03, z1 - z0 - .1), (0, -d / 2 - .012, (z0 + z1) / 2), en, .022), box((w + .02, d + .02, .03), (0, 0, z0 + .012), en, .01)]
    for sx in (-1, 1):
        for sy in (-1, 1): o += [GL.turn([(.016, 0, 1), (.02, .01), (.024, .2), (.04, .29), (.045, .3, 1)], (sx * (w / 2 - .06), sy * (d / 2 - .06), 0), en, 10, 2, 'turned-leg')]
    o += [box((.014, .03, .09), (w / 2 - .045, -d / 2 - .03, z), nickel, .004) for z in (z0 + .2, z1 - .2)] + [box((.03, .022, .15), (-w / 2 + .075, -d / 2 - .036, 0.86), nickel, .008), PM.rod((-w / 2 + .075, -d / 2 - .04, .9), (-w / 2 + .13, -d / 2 - .075, .9), .009, nickel, 8)]
    o += [box((.16, .006, .05), (0, -d / 2 - .029, z1 - .13), nickel, .003)]
    r = .2; o += [GL.turn([(0, 0, 1), (r * .82, 0, 1), (r * .86, .01), (r * .86, .22), (r * .7, .27), (r * .3, .29), (0, .292, 1)], (0, 0, z1), en, 30, 2, 'turned-works')] + [PM.torus(r * .9, .006, (0, 0, z1 + .03 + k * .022), en, seg=30, minor=5) for k in range(8)] + [cyl(r * .5, .02, (0, 0, z1 + .005), dark, verts=20, bevel=0)]
    o.append(CH.tube(CH.smooth([(.15, d / 2 - .02, z1 + .05), (.2, d / 2 + .03, z1 - .1), (.26, d / 2 + .035, .6), (.34, d / 2 + .04, .42)], 5), [.0045] * 3, flex, 6, 'tube-cord')); bpy.context.view_layer.update(); return PM.place(o, at, ang), z1 + .292
