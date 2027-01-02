"""Petunia's doctor's office (1 Jan 2027): made for tools/waiting_bake.py and tools/surgery_bake.py. Marie, 29 Dec: "Perhaps Dusty and unused because she's a bad doctor but just the same."

    receptionist()   the automaton: a doll of about 1880, half life size, china head and hands, clockwork showing where her back opens; a pen in her hand
    wax_lady()       an anatomical wax of the Florentine kind, in her glass case: the front of the trunk is lifted away and everything is in its place. The body is MakeHuman's stock CC0 one
    Lengths in metres.
"""
import os, math, random
import numpy as np
from roombake import *                     # noqa
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_hearth as H
import props_cosy as PC
import papers as PA
from PIL import Image, ImageDraw, ImageFilter
rod, place, ico = PM.rod, PM.place, PM.ico; PI = math.pi
CREAM, SAGE, DUST, RUST, INKY = '#c9bd9c', '#6d7a62', '#a89c80', '#8a4a32', '#2c2a2a'

def _save(s, name, age=.07):
    a = s.array(); g = np.random.default_rng(len(name)); a = a * (1 + g.normal(0, age, a.shape[:2])[..., None] * .6); p = os.path.join(TEX, 'doc-%s.png' % name); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p); return p

def paper():
    """a sanitary paper of about 1905, printed in sage on cream to look like tiles, each with a small medicinal flower; faded"""
    s = PA.Sheet('#b5ab8b', 1, 1)
    for i in range(4):
        for j in range(4):
            x, y = (i + .5) / 4, (j + .5) / 4
            s.put(lambda c: (c.rectangle(-.121, -.121, .242, .242), PA.line(c, '#93906f', .004)), x, y)
            s.put(lambda c, k=(i + j) % 2: ((PA.flower(c, 0, .02, .05, 6, '#8a8f6e', '#a5743f'), [PA.leaf(c, 0, -.03, .07, .024, sg * 1.0, '#7d8665', None, .2) for sg in (-1, 1)]) if k else (PA.star(c, 0, 0, .03, 4, '#9a9776', .35))), x, y)
    return _save(s, 'paper')

def lino(w=1.0):
    """linoleum, black and buff squares worn through to the brown along the middle"""
    n = 1024; g = np.random.default_rng(4); im = Image.new('RGB', (n, n), (120, 104, 76)); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4): c = (54, 50, 46) if (i + j) % 2 else (134, 118, 88); d.rectangle((i * 256, j * 256, i * 256 + 255, j * 256 + 255), fill=c)
    a = np.asarray(im).astype(float); m = Image.fromarray((g.random((64, 64)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)); k = np.clip((np.asarray(m).astype(float) - 138) / 60, 0, .6)[..., None]; a = a * (1 - k) + np.array([98, 76, 52]) * k; a *= 1 + g.normal(0, .05, a.shape[:2])[..., None]; return PM.put(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'doclino')

def sheet_over(loc, ang, w, d, h, m, back=None, seed=1):
    """a dust sheet thrown over a chair or a table: the top follows what is under it, the sides hang in folds to the floor"""
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(4)]; bh = back or h
    def f(u, v):
        x, y = (u * 2 - 1) * (w / 2 + .34), (v * 2 - 1) * (d / 2 + .34); ex, ey = max(0, abs(x) - w / 2), max(0, abs(y) - d / 2); e = math.hypot(ex, ey); top = h + (bh - h) * (1 / (1 + math.exp(-(y - d * .22) * 26))); a = math.atan2(y, x); ruck = .012 * math.sin(x * 17 + ph[0]) * math.sin(y * 13 + ph[1]); z = top + ruck
        if e > 0: t = min(1, e / .34); fold = .035 * math.sin(a * 11 + ph[2]) * t; k = (.045 + .035 * t + fold); nx, ny = (ex * (1 if x > 0 else -1)) / e, (ey * (1 if y > 0 else -1)) / e; x = math.copysign(min(abs(x), w / 2), x) + nx * k; y = math.copysign(min(abs(y), d / 2), y) + ny * k; z = top - (top - .02) * t ** .8
        return Vector((x, y, max(.008, z)))
    return place([PC._grid('dustsheet', 46, 46, f, m, thick=.005, out=(0, 0, 1))], loc, ang)

