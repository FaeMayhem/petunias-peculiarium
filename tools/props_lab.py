"""What stands in Petunia's laboratory (1 Jan 2027): made for tools/lab_bake.py. Lengths in metres; most things are built at the origin and set down with PM.place()."""
import os, math, random
import numpy as np
from roombake import *                     # noqa
import props_vault as V
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_hearth as H
import props_cosy as PC
import props_kitchen as K
import props_blender as PB
from PIL import Image, ImageDraw, ImageFont
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'; SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
rod, place = PM.rod, PM.place


def skin(name, m, to3d, uv, w, h, holes, want):
    """a wall one skin thick, w by h, with openings (a0, a1, z0, z1) left out of it"""
    xs = sorted({0, w} | {v for q in holes for v in q[:2]}); zs = sorted({0, h} | {v for q in holes for v in q[2:]}); Q = []
    for a0, a1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            c = ((a0 + a1) / 2, (z0 + z1) / 2)
            if not any(q[0] < c[0] < q[1] and q[2] < c[1] < q[3] for q in holes): Q.append([to3d(a0, z0), to3d(a1, z0), to3d(a1, z1), to3d(a0, z1)])
    return V._face(name, Q, m, uv, want)

def dark(name, x0, y0, x1, y1): pass

# ------------------------------------------------------------------------------------------------ the slab
TILT = math.radians(78)                                                    # how far the table is wound up from flat
def on_slab(objs, at): return place(objs, at, 0, (TILT, 0, 0))             # flat on the table's own plane (x across, y toward the head, z out of it) to where it stands in the room
def slab_top(zinc, iron, leather, brass, L=2.06, w=.84):
    """the table's zinc top: a dished tray with a rolled rim, a herringbone of gutters to a drain at the foot, and four straps, unbuckled, hanging off its sides"""
    o = [box((w, L, .022), (0, L / 2, -.011), zinc, .004)] + [rod((s * w / 2, 0, .006), (s * w / 2, L, .006), .017, zinc, 12) for s in (-1, 1)] + [rod((-w / 2, y, .006), (w / 2, y, .006), .017, zinc, 12) for y in (0, L)] + [PM.ico(.0175, (s * w / 2, y, .006), zinc, 2) for s in (-1, 1) for y in (0, L)]
    dk = mat('gutter', (.1, .105, .105), rough=.5, metal=.5)
    o += [box((.014, L - .3, .0012), (0, L / 2 + .02, .0008), dk, 0)] + [box((.36, .009, .0011), (s * .18, .32 + .34 * k + .0, .0007), dk, 0, rot=(0, 0, s * .32)) for k in range(5) for s in (-1, 1)] + [PM.torus(.034, .006, (0, .12, .002), zinc, seg=26, minor=6), cyl(.03, .002, (0, .12, .0015), dk, verts=20, bevel=0)]
    for k, y in enumerate((.42, .86, 1.2, 1.56)):                            # straps: each half runs out from a loop under the rim and hangs
        for s in (-1, 1):
            l = .34 + .05 * ((k * 3 + (s > 0)) % 3); P = [(s * (w / 2 - .03), y, -.03), (s * (w / 2 + .012), y, -.018), (s * (w / 2 + .03), y - .012, .012), (s * (w / 2 + .034), y - .06, .02), (s * (w / 2 + .03 + .01 * (k % 2)), y - l, .012)]; S = CH.smooth(P, 5)
            o.append(PC._grid('strap', 3, len(S) - 1, lambda u, v, S=S, s=s: S[min(len(S) - 1, int(round(v * (len(S) - 1))))] + Vector((0, (u - .5) * .042 if v < .45 else 0, (u - .5) * .042 if v >= .45 else 0)), leather, thick=.005, out=(s, 0, .2)))
            if s > 0: e = S[-1]; o += [PM.torus(.022, .0032, (e.x + .004, e.y - .012, e.z), brass, rot=(0, math.pi / 2, 0), seg=4, minor=5), rod((e.x + .004, e.y - .03, e.z), (e.x + .004, e.y + .012, e.z), .002, brass, 5)]
    o += [box((.5, .05, .11), (0, -.03, .05), zinc, .004), box((.5, .012, .05), (0, -.05, .125), zinc, .004)]                              # the ledge the feet stand on
    for s in (-1, 1):                                                       # two copper clamps at the head, for the wires
        o += [PM.torus(.03, .007, (s * .2, L - .03, .034), mat('clampcopper', (.5, .22, .12), rough=.35, metal=.9), rot=(math.pi / 2, 0, 0), seg=20, minor=6), box((.03, .03, .03), (s * .2, L - .03, .02), brass, .004)]
    return o