def waiting_chair(loc, ang, wood, seat):
    """a bentwood chair, as every waiting room had: a round seat, a double hoop back"""
    o = [GL.turn([(.0, .445, 1), (.2, .445, 1), (.205, .455), (.2, .468, 1), (0, .465, 1)], (0, 0, 0), wood, 30, 2, 'seat'), GL.turn([(.165, .466, 1), (.16, .472), (0, .47, 1)], (0, 0, 0), seat, 28, 1, 'cane'), PM.torus(.165, .008, (0, 0, .27), wood, seg=30, minor=7)]
    for r_, z1, k in ((.19, .95, .0135), (.11, .86, .01)): o.append(CH.tube(CH.smooth([(-r_, -.13, .45), (-r_ * 1.02, -.2, .7), (-r_ * .7, -.235, z1 - .04), (0, -.245, z1), (r_ * .7, -.235, z1 - .04), (r_ * 1.02, -.2, .7), (r_, -.13, .45)], 6), [k] * 3, wood, 9, 'hoop'))
    for a in (.7, 2.44, 3.84, 5.58): o.append(CH.tube([(.16 * math.cos(a), .16 * math.sin(a), .445), (.18 * math.cos(a), .18 * math.sin(a), .22), (.215 * math.cos(a), .215 * math.sin(a), 0)], [.015, .0135, .012], wood, 9, 'leg'))
    return place(o, loc, ang)

# ------------------------------------------------------------------------------------------------ the receptionist
def receptionist(skin_, hair, dress, lace, brass, steel, ink, boot):
    """seated, facing -y, her seat at z = 0; about 1.0 high from there. Head and hands are glazed china; her back is open on the clockwork"""
    o = []; lip = mat('dolllip', (.45, .06, .06), rough=.2, coat=.8); eye = mat('dolleye', (.05, .12, .2), rough=.05, coat=1.); white = mat('dollwhite', (.75, .73, .68), rough=.1, coat=1.); brow = mat('dollbrow', (.1, .05, .03), rough=.5)
    o.append(PC._grid('bodice', 40, 18, lambda u, v: (lambda a, w, d: Vector((w * math.cos(a), d * math.sin(a) + .015 * v, .02 + .44 * v)))(u * 1.62 * PI - 1.31 * PI + 0, .115 + .05 * abs(v - .32) ** .8 + -.11 * max(0, v - .86), .09 + .045 * abs(v - .3)), dress, thick=.006, out=(0, 0, 0)))
    o += [GL.turn([(.05, .44, 1), (.046, .5), (.04, .535), (.043, .56, 1)], (0, .01, 0), skin_, 20, 3, 'dollneck'), PM.torus(.056, .014, (0, .01, .485), lace, seg=26, minor=7), GL.turn([(.15, .41, 1), (.11, .45), (.052, .475, 1)], (0, .01, 0), dress, 30, 2, 'yoke')]; o[-1].scale = (1.05, .68, 1)
    c = Vector((0, -.008, .665)); hd = ico(.098, tuple(c), skin_, 4, (.86, .98, 1.12)); me = hd.data
    for v in me.vertices:                                                   # a doll's face: full cheeks, a small chin, a button of a nose, the eye hollows
        p = v.co
        n_ = p.normalized()
        if n_.y < 0: p.y -= .012 * math.exp(-((n_.x / .13) ** 2 + ((n_.z + .1) / .15) ** 2)) ; p.y += .009 * sum(math.exp(-(((n_.x - s * .36) / .17) ** 2 + ((n_.z - .1) / .12) ** 2)) for s in (-1, 1)); p.y -= .006 * sum(math.exp(-(((n_.x - s * .42) / .25) ** 2 + ((n_.z + .34) / .22) ** 2)) for s in (-1, 1)); p.y -= .008 * math.exp(-((n_.x / .2) ** 2 + ((n_.z + .78) / .16) ** 2))
    o.append(hd); F = lambda x, z, d=0.: Vector((c.x + x, c.y - math.sqrt(max(0, 1 - (x / .084) ** 2 - ((z) / .11) ** 2)) * .096 - d, c.z + z))
    for s in (-1, 1): e = F(s * .031, .011, -.0075); o += [ico(.0155, tuple(e), white, 3, (1.1, .7, .9)), ico(.008, tuple(e + Vector((0, -.0085, 0))), eye, 2, (1, .5, 1)), ico(.0036, tuple(e + Vector((0, -.0122, 0))), brow, 1), CH.tube([tuple(F(s * .017, .04, .0)), tuple(F(s * .032, .047, .0005)), tuple(F(s * .05, .04, .0))], [.0012, .0018, .001], brow, 5, 'brow'), CH.tube([tuple(F(s * .015, .018, .001)), tuple(F(s * .031, .028, .0015)), tuple(F(s * .048, .019, .001))], [.0013] * 3, brow, 5, 'lid')]
    o += [ico(.0085, tuple(F(0, -.046, .0005)), lip, 2, (1.5, .5, .62)), rod(tuple(F(-.013, -.046, .003)), tuple(F(.013, -.046, .003)), .0007, brow, 4)] + [rod(tuple(F(s * .016, -.05, .0006)), tuple(F(s * .017, -.088, .002)), .0006, brow, 4) for s in (-1, 1)]                         # the mouth, and the hinge lines of a jaw that used to speak
    cap = ico(.106, (c.x, c.y + .014, c.z + .018), hair, 3, (.9, 1., 1.06)); bm = bmesh.new(); bm.from_mesh(cap.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -.035 and f.calc_center_median().z < .052 - .0], context='FACES'); bm.to_mesh(cap.data); bm.free(); o += [cap, ico(.04, (0, .07, c.z + .09), hair, 3, (1.1, 1, .8))] + [ico(.013 - .0006 * k, (s * (.082 + .003 * math.sin(k)), .012 + .004 * math.cos(k * 1.7), c.z + .03 - .019 * k), hair, 2, (1, 1, 1.2)) for s in (-1, 1) for k in range(7)] + [CH.tube([(-.07, -.07, c.z + .072), (0, -.088, c.z + .088), (.07, -.07, c.z + .072)], [.006] * 3, lace, 6, 'ribbon')]
    hand = lambda at, yaw, pen: place([ico(.02, (0, 0, 0), skin_, 3, (.85, 1.3, .5))] + [CH.tube(CH.smooth([((k - 1.5) * .0085, -.02, .002), ((k - 1.5) * .0092, -.038, .004 if not pen else .008), ((k - 1.5) * .009, -.055, -.004 if not pen else -.008)], 4), [.0042, .004, .003], skin_, 7, 'finger') for k in range(4)] + [CH.tube([(.016, -.005, 0), (.024, -.022, -.003), (.018, -.037, -.008)], [.005, .0046, .0035], skin_, 7, 'thumb')], at, yaw)
    for s in (-1, 1):
        sh, el, wr = Vector((s * .15, .0, .4)), Vector((s * .215, -.06, .2)), Vector((s * (.085 if s > 0 else .13), -.27, .19 if s > 0 else .175)); o += [CH.tube(CH.smooth([tuple(sh), tuple((sh + el) / 2 + Vector((s * .03, 0, .02))), tuple(el)], 6), [.056, .062, .036], dress, 14, 'sleeve'), CH.tube([tuple(el), tuple((el + wr) / 2), tuple(wr)], [.034, .028, .024], dress, 12, 'cuffarm'), PM.torus(.024, .006, tuple(wr), lace, seg=18, minor=6)]; PM.aim_z(o[-1], tuple(wr), tuple(wr + (wr - el))); o += hand(tuple(wr + (wr - el).normalized() * .028), -.25 * s, s > 0)
    p0 = Vector((.072, -.345, .172)); o += [rod(tuple(p0), tuple(p0 + Vector((.035, .05, .11))), .003, brass, 7, .002), rod(tuple(p0 - Vector((.004, .006, .013))), tuple(p0), .0006, steel, 5, .0025)]
    o.append(PC._grid('skirt', 72, 14, lambda u, v: (lambda a, r: Vector((r * 1.1 * math.cos(a), -.03 + r * .82 * math.sin(a) - .1 * min(1, v * 2), .05 - .05 * min(1, v * 3) - .44 * max(0, v - .3) / .7)))(u * 2 * PI, .105 + .17 * min(1, v * 2.2) + .016 * math.sin(u * 2 * PI * 15) * v), dress, thick=.006, out=(0, 0, 0))); o += [GL.turn([(.02, 0, 1), (.026, .01), (.022, .05, 1)], (s * .06, -.2, -.475), boot, 14, 2, 'bootee') for s in (-1, 1)]
    def gear(r, n, at, m, th=.006): P = [((r + (.0045 if k % 4 in (1, 2) else 0)) * math.cos(2 * PI * k / (4 * n)), (r + (.0045 if k % 4 in (1, 2) else 0)) * math.sin(2 * PI * k / (4 * n))) for k in range(4 * n)]; return [H.extrude(P, th, m, at, 'xz', 'gear', .0006), rod((at[0], at[1] - .03, at[2]), (at[0], at[1] + .012, at[2]), .003, steel, 7)]
    for r_, n, x, z, y in ((.044, 24, -.02, .21, .07), (.024, 14, .044, .245, .076), (.032, 18, .018, .31, .07), (.016, 10, -.036, .29, .078), (.03, 16, .03, .165, .078)): o += gear(r_, n, (x, y, z), brass)
    o += [box((.15, .004, .25), (0, .055, .235), steel, .001), cyl(.03, .035, (-.035, .075, .135), brass, rot=(PI / 2, 0, 0), verts=24), rod((.0, .07, .1), (.0, .17, .1), .004, steel, 8), H.extrude([(-.03, -.008), (-.03, .008), (-.008, .008), (0, .004), (.008, .008), (.03, .008), (.03, -.008), (.008, -.008), (0, -.004), (-.008, -.008)], .005, steel, (0, .17, .1), 'xz', 'key', .001)]
    return o