def slab_stand(at, iron, steel, wood, L=2.06, w=.84):
    """the iron frame under it: two A-shaped ends, a shaft across, a toothed quarter-wheel and the hand-wheel that winds the table up and down"""
    x, y, z = at; c = 1.02; cy = y + c * math.cos(TILT) + .045; cz = z + c * math.sin(TILT); o = []
    for s in (-1, 1):
        X = s * (w / 2 + .075); o += [rod((X, cy + .01, cz), (X, cy - .3, .03), .019, iron, 8), rod((X, cy + .01, cz), (X, cy + .22, .03), .019, iron, 8), rod((X, cy - .2, .4), (X, cy + .15, .4), .011, iron, 7), box((.07, .62, .03), (X, cy - .04, .015), iron, .006), cyl(.045, .06, (X, cy + .01, cz), iron, rot=(0, math.pi / 2, 0), verts=18)]
    o += [rod((-w / 2 - .09, cy + .01, cz), (w / 2 + .09, cy + .01, cz), .017, steel, 12), rod((-w / 2 - .075, cy + .2, .05), (w / 2 + .075, cy + .2, .05), .012, iron, 7)]
    n = 15; Q = [(.24 * math.cos(a), .24 * math.sin(a)) for a in [-2.2 + 1.9 * k / n for k in range(n + 1)]]; qx = w / 2 + .135                 # the quarter-wheel, toothed
    o += [rod((qx, cy + .01 + a[0], cz + a[1]), (qx, cy + .01 + b[0], cz + b[1]), .011, iron, 6) for a, b in zip(Q, Q[1:])] + [box((.018, .016, .016), (qx, cy + .01 + p[0] * 1.06, cz + p[1] * 1.06), iron, .002, rot=(math.atan2(p[1], p[0]), 0, 0)) for p in Q] + [rod((qx, cy + .01, cz), (qx, cy + .01 + q[0], cz + q[1]), .009, iron, 6) for q in (Q[0], Q[n // 2], Q[-1])]
    hx, hy, hz = qx + .07, cy - .17, cz - .24; o += [PM.torus(.115, .0105, (hx, hy, hz), iron, rot=(0, math.pi / 2, 0), seg=30, minor=7), cyl(.02, .1, (hx - .03, hy, hz), steel, rot=(0, math.pi / 2, 0), verts=12), rod((hx, hy - .09, hz + .07), (hx + .075, hy - .09, hz + .07), .011, wood, 9)] + [rod((hx, hy, hz), (hx, hy + .115 * math.cos(a), hz + .115 * math.sin(a)), .007, iron, 6) for a in (.5, 2.07, 3.64, 5.21)]
    o += [rod((hx - .09, hy, hz), (w / 2 + .075, cy - .12, .62), .011, iron, 6)]
    return o

def alone(fn):
    """run one of props_anatomy's sculptors with the rest of the room out of the scene: some of them turn or shift every mesh they find. Returns what it made"""
    col = bpy.context.collection; was = list(col.objects); [col.objects.unlink(o) for o in was]; fn(); new = [o for o in col.objects if o.type == 'MESH']; bpy.context.view_layer.update()
    for o in new: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in [q for q in col.objects if q.type != 'MESH']: bpy.data.objects.remove(o)
    for o in was: col.objects.link(o)
    bpy.context.view_layer.update(); return new

def right_way(o):
    """turn a closed sculpted shape outward if it is inside out"""
    vs = o.data.vertices; vol = 0.
    for p_ in o.data.polygons:
        q = [vs[i].co for i in p_.vertices]
        for a, b in zip(q[1:], q[2:]): vol += q[0].dot(a.cross(b))
    if vol < 0: o.data.flip_normals()
    return o

def frame_bones(at, lean_):
    """the Subject's bones, sculpted (tools/props_anatomy.py), each of the ten sets laid where it belongs on the table: {find: [pieces]}"""
    import props3d as P3; import props_anatomy as A; P3.TX.update(gen_textures()); A.TX = P3.TX; out = {}
    def put(fn, spots, n, s=(1, 1, 1)):
        new = alone(fn); lean_(new, n, 'skull'); got = []
        for k, (x, y, off, ang, mir, flip) in enumerate(spots):
            part = []
            for o in new:
                q = o.copy(); q.data = o.data.copy(); q.name = 'turned-' + o.name; bpy.context.collection.objects.link(q)
                for m_ in list(q.modifiers): q.modifiers.remove(m_)
                M_ = o.matrix_world.copy(); R_ = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))                       # a bone stands along z and faces -y: on the table it lies along y and faces out
                for v in q.data.vertices:
                    p = M_ @ v.co; p = Vector((p.x * s[0] * (-1 if mir else 1), p.y * s[1], p.z * s[2] * (-1 if flip else 1))); p = R_ @ p; c, n_ = math.cos(ang), math.sin(ang); v.co = Vector((p.x * c - p.y * n_ + x, p.x * n_ + p.y * c + y, p.z + off))
                right_way(q)
                q.matrix_world = Matrix.Identity(4); part.append(q)
            on_slab(part, at); got += part
        for o in new: bpy.data.objects.remove(o)
        return got
    b = .1
    out['teeth'] = put(A.skull_b, [(0, 1.63 + b, .128, 0, False, False)], 1500); out['broom'] = put(A.spine, [(0, 1.235 + b, .034, 0, False, False)], 1500, (1.45, 1.1, 2.55)); out['cabinet-key'] = put(A.pelvis, [(0, 1.0 + b, .062, 0, False, False)], 1500, (1.05, 1, 1.05)); out['lantern'] = put(A.ribcage, [(0, 1.315 + b, .09, 0, False, False)], 3400, (1.36, 1.15, 1.42))
    out['spiders'] = put(A.humerus, [(-.215, 1.29 + b, .03, -.07, False, False), (.215, 1.29 + b, .03, .07, True, False)], 420); out['notebook'] = put(A.forearm, [(-.245, .99 + b, .028, -.04, False, False), (.245, .99 + b, .028, .04, True, False)], 400); out['splinter'] = put(A.handbones, [(-.255, .775 + b, .016, 0, False, True), (.255, .775 + b, .016, 0, True, True)], 900)
    out['orange-oil'] = put(A.femur, [(-.092, .735 + b, .034, .05, False, False), (.092, .735 + b, .034, -.05, True, False)], 420); out['spectacles'] = put(A.shin, [(-.085, .315 + b, .034, 0, False, False), (.085, .315 + b, .034, 0, True, False)], 420); out['dime'] = put(A.foot, [(-.09, .055 + b, .05, .1, True, True), (.09, .055 + b, .05, -.1, False, True)], 800, (1, 1, .8))
    return out

def organs(places, r, h, lean_):
    """the eleven that come with the season, sculpted, each small enough for its jar: {organ: [pieces]}"""
    import props3d as P3; import props_anatomy as A; P3.TX.update(gen_textures()); A.TX = P3.TX; out = {}
    for name, (x, y, z, ang) in places.items():
        fn = A.ORGANS['eyeball' if name == 'eyes' else name]; new = alone(fn); P = [o.matrix_world @ v.co for o in new for v in o.data.vertices]
        lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; wide = max(hi.x - lo.x, hi.y - lo.y); k = min(r * 1.62 / wide, h * .72 / (hi.z - lo.z)); k = k * .62 if name == 'eyes' else k; lean_(new, 900 if len(new) < 2 else 520, 'skull'); got = []
        for j in range(2 if name == 'eyes' else 1):
            for o in new:
                q = o.copy(); q.data = o.data.copy(); q.name = 'turned-' + o.name; bpy.context.collection.objects.link(q); [q.modifiers.remove(m_) for m_ in list(q.modifiers)]; M_ = o.matrix_world
                for v in q.data.vertices: p = (M_ @ v.co - c) * k; v.co = p + Vector(((-.02 if j else .018) if name == 'eyes' else 0, .006 * j, (hi.z - lo.z) * k / 2 + .012 + .052 * j))
                right_way(q); q.matrix_world = Matrix.Identity(4); got.append(q)
        for o in new: bpy.data.objects.remove(o)
        place(got, (x, y, z), ang); out[name] = got
    return out

# ------------------------------------------------------------------------------------------------ the electricity
def gauge_png(name, unit, top, n=8):
    im = Image.new('RGB', (420, 420), (232, 222, 196)); d = ImageDraw.Draw(im); f = ImageFont.truetype(SERIF, 34); ink = (30, 22, 18)
    for k in range(n * 5 + 1):
        a = math.radians(215 - 250 * k / (n * 5)); r0 = 168 if k % 5 else 152; d.line([(210 + r0 * math.cos(a), 210 - r0 * math.sin(a)), (210 + 186 * math.cos(a), 210 - 186 * math.sin(a))], fill=ink, width=3 if k % 5 else 6)
        if k % 5 == 0: d.text((210 + 122 * math.cos(a), 210 - 122 * math.sin(a)), str(int(top * k / (n * 5))), font=f, fill=(150, 30, 24) if k >= n * 4 else ink, anchor='mm')
    d.text((210, 268), unit, font=ImageFont.truetype(SERIF_B, 36), fill=ink, anchor='mm'); d.text((210, 318), 'BOSTON', font=ImageFont.truetype(SERIF, 20), fill=ink, anchor='mm'); return PM.put(im, 'gauge-' + name)

def switchboard(cx, FY, slate_m, oak, brass, porc, copper, black, iron, w=1.04, z0=.92, h=1.36):
    """a switchboard of about 1900: a slate panel in an oak frame, two gauges, three knife switches, six porcelain fuses, a pilot lamp, an enamel notice. The great lever at its foot is a loose thing"""
    y = FY - .05; zc = z0 + h / 2; f = lambda a, off, z: (cx + a, y - off, z); o = [box((w - .1, .035, h - .1), (cx, y, zc), slate_m, .004)] + [box((.07, .075, h), (cx + s * (w / 2 - .035), y, zc), oak, .008) for s in (-1, 1)] + [box((w + .02, .08, .07), (cx, y, z), oak, .008) for z in (z0 + .035, z0 + h - .035)]
    for k, (a, unit, top) in enumerate(((-.235, 'AMPERES', 40), (.235, 'VOLTS', 400))):
        z = z0 + h - .25; o += [GL.turn([(.118, 0, 1), (.13, .004), (.13, .03), (.12, .04), (.11, .036, 1)], (0, 0, 0), brass, 40, 2, 'bezel')]; PM.aim_z(o[-1], f(a, .016, z), f(a, 1, z)); o.append(PM.disc_img(gauge_png(unit, unit, top), .114, f(a, .042, z), (math.pi / 2, 0, 0), 'dial' + unit, .5))
        t = math.radians(200 if k == 0 else 120); o += [rod(f(a, .047, z), f(a + .085 * math.cos(t), .047, z + .085 * math.sin(t)), .0022, black, 5), cyl(.009, .01, f(a, .048, z), brass, rot=(math.pi / 2, 0, 0), verts=12)]
    for k, a in enumerate((-.3, -.1, .1)):                                  # knife switches: two copper blades to a handle, standing open
        z = z0 + .68; op = (.9, .25, .9)[k]
        for s in (-.03, .03): o += [box((.018, .03, .03), f(a + s, .032, z), copper, .003), box((.018, .03, .03), f(a + s, .032, z + .15), copper, .003), rod(f(a + s, .045, z), f(a + s, .045 + .17 * math.sin(op), z + .17 * math.cos(op)), .0058, copper, 4)]
        e = Vector(f(a, .045 + .17 * math.sin(op), z + .17 * math.cos(op))); o += [rod(e - Vector((.036, 0, 0)), e + Vector((.036, 0, 0)), .0075, black, 7), rod(e, e + Vector((0, -.055 * math.sin(op), .055 * math.cos(op))), .013, black, 9)]
    for k in range(6): a = -.36 + .09 * k; o.append(GL.turn([(.02, 0, 1), (.025, .004), (.025, .014), (.018, .02), (.018, .05), (.012, .056, 1), (0, .056, 1)], (0, 0, 0), porc, 14, 1, 'fuse')); PM.aim_z(o[-1], f(a, .017, z0 + .5), f(a, 1, z0 + .5))
    for a, b in (((-.36, .53), (-.33, .66)), ((-.18, .53), (-.13, .66)), ((0, .53), (.07, .66)), ((-.27, .47), (-.27, .3)), ((.09, .47), (.16, .3))): o.append(CH.tube(CH.smooth([f(a[0], .02, z0 + a[1]), f(a[0], .03, z0 + (a[1] + b[1]) / 2), f(b[0], .02, z0 + b[1])], 4), [.0042] * 3, copper, 6, 'bus'))
    im = Image.new('RGB', (560, 240), (226, 216, 190)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 551, 231), outline=(140, 26, 20), width=9); d.text((280, 92), 'DANGER', font=ImageFont.truetype(SERIF_B, 92), fill=(140, 26, 20), anchor='mm'); d.text((280, 182), 'AND I DO MEAN IT. P.P.', font=ImageFont.truetype(SERIF, 34), fill=(40, 28, 22), anchor='mm')
    o += [plane_img(PM.put(im, 'danger'), .28, .12, f(.28, .0195, z0 + .52), (math.pi / 2, 0, 0), name='enamel-danger', rough=.2)]; return o