# ------------------------------------------------------------------------------------------------ the wax
def opened(wax_=None, ivory=False, hair_=True):
    """a standing figure with the front of the trunk lifted away and everything in its place: (pieces, height, where the hips are cut, her middle plane)"""
    import mh_body as MB, props_anatomy as AN, props_lab as PL
    from mathutils.bvhtree import BVHTree
    AN.TX.update(gen_textures()); wax_ = wax_ or mat('waxflesh', (.62, .4, .27), rough=.34, coat=.35); inside = mat('ivoryinside', (.5, .36, .2), rough=.4) if ivory else mat('waxinside', (.38, .06, .045), rough=.3, coat=.6); hairm = mat('waxhair', (.16, .07, .03), rough=.5, sheen=.3); lipm = mat('waxlip', (.5, .12, .09), rough=.25, coat=.5); rib_ = mat('waxbone', (.66, .55, .36), rough=.4)
    b = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': 1}, 'wax'); turn = lambda bn, ax, deg: bn in b.arm.pose.bones and (lambda pb: (setattr(pb, 'matrix', Matrix.Translation(pb.head) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-pb.head) @ pb.matrix), bpy.context.view_layer.update()))(b.arm.pose.bones[bn])
    bpy.context.view_layer.update(); [turn(n, 'Y', d) for n, d in (('upperarm01.L', 39), ('upperarm01.R', -39), ('lowerarm01.L', 6), ('lowerarm01.R', -6))]; turn('lowerarm01.L', 'X', 14); turn('lowerarm01.R', 'X', 14); turn('head', 'Z', 17); turn('head', 'X', -6); ob = b.obj; bpy.context.view_layer.objects.active = ob; [o.select_set(False) for o in bpy.data.objects]; ob.select_set(True)
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    ob.parent = None; J = lambda n: b.joint(n); jn = J('neck01'); jp = J('pelvis.L') if 'pelvis.L' in b.arm.pose.bones else J('root'); top, bot = jn.z - .035, jp.z + .03; cz = (top + bot) / 2; hz = (top - bot) / 2; ob.data.materials.clear(); ob.data.materials.append(wax_); mid = jn.y
    bm = bmesh.new(); bm.from_mesh(ob.data); src = BVHTree.FromBMesh(bm); wx = .098; inw = lambda q: (q.x / wx) ** 2 + ((q.z - cz) / hz) ** 2 < 1 and q.y < mid + .02
    gone = [f for f in bm.faces if inw(f.calc_center_median())]; lows = [f for f in bm.faces if f.calc_center_median().z < bot - .16 and f not in gone]; rim = [e for e in {e for f in gone for e in f.edges} if sum(1 for f in e.link_faces if f in set(gone)) == 1]; RV = {v for e in rim for v in e.verts}
    for v in RV:                                                            # the cut runs clean along an oval, lying on the skin as it was
        k = math.sqrt((v.co.x / wx) ** 2 + ((v.co.z - cz) / hz) ** 2); x_, z_ = v.co.x / k, cz + (v.co.z - cz) / k; h_ = src.ray_cast(Vector((x_, mid - .5, z_)), Vector((0, 1, 0)))[0]; v.co = h_ if h_ else Vector((x_, v.co.y, z_))
    R = [v.co.copy() for v in RV]; bmesh.ops.delete(bm, geom=gone + lows, context='FACES'); bm.to_mesh(ob.data); bm.free(); bpy.data.objects.remove(b.arm)
    o = [ob]; R = sorted({(round(p.x, 4), round(p.y, 4), round(p.z, 4)) for p in R}, key=lambda p: math.atan2((p[2] - cz) / hz, p[0] / wx)); n = len(R); cv = Vector((0, mid + .055, cz)); V, Fc = [], []                                       # the lining of the cavity: from the cut edge in and back to the spine
    for t in (0, .2, .5, .8, 1.): V += [tuple(Vector(p).lerp(Vector((p[0] * .8, cv.y, cz + (p[2] - cz) * .88)), t ** .7) if t < 1 else Vector((p[0] * .12, cv.y + .004, cz + (p[2] - cz) * .7))) for p in R]
    Fc = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(4) for i in range(n)]; o.append(GL._mesh(V, Fc, inside, (0, 0, 0), True, 'cavity')); o.append(CH.tube([R[i % n] for i in range(0, n + 1, 2)] + [R[0]], [.0045] * 3, mat('waxrim', (.55, .2, .1), rough=.3, coat=.5), 6, 'cutedge'))
    scale_ = (top - bot); put = lambda fn, x, y, z, k, rx=0.: PL.alone(fn)
    def organ(name, fn, at, size, rot=(0, 0, 0)):
        q = PL.alone(fn); q = [p for p in (q if isinstance(q, (list, tuple)) else [q]) if p]; bpy.context.view_layer.update(); P = [p.matrix_world @ Vector(c) for p in q for c in p.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); k = size / (hi.z - lo.z); M = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)
        for p in q: p.matrix_world = M @ p.matrix_world; p.type == 'MESH' and len(p.data.polygons) > 1500 and PM.few(p, 1500)
        o.extend(q)
    y0 = mid + .006; organ('lungs', AN.lungs, (0, y0 + .012, top - scale_ * .26), scale_ * .4); organ('heart', AN.heart, (.012, y0 - .03, top - scale_ * .31), scale_ * .21); organ('liver', AN.liver, (-.022, y0 - .008, top - scale_ * .53), scale_ * .2); organ('stomach', AN.stomach, (.045, y0 - .012, top - scale_ * .58), scale_ * .2); organ('guts', AN.guts, (0, y0 - .004, top - scale_ * .8), scale_ * .33)
    hz_ = max(v.co.z for v in ob.data.vertices)
    if not hair_: return o, hz_, bot, mid
    hz_ = max(v.co.z for v in ob.data.vertices); q = ico(.1, (0, mid + .01, hz_ - .085), hairm, 3, (.86, 1.02, 1.04)); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -.02 and f.calc_center_median().z < .068], context='FACES'); bm.to_mesh(q.data); bm.free(); o.append(q)
    for s in (-1, 1):
        for k in range(3): o.append(CH.tube(CH.smooth([(s * .075, mid + .01 + .02 * k, hz_ - .1), (s * (.11 + .02 * k), mid + .03, hz_ - .2), (s * (.1 + .03 * k), mid + .02 - .01 * k, hz_ - .33), (s * (.13 + .035 * k), mid + .01, hz_ - .46 - .03 * k)], 6), [.02, .017, .004], hairm, 9, 'tress'))
    o.append(CH.tube(CH.smooth([(-.062, mid + .0, jn.z + .012), (-.05, mid - .052, jn.z - .006), (0, mid - .072, jn.z - .02), (.05, mid - .052, jn.z - .006), (.062, mid + .0, jn.z + .012)], 6), [.0055] * 3, mat('pearlbead', (.72, .68, .6), rough=.15, coat=.8), 7, 'pearls'))
    return o, hz_, bot, mid

def wax_lady(wood, brass, glass_, silk, velvet, gold):
    """in a glass case 1.9 long on a carved stand, lying along x with her head at +x. Returns her pieces; the case's top is at 1.4"""
    o, L, bot, mid = opened(); bpy.context.view_layer.update()
    M = Matrix.Translation((.82 - 0, 0, .97)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation((0, -mid - .06, -L))
    for p in o: p.matrix_world = M @ p.matrix_world
    hipx = .82 + (bot - .03 - L); o += [PC._grid('silk', 60, 40, lambda u, v: (lambda x, y: Vector((x, y, .872 + (.135 * math.exp(-((y - .085 * (1 if y > 0 else -1)) / .085) ** 2) * (1 - .35 * v) + .02 * (1 - v)) + .007 * math.sin(x * 34 + y * 9) + .005 * math.sin(y * 60 + x * 11))))(hipx + .07 - v * (hipx + .07 + .82), (u - .5) * .66), silk, thick=.006, out=(0, 0, 1)), PC._grid('cushion', 40, 20, lambda u, v: Vector(((u - .5) * 1.78, (v - .5) * .68, .865 + .012 * math.sin(u * 40) * math.sin(v * 16))), velvet, thick=.02, out=(0, 0, 1)), ico(.16, (.74, 0, .885), velvet, 3, (.7, 1.3, .3))]
    o += [box((1.94, .84, .06), (0, 0, .82), wood, .012), box((1.9, .8, .12), (0, 0, .73), wood, .01), box((1.98, .88, .025), (0, 0, .855), wood, .01)] + [GL.turn([(.03, 0, 1), (.045, .02), (.03, .06), (.05, .2), (.035, .34), (.052, .5), (.04, .6), (.055, .67, 1)], (sx * .86, sy * .33, 0), wood, 20, 3, 'leg') for sx in (-1, 1) for sy in (-1, 1)]
    o += [rod((sx * .93, sy * .38, .868), (sx * .93, sy * .38, 1.36), .008, brass, 8) for sx in (-1, 1) for sy in (-1, 1)] + [rod((-.93, sy * .38, 1.36), (.93, sy * .38, 1.36), .008, brass, 8) for sy in (-1, 1)] + [rod((sx * .93, -.38, 1.36), (sx * .93, .38, 1.36), .008, brass, 8) for sx in (-1, 1)] + [box((1.84, .004, .47), (0, sy * .38, 1.11), glass_, 0) for sy in (-1, 1)] + [box((.004, .74, .47), (sx * .93, 0, 1.11), glass_, 0) for sx in (-1, 1)] + [box((1.84, .74, .004), (0, 0, 1.358), glass_, 0)] + [ico(.02, (sx * .93, sy * .38, 1.38), brass, 2) for sx in (-1, 1) for sy in (-1, 1)]
    return o

def manikin(loc, ang, wood, velvet, k=.15):
    """an ivory manikin of about 1650, the length of a hand, in a velvet-lined box: a doctor's way of showing what he would rather not say"""
    iv = mat('ivory', (.62, .53, .36), rough=.35, coat=.3); o, L, bot, mid = opened(iv, True, False); bpy.context.view_layer.update(); M = Matrix.Translation((L * k / 2, 0, .022)) @ Matrix.Scale(k, 4) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation((0, -mid - .02, -L))
    for q in o: q.matrix_world = M @ q.matrix_world; PM.few(q, 900) if q.type == 'MESH' and len(q.data.polygons) > 900 else None
    w = L * k + .04; o += [box((w, .13, .012), (-.02, 0, .006), velvet, .002)] + [box((w + .012, .008, .034), (-.02, sg * .068, .017), wood, .002) for sg in (-1, 1)] + [box((.008, .14, .034), (-.02 + sg * (w / 2 + .002), 0, .017), wood, .002) for sg in (-1, 1)] + [box((w + .012, .008, .13), (-.02, .075, .085), wood, .002, rot=(-.2, 0, 0))]; return place(o, loc, ang)

def flayed(loc, ang, plinth, k=.36, skin_='muscle'):
    """an écorché on a plinth, after the muscle men in Vesalius: one arm raised, looking at it. skin_='veins': a white figure with every vessel laid on it, as they were injected with coloured wax"""
    import mh_body as MB; b = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1}, 'ecorche'); T = gen_textures()
    turn = lambda bn, ax, deg: bn in b.arm.pose.bones and (lambda pb: (setattr(pb, 'matrix', Matrix.Translation(pb.head) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-pb.head) @ pb.matrix), bpy.context.view_layer.update()))(b.arm.pose.bones[bn]); bpy.context.view_layer.update()
    for n, a, d in ((('upperarm01.L', 'Y', -62), ('lowerarm01.L', 'Y', -38), ('head', 'Z', 24), ('head', 'X', 8), ('upperarm01.R', 'Y', -34), ('upperleg01.L', 'X', -14), ('lowerleg01.L', 'X', 22)) if skin_ == 'muscle' else (('upperarm01.L', 'Y', 30), ('upperarm01.R', 'Y', -30), ('lowerarm01.L', 'X', -40), ('head', 'X', 6))): turn(n, a, d)
    ob = b.obj; [q.select_set(False) for q in bpy.data.objects]; ob.select_set(True); bpy.context.view_layer.objects.active = ob; [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(ob.modifiers)]; ob.parent = None; J = {n: b.arm.matrix_world @ b.arm.pose.bones[n].head for n in ('neck01', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'wrist.L', 'wrist.R', 'upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'foot.L', 'foot.R', 'root') if n in b.arm.pose.bones}; bpy.data.objects.remove(b.arm); ob.data.materials.clear(); o = [ob]; P0 = [v.co.copy() for v in ob.data.vertices]; N0 = [v.normal.copy() for v in ob.data.vertices]
    if skin_ == 'muscle':                                                   # the strands run down the limbs: ridges round each bone's line
        ob.data.materials.append(mat('musclewax', (.33, .07, .045), rough=.38, coat=.4, tex=T['woodv'], scale=5, amt=.55)); ob.modifiers.new('s', 'SUBSURF').levels = 1; bpy.ops.object.modifier_apply(modifier='s')
        for v in ob.data.vertices: p = v.co; v.co = p + v.normal * (.0035 * math.sin(p.x * 210 + math.sin(p.z * 14) * 2.2 + p.y * 120) - .004)
    else:
        ob.data.materials.append(mat('plasterwhite', (.6, .56, .47), rough=.7)); from mathutils.bvhtree import BVHTree; tree = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get()); rn = random.Random(6); red, blu = mat('vesselred', (.45, .03, .025), rough=.3, coat=.4), mat('vesselblue', (.05, .1, .34), rough=.3, coat=.4); near = lambda q: (lambda h: tuple(h[0] + h[1] * .003))(tree.find_nearest(q))
        def vessel(P, m, w, n, sd): Q = [P[int(t)].lerp(P[min(len(P) - 1, int(t) + 1)], t - int(t)) + Vector((sd.x, -.09 + sd.y, 0)) + Vector((rn.uniform(-.012, .012), 0, rn.uniform(-.01, .01))) for t in np.linspace(0, len(P) - 1.001, n)]; L_ = [near(q) for q in Q]; o.append(CH.tube(L_, [w, w * .8, w * .4], m, 6, 'vessel')); return L_
        for s_ in ('L', 'R'):
            g = 1 if s_ == 'L' else -1
            for m, off in ((red, .012), (blu, -.012)):
                for C in (['neck01', 'upperarm01.' + s_, 'lowerarm01.' + s_, 'wrist.' + s_], ['root', 'upperleg01.' + s_, 'lowerleg01.' + s_, 'foot.' + s_]):
                    C = [J[c] for c in C if c in J]; L_ = vessel(C, m, .0055, 20, Vector((off, 0)))
                    for k_ in range(2, 18, 2): a = Vector(L_[k_]); e = a + Vector((rn.uniform(-.05, .05), -.02, -rn.uniform(.03, .08))); o.append(CH.tube([tuple(a), near((a + e) / 2), near(e)], [.0028, .0022, .001], m, 5, 'branch'))
    h = max(v.co.z for v in ob.data.vertices); PM.few(ob, 9000) if len(ob.data.polygons) > 9000 else None; bpy.context.view_layer.update(); base = [GL.turn([(.13, 0, 1), (.135, .012), (.115, .025), (.1, .05), (.105, .075), (.12, .085, 1), (0, .085, 1)], (0, 0, 0), plinth, 36, 3, 'plinth')]
    for q in o: q.matrix_world = Matrix.Translation((0, 0, .085)) @ Matrix.Scale(k, 4) @ q.matrix_world
    return place(o + base, loc, ang)

def torso(loc, ang, paper_, stand, k=.5):
    """a papier-mâché teaching torso, after Dr. Auzoux of about 1860: armless, legless, painted, all its works showing"""
    o, L, bot, mid = opened(paper_, False, False); ob = o[0]; bm = bmesh.new(); bm.from_mesh(ob.data); dl = bm.verts.layers.deform.verify(); arm_ = {g.index for g in ob.vertex_groups if any(w in g.name for w in ('arm', 'hand', 'finger', 'metacarpal', 'wrist'))}; limb = lambda v: sum(w for g, w in v[dl].items() if g in arm_) > .5; bmesh.ops.delete(bm, geom=[f for f in bm.faces if sum(limb(v) for v in f.verts) > 1 or f.calc_center_median().z < bot - .07], context='FACES'); [bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and abs(e.verts[0].co.x) > .12], sides=60)]; bm.to_mesh(ob.data); bm.free(); bpy.context.view_layer.update()
    for q in o: q.matrix_world = Matrix.Scale(k, 4) @ Matrix.Translation((0, -mid, -bot + .07 + .05 / k)) @ q.matrix_world
    return place(o + [GL.turn([(.1, 0, 1), (.105, .01), (.085, .022), (.05, .05), (.055, .066, 1)], (0, 0, 0), stand, 30, 2, 'stand')], loc, ang)