def lever(cx, y, z, iron, wood, brass, copper):
    """the great lever: (the plate it turns on, the arm: loose, pivot at z)"""
    plate = [box((.2, .03, .34), (cx, y, z + .03), iron, .006), box((.045, .06, .05), (cx - .05, y - .035, z), iron, .005), box((.045, .06, .05), (cx + .05, y - .035, z), iron, .005), cyl(.014, .17, (cx, y - .045, z), brass, rot=(0, math.pi / 2, 0), verts=12)] + [box((.03, .05, .05), (cx + s * .05, y - .03, z + .15), copper, .004) for s in (-1, 1)]
    arm = [box((.05, .018, .46), (cx, y - .05, z + .22), iron, .005), cyl(.034, .03, (cx, y - .05, z), iron, rot=(0, math.pi / 2, 0), verts=18), rod((cx - .105, y - .05, z + .46), (cx + .105, y - .05, z + .46), .0205, wood, 14), PM.ico(.024, (cx - .105, y - .05, z + .46), brass, 2), PM.ico(.024, (cx + .105, y - .05, z + .46), brass, 2), box((.13, .012, .03), (cx, y - .046, z + .15), copper, .003)]
    return plate, arm

def coil(at, mah, ebon, brass, silk, glassjar, foil, ang=0.):
    """a great induction coil after Ruhmkorff: a yard of silk-wound secondary between ebonite cheeks, on a mahogany base with its commutator; two brass pillars with their balls an inch and a half apart; three Leyden jars. Long along x; spark gap in the middle"""
    o = [box((1.02, .4, .09), (0, 0, .045), mah, .012), box((.98, .36, .02), (0, 0, .1), mah, .006), cyl(.108, .66, (0, 0, .27), silk, rot=(0, math.pi / 2, 0), verts=36, bevel=0)] + [cyl(.1095, .004, (-.3 + .05 * k, 0, .27), ebon, rot=(0, math.pi / 2, 0), verts=36, bevel=0) for k in range(13)]
    for s in (-1, 1): o += [cyl(.155, .024, (s * .342, 0, .27), ebon, rot=(0, math.pi / 2, 0), verts=40, bevel=.004), cyl(.03, .1, (s * .4, 0, .27), brass, rot=(0, math.pi / 2, 0), verts=18)]
    gap = .038; zb = .54
    for s in (-1, 1):
        o += [GL.turn([(.024, 0, 1), (.027, .006), (.015, .016), (.012, .1), (.011, .2, 1)], (s * .2, 0, .375), ebon, 16, 2, 'pillar'), PM.ico(.022, (s * .2, 0, zb + .04), brass, 2), rod((s * (gap / 2 + .03), 0, zb + .04), (s * .33, 0, zb + .04), .005, brass, 8), PM.ico(.024 if s > 0 else .017, (s * (gap / 2 + .02), 0, zb + .04), brass, 2), PM.ico(.014, (s * .34, 0, zb + .04), ebon, 2)]
        o.append(CH.tube(CH.smooth([(s * .2, .02, zb + .03), (s * .27, .07, .46), (s * .342, .05, .43)], 5), [.0035] * 3, brass, 6, 'lead'))
    o += [cyl(.03, .05, (-.42, -.1, .135), brass, verts=18), rod((-.42, -.145, .15), (-.42, -.055, .15), .009, ebon, 8)] + [GL.turn([(.011, 0, 1), (.013, .004), (.009, .012), (.009, .022), (.013, .026), (.013, .034), (0, .038, 1)], (.3 + .07 * k, -.13, .11), brass, 12, 1, 'terminal') for k in range(3)]
    return place(o, at, ang), Vector(at) + Matrix.Rotation(ang, 3, 'Z') @ Vector((0, 0, zb + .04)), gap

def leyden(loc, glassjar, foil, brass, wood, h=.28, r=.058):
    return [GL.turn([(r, 0, 1), (r, h * .97), (r * .97, h, 1)], loc, glassjar, 20, 1, 'leyden'), GL.turn([(r * 1.012, .002, 1), (r * 1.012, h * .66, 1)], loc, foil, 20, 1, 'foil'), cyl(r * 1.02, .016, (loc[0], loc[1], loc[2] + h + .004), wood, verts=20), rod((loc[0], loc[1], loc[2] + h), (loc[0], loc[1], loc[2] + h + .09), .004, brass, 7), PM.ico(.014, (loc[0], loc[1], loc[2] + h + .1), brass, 2)]

def op_lamp(x, y, z0, z, enamel, white_in, bulb, brass, flex, iron, porc):
    """the operating lamp: a wide enamelled reflector on a cord that runs over two pulleys to a counterweight, so it can be drawn down over the table"""
    o = [GL.turn([(.285, 0, 1), (.28, .012), (.2, .085), (.09, .15), (.045, .185), (.045, .23, 1)], (x, y, z), enamel, 44, 3, 'reflector'), GL.turn([(.281, .002, 1), (.276, .012), (.196, .081), (.086, .145), (.04, .18, 1)], (x, y, z), white_in, 44, 3, 'reflector-in')]; bpy.context.view_layer.update(); o[1].data.flip_normals()
    b = GL.turn([(0, 0, 1), (.02, .004), (.042, .03), (.044, .055), (.03, .09), (.018, .11, 1)], (x, y, z + .03), bulb, 24, 3, 'bulb'); b.visible_shadow = False; o += [b, GL.turn([(.045, .225, 1), (.05, .23), (.05, .26), (.02, .285), (.008, .29, 1)], (x, y, z), brass, 20, 2, 'cap'), PM.torus(.018, .004, (x, y, z + .305), brass, rot=(math.pi / 2, 0, 0), seg=18, minor=6)]
    o += [CH.tube([(x, y, z + .31), (x, y, z0 - .06)], [.004, .004], flex, 7, 'cord'), cyl(.035, .018, (x + .035, y, z0 - .06), porc, rot=(math.pi / 2, 0, 0), verts=20), cyl(.035, .018, (x + .5, y, z0 - .06), porc, rot=(math.pi / 2, 0, 0), verts=20), rod((x + .035, y, z0 - .025), (x + .5, y, z0 - .025), .004, flex, 7), box((.03, .04, .06), (x + .035, y, z0 - .03), iron, .004), box((.03, .04, .06), (x + .5, y, z0 - .03), iron, .004),
          CH.tube([(x + .535, y, z0 - .06), (x + .535, y, z0 - .5)], [.004, .004], flex, 7, 'cord'), GL.turn([(0, 0, 1), (.026, .004), (.03, .03), (.026, .1), (.01, .125), (.005, .13, 1)], (x + .535, y, z0 - .63), porc, 18, 2, 'weight')]; return o