def face_cast(wax_, sore, rn):
    """a sleeping face, cast in wax: the front of the stock figure's head, its eyes shut by two lids laid over them"""
    import mh_body as MB; b = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': .6}, 'facecast'); ob = b.obj; ob.modifiers.clear(); ob.parent = None; bpy.data.objects.remove(b.arm); ob.data.materials.clear(); ob.data.materials.append(wax_); zt = max(v.co.z for v in ob.data.vertices); ym = sum(v.co.y for v in ob.data.vertices if v.co.z > zt - .2) / max(1, sum(1 for v in ob.data.vertices if v.co.z > zt - .2)); bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < zt - .225 or f.calc_center_median().y > ym + .0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(ob.data); bm.free(); c = Vector((0, ym, zt - .112)); k = .86
    for v in ob.data.vertices: v.co = (v.co - c) * k
    from mathutils.bvhtree import BVHTree; t = BVHTree.FromPolygons([tuple(v.co) for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons]); o = [ob]; e = [P for P in b.helper('l-eye')]; ez = (sum(p.z for p in e) / len(e) - c.z) * k; ex = (sum(p.x for p in e) / len(e) - c.x) * k; ey = (min(p.y for p in e) - c.y) * k; er = (max(p.x for p in e) - min(p.x for p in e)) / 2 * k
    for s in (-1, 1): o += [ico(er * 1.02, (s * abs(ex), ey + er * 1.0, ez), wax_, 3), CH.tube([(s * abs(ex) - er * .8, ey + er * .36, ez - er * .18), (s * abs(ex), ey - er * .03, ez - er * .42), (s * abs(ex) + er * .8, ey + er * .36, ez - er * .18)], [.0009] * 3, mat('lash', (.05, .03, .02), rough=.7), 4, 'lash')]
    for _ in range(14):
        h = t.ray_cast(Vector((rn.uniform(-.055, .055), -.5, rn.uniform(-.085, .07))), Vector((0, 1, 0)))[0]
        if h: o.append(ico(rn.uniform(.002, .006), tuple(h), sore, 1))
    return place(o, (0, -.012, 0), 0)