# ------------------------------------------------------------------------------------------------ the alembic, and the bench
def alembic(at, brick, soot, copper, iron, embers, glass_, liq, wood, cork_):
    """a copper alembic bedded in a little brick furnace, its beak running down to a glass receiver on a stool. Faces -x"""
    o = [box((.62, .66, .56), (0, 0, .28), brick, .01), box((.66, .7, .05), (0, 0, .585), mat('hearthstone', (.2, .19, .175), rough=.85, tex=gen_textures()['plaster'], scale=2, amt=.5), .01)]
    o += [box((.02, .3, .24), (-.302, 0, .24), iron, .006), box((.012, .2, .14), (-.314, 0, .235), soot, 0)]; g = box((.004, .18, .12), (-.3215, 0, .23), embers, 0); g.visible_shadow = False; o += [g] + [rod((-.328, -.075 + .0375 * k, .165), (-.328, -.075 + .0375 * k, .305), .0055, iron, 6) for k in range(5)] + [box((.03, .24, .02), (-.325, 0, .155), iron, .004), box((.03, .24, .02), (-.325, 0, .315), iron, .004), box((.1, .26, .014), (-.36, 0, .14), iron, .003)]
    o += [GL.turn([(.17, .0, 1), (.235, .04), (.255, .12), (.235, .2), (.16, .262), (.1, .285, 1), (.1, .32, 1), (.108, .325), (.108, .34, 1)], (0, 0, .6), copper, 44, 3, 'pot'), GL.turn([(.102, .0, 1), (.108, .01), (.1, .03), (.135, .07), (.175, .13), (.17, .2), (.12, .255), (.05, .28), (0, .284, 1)], (0, 0, .93), copper, 44, 3, 'head')] + [PM.ico(.0085, (.238 * math.cos(a), .238 * math.sin(a), .785), copper, 1) for a in [k * math.pi / 9 for k in range(18)]]
    b = CH.smooth([(-.1, .06, 1.13), (-.2, .13, 1.16), (-.3, .2, 1.1), (-.42, .29, .9), (-.5, .35, .72)], 7); o.append(CH.tube(b, [.052, .04, .026, .018, .0125], copper, 16, 'beak'))
    e = b[-1]; f = [(.03, 0, 1), (.075, .012), (.088, .055), (.075, .1), (.034, .135), (.021, .16), (.021, .22, 1), (.025, .223, 1)]; zf = .48; o += [GL.turn(f, (e.x, e.y, zf), glass_, 26, 3, 'receiver'), GL.drink(f[:5], .05, (e.x, e.y, zf), liq, segs=22), GL.turn([(.013, .2, 1), (.021, .205), (.0235, .23, 1), (.0125, .23, 1)], (e.x, e.y, zf), cork_, 14, 1, 'bung')]
    o += [cyl(.13, .025, (e.x, e.y, zf - .0125), wood, verts=24)] + [rod((e.x + .09 * math.cos(a), e.y + .09 * math.sin(a), zf - .02), (e.x + .13 * math.cos(a), e.y + .13 * math.sin(a), 0), .013, wood, 8) for a in (.4, 2.5, 4.6)]
    o += [GL.turn([(0, 0, 1), (.03, .0, 1), (.012, .02), (.016, .03), (0, .036, 1)], (0, 0, 1.212), copper, 16, 2, 'finial')]; return place(o, at)

def balance(loc, brass, ebon, ang=0.):
    """a chemist's balance: a pillar, a beam, two pans on three threads, a drawer of weights under it"""
    o = [box((.36, .15, .04), (0, 0, .02), ebon, .006), GL.turn([(.03, 0, 1), (.034, .006), (.014, .02), (.009, .1), (.011, .2), (.008, .27, 1)], (0, 0, .04), brass, 18, 3, 'pillar'), CH.tube(CH.smooth([(-.15, 0, .302), (-.07, 0, .318), (0, 0, .324), (.07, 0, .316), (.15, 0, .296)], 5), [.0028, .0055, .0028], brass, 7, 'beam'), rod((0, -.006, .322), (-.006, -.006, .2), .0015, brass, 5), PM.ico(.007, (0, 0, .336), brass, 1)]
    for s, z in ((-1, .302), (1, .296)):
        zp = z - .17; o += [GL.turn([(0, 0, 1), (.03, .002), (.05, .012, 1), (.048, .0135, 1), (.028, .0045), (0, .003, 1)], (s * .15, 0, zp), brass, 24, 2, 'pan')] + [rod((s * .15, 0, z), (s * .15 + .047 * math.cos(a), .047 * math.sin(a), zp + .012), .0008, brass, 3) for a in (.5, 2.6, 4.7)]
    o += [cyl(.008 - .0012 * k, .018 - .003 * k, (.06 + .024 * k, -.05, .049 - .0015 * k), brass, verts=10, bevel=0) for k in range(4)]; return place(o, loc, ang)

def ether_mask(loc, steel, gauze, ang=0.):
    """the wire mask of 1890, gauze over its ribs, a hinged rim to hold it; lying face up"""
    o = [PC._grid('gauze', 18, 12, lambda u, v: Vector(((u - .5) * .15 * math.cos((v - .5) * 1.5), (v - .5) * .11, .052 * max(0, (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)) ** .5 + .006)), gauze, uv=lambda u, v: (u * 3, v * 3), out=(0, 0, 1), thick=.0012), PM.torus(.066, .0026, (0, 0, .005), steel, seg=34, minor=6, scale=(1.13, .86, 1))]
    for k in range(5): x = -.05 + .025 * k; o.append(CH.tube(CH.smooth([(x, -.052 * (1 - (x / .09) ** 2), .008), (x, -.02, .05 * (1 - (x / .09) ** 2) + .009), (x, .02, .05 * (1 - (x / .09) ** 2) + .009), (x, .052 * (1 - (x / .09) ** 2), .008)], 4), [.0014] * 3, steel, 5, 'rib'))
    o += [rod((.07, 0, .005), (.16, .01, .012), .0032, steel, 6), PM.torus(.011, .0024, (.17, .011, .012), steel, seg=14, minor=5)]; return place(o, loc, ang)

def mortar(loc, stone, wood, powder):
    return [GL.turn([(.045, 0, 1), (.06, .004), (.055, .014), (.065, .04), (.085, .095), (.088, .104, 1), (.078, .106, 1), (.05, .045), (.0, .03, 1)], loc, stone, 28, 2, 'mortar'), cyl(.05, .006, (loc[0], loc[1], loc[2] + .046), powder, verts=20, bevel=0), rod((loc[0] + .012, loc[1], loc[2] + .05), (loc[0] + .075, loc[1] + .03, loc[2] + .2), .0125, stone, 12, .009), PM.ico(.016, (loc[0] + .012, loc[1], loc[2] + .056), stone, 2), rod((loc[0] + .068, loc[1] + .027, loc[2] + .184), (loc[0] + .092, loc[1] + .038, loc[2] + .24), .014, wood, 12)]