def moulage(k, at, face, board, wax_, sore, linen_):
    """a wax cast of a complaint, on a black board with a linen edge and a label"""
    import props_wunder as PW; o = [box((.27, .018, .33), (0, 0, 0), board, .005), PC._grid('ruff', 60, 3, lambda u, v: Vector(((.085 + .03 * v) * math.cos(u * 2 * PI) * (1 + .05 * math.sin(u * 2 * PI * 14) * v), -.012 - .012 * (1 - v) - .006 * math.sin(u * 2 * PI * 14) * v, .03 + (.1 + .03 * v) * math.sin(u * 2 * PI) * (1 + .05 * math.sin(u * 2 * PI * 14) * v))), linen_, thick=.003, out=(0, -1, 0))]; rn = random.Random(k)
    if k % 3 == 0: o += place(face_cast(wax_, sore, rn), (0, -.0, .03), 0)
    elif k % 3 == 1: o += [q for q in place(PW.hand_wax((0, 0, 0), 0, wax_, sore, board)[1:], (0, -.03, -.08), 0)]
    else:
        P = [(0, -.02, .12), (0, -.03, .03), (-.004, -.034, -.03), (-.03, -.045, -.055)]; o += [CH.tube(CH.smooth(P, 6), [.034, .03, .026], wax_, 16, 'foot'), ico(.03, (-.05, -.045, -.058), wax_, 3, (1.5, .9, .6))] + [ico(.0095 - .0012 * j, (-.094 + .004 * j, -.066 + .011 * j, -.062), wax_, 2, (1.3, 1, .9)) for j in range(5)] + [ico(rn.uniform(.003, .007), (rn.uniform(-.02, .02), -.055, rn.uniform(-.01, .09)), sore, 1) for _ in range(9)]
    im = Image.new('RGB', (420, 90), (222, 212, 184)); d = ImageDraw.Draw(im); d.text((210, 44), ('Barber’s Rash', 'Sailor’s Hand', 'Dancer’s Foot', 'Scrivener’s Brow', 'Glover’s Thumb', 'Trench Toe')[k % 6], font=GL.FELL('i', 52), fill=(44, 30, 26), anchor='mm'); o.append(plane_img(PM.put(im, 'label-moulage%d' % k), .15, .032, (0, -.0105, -.142), (PI / 2, 0, 0), name='label-moulage%d' % k, rough=.7))
    dx, dy = face; rz = {(0, -1): 0, (0, 1): PI, (1, 0): PI / 2, (-1, 0): -PI / 2}[face]; return place(o, (at[0] + dx * .01, at[1] + dy * .01, at[2]), rz)