def instruments(LX, yc, zc, board, steel, ebon, brass, leather, wood):
    """the rack on the wall: an amputation saw, a trephine, bone forceps, two knives, a mallet, a tourniquet, each on its pegs. Faces +x"""
    X = LX + .03; o = [box((.028, 2.0, .6), (LX + .014, yc, zc), board, .005)] + [box((.034, 2.04, .03), (LX + .017, yc, zc + s * .3), board, .005) for s in (-1, 1)]; at = lambda y, z, off=.02: (X + off, yc + y, zc + z)
    bl = lambda P, t=.0022, m=steel: H.extrude([(p[0], p[1]) for p in P], t, m, at(0, 0), 'yz', 'blade', .0008)
    # the saw: a bow back, a toothed blade, a pistol handle
    o += [bl([(-.9, .1), (-.52, .1), (-.52, .145), (-.9, .145)]), box((.008, .4, .012), at(-.71, .15), steel, .002)] + [bl([(-.9 + .0127 * k, .101), (-.9 + .0127 * (k + 1), .101), (-.9 + .0127 * (k + .5), .092)], .002) for k in range(30)] + [H.extrude([(-.52, .165), (-.5, .175), (-.46, .172), (-.43, .14), (-.425, .07), (-.45, .035), (-.48, .04), (-.47, .08), (-.49, .1), (-.52, .09)], .022, ebon, at(0, 0), 'yz', 'grip', .005)]
    # two knives, a catlin and a scalpel's big brother
    for k, (y, L) in enumerate(((-.78, .3), (-.66, .24))): z = -.05 - .075 * k; o += [bl([(y - .12, z - .008), (y - .12 + L * .85, z - .009), (y - .12 + L, z + .004), (y - .12 + L * .8, z + .011), (y - .12, z + .009)], .002), rod(at(y - .25, z), at(y - .12, z), .0105, ebon, 8), cyl(.0115, .012, at(y - .122, z), brass, rot=(math.pi / 2, 0, 0), verts=10)]
    # the trephine: a toothed crown on a shaft, a cross handle
    o += [GL.turn([(.02, 0, 1), (.0205, .03), (.008, .038), (.006, .13, 1)], (0, 0, 0), steel, 20, 1, 'crown')]; PM.aim_z(o[-1], at(-.26, -.16, .03), at(-.26, 1, .03)); o += [rod(at(-.33, -.02, .03), at(-.19, -.02, .03), .0125, ebon, 10)] + [box((.004, .005, .007), at(-.26 + .0195 * math.cos(a), -.163, .03 + .0195 * math.sin(a)), steel, 0) for a in [k * .698 for k in range(9)]]
    # bone forceps
    for s in (-1, 1): o += [CH.tube(CH.smooth([at(-.06 + s * .004, .16), at(-.06 - s * .012, .1), at(-.06 - s * .03, 0), at(-.06 - s * .036, -.1), at(-.06 - s * .014, -.17)], 5), [.0065, .007, .0055, .005], steel, 7, 'forceps'), bl([(-.06 + s * .003, .155), (-.06 + s * .018, .165), (-.06 + s * .012, .21), (-.06 + s * .001, .222)], .008)]
    o.append(cyl(.0095, .018, at(-.06, .105), steel, rot=(0, math.pi / 2, 0), verts=12))
    # a mallet, a bone chisel, a probe, a pair of scissors
    o += [cyl(.032, .1, at(.14, .13, .025), wood, rot=(math.pi / 2, 0, 0), verts=18), rod(at(.14, .1, .025), at(.14, -.17, .025), .0115, wood, 9, .014), bl([(.262, .19), (.298, .19), (.29, .02), (.27, .02)], .005), rod(at(.28, .02), at(.28, -.12), .0125, ebon, 8), rod(at(.37, .2), at(.37, -.16), .0022, steel, 6), PM.torus(.011, .0022, at(.37, -.172), steel, rot=(0, math.pi / 2, 0), seg=14, minor=5)]
    for s in (-1, 1): o += [bl([(.47 + s * .002, .2), (.47 + s * .011, .05), (.47 - s * .006, .04), (.47 - s * .004, .1)], .003), rod(at(.47 - s * .002, .05), at(.47 - s * .03, -.07), .0035, steel, 6), PM.torus(.019, .003, at(.47 - s * .034, -.09), steel, rot=(0, math.pi / 2, 0), seg=18, minor=5)]
    # the tourniquet: a screw in a brass frame on a strap
    o += [box((.02, .085, .014), at(.72, .02), brass, .003), box((.02, .085, .014), at(.72, .1), brass, .003), rod(at(.72, .0), at(.72, .17), .006, brass, 9), rod(at(.685, .17), at(.755, .17), .006, brass, 8)] + [PC._grid('band', 3, 26, lambda u, v: Vector(at(.72 + .085 * math.cos(-1.1 + v * 4.35 - 1.57 + 3.14), -.1 + .115 * math.sin(-1.1 + v * 4.35 - 1.57 + 3.14), .004 + .032 * u)), leather, thick=.003, out=(0, -1, 0))]
    o += [rod(at(y, z, -.02), at(y, z, .03), .0035, brass, 6) for y, z in ((-.85, .155), (-.56, .155), (-.28, -.01), (-.24, -.01), (-.06, .07), (.11, .09), (.17, .09), (.28, .195), (.37, .205), (.47, .0), (.69, .11), (.75, .11))]; return o

def tool_roll(loc, leather, lining, steel, ebon, ang=0.):
    """a roll of small instruments, open on the bench: eight in their loops"""
    o = [PC._grid('roll', 20, 8, lambda u, v: Vector(((u - .5) * .46, (v - .5) * .25, .006 + .003 * math.sin(u * 19) + (.03 * max(0, u - .88) / .12) ** 1)), leather, thick=.005, out=(0, 0, 1)), cyl(.024, .25, (.245, 0, .03), leather, rot=(math.pi / 2, 0, 0), verts=18), box((.4, .03, .003), (-.02, -.01, .0135), lining, 0), box((.4, .03, .003), (-.02, .05, .0135), lining, 0)]
    for k in range(8):
        x = -.19 + .048 * k; l = .17 - .012 * (k % 3); o += [rod((x, -.09, .0165), (x, -.09 + l * .55, .0165), .0042, ebon if k % 2 else steel, 6), H.extrude([(-.004, 0), (.004, 0), (.005, l * .3), (.001, l * .45), (-.003, l * .4)], .0014, steel, (x, -.09 + l * .55, .0165), 'xy', 'lancet', 0)]
    return place(o, loc, ang)

# ------------------------------------------------------------------------------------------------ the lab kit, the door, the stair
def hanging(name, x, y0, w, z0, z1, m, flare=1.25, deep=.05, waves=3, seed=0, thick=.006, neck=.45):
    """a flat piece of cloth or leather hung on the left-hand wall: gathered at the top, hanging in soft folds. Faces +x"""
    rn = random.Random(seed); ph = rn.uniform(0, 6)
    def fn(u, v): t = v; hw = w / 2 * (neck + (1 - neck) * min(1, t * 3.2) ** .7) * (1 + (flare - 1) * t); a = u * 2 - 1; return Vector((x + .018 + deep * (.35 + .65 * t) * (.55 + .45 * math.cos(a * math.pi * waves + ph + t)) * (1 - .5 * a * a), y0 + a * hw, z1 - (z1 - z0) * t - .03 * a * a * (1 - t)))
    return PC._grid(name, 40, 26, fn, m, uv=lambda u, v: (u * w / .5, v * (z1 - z0) / .5), thick=thick, out=(1, 0, 0))

def kit(LX, y0, rail, brass, holland, leather, rubber, glass_, steel, wood):
    """on pegs along the left-hand wall: a holland coat with its sleeves, a leather apron, two face shields, goggles, gauntlets; the waders stand underneath"""
    o = [box((.03, 1.5, .1), (LX + .015, y0 + .75, 1.86), rail, .006)] + [GL.turn([(.012, 0, 1), (.008, .012), (.007, .05), (.014, .066), (.011, .076), (0, .079, 1)], (0, 0, 0), brass, 12, 2, 'peg') for _ in range(6)]
    P = [y0 + .14 + .245 * k for k in range(6)]; [PM.aim_z(q, (LX + .03, y, 1.87), (LX + 1, y, 1.98)) for q, y in zip(o[1:], P)]; X = LX + .045
    c = P[0] + .09; o += [hanging('coatbody', X, c, .46, .62, 1.84, holland, 1.25, .1, 2.5, 3, .006, .5), hanging('coatfront', X + .03, c + .07, .24, .64, 1.8, holland, 1.3, .1, 1.5, 7, .006, .5)]
    for s in (-1, 1): S = CH.smooth([(X + .06, c + s * .15, 1.74), (X + .09, c + s * .215, 1.55), (X + .1, c + s * .235, 1.3), (X + .085, c + s * .225, 1.08)], 6); o.append(CH.tube(S, [.055, .062, .055, .06], holland, 14, 'sleeve'))
    o += [PC._grid('collar', 18, 3, lambda u, v: Vector((X + .05 + .045 * math.sin(u * math.pi), c + (u - .5) * .2, 1.8 + .045 * v - .05 * math.sin(u * math.pi))), holland, thick=.005, out=(1, 0, .4))] + [PM.ico(.0095, (X + .135 - .01 * k, c + .0, 1.56 - .17 * k), mat('hornbutton', (.1, .06, .035), rough=.3), 1, (.45, 1, 1)) for k in range(4)]
    a = P[2] + .03; o += [hanging('apron', X, a, .4, .78, 1.72, leather, 1.18, .035, 1.5, 9, .007, .55), CH.tube(CH.smooth([(X + .02, a - .1, 1.7), (X + .02, a - .02, 1.87), (X + .02, a + .02, 1.87), (X + .02, a + .1, 1.7)], 5), [.005] * 3, leather, 6, 'bib'), box((.012, .2, .16), (X + .062, a, 1.16), leather, .004)]
    for k, y in enumerate((P[3] + .02, P[3] + .1)): o += [PC._grid('visor', 14, 6, lambda u, v, y=y, k=k: Vector((X + .05 + .045 * k + .05 * math.sin(u * math.pi), y + (u - .5) * .23, 1.8 - .24 * v)), glass_, thick=.002, out=(1, 0, 0)), PC._grid('brow', 14, 3, lambda u, v, y=y, k=k: Vector((X + .053 + .045 * k + .05 * math.sin(u * math.pi), y + (u - .5) * .235, 1.845 - .05 * v)), leather, thick=.005, out=(1, 0, 0))]
    g = P[4] + .04
    for s in (-1, 1): o += [GL.turn([(.032, 0, 1), (.036, .004), (.035, .022), (.029, .028, 1)], (0, 0, 0), brass, 20, 1, 'goggle')]; PM.aim_z(o[-1], (X + .04, g + s * .04, 1.77), (X + 1, g + s * .04, 1.8)); d = cyl(.028, .003, (X + .064, g + s * .04, 1.7705), glass_, rot=(0, math.pi / 2, 0), verts=18, bevel=0); o.append(d)
    o += [CH.tube(CH.smooth([(X + .045, g - .07, 1.775), (X + .01, g - .05, 1.86), (X + .01, g + .05, 1.86), (X + .045, g + .07, 1.775)], 5), [.006] * 3, leather, 6, 'strap'), rod((X + .05, g - .012, 1.775), (X + .05, g + .012, 1.775), .004, brass, 6)]
    h = P[5] + .02
    for s in (-1, 1):                                                       # gauntlets, clipped up by their cuffs
        y = h + s * .065; o.append(GL.turn([(.018, 0, 1), (.034, .02), (.041, .07), (.036, .13), (.034, .17), (.05, .32), (.056, .38, 1)], (0, 0, 0), leather, 16, 3, 'gauntlet')); o[-1].scale = (.62, 1, 1); o[-1].location = (X + .05, y, 1.42); o[-1].rotation_euler = (s * .05, 0, 0); o.append(rod((X + .045, y - .028, 1.53), (X + .052, y - .052, 1.45), .0125, leather, 9, .01))
    w = P[4]
    for s in (-1, 1):                                                       # the waders
        y = w + s * .1; q = CH.smooth([(LX + .22, y, .05), (LX + .2, y, .1), (LX + .17, y, .2), (LX + .15, y, .5), (LX + .13, y + s * .01, .98)], 6); o += [CH.tube(q, [.05, .062, .06, .072, .088], rubber, 16, 'wader'), PM.torus(.088, .006, (LX + .13, y + s * .01, .98), rubber, seg=22, minor=6), PC._grid('boot', 12, 10, lambda u, v, y=y: Vector((LX + .15 + .24 * u, y + .056 * (1 - .25 * u) * math.cos(v * math.pi), .012 + .1 * (1 - .45 * u) * math.sin(v * math.pi) * (1 - .6 * max(0, u - .8) * 5 * .6))), rubber, out=(0, 0, 1)), box((.27, .1, .018), (LX + .265, y, .009), rubber, .006)]
    return o