def great_eye(loc, ang, stand, k=1.):
    """a teaching eye as big as a cabbage, a quarter of it lifted out"""
    wh, ir, red, gel = mat('bigwhite', (.7, .66, .58), rough=.2, coat=.7), mat('bigiris', (.08, .2, .16), rough=.2, coat=.7), mat('bigchoroid', (.34, .05, .03), rough=.5), mat('bigveins', (.5, .04, .03), rough=.3); q = ico(.11, (0, 0, .25), wh, 4); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x > .0 and f.calc_center_median().z > .0], context='FACES'); bm.to_mesh(q.data); bm.free(); i_ = ico(.103, (0, 0, .25), red, 4); bm = bmesh.new(); bm.from_mesh(i_.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x > .004 and f.calc_center_median().z > .004], context='FACES'); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(i_.data); bm.free()
    o = [q, i_, GL.turn([(.048, 0, 1), (.046, .006), (.018, .009, 1), (0, .0, 1)], (0, 0, 0), ir, 30, 2, 'iris'), ico(.019, (0, -.1, .25), mat('pupil', (.005, .005, .005), rough=.1), 2, (1, .5, 1)), ico(.034, (0, -.062, .25), GL.glass_m('clearglass', (.66, .7, .68)), 3, (1, .6, 1)), CH.tube(CH.smooth([(0, .1, .25), (.005, .14, .245), (.02, .19, .23)], 4), [.026, .023, .02], mat('bignerve', (.6, .5, .3), rough=.5), 14, 'nerve'), GL.turn([(.08, 0, 1), (.085, .012), (.06, .024), (.014, .04), (.012, .12), (.03, .145, 1)], (0, 0, 0), stand, 30, 3, 'stand')]; PM.aim_z(o[2], (0, -.096, .25), (0, -1, .25)); rn = random.Random(2)
    for a in np.linspace(0, 2 * PI, 9)[:-1]: P = [Vector((math.cos(a + .2 * t) * math.sin(.75 + t), -math.cos(.75 + t), math.sin(a + .2 * t) * math.sin(.75 + t))) * .1112 + Vector((0, 0, .25)) for t in (0, .4, .8, 1.2)]; (P[1].x > 0 and P[1].z > .25) or o.append(CH.tube([tuple(p) for p in P], [.0012, .002, .003], gel, 5, 'vein'))
    return place(o, loc, ang)