def arch_door(at, w, h, oak, iron, stone, brass, rust):
    """the door to the tunnels, in the back wall: planks under a round head in a ring of dressed stone; strap hinges; a chain from staple to staple with a padlock on it. Faces +y"""
    x, y, z = at; r = w / 2; zs = h - r; o = []; n = 5
    for k in range(n):
        a0, a1 = -r + w * k / n + .003, -r + w * (k + 1) / n - .003; top = lambda a: zs + math.sqrt(max(0, r * r - a * a)) - .004; m = [(a0, .012)] + [(a1, .012), (a1, top(a1))] + [(a1 + (a0 - a1) * t, top(a1 + (a0 - a1) * t)) for t in (.25, .5, .75)] + [(a0, top(a0))]; o.append(H.extrude([(p[0], p[1]) for p in m], .045, oak, (x, y - .03, 0), 'xz', 'plank', .004))
    for zz in (.42, zs - .02): o += [box((w * .84, .012, .05), (x + w * .05, y - .002, zz), iron, .003), PM.torus(.022, .008, (x - w * .4, y + .002, zz), iron, seg=16, minor=6)] + [PM.ico(.011, (x - w * .28 + w * .2 * k, y + .006, zz), iron, 1, (1, .5, 1)) for k in range(4)]
    m_ = 13; R0, R1 = r + .012, r + .2; J = [math.pi * k / m_ for k in range(m_ + 1)]
    for a, b in zip(J, J[1:]): g = .012; o.append(H.extrude([(R0 * math.cos(a + g), R0 * math.sin(a + g)), (R1 * math.cos(a + g * .7), R1 * math.sin(a + g * .7)), (R1 * math.cos((a + b) / 2), R1 * math.sin((a + b) / 2)), (R1 * math.cos(b - g * .7), R1 * math.sin(b - g * .7)), (R0 * math.cos(b - g), R0 * math.sin(b - g)), (R0 * math.cos((a + b) / 2), R0 * math.sin((a + b) / 2))], .16, stone, (x, y - .02, zs), 'xz', 'voussoir', .006))
    zz = 0; k = 0
    while zz < zs - .05: hh = min(.3 if k % 2 else .24, zs - zz); [o.append(box(((.26 if (k + (s > 0)) % 2 else .17), .16, hh - .008), (x + s * (r + .012 + (.26 if (k + (s > 0)) % 2 else .17) / 2), y - .02, zz + hh / 2), stone, .006)) for s in (-1, 1)]; zz += hh; k += 1
    o.append(box((w + .1, .2, .03), (x, y + .01, .012), stone, .006)); before = set(bpy.data.objects); yc = y + .05
    for s in (-1, 1): PM.torus(.034, .009, (x + s * (r - .06), y + .03, 1.32), iron, rot=(0, math.pi / 2, 0), seg=18, minor=7)
    PB.chain(rust, [(x - r + .06, yc, 1.3), (x - .2, yc + .012, 1.02), (x, yc + .02, .93), (x + .2, yc + .012, 1.02), (x + r - .06, yc, 1.3)], R=.03, r=.0072)
    ch = [q for q in bpy.data.objects if q not in before and q.type == 'MESH']; o += ch; o += [box((.085, .034, .1), (x, yc + .03, .84), brass, .01), CH.tube(CH.smooth([(x - .028, yc + .03, .88), (x - .028, yc + .03, .925), (x, yc + .03, .95), (x + .028, yc + .03, .925), (x + .028, yc + .03, .88)], 5), [.0065] * 3, iron, 8, 'shackle'), cyl(.009, .004, (x, yc + .048, .84), iron, rot=(math.pi / 2, 0, 0), verts=12)]
    return o

def stair(x0, x1, y0, y1, h, oak, tread, iron, n=14):
    """an open plank stair along the back wall: two strings, treads worn hollow, a handrail on iron stanchions"""
    o = []; dx = (x1 - x0) / n; rise = h / n; a = math.atan2(h, x1 - x0); L = math.hypot(h, x1 - x0)
    for y in (y0 + .03, y1 - .03): o.append(box((L + .1, .045, .26), ((x0 + x1) / 2 + .02, y, h / 2 - .04), oak, .006, rot=(0, -a, 0)))
    for k in range(n - 1): z = rise * (k + 1); x = x0 + dx * (k + .5); o.append(PC._grid('tread', 2, 12, lambda u, v, x=x, z=z: Vector((x + (u - .5) * (dx + .05), y0 + .05 + v * (y1 - y0 - .1), z - .010 * math.exp(-((v - .5) / .22) ** 2) * (1 if u < .6 else .4))), tread, uv=lambda u, v: (v * .8, u * .3), thick=.036, out=(0, 0, 1)))
    for k in range(0, n + 1, 3): x = x0 + dx * k; o.append(rod((x, y1 - .03, rise * k + .02), (x, y1 - .03, rise * k + .92), .0125, iron, 8))
    o.append(rod((x0 - .1, y1 - .03, .86), (x1 + .02, y1 - .03, h + .92 - .05), .026, oak, 12)); return o

def floor_ring(at, ang, n, iron, rust, seed):
    """an iron ring let into a flagstone, a chain, an open shackle on the end of it"""
    x, y = at; before = set(bpy.data.objects); cyl(.12, .02, (x, y, .01), iron, verts=6, bevel=.004); PM.torus(.036, .013, (x, y, .042), iron, rot=(math.pi / 2, 0, ang), seg=20, minor=8); PB.ring(iron, (x + .1 * math.cos(ang), y + .1 * math.sin(ang), .02), R=.09, r=.013, rot=(0, math.radians(7), ang)); rr = random.Random(seed); pts = [(x + .2 * math.cos(ang), y + .2 * math.sin(ang), .014)]; a = ang
    for k in range(n): a += rr.uniform(-.5, .5); pts.append((pts[-1][0] + .13 * math.cos(a), pts[-1][1] + .13 * math.sin(a), .014))
    PB.chain(rust, pts, R=.032, r=.0085); PB.shackle_open(iron, (pts[-1][0] + .1 * math.cos(a), pts[-1][1] + .1 * math.sin(a), .055), (0, 0, a), R=.052, band=.034, open_ang=58); bpy.context.view_layer.update()
    for o in [q for q in bpy.data.objects if q not in before]:                 # the shackle hangs on a turned empty: let go of it, or the whole room is joined to that empty's turn
        if o.parent: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
