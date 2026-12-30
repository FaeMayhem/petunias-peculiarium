"""Things for the three rooms of the family's other trade (30 Dec 2026, segment 5 of the rebuild, fifth chat): the séance parlor, Celandine's astrology room and the room behind the
chained case. The picture rooms had stand-ins for most of these (balls, boxes, a solid block for a glass case, a wheel whose picture was cut in half); here they are made as things.
Everything drawn is drawn in code; the stars are real (assets/sky-stars.js, and the twelve signs' own stars below).
"""
import sys, os, math, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import attic_props as AP
import sdf3d as D
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils import Matrix, Vector, Euler, noise

FELL = GL.FELL
SYM = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
SIGNS = '♈♉♊♋♌♍♎♏♐♑♒♓'
def put(im, name): p = os.path.join(TEX, 'med-%s.png' % name); im.save(p); return p
def old(im, seed=1, foxed=True):
    """paper with age in it: a soft mottling, brown at the edges, a few spots"""
    a = np.asarray(im.convert('RGB')).astype(np.float32); h, w = a.shape[:2]; g = np.random.default_rng(seed); n = cv2.resize(g.normal(0, 1, (max(2, h // 40), max(2, w // 40))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x) / w, np.minimum(y, h - y) / h); k = np.clip(1 - e * 9, 0, 1)[..., None]; a = a * (1 + .02 * n[..., None]) * (1 - k * np.array([.1, .16, .26]))
    if foxed:
        s = np.zeros((h, w), np.float32)
        for _ in range(26): cv2.circle(s, (int(g.integers(w)), int(g.integers(h))), int(g.integers(2, 9)), float(g.uniform(.1, .35)), -1, cv2.LINE_AA)
        a *= 1 - cv2.GaussianBlur(s, (0, 0), 2)[..., None] * np.array([.35, .55, .8])
    return Image.fromarray(np.clip(a + g.normal(0, 2, a.shape), 0, 255).astype(np.uint8))

# ------------------------------------------------------------------------------------------------ small helpers
def aim(o, a, b):
    d = Vector(b) - Vector(a); o.location = (Vector(a) + Vector(b)) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o
def rod(a, b, r, m, verts=12, r2=None): return aim(cyl(r, (Vector(b) - Vector(a)).length, (0, 0, 0), m, verts=verts, bevel=0, r2=r2), a, b)
def place(objs, loc, ang=0., tilt=None):
    bpy.context.view_layer.update(); T = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(ang, 4, 'Z')
    if tilt: T = T @ Euler(tilt).to_matrix().to_4x4()
    for o in objs: o.matrix_world = T @ o.matrix_world
    return objs
def few(o, most):
    if len(o.data.polygons) > most:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('few', 'DECIMATE'); d.ratio = most / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='few')
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def disc_img(path, r, loc, rot, name, rough=.6, segs=72):
    """a round picture: the whole square of the drawing is laid across the disc"""
    V = [(0, 0, 0)] + [(r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), 0) for i in range(segs)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(0, i + 1, (i + 1) % segs + 1) for i in range(segs)]); l = me.uv_layers.new(name='UVMap')
    for lp in me.loops: v = me.vertices[lp.vertex_index].co; l.data[lp.index].uv = (.5 + v.x / r * .5, .5 + v.y / r * .5)
    me.materials.append(imgmat(name + '-m', path, rough)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
def torus(R_, r, loc, m, rot=(0, 0, 0), seg=64, minor=8, scale=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=seg, minor_segments=minor, location=loc, rotation=rot); o = bpy.context.active_object
    if scale: o.scale = scale
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def ico(r, loc, m, sub=2, scale=(1, 1, 1), rough=0., seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.active_object; o.scale = scale; o.data.materials.append(m)
    if rough:
        for v in o.data.vertices: v.co *= 1 + rough * noise.noise(v.co / r * 1.4 + Vector((seed * 7.1, seed * 3.3, seed)))
    bpy.ops.object.shade_smooth(); return o
def ring_fringe(cx, cy, z, r, drop, m, waves=None, shape=None, flare=.0):
    """a fringe all the way round something round: a corrugated skirt of cords. shape(a) gives the radius at an angle, if it isn't a circle"""
    n = (waves or int(r * 2 * math.pi / .016)); nu = n * 2; V, F = [], []; shape = shape or (lambda a: r)
    for j in range(3):
        for i in range(nu): a = 2 * math.pi * i / nu; q = shape(a) + (.0035 if i % 2 else -.002) + flare * j / 2; V.append((cx + q * math.cos(a), cy + q * math.sin(a), z - drop * j / 2 - (.004 if i % 2 and j == 2 else 0)))
    for j in range(2):
        for i in range(nu): k = (i + 1) % nu; F.append((j * nu + i, (j + 1) * nu + i, (j + 1) * nu + k, j * nu + k))
    return GL._mesh(V, F, m, (0, 0, 0), True, 'fringe')

# ------------------------------------------------------------------------------------------------ photographs of the departed, and the others in them
def _sitter(d, x, y, s, who, t=1.):
    """someone sitting for the camera, drawn in greys. who: 'woman', 'man', 'girl'. (x, y) the chin, s the head's height"""
    g = lambda v: int(max(0, min(255, v * t))); E = lambda a, b, c, e, v: d.ellipse((x + a * s, y + b * s, x + c * s, y + e * s), fill=g(v)); P = lambda pts, v: d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=g(v))
    if who == 'man':
        P([(-.24, .02), (.24, .02), (.95, .42), (1.15, 1.2), (1.2, 3.6), (-1.2, 3.6), (-1.15, 1.2), (-.95, .42)], 40); P([(-.17, .05), (.17, .05), (.1, 1.1), (-.1, 1.1)], 205); P([(-.2, .04), (0, .42), (-.52, 1.5), (-.62, .35)], 28); P([(.2, .04), (0, .42), (.52, 1.5), (.62, .35)], 28); P([(-.14, .16), (0, .22), (.14, .16), (.14, .34), (0, .27), (-.14, .34)], 20)
    else:
        P([(-.17, 0), (.17, 0), (.3, .2), (.82, .42), (.95, 1.25), (.62, 1.75), (1.7, 3.7), (-1.7, 3.7), (-.62, 1.75), (-.95, 1.25), (-.82, .42), (-.3, .2)], 46 if who == 'woman' else 120)
        [d.line((x + a * s * .5, y + 1.8 * s, x + a * s * 1.45, y + 3.7 * s), fill=g(28 if who == 'woman' else 96), width=max(1, int(s * .05))) for a in (-.9, -.5, -.1, .3, .7)]; P([(-.2, .05), (.2, .05), (.26, .24), (0, .36), (-.26, .24)], 214); E(-.06, .27, .06, .39, 90); [E(a - .11, 1.68 + .05 * k, a + .13, 1.86 + .05 * k, 176) for k, a in enumerate((-.12, .1))]
    P([(-.13, -.2), (.13, -.2), (.15, .12), (-.15, .12)], 150)
    if who != 'man': E(-.41, -1.04, .41, -.12, 26 if who == 'woman' else 70)
    E(-.31, -.95, .31, .03, 186); E(-.3, -.6, -.06, .0, 166)
    if who == 'man': E(-.35, -1.04, .35, -.6, 34); P([(-.31, -.42), (-.2, -.36), (.0, -.3), (.2, -.36), (.31, -.42), (.24, .1), (0, .3), (-.24, .1)], 44)
    else: P([(-.36, -.42), (-.34, -.8), (0, -1.0), (0, -.82), (-.22, -.68), (-.3, -.42)], 26 if who == 'woman' else 70); P([(.36, -.42), (.34, -.8), (0, -1.0), (0, -.82), (.22, -.68), (.3, -.42)], 26 if who == 'woman' else 70)
    for q in (-1, 1): E(q * .135 - .075, -.6, q * .135 + .075, -.49, 116); E(q * .135 - .04, -.575, q * .135 + .035, -.51, 34); d.line((x + (q * .135 - .09) * s, y - .665 * s, x + (q * .135 + .09) * s, y - .68 * s), fill=g(90), width=max(1, int(s * .025)))
    d.line((x + .03 * s, y - .54 * s, x + .05 * s, y - .34 * s), fill=g(142), width=max(1, int(s * .03))); d.line((x - .1 * s, y - .205 * s, x + .1 * s, y - .205 * s), fill=g(104), width=max(1, int(s * .035)))

def photograph(name, who='woman', extra=None, seed=1, w=540, h=720):
    """a cabinet photograph. extra: somebody behind who wasn't in the room ('veil': a pale draped figure; 'man' or 'girl': a face); who='dead': a girl laid on a chaise, with violets"""
    r = random.Random(seed); c = Image.new('L', (w, h)); d = ImageDraw.Draw(c); [d.line((0, y, w, y), fill=int(96 + 66 * math.sin(y / h * 2.6))) for y in range(h)]
    d.rectangle((w * .74, 0, w * .84, h * .8), fill=122); d.polygon([(0, 0), (w * .3, 0), (w * .16, h * .4), (0, h * .74)], fill=62); c = c.filter(ImageFilter.GaussianBlur(13)); d = ImageDraw.Draw(c); d.rectangle((0, h * .86, w, h), fill=76)
    if who == 'dead':
        d.rounded_rectangle((w * .08, h * .56, w * .92, h * .78), 26, fill=48); d.ellipse((w * .06, h * .4, w * .26, h * .7), fill=56); d.ellipse((w * .13, h * .43, w * .34, h * .58), fill=214); d.ellipse((w * .185, h * .445, w * .315, h * .55), fill=178); [d.ellipse((w * a, h * .487, w * (a + .028), h * .5), fill=40) for a in (.215, .265)]; d.line((w * .24, h * .528, w * .272, h * .529), fill=110, width=3); d.ellipse((w * .16, h * .43, w * .33, h * .475), fill=70)
        d.polygon([(w * .28, h * .53), (w * .88, h * .56), (w * .92, h * .68), (w * .3, h * .66)], fill=206); [d.line((w * (.36 + .07 * k), h * .555, w * (.4 + .075 * k), h * .665), fill=176, width=4) for k in range(7)]; [(lambda x, y: d.ellipse((x, y, x + 13, y + 11), fill=r.choice((60, 84, 110))))(w * .47 + r.uniform(-34, 34), h * .57 + r.uniform(-11, 11)) for _ in range(26)]
    else: _sitter(d, w * .47, h * .4, h * (.17 if who != 'girl' else .15), who)
    if extra:
        g = Image.new('L', (w, h), 0); e = ImageDraw.Draw(g); x, y, s = w * .73, h * .26, h * .15
        e.polygon([(x - .55 * s, y - .9 * s), (x, y - 1.2 * s), (x + .5 * s, y - .8 * s), (x + 1.0 * s, y + 1.2 * s), (x + 1.5 * s, h * .84), (x - 1.5 * s, h * .84), (x - .95 * s, y + .9 * s)], fill=112 if extra == 'veil' else 74)
        [e.line((x + k * .18 * s, y - .6 * s, x + k * .36 * s, h * .8), fill=150 if k % 2 else 78, width=int(s * .07)) for k in range(-4, 5)]; e.ellipse((x - .3 * s, y - .92 * s, x + .3 * s, y + .04 * s), fill=196); [e.ellipse((x + q * .13 * s - .08 * s, y - .62 * s, x + q * .13 * s + .08 * s, y - .46 * s), fill=52) for q in (-1, 1)]; e.ellipse((x - .08 * s, y - .25 * s, x + .08 * s, y - .16 * s), fill=80)
        g = g.filter(ImageFilter.GaussianBlur(6.5)); a = np.asarray(c).astype(np.float32); m = np.asarray(g).astype(np.float32) / 255; c = Image.fromarray(np.clip(a + (236 - a) * m * .82, 0, 255).astype(np.uint8))
    a = np.asarray(c.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32); g = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w]; v = np.hypot((x - w / 2) / w, (y - h * .46) / h); a = a * (1 - np.clip(v - .28, 0, 1) * 1.1) + g.normal(0, 5, (h, w)); a = np.clip(a, 0, 255) / 255
    rgb = np.stack([a ** .82 * 214 + 14, a ** .95 * 184 + 8, a ** 1.12 * 142 + 5], -1); im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); o = Image.new('RGB', (w + 44, h + 44), (206, 190, 154)); ImageDraw.Draw(o).rectangle((14, 14, w + 29, h + 29), outline=(150, 112, 52), width=3); o.paste(im, (22, 22)); return put(o, name)

# ------------------------------------------------------------------------------------------------ the séance table
def board_png(w=1860, h=1240):
    """the talking board: maple under old varnish, the letters in two arcs, sun and moon in the top corners, the numbers, and the way to finish"""
    g = np.random.default_rng(5); y, x = np.mgrid[0:h, 0:w].astype(np.float32); wv = cv2.resize(g.normal(0, 1, (7, 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); gr = np.sin((y + wv * 46 + 10 * np.sin(x / 330)) / 5.4) * .5 + np.sin((y + wv * 60) / 17.) * .5; fine = cv2.GaussianBlur(g.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 15, sigmaY=1) * 4; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / h
    k = (1 + .055 * gr + .07 * fine) * (.72 + .28 * np.clip(e * 7, 0, 1)); im = Image.fromarray(np.clip(np.stack([184 * k, 122 * k, 60 * k], -1), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); ink = (34, 17, 9)
    d.rounded_rectangle((34, 34, w - 35, h - 35), 46, outline=ink, width=7); d.rounded_rectangle((52, 52, w - 53, h - 53), 34, outline=ink, width=2)
    def arc(txt, cy, R_, a0, a1, size):
        for i, ch in enumerate(txt):
            a = math.radians(a0 + (a1 - a0) * i / (len(txt) - 1)); t = Image.new('L', (size * 2, size * 2), 0); q = ImageDraw.Draw(t); q.text((size, size), ch, font=FELL('r', size), fill=255, anchor='mm'); t = t.rotate(-math.degrees(a), resample=Image.BICUBIC); im.paste(ink, (int(w / 2 + R_ * math.sin(a) - size), int(cy - R_ * math.cos(a) - size)), t)
    arc('ABCDEFGHIJKLM', 1500, 1090, -36, 36, 126); arc('NOPQRSTUVWXYZ', 1500, 900, -36, 36, 126)
    for i, ch in enumerate('1234567890'): d.text((w / 2 + (i - 4.5) * 104, 905), ch, font=FELL('r', 96), fill=ink, anchor='mm')
    d.text((w / 2, 1072), 'GOOD BYE', font=FELL('c', 118), fill=ink, anchor='mm'); d.text((420, 190), 'YES', font=FELL('r', 104), fill=ink, anchor='mm'); d.text((w - 400, 190), 'NO', font=FELL('r', 104), fill=ink, anchor='mm')
    cx, cy = 170, 190
    for i in range(24): a = i * math.pi / 12; r1 = 104 if i % 2 else 88; d.polygon([(cx + 58 * math.cos(a - .1), cy + 58 * math.sin(a - .1)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + 58 * math.cos(a + .1), cy + 58 * math.sin(a + .1))], fill=ink)
    d.ellipse((cx - 54, cy - 54, cx + 54, cy + 54), outline=ink, width=6); [d.ellipse((cx + q * 20 - 7, cy - 18, cx + q * 20 + 7, cy - 8), fill=ink) for q in (-1, 1)]; d.line((cx, cy - 8, cx - 5, cy + 10), fill=ink, width=4); d.arc((cx - 24, cy - 6, cx + 24, cy + 30), 25, 155, fill=ink, width=5)
    cx = w - 170; m = Image.new('L', (w, h), 0); q = ImageDraw.Draw(m); q.ellipse((cx - 84, cy - 84, cx + 84, cy + 84), fill=255); q.ellipse((cx - 34, cy - 92, cx + 122, cy + 84), fill=0); im.paste(ink, (0, 0), m)
    for (a, b, r_) in ((cx + 30, cy - 34, 17), (cx + 62, cy + 26, 12), (150, h - 180, 22), (w - 150, h - 180, 22)): d.polygon([(a + (r_ if i % 2 == 0 else r_ * .42) * math.sin(i * math.pi / 5), b - (r_ if i % 2 == 0 else r_ * .42) * math.cos(i * math.pi / 5)) for i in range(10)], fill=ink)
    return put(im.filter(ImageFilter.GaussianBlur(.6)), 'board')

def spirit_board(cx, cy, z, w=.6, ang=0.):
    """the board and its planchette, lying on the cloth"""
    h = w / 1.5; edge = mat('boardedge', (.3, .16, .06), rough=.35, coat=.5); wd = mat('planchette', (.1, .04, .02), rough=.3, coat=.7); br = bpy.data.materials['brass']; o = [box((w, h, .012), (0, 0, .006), edge, .003), plane_img(board_png(), w - .006, h - .006, (0, 0, .0123), (0, 0, 0), name='board', rough=.28)]
    H = [(math.sin(t) ** 3 * .062, (.8125 * math.cos(t) - .3125 * math.cos(2 * t) - .125 * math.cos(3 * t) - .0625 * math.cos(4 * t)) * .066) for t in np.linspace(0, 2 * math.pi, 41)[:-1]]; n = len(H); V = [(x, -y * 1.15, zz) for zz in (0, .007) for x, y in H]; me = bpy.data.meshes.new('planch'); me.from_pydata(V, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.materials.append(wd); q = bpy.data.objects.new('planch', me); bpy.context.collection.objects.link(q); few(q, 9999); b = q.modifiers.new('b', 'BEVEL'); b.width = .0015; b.limit_method = 'ANGLE'
    pl = [q, torus(.0165, .0028, (0, .004, .0075), br, seg=28), cyl(.0155, .003, (0, .004, .0076), GL.glass_m('clearglass', (.62, .68, .66)), verts=24, bevel=0)] + [sph(.0055, (a, b_, -.0055), br) for a, b_ in ((-.034, -.03), (.034, -.03), (0, .05))]; q.location.z = 0; place(pl, (-.045, -.075, .0235), .5); o += pl
    return place(o, (cx, cy, z), ang)

def balloon_chair(loc, ang, wood, uph, piping=None):
    """a balloon-back chair of the 1860s: a hooped back with a carved cross-rail, a round sprung seat, cabriole legs at the front. It faces +y"""
    o = []; T = lambda P, R_, n=6, k=10: o.append(CH.tube(CH.smooth(P, n), R_, wood, k, 'hoop'))
    rim = GL.turn([(.0, .4, 1), (.232, .4, 1), (.243, .41), (.243, .435), (.236, .448, 1), (0, .448, 1)], (0, 0, 0), wood, 40, 2, 'seatrim'); st = GL.turn([(.234, .447, 1), (.24, .47), (.222, .505), (.15, .533), (.06, .542), (0, .543, 1)], (0, 0, 0), uph, 40, 4, 'seat'); pp = torus(.2375, .005, (0, 0, .4515), piping or uph, seg=40, minor=6)
    for q in (rim, st, pp): q.scale = (1, .94, 1); o.append(q)
    for s in (-1, 1): T([(s * .155, .15, .425), (s * .185, .185, .36), (s * .178, .18, .22), (s * .16, .163, .09), (s * .172, .178, .02), (s * .182, .192, .0135)], [.027, .031, .021, .0135, .012, .0165]); T([(s * .15, -.165, .43), (s * .155, -.185, .25), (s * .165, -.235, .015)], [.019, .017, .014])
    B = lambda z: -.175 - .13 * max(0, z - .43); pts = [(-.15, .42), (-.137, .55), (-.175, .68), (-.222, .8), (-.213, .915), (-.13, .985), (0, 1.0), (.13, .985), (.213, .915), (.222, .8), (.175, .68), (.137, .55), (.15, .42)]
    T([(x, B(z), z) for x, z in pts], [.017, .015, .017, .02, .022, .02, .017, .015, .017], 6, 10); T([(-.165, B(.665), .665), (-.1, B(.7) + .004, .7), (-.045, B(.665) + .006, .668), (0, B(.68) + .008, .69), (.045, B(.665) + .006, .668), (.1, B(.7) + .004, .7), (.165, B(.665), .665)], [.011, .014, .012, .019, .012, .014, .011], 5, 8)
    for s in (-1, 1): o.append(ico(.02, (s * .058, B(.98) + .016, .98), wood, 2, (1.5, .5, .8)))
    o.append(ico(.024, (0, B(1) + .016, .995), wood, 2, (1.1, .6, 1.1))); return place(o, loc, ang)

def tripod_table(loc, r, h, wood, ang=0.):
    """a small round table on a turned stem and three curved legs"""
    o = [GL.turn([(0, h - .024, 1), (r - .012, h - .024, 1), (r, h - .016), (r, h - .006), (r - .01, h, 1), (0, h, 1)], (0, 0, 0), wood, 48, 2, 'top'), GL.turn([(.028, .2, 1), (.036, .23), (.024, .27), (.044, .34), (.05, .4), (.026, .5), (.021, h * .82), (.032, h * .87), (.05, h - .034), (.075, h - .024, 1)], (0, 0, 0), wood, 24, 3, 'stem')]
    for k in range(3): a = k * 2 * math.pi / 3 + .5; c, s = math.cos(a), math.sin(a); o.append(CH.tube(CH.smooth([(c * q, s * q, z) for q, z in ((.018, .25), (.07, .23), (.13, .13), (.18, .045), (.22, .02), (.235, .018))], 5), [.021, .021, .016, .013, .015, .012], wood, 9, 'leg'))
    return place(o, loc, ang)

def crystal_ball(loc, brass, r=.09):
    """a ball of rock crystal on three brass claws. The page puts the fog in it"""
    g = GL.glass_m('crystalglass', (.66, .7, .78)); o = [GL.turn([(0, 0, 1), (.078, 0, 1), (.082, .007), (.066, .018), (.034, .03), (.028, .044), (.05, .058), (.052, .064, 1), (0, .062, 1)], (0, 0, 0), brass, 40, 3, 'stand')]
    for k in range(3): a = k * 2 * math.pi / 3; c, s = math.cos(a), math.sin(a); o.append(CH.tube(CH.smooth([(c * q, s * q, z) for q, z in ((.036, .055), (.062, .066), (.071, .09), (.0745, .112))], 4), [.007, .007, .005, .003], brass, 8, 'claw'))
    b = sph(r, (0, 0, .062 + r), g); o.append(b); return place(o, loc)

# ------------------------------------------------------------------------------------------------ the whatnot's things
def trumpet(a, b, r0, r1, m, glow_paint):
    """a spirit trumpet: tin, in three sections, luminous paint round the rim"""
    L = (Vector(b) - Vector(a)).length; P = []; f = lambda t: r0 + (r1 - r0) * t ** 1.15
    for k in range(3): t0, t1 = k / 3, (k + 1) / 3; P += [(f(t0) + .0012 * (k > 0), L * t0, 1), (f(t0) + .0032, L * t0 + .004), (f(t0) + .001, L * t0 + .009), (f(t1) - .0005, L * t1 - .001, 1)]
    P += [(f(1) + .004, L - .001), (f(1) + .004, L + .003, 1), (f(1) - .003, L, 1), (r0 * .7, L * .3, 1)]; return [aim_z(GL.turn(P, (0, 0, 0), m, 30, 2, 'trumpet'), a, b), aim_z(GL.turn([(f(.93) + .001, L * .93, 1), (f(.985) + .0035, L * .985, 1)], (0, 0, 0), glow_paint, 30, 1, 'rim'), a, b)]
def aim_z(o, a, b): o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((Vector(b) - Vector(a)).normalized()); return o

def slate(loc, ang, wood, tilt=1.2):
    """a school slate in a wooden frame, leaning; one word on it"""
    im = Image.new('RGB', (420, 300), (30, 32, 35)); d = ImageDraw.Draw(im); g = np.random.default_rng(2); L = Image.new('L', im.size, 0); q = ImageDraw.Draw(L); q.text((205, 140), 'yes', font=FELL('i', 170), fill=235, anchor='mm'); a = np.asarray(L.rotate(7, resample=Image.BICUBIC)).astype(np.float32) * (g.random((300, 420)) > .3); sm = cv2.GaussianBlur(g.normal(0, 1, (300, 420)).astype(np.float32), (0, 0), 28) * 90
    im = Image.fromarray(np.clip(np.asarray(im) + (a * .8 + np.clip(sm, 0, 26))[..., None], 0, 255).astype(np.uint8)); o = [box((.2, .012, .145), (0, 0, .0725), wood, .002), plane_img(put(im, 'slate'), .174, .119, (0, -.0063, .0725), (math.pi / 2, 0, 0), name='slate', rough=.7)]
    o += [box((.2, .016, .014), (0, 0, z), wood, .002) for z in (.007, .138)] + [box((.014, .0155, .118), (s * .093, 0, .0725), wood, .002) for s in (-1, 1)]; return place(o, loc, ang, (tilt - math.pi / 2, 0, 0))

def bloom(c, n, r, m, heart, seed=0):
    """a wax flower: two rings of cupped petals round a heart, looking along n"""
    V, F = [], []; rnd = random.Random(seed)
    for ring_, (k, q, up) in enumerate(((6, 1., .25), (5, .66, .6))):
        for i in range(k):
            a = 2 * math.pi * (i + .5 * ring_) / k + rnd.uniform(-.1, .1); w_ = math.pi / k * 1.15; b = len(V)
            for (s, t) in ((0, .06), (-1, .5), (0, .55), (1, .5), (-.6, .98), (0, 1.06), (.6, .98)): z = up * t * t * r * 1.1 + (-.0 if s else -.06 * r * t); V.append((q * t * r * math.cos(a + s * w_ * .9), q * t * r * math.sin(a + s * w_ * .9), z + (.05 * r if s else 0)))
            F += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b + 1, b + 4, b + 5, b + 2), (b + 2, b + 5, b + 6, b + 3)]
    o = GL._mesh(V, F, m, (0, 0, 0), True, 'bloom')
    if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()
    h = ico(r * .2, (0, 0, r * .17), heart, 1); c = Vector(c); return [aim_z(k, c, c + Vector(n)) for k in (o, h)] if not h.location.length else [aim_z(o, c, c + Vector(n)), aim_z(h, c + Vector(n).normalized() * r * .17, c + Vector(n))]

def wax_flowers(loc, wood, h=.3, r=.085, seed=3):
    """wax flowers under a glass dome"""
    x, y, z = loc; rnd = random.Random(seed); lf = mat('waxleaf', (.09, .15, .06), rough=.5); st = mat('waxstem', (.13, .15, .07), rough=.6); he = mat('waxheart', (.5, .32, .08), rough=.7); C = [mat('wax' + n, c, rough=.42, coat=.15) for n, c in (('white', (.74, .69, .56)), ('rose', (.52, .2, .2)), ('violet', (.2, .11, .26)))]
    o = [GL.turn([(0, 0, 1), (r + .022, 0, 1), (r + .024, .007), (r + .012, .018), (r + .008, .024, 1), (0, .024, 1)], loc, wood, 40, 2, 'base'), GL.turn([(r, .0245, 1), (r, h - r * 1.1), (r * .82, h - r * .45), (r * .4, h - r * .06), (0, h, 1)], loc, GL.glass_m('clearglass', (.62, .68, .66)), 40, 4, 'dome'), GL.turn([(.024, .024, 1), (.018, .03), (.03, .06), (.034, .085, 1), (.028, .085, 1), (0, .08, 1)], loc, mat('vaseglass', (.05, .1, .16), rough=.12, coat=.8), 20, 2, 'vase')]
    for k in range(13): a = k * 2.4; q = r * .72 * math.sqrt((k + .3) / 13); c = Vector((x + q * math.cos(a), y + q * math.sin(a), z + h * .68 - q * q * 9 + rnd.uniform(-.008, .008))); n = Vector((math.cos(a) * q * 11, math.sin(a) * q * 11, 1 - q * 5)); o += bloom(c, n, .0235 * rnd.uniform(.8, 1.12), C[k % 3 if k else 0], he, k); o.append(CH.tube(CH.smooth([(x, y, z + .08), tuple((c + Vector((x, y, z + .08))) / 2 + Vector((0, 0, .012))), tuple(c)], 3), [.0014] * 3, st, 4, 'stem'))
    for k in range(9): a = k * .7 + .3; b = Vector((x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, z + .12 + .022 * (k % 3))); s = Vector((-math.sin(a), math.cos(a), 0)); u = Vector((math.cos(a) * .3, math.sin(a) * .3, -.25)) * .12; m = GL._mesh([tuple(b), tuple(b + u * .5 + s * .011), tuple(b + u), tuple(b + u * .5 - s * .011)], [(0, 1, 2, 3)], lf, (0, 0, 0), True, 'leaf'); m.modifiers.new('s', 'SOLIDIFY').thickness = .0012; o.append(m)
    return o

def skull(loc, ang, s=1.):
    import props3d as P3
    b = mat('oldbone', (.52, .43, .28), rough=.55); dk = mat('socket', (.05, .035, .025), rough=.9); v, f = D.mesh(lambda P: P3.skull_sdf(P, True), (-.09, -.12, -.12), (.09, .14, .13), .0024); o = D.to_blender(v, f, 'skull'); o.data.materials.append(b); few(o, 3600); o = [o] + [ico(.018, (q * .033, -.071, 0), dk, 2, (1, .6, .95)) for q in (-1, 1)]; t = mat('oldtooth', (.6, .5, .34), rough=.35)
    for i in range(10): a = (i - 4.5) * .17; o += [ico(.0052, (math.sin(a) * .032, -.08 + (1 - math.cos(a)) * .05, zz), t, 1, (.85, .7, 1.45)) for zz in (-.068, -.078)]
    bpy.context.view_layer.update()
    for q in o: q.matrix_world = Matrix.Scale(s, 4) @ q.matrix_world
    return place(o, (loc[0], loc[1], loc[2] + .107 * s), ang)

def owl(loc, ang, wood):
    """a stuffed owl on a stump of branch: a round head with its two pale discs and tufts, folded wings, barred breast, amber glass eyes. It looks along -y"""
    fe = mat('owlfeather', (.17, .105, .05), rough=.9, sheen=.35, tex=gen_textures()['nap'], scale=9, amt=.75, bump=.5); pale = mat('owlpale', (.42, .32, .19), rough=.92, sheen=.3, tex=gen_textures()['nap'], scale=13, amt=.55, bump=.4); bk = mat('owlhorn', (.05, .04, .035), rough=.35, coat=.4); am = mat('owlamber', (.75, .33, .02), rough=.06, coat=1.); jt = mat('owlpupil', (.004, .004, .004), rough=.05, coat=1.)
    def body(P):
        d = D.ell(P, (0, .006, .2), (.075, .07, .118)); d = D.U(d, D.ell(P, (0, -.008, .335), (.076, .066, .06)), .03)
        for s in (-1, 1): d = D.U(d, D.ell(P, (s * .066, .022, .19), (.024, .06, .118)), .008); d = D.U(d, D.cap(P, (s * .074, .055, .11), (s * .022, .1, .035), .017, .007), .008); d = D.U(d, D.cap(P, (s * .038, -.014, .372), (s * .066, -.012, .42), .02, .0045), .012); d = D.U(d, D.cap(P, (s * .032, -.02, .1), (s * .032, -.03, .055), .021, .014), .01)
        d = D.U(d, D.cap(P, (0, .06, .1), (0, .105, .0), .035, .022), .015); a = np.arctan2(P[..., 0], -P[..., 1]); return d + .0016 * np.sin(P[..., 2] * 260 + 2.4 * np.abs(np.sin(a * 9))) * (P[..., 2] < .3) + .0008 * np.sin(P[..., 2] * 300) * np.sin(a * 24)
    def face(P):
        d = None
        for s in (-1, 1): e = D.S(D.ell(P, (s * .032, -.056, .338), (.037, .02, .04)), D.ell(P, (s * .032, -.094, .338), (.028, .026, .031)), .006); d = e if d is None else D.U(d, e, .004)
        return d + .0009 * np.sin(np.hypot(np.abs(P[..., 0]) - .032, P[..., 2] - .338) * 900)
    lo, hi = (-.12, -.12, -.03), (.12, .15, .44); o = []
    for fn, m, n, st in ((body, fe, 5200, .0032), (face, pale, 2200, .0024)): v, f = D.mesh(fn, lo, hi, st); q = D.to_blender(v, f, 'owl'); q.data.materials.append(m); few(q, n); o.append(q); [setattr(p, 'use_smooth', True) for p in q.data.polygons]; _barred(q, fn is face)
    for s in (-1, 1): o += [ico(.0145, (s * .0315, -.0665, .338), am, 3), ico(.0092, (s * .0315, -.0752, .338), jt, 2, (1, .75, 1))]
    o.append(CH.tube([(0, -.07, .335), (0, -.092, .322), (0, -.096, .3), (0, -.089, .288)], [.004, .0085, .006, .0012], bk, 8, 'beak'))
    for s in (-1, 1):
        for k in (-1, 0, 1): o.append(CH.tube([(s * .032 + k * .012, -.03, .052), (s * .032 + k * .016, -.056, .05), (s * .032 + k * .017, -.064, .034)], [.0055, .005, .0015], bk, 6, 'claw'))
    br = mat('owlbranch', (.13, .085, .05), rough=.9, tex=gen_textures()['plaster'], scale=7, amt=.6, bump=.6); o.append(CH.tube(CH.smooth([(-.15, .0, .02), (-.07, -.02, .034), (.03, -.026, .026), (.12, -.012, .04), (.17, .01, .06)], 4), [.018, .024, .022, .017, .011], br, 10, 'branch')); o.append(CH.tube([(-.02, -.01, .03), (-.02, 0, -.02), (-.02, 0, -.06)], [.018, .022, .026], br, 10, 'branch'))
    o.append(GL.turn([(0, -.078, 1), (.105, -.078, 1), (.108, -.07), (.092, -.058), (.088, -.052, 1), (0, -.05, 1)], (0, .01, 0), wood, 40, 2, 'base')); return place(o, (loc[0], loc[1], loc[2] + .078), ang)

def _barred(o, disc):
    """the owl's own colours, on the mesh: a pale breast barred with brown, a mottled back, rings round the eyes"""
    me = o.data; l = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); m = o.data.materials[0]; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    for lp in me.loops:
        x, y, z = me.vertices[lp.vertex_index].co; n = noise.noise(Vector((x * 60, y * 60, z * 60))); q = noise.noise(Vector((x * 160, y * 160, z * 90)))
        if disc: d = math.hypot(abs(x) - .032, z - .338); c = (.4, .3, .18) if d < .0335 else (.06, .035, .02); k = 1 - .35 * (math.sin(d * 900) > .5) + .2 * q
        else:
            f = max(0., min(1., (-y - .02) / .03)) * (z < .29) * (abs(x) < .06); bar = .5 + .5 * math.sin(z * 330 + 5 * n + 2 * math.sin(x * 90)); p = tuple(v * (1 - .62 * (bar > .62)) for v in (.4, .29, .16)); w = tuple(v * (1 + .9 * n + .6 * q) for v in (.15, .085, .036)); c = tuple(max(.01, u * (1 - f) + v * f) for u, v in zip(w, p)); k = 1
        l.data[lp.index].color = tuple(max(0., min(1., v * k)) for v in c) + (1,)

def jet_casket(loc, ang):
    """a casket covered in jet beads, with a domed lid"""
    jt = mat('jet', (.006, .006, .008), rough=.08, coat=1.); bd = mat('jetbead', (.012, .012, .016), rough=.05, coat=1.); br = bpy.data.materials['brass']; w, d, h = .24, .15, .085; o = [box((w, d, h), (0, 0, h / 2 + .008), jt, .004), box((w + .014, d + .014, .01), (0, 0, .008), jt, .003)]
    V = []; n = 10
    for x in (-w / 2, w / 2): V += [(x, -d / 2 * math.cos(math.pi * i / n), h + .012 + .045 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    k = n + 1; l = GL._mesh(V, [(i, i + 1, i + 1 + k, i + k) for i in range(n)] + [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1)), (0, k, 2 * k - 1, k - 1)], jt, (0, 0, 0), False, 'lid'); few(l, 9999); o.append(l)
    for i in range(12): x = -w / 2 + .01 + i * (w - .02) / 11; o += [ico(.0058, (x, -d / 2 - .001, z), bd, 1) for z in (.022, h - .004)]
    for i in range(1, 5): z = .022 + i * (h - .026) / 5; o += [ico(.0058, (x, -d / 2 - .001, z), bd, 1) for x in (-w / 2 + .01, w / 2 - .01)]
    for i in range(7): x = -.06 + i * .02; o += [ico(.0062, (x, -d / 2 - .001, .05 + .016 * math.cos(i * math.pi / 3)), bd, 1)]
    o.append(cyl(.011, .006, (0, -d / 2 - .003, h + .004), br, rot=(math.pi / 2, 0, 0), verts=16, bevel=0)); o += [ico(.008, (sx * (w / 2 - .01), sy * (d / 2 - .01), .004), br, 1) for sx in (-1, 1) for sy in (-1, 1)]; return place(o, loc, ang)

def witch_ball(loc, r, col, brass, name):
    """a ball of silvered coloured glass in a turned cup"""
    m = mat(name, col, metal=1., rough=.06, coat=1.); x, y, z = loc; return [GL.turn([(0, 0, 1), (r * .7, 0, 1), (r * .72, .006), (r * .3, .016), (r * .26, .03), (r * .56, .044), (r * .6, .05, 1), (0, .046, 1)], loc, bpy.data.materials['wood'], 28, 2, 'cup'), sph(r, (x, y, z + .034 + r * .92), m), GL.turn([(.013, 0, 1), (.013, .01), (.005, .014, 1), (0, .014, 1)], (x, y, z + .034 + r * 1.9), brass, 14, 1, 'cap')]

def ribbon_candle(loc, h, wax, black, brass):
    """a candle tied with black ribbon, for an anniversary"""
    x, y, z = loc; o = [GL.turn([(0, 0, 1), (.032, 0, 1), (.034, .005), (.016, .012), (.015, .022), (.02, .028, 1), (0, .026, 1)], loc, brass, 22, 2, 'stick'), GL.turn([(.0125, .026, 1), (.0125, .026 + h - .004), (.011, .026 + h, 1), (.004, .024 + h, 1), (0, .024 + h, 1)], loc, wax, 18, 1, 'candle'), GL.turn([(.0135, .03 + h * .3, 1), (.0142, .036 + h * .3), (.0135, .042 + h * .3, 1)], loc, black, 18, 2, 'ribbon'), cyl(.0009, .009, (x, y, z + .028 + h), black, verts=5, bevel=0)]
    zz = z + .036 + h * .3
    for s in (-1, 1): o += [CH.tube(CH.smooth([(x, y - .0145, zz), (x + s * .014, y - .019, zz + .009), (x + s * .023, y - .018, zz + .002), (x + s * .012, y - .017, zz - .004), (x, y - .0145, zz)], 3), [.0018] * 3, black, 5, 'bow'), CH.tube([(x, y - .015, zz), (x + s * .008, y - .018, zz - .022), (x + s * .012, y - .016, zz - .045)], [.0022, .002, .0016], black, 5, 'tail')]
    return o

def candlestick(loc, brass, wax, flame_m, h=.3, c=.18):
    """a turned brass stick, a burning candle with its drips. The flame is a separate glowing thing. Returns (objects, where the flame is)"""
    x, y, z = loc; k = h / .3; o = [GL.turn([(0, 0, 1), (.056, 0, 1), (.059, .006), (.05, .014), (.026, .022), (.017, .036), (.013 , .06), (.02, .075), (.013, .09), (.011, .16 * k), (.018, .18 * k), (.012, .2 * k), (.016, .25 * k), (.027, .27 * k), (.028, .283 * k, 1), (.0135, .284 * k, 1), (0, .28 * k, 1)], loc, brass, 30, 3, 'stick'), GL.turn([(.0125, .28 * k, 1), (.0128, .28 * k + c * .8), (.0118, .28 * k + c - .004), (.0135, .28 * k + c, 1), (.006, .275 * k + c, 1), (0, .275 * k + c, 1)], loc, wax, 20, 2, 'candle')]
    for a, l in ((.5, .05), (2.6, .08), (4.4, .035)): o.append(CH.tube([(x + math.cos(a) * .0122, y + math.sin(a) * .0122, z + .28 * k + c - q) for q in (0, l * .6, l)], [.0022, .0024, .0034], wax, 6, 'drip'))
    zt = z + .28 * k + c; o.append(cyl(.0011, .012, (x, y, zt + .002), mat('wick', (.02, .015, .012), rough=1.), verts=5, bevel=0)); f = GL.turn([(.0005, 0, 1), (.006, .008), (.0066, .016), (.0035, .032), (0, .046, 1)], (x, y, zt + .005), flame_m, 14, 3, 'flame'); f.visible_shadow = False; return o + [f], (x, y, zt + .022)

# ------------------------------------------------------------------------------------------------ the necrophone
def horn(path, rad, m, petals=10, scallop=.05, segs=60):
    """a horn along a path, opening like a morning glory: panels between raised seams, a scalloped rim"""
    P = [Vector(p) for p in path]; n = len(P); V, F = [], []; up = Vector((0, 1, 0)); A = None; q = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad)
    for k, p in enumerate(P):
        t = (P[min(k + 1, n - 1)] - P[max(k - 1, 0)]).normalized(); A = (up if A is None else A); A = (A - t * A.dot(t)).normalized(); B = t.cross(A); w = max(0., (q[k] - .05) / (max(q) - .05)) ** .7
        for i in range(segs): a = 2 * math.pi * i / segs; c = abs(math.sin(a * petals / 2)); r = q[k] * (1 + scallop * w * (c - .6)) + .0035 * w * (c < .12); V.append(tuple(p + (A * math.cos(a) + B * math.sin(a)) * r + t * (scallop * .7 * w * w * q[k] * c)))
    for k in range(n - 1):
        for i in range(segs): j = (i + 1) % segs; F.append((k * segs + i, k * segs + j, (k + 1) * segs + j, (k + 1) * segs + i))
    o = GL._mesh(V, F, m, (0, 0, 0), True, 'horn'); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0025; s.offset = 0; return o

def necrophone(loc, ang, wood, brass):
    """the necrophone: a walnut cabinet with a gold-cloth grille, a needle dial, six stops, and a brass horn that opens into the room. Its front is at -y"""
    dk = mat('necrowood', (.06, .028, .016), rough=.32, tex=gen_textures()['woodv'], scale=1.2, amt=.4, coat=.6); gc = mat('grillecloth', (.36, .24, .1), rough=.95, sheen=.4, tex=gen_textures()['nap'], scale=14, amt=.6); bk = mat('necroblack', (.012, .011, .012), rough=.3, coat=.6)
    o = PF.panel_case((.72, .5, .62), (0, 0, 0), 0, wood, cols=2, kind='doors', pull_m=brass, cornice=.05, plinth=.08) + [box((.68, .46, .4), (0, .01, .82), dk, .008), box((.74, .52, .03), (0, 0, 1.035), wood, .008), box((.4, .012, .24), (-.1, -.2225, .85), bk, .004), box((.37, .01, .21), (-.1, -.2255, .85), gc, .002)]
    for k in range(9): x = -.1 + (k - 4) * .041; o.append(box((.009, .012, .21), (x, -.2315, .85), dk, .002))
    im = Image.new('RGB', (420, 420), (216, 196, 150)); d = ImageDraw.Draw(im); [d.line((210 + (150 if k % 5 else 132) * math.cos(a), 250 - (150 if k % 5 else 132) * math.sin(a), 210 + 172 * math.cos(a), 250 - 172 * math.sin(a)), fill=(40, 24, 16), width=4) for k, a in enumerate(np.linspace(.35, math.pi - .35, 26))]; d.arc((38, 78, 382, 422), 200, 340, fill=(40, 24, 16), width=4); d.line((210, 250, 116, 138), fill=(150, 20, 16), width=7); d.ellipse((194, 234, 226, 266), fill=(40, 24, 16)); d.text((210, 330), '†', font=SYM(70), fill=(40, 24, 16), anchor='mm')
    o += [cyl(.068, .016, (.225, -.228, .89), brass, rot=(math.pi / 2, 0, 0), verts=40, bevel=.003), disc_img(put(im, 'necrodial'), .057, (.225, -.2365, .89), (math.pi / 2, 0, 0), 'necrodial', .35)]
    for k in range(6): x = -.25 + k * .1; o += [GL.turn([(.018, 0, 1), (.018, .004), (.009, .007), (.008, .02), (.014, .026), (.014, .034), (.008, .038, 1), (0, .038, 1)], (0, 0, 0), brass, 18, 2, 'stop')]; aim_z(o[-1], (x, -.22, .68), (x, -1, .68))
    o += [GL.turn([(0, 0, 1), (.075, 0, 1), (.078, .008), (.055, .03), (.036, .042), (.034, .06, 1), (0, .06, 1)], (.06, .1, 1.05), brass, 36, 3, 'collar'), horn(CH.smooth([(.06, .1, 1.1), (.06, .112, 1.22), (.06, .11, 1.36), (.055, .075, 1.5), (.045, 0, 1.6), (.03, -.1, 1.645), (.015, -.2, 1.655)], 6), [.026, .028, .034, .046, .07, .12, .21, .3], horn_brass())]
    o += [rod((.06, .14, 1.05), (.06, .205, 1.42), .008, brass, 10), rod((.06, .205, 1.42), (.06, .1, 1.47), .007, brass, 10)]; return place(o, loc, ang)

# ------------------------------------------------------------------------------------------------ walls: the veil, the clock, the wreath
def veiled(loc_z, x, y, w, h, gilt, m, sg=-1):
    """a portrait on the right-hand wall under black crape: the cloth hangs from the top of the frame in folds and one lower corner of the gilt shows. x: the wall"""
    o = frame_pic(photograph('veiled', 'woman', None, 21), w, h, (x - .004, y, loc_z), (math.pi / 2, 0, -math.pi / 2), gilt, border=.08); W_ = w + .3; zt = loc_z + h / 2 + .1; r = lambda u: 6.283 * (u * 5.5 + .12 * math.sin(u * 9))
    def fn(u, v):
        s = u * 2 - 1; L = h + .2 + .17 * (1 - u) ** 1.6 - .27 * max(0, u - .5) ** 1.2 * 1.6; g = min(1, v * 6); f = math.sin(r(u)) * (.009 + .024 * v) + .008 * math.sin(r(u) * 2.3 + 1); sag = .035 * math.sin(math.pi * ((u * 3) % 1)) * (1 - g); edge = abs(s) ** 16
        return Vector((x - .098 - f * (1 - .5 * edge) + .05 * edge, y - s * W_ / 2 * (.98 + .05 * v), zt - sag - L * v + (.05 * math.sin(math.pi * min(1, v * 9)) if v < .11 else 0) * .12))
    c = PC._grid('veil', 90, 40, fn, m, thick=.003, out=(-1, 0, 0)); o.append(c); [o.append(ico(.013, (x - .085, y - q * W_ / 2 * .98, zt - .004), bpy.data.materials['brass'], 1)) for q in (-.985, -.34, .33, .985)]; return o

def dial_png(name, hour, minute, d_=700):
    im = Image.new('RGB', (d_, d_), (224, 212, 180)); d = ImageDraw.Draw(im); c = d_ / 2; ink = (24, 16, 12); d.ellipse((14, 14, d_ - 15, d_ - 15), outline=ink, width=5); d.ellipse((44, 44, d_ - 45, d_ - 45), outline=ink, width=2)
    for k in range(60): a = k * math.pi / 30; d.line((c + (c - 44) * math.sin(a), c - (c - 44) * math.cos(a), c + (c - (30 if k % 5 else 16)) * math.sin(a), c - (c - (30 if k % 5 else 16)) * math.cos(a)), fill=ink, width=3 if k % 5 else 7)
    for k, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = k * math.pi / 6; q = Image.new('L', (200, 200), 0); ImageDraw.Draw(q).text((100, 100), t, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 56), fill=255, anchor='mm'); q = q.rotate(-math.degrees(a) + (180 if 3 < k < 9 else 0), resample=Image.BICUBIC); im.paste(ink, (int(c + (c - 100) * math.sin(a) - 100), int(c - (c - 100) * math.cos(a) - 100)), q)
    for a, l, w in ((math.radians(30 * (hour % 12) + minute / 2), .5, 20), (math.radians(6 * minute), .76, 13)): x, y = math.sin(a), -math.cos(a); d.polygon([(c - y * w * .4, c + x * w * .4), (c + x * l * c * .72 - y * w, c + y * l * c * .72 + x * w), (c + x * l * c, c + y * l * c), (c + x * l * c * .72 + y * w, c + y * l * c * .72 - x * w), (c + y * w * .4, c - x * w * .4)], fill=ink)
    d.ellipse((c - 17, c - 17, c + 17, c + 17), fill=ink); return put(old(im, 4), name)

def slate_clock(loc, ang, hour=3, minute=0):
    """a black slate mantel clock like a little temple, stopped. Its face is at -y"""
    s = mat('clockslate', (.012, .012, .014), rough=.22, coat=.7); gr = mat('clockgreen', (.03, .075, .055), rough=.2, coat=.7); br = bpy.data.materials['brass']; o = [box((.36, .15, .03), (0, 0, .015), s, .004), box((.33, .13, .02), (0, 0, .04), s, .003), box((.25, .115, .17), (0, 0, .135), s, .003), box((.33, .135, .022), (0, 0, .231), s, .003), box((.29, .12, .016), (0, 0, .25), s, .003)]
    o += [GL.turn([(.014, .05, 1), (.016, .056), (.0125, .062), (.0115, .19), (.0155, .206), (.0165, .2195, 1)], (sx * .141, -.048, 0), gr, 18, 2, 'col') for sx in (-1, 1)]; V = [(-.13, q, .258) for q in (-.05, .05)] + [(.13, q, .258) for q in (-.05, .05)] + [(0, q, .305) for q in (-.05, .05)]; t = GL._mesh(V, [(0, 2, 4), (1, 5, 3), (0, 4, 5, 1), (2, 3, 5, 4), (0, 1, 3, 2)], s, (0, 0, 0), False, 'ped'); few(t, 99); o.append(t)
    o += [aim_z(GL.turn([(.075, 0, 1), (.077, .005), (.07, .012), (.0655, .012, 1)], (0, 0, 0), br, 40, 2, 'bezel'), (0, -.056, .136), (0, -1, .136)), disc_img(dial_png('clockdial', hour, minute), .0675, (0, -.0595, .136), (math.pi / 2, 0, 0), 'clockdial', .4)]; return place(o, loc, ang)

def wreath_png(d_=900):
    """a mourning wreath worked from hair, in its shadow box: loops, coils and flowers, in the greys, browns and reds of one family"""
    S = 2; im = Image.new('RGB', (d_ * S, d_ * S), (205, 192, 160)); d = ImageDraw.Draw(im); r = random.Random(8); C = [(62, 40, 24), (96, 66, 38), (150, 142, 128), (112, 104, 94), (132, 58, 24), (40, 28, 20), (120, 88, 50)]; c = d_ * S / 2
    def strand(pts, col, w): d.line([(x + 5, y + 7) for x, y in pts], fill=(150, 134, 104), width=w + 1); d.line(pts, fill=col, width=w, joint='curve'); d.line([(x - 1, y - 1) for x, y in pts], fill=tuple(min(255, v + 34) for v in col), width=max(1, w // 3))
    def loops(x, y, R_, n, col, a0=0., k=5):
        for i in range(n):
            a = a0 + 2 * math.pi * i / n
            for q in range(k): L = R_ * (1 - .13 * q); w_ = .42 - .06 * q; strand([(x + L * math.sin(t) * math.cos(a + w_ * math.sin(2 * t)), y + L * math.sin(t) * math.sin(a + w_ * math.sin(2 * t))) for t in np.linspace(0, math.pi, 22)], col, 3)
    for i in range(46):
        a = math.radians(-60 + 300 * i / 45) + math.pi / 2 + math.pi / 6 * 0; a = math.radians(120 + 300 * i / 45); R_ = c * .56 + r.uniform(-24, 24); loops(c + R_ * math.cos(a), c + R_ * math.sin(a), r.uniform(70, 120), r.choice((4, 5, 6)), r.choice(C), r.uniform(0, 6), 3)
    for i in range(11): a = math.radians(135 + 270 * i / 10); R_ = c * .57; x, y = c + R_ * math.cos(a), c + R_ * math.sin(a); col = C[(i * 3) % 7]; loops(x, y, 128 if i % 2 else 104, 7, col, i, 5); loops(x, y, 60, 6, C[(i * 3 + 2) % 7], i + .4, 3); [d.ellipse((x + 14 * math.cos(q) - 7, y + 14 * math.sin(q) - 7, x + 14 * math.cos(q) + 7, y + 14 * math.sin(q) + 7), fill=(236, 230, 214)) for q in np.linspace(0, 6.28, 7)[:-1]]
    im = im.resize((d_, d_), Image.LANCZOS); d = ImageDraw.Draw(im); d.text((d_ / 2, d_ * .5), 'In Memory', font=FELL('i', 88), fill=(60, 40, 26), anchor='mm'); return put(old(im, 6), 'wreath')

def coals(cx, cy, z, w, d_, live, dead, seed=2, n=46):
    """a banked fire: a heap of coals, black on top and red in the cracks"""
    r = random.Random(seed); o, h = [], []
    for k in range(n): x, y = r.uniform(-1, 1), r.uniform(-1, 1); zz = z + .06 * (1 - x * x) * (1 - y * y * .5) * r.uniform(.3, 1.1); q = ico(r.uniform(.02, .036), (cx + x * d_ / 2, cy + y * w / 2, zz), dead, 1, (1, r.uniform(.8, 1.3), r.uniform(.6, .9)), .5, k); q.rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), 0); o.append(q)
    for k in range(n // 2): x, y = r.uniform(-.9, .9), r.uniform(-.92, .92); q = ico(r.uniform(.022, .034), (cx + x * d_ / 2, cy + y * w / 2, z + .022 * (1 - x * x) + .012), live, 1, (1, 1.2, .7), .5, k + 90); q.visible_shadow = False; h.append(q)
    return o, h

# ------------------------------------------------------------------------------------------------ the sky, on ceilings, walls and paper
def stars():
    raw = re.search(r'PEC_STARS\s*=\s*\[([^\]]*)\]', open(os.path.join(HERE, '..', 'assets', 'sky-stars.js')).read()).group(1); return np.array([float(v) for v in raw.split(',') if v.strip()]).reshape(-1, 4) / 100        # RA, Dec in degrees, magnitude, colour
ZODIAC = {   # the twelve signs' own stars, RA and Dec (J2000, degrees), and how they are joined
 'Aries': ([(31.79, 23.46), (28.66, 20.81), (28.38, 19.29), (42.5, 27.26)], ((3, 0), (0, 1), (1, 2))),
 'Taurus': ([(68.98, 16.51), (81.57, 28.61), (84.41, 21.14), (67.15, 19.18), (64.95, 15.63), (60.17, 12.49), (65.73, 17.54)], ((0, 2), (3, 1), (3, 6), (6, 4), (4, 0), (4, 5))),
 'Gemini': ([(113.65, 31.89), (116.33, 28.03), (99.43, 16.4), (100.98, 25.13), (95.74, 22.51), (93.72, 22.51), (110.03, 21.98), (106.03, 20.57), (107.78, 30.25), (116.11, 24.4)], ((0, 8), (8, 3), (3, 4), (4, 5), (1, 9), (9, 6), (6, 7), (7, 2), (0, 1))),
 'Cancer': ([(134.62, 11.86), (131.17, 18.15), (130.82, 21.47), (131.67, 28.76), (124.13, 9.19)], ((0, 1), (1, 2), (2, 3), (1, 4))),
 'Leo': ([(152.09, 11.97), (151.83, 16.76), (154.99, 19.84), (154.17, 23.42), (148.19, 26.01), (146.46, 23.77), (168.53, 20.52), (168.56, 15.43), (177.26, 14.57)], ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 8), (8, 7), (7, 0), (6, 7))),
 'Virgo': ([(201.3, -11.16), (190.42, -1.45), (193.9, 3.4), (195.54, 10.96), (203.67, -.6), (184.98, -.67), (177.67, 1.76), (197.49, -5.54), (214., -6.)], ((6, 5), (5, 1), (1, 2), (2, 3), (1, 7), (7, 0), (2, 4), (4, 8))),
 'Libra': ([(222.72, -16.04), (229.25, -9.38), (233.88, -14.79), (226.02, -25.28)], ((0, 1), (1, 2), (0, 2), (0, 3))),
 'Scorpio': ([(247.35, -26.43), (241.36, -19.81), (240.08, -22.62), (239.71, -26.11), (245.3, -25.59), (248.97, -28.22), (252.54, -34.29), (252.97, -38.05), (253.65, -42.36), (258.04, -43.24), (264.33, -43.), (266.9, -40.13), (265.62, -39.03), (263.4, -37.1)], ((1, 2), (2, 3), (2, 4), (4, 0), (0, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13))),
 'Sagittarius': ([(276.04, -34.38), (275.25, -29.83), (276.99, -25.42), (283.82, -26.3), (285.65, -29.88), (281.41, -26.99), (286.74, -27.67), (271.45, -30.42)], ((7, 1), (1, 0), (0, 4), (4, 6), (6, 3), (3, 5), (5, 2), (2, 1), (5, 4), (7, 0))),
 'Capricorn': ([(304.51, -12.54), (305.25, -14.78), (311.52, -25.27), (312.96, -26.92), (321.67, -22.41), (326.76, -16.13), (325.02, -16.66), (316.49, -17.23)], ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 1))),
 'Aquarius': ([(331.45, -.32), (322.89, -5.57), (311.92, -9.5), (335.41, -1.39), (337.21, -.02), (338.84, -.12), (343.15, -7.58), (343.66, -15.82)], ((2, 1), (1, 0), (0, 3), (3, 4), (4, 5), (5, 6), (6, 7))),
 'Pisces': ([(30.51, 2.76), (22.87, 15.35), (26.35, 9.16), (15.74, 7.89), (12.17, 7.59), (359.83, 6.86), (354.99, 5.63), (351.99, 6.38), (349.29, 3.28), (351.73, 1.26), (355.51, 1.78)], ((1, 2), (2, 0), (0, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 6)))}
def ecliptic(ra, dec): a, d, e = np.radians(ra), np.radians(dec), math.radians(23.44); b = np.arcsin(np.sin(d) * math.cos(e) - np.cos(d) * math.sin(e) * np.sin(a)); return np.degrees(np.arctan2(np.sin(a) * math.cos(e) + np.tan(d) * math.sin(e), np.cos(a))), np.degrees(b)
def _star(im, x, y, r, col, rays=False):
    q = 16; c = tuple(int(v) for v in col[::-1])
    if rays: [cv2.fillPoly(im, [np.int32([[(x + r * 2.5 * math.cos(a)) * q, (y + r * 2.5 * math.sin(a)) * q], [(x + r * .5 * math.cos(a + .8)) * q, (y + r * .5 * math.sin(a + .8)) * q], [(x + r * .5 * math.cos(a - .8)) * q, (y + r * .5 * math.sin(a - .8)) * q]])], c, cv2.LINE_AA, 4) for a in np.arange(8) * math.pi / 4]
    cv2.circle(im, (int(x * q), int(y * q)), int(r * q), c, -1, cv2.LINE_AA, 4)

def zodiac_ceiling(w=4.3, px=3000, ecl=1.42):
    """the ceiling: every star a Boston sky can show, in gold leaf on midnight blue, laid out round the pole of the ecliptic so that the twelve signs stand in a ring round the room, over the brass
    circle on the floor. Each sign's stars are joined, and its mark is beside it"""
    g = np.random.default_rng(7); n = cv2.resize(g.normal(0, 1, (22, 22)).astype(np.float32), (px, px), interpolation=cv2.INTER_CUBIC) + .5 * cv2.resize(g.normal(0, 1, (90, 90)).astype(np.float32), (px, px), interpolation=cv2.INTER_CUBIC); im = np.clip(np.array([62, 26, 12])[None, None] * (1 + .13 * n[..., None]), 0, 255).astype(np.uint8); k = px / w; c = px / 2; gold = (214, 164, 74); dim = (128, 100, 58)
    def at(ra, dec): l, b = ecliptic(ra, dec); r = (90 - b) / 90 * ecl * k; return c + r * np.cos(np.radians(l)), c + r * np.sin(np.radians(l))        # as it is seen from below: eastward is clockwise
    for r_, t in ((ecl - .165, 3), (ecl + .165, 3), (.3, 3), (.315, 2)): cv2.circle(im, (int(c), int(c)), int(r_ * k), dim[::-1], t, cv2.LINE_AA)
    for q in range(12): a = q * math.pi / 6; cv2.line(im, (int(c + (ecl - .165) * k * math.cos(a)), int(c - (ecl - .165) * k * math.sin(a))), (int(c + (ecl + .165) * k * math.cos(a)), int(c - (ecl + .165) * k * math.sin(a))), dim[::-1], 3, cv2.LINE_AA)
    own = set()
    for name, (P, J) in ZODIAC.items():
        X = [at(*p) for p in P]; [cv2.line(im, tuple(int(v) for v in X[a]), tuple(int(v) for v in X[b]), (70, 124, 168), 3, cv2.LINE_AA) for a, b in J]
    for ra, dec, mag, _ in stars():
        x, y = at(ra, dec)
        if 6 < x < px - 6 and 6 < y < px - 6: r_ = max(2.2, 10.5 - 1.95 * mag) * px / 3000; _star(im, x, y, r_, gold, mag < 2.1)
    for a in np.arange(16) * math.pi / 8: cv2.line(im, (int(c + .11 * k * math.cos(a)), int(c + .11 * k * math.sin(a))), (int(c + (.27 if int(round(a / (math.pi / 8))) % 2 == 0 else .2) * k * math.cos(a)), int(c + (.27 if int(round(a / (math.pi / 8))) % 2 == 0 else .2) * k * math.sin(a))), gold[::-1], 7, cv2.LINE_AA)
    pim = Image.fromarray(im[..., ::-1]); d = ImageDraw.Draw(pim)
    for q, (name, (P, J)) in enumerate(ZODIAC.items()): X = np.array([at(*p) for p in P]); m = X.mean(0) - c; a = math.atan2(-m[1], m[0]); r_ = (ecl + .3) * k; d.text((c + r_ * math.cos(a), c - r_ * math.sin(a)), SIGNS[q], font=SYM(112 * px / 3000), fill=gold, anchor='mm')
    return put(pim, 'zodiacsky')

def wheel_png(px=1400):
    """the horoscope wheel: twelve houses, the twelve signs round the rim, the family's planets, and the sun in the middle"""
    im = Image.new('RGB', (px, px), (218, 203, 166)); d = ImageDraw.Draw(im); c = px / 2; ink = (44, 28, 20); red = (126, 26, 22); bl = (30, 44, 84); C = lambda r, **k: d.ellipse((c - r, c - r, c + r, c + r), **k)
    C(c - 8, fill=bl); C(c * .97, outline=(200, 160, 80), width=5); C(c * .75, fill=(218, 203, 166), outline=(200, 160, 80), width=6)
    for k in range(12):
        a = math.radians(k * 30); d.line((c + c * .75 * math.cos(a), c - c * .75 * math.sin(a), c + c * .97 * math.cos(a), c - c * .97 * math.sin(a)), fill=(200, 160, 80), width=5); b = a + math.radians(15); d.text((c + c * .86 * math.cos(b), c - c * .86 * math.sin(b)), SIGNS[k], font=SYM(118), fill=(224, 186, 104), anchor='mm')
        d.line((c + c * .3 * math.cos(a + .12), c - c * .3 * math.sin(a + .12), c + c * .75 * math.cos(a + .12), c - c * .75 * math.sin(a + .12)), fill=ink, width=5 if k % 3 == 0 else 2); d.text((c + c * .36 * math.cos(b + .12), c - c * .36 * math.sin(b + .12)), str(k + 1), font=FELL('r', 54), fill=ink, anchor='mm')
    for k in range(72): a = math.radians(k * 5); d.line((c + c * .75 * math.cos(a), c - c * .75 * math.sin(a), c + c * (.72 if k % 2 else .7) * math.cos(a), c - c * (.72 if k % 2 else .7) * math.sin(a)), fill=ink, width=2)
    pl = [('☽', 24, .6), ('☿', 71, .55), ('♀', 96, .62), ('♂', 163, .57), ('♃', 208, .61), ('♄', 262, .55), ('♅', 305, .62), ('♆', 341, .56)]
    for i, (_, a, r) in enumerate(pl):
        for (_, b, q) in pl[i + 2::3]: d.line((c + c * .29 * math.cos(math.radians(a)), c - c * .29 * math.sin(math.radians(a)), c + c * .29 * math.cos(math.radians(b)), c - c * .29 * math.sin(math.radians(b))), fill=red if i % 2 else bl, width=4)
    [d.text((c + c * r * math.cos(math.radians(a)), c - c * r * math.sin(math.radians(a))), s, font=SYM(92), fill=ink, anchor='mm') for s, a, r in pl]; C(c * .3, outline=ink, width=5)
    for k in range(16): a = k * math.pi / 8; d.polygon([(c + c * .09 * math.cos(a - .19), c + c * .09 * math.sin(a - .19)), (c + c * (.2 if k % 2 == 0 else .15) * math.cos(a), c + c * (.2 if k % 2 == 0 else .15) * math.sin(a)), (c + c * .09 * math.cos(a + .19), c + c * .09 * math.sin(a + .19))], fill=(190, 138, 48))
    C(c * .095, fill=(206, 156, 60), outline=ink, width=4); return put(old(im, 12), 'wheel')

FIGS = {'winter': (((88.79, 7.41), (81.28, 6.35), (83., -.3), (84.05, -1.2), (85.19, -1.94), (86.94, -9.67), (78.63, -8.2), (83., -.3)), ((88.79, 7.41), (85.19, -1.94)), ((68.98, 16.51), (84.41, 21.14)), ((67.15, 19.18), (81.57, 28.61)), ((113.65, 31.89), (100.98, 25.13), (95.74, 22.51)), ((116.33, 28.03), (110.03, 21.98), (99.43, 16.4)), ((79.17, 46.), (89.88, 44.95), (89.93, 37.21), (81.57, 28.61), (74.25, 33.17), (79.17, 46.)), ((101.29, -16.72), (95.67, -17.96)), ((101.29, -16.72), (107.1, -26.39), (104.66, -28.97))),
        'summer': (((310.36, 45.28), (305.56, 40.26), (292.68, 27.96)), ((296.24, 45.13), (305.56, 40.26), (311.55, 33.97)), ((279.23, 38.78), (281.19, 37.6), (282.52, 33.36), (284.74, 32.69)), ((297.7, 8.87), (296.56, 10.61)), ((297.7, 8.87), (298.83, 6.41)), ((213.92, 19.18), (221.25, 27.07), (218.02, 38.31), (225.49, 40.39), (228.88, 33.31), (221.25, 27.07)), ((247.35, -26.43), (240.08, -22.62)), ((247.35, -26.43), (252.54, -34.29), (253.65, -42.36))),
        'both': (((165.93, 61.75), (165.46, 56.38), (178.46, 53.69), (183.86, 57.03), (193.51, 55.96), (200.98, 54.93), (206.89, 49.31)), ((183.86, 57.03), (165.93, 61.75)), ((2.29, 59.15), (10.13, 56.54), (14.18, 60.72), (21.45, 60.24), (28.6, 63.67)), ((37.95, 89.26), (263.05, 86.59), (251.49, 82.04), (236.01, 77.79), (222.68, 74.16), (230.18, 71.83), (244.38, 75.76), (236.01, 77.79)))}
def sky_chart(name, lst, title, seed=1, w=1200, h=960):
    """a chart of the whole sky over Boston at one sidereal hour, drawn by hand and pricked with a pin. name 'none': a sky that isn't ours, its figures marked only with initials"""
    im = Image.new('RGB', (w, h), (224, 211, 178)); d = ImageDraw.Draw(im); ink = (34, 38, 66); fa = (166, 158, 138); cx, cy, R_ = w / 2, h * .475, h * .42; r = random.Random(seed); d.rectangle((16, 16, w - 17, h - 17), outline=ink, width=5); d.rectangle((28, 28, w - 29, h - 29), outline=ink, width=2)
    for q in (1 / 3, 2 / 3): d.ellipse((cx - R_ * q, cy - R_ * q, cx + R_ * q, cy + R_ * q), outline=fa, width=2)
    for k in range(12): a = k * math.pi / 6; d.line((cx, cy, cx + R_ * math.cos(a), cy + R_ * math.sin(a)), fill=fa, width=2)
    d.ellipse((cx - R_, cy - R_, cx + R_, cy + R_), outline=ink, width=5); d.ellipse((cx - R_ - 9, cy - R_ - 9, cx + R_ + 9, cy + R_ + 9), outline=ink, width=2)
    def at(ra, dec):
        H, e, f = math.radians(lst * 15 - ra), math.radians(dec), math.radians(42.36); al = math.asin(math.sin(e) * math.sin(f) + math.cos(e) * math.cos(f) * math.cos(H)); az = math.atan2(-math.sin(H) * math.cos(e), math.sin(e) * math.cos(f) - math.cos(e) * math.sin(f) * math.cos(H)); q = (math.pi / 2 - al) / (math.pi / 2) * R_; return cx - q * math.sin(az), cy - q * math.cos(az), al
    def dot(x, y, q): d.ellipse((x - q, y - q, x + q, y + q), fill=ink); d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=(250, 244, 222))
    if name != 'none':
        for F in FIGS[name] + FIGS['both']:
            X = [at(*p) for p in F]
            for a, b in zip(X, X[1:]):
                if a[2] > 0 and b[2] > 0: d.line((a[0], a[1], b[0], b[1]), fill=(120, 48, 34), width=3)
        for ra, dec, mag, _ in stars():
            x, y, al = at(ra, dec)
            if al > .02: dot(x, y, max(2, 9 - 1.75 * mag))
    else:
        for k in range(210): a, q = r.uniform(0, 6.28), R_ * math.sqrt(r.random()) * .98; dot(cx + q * math.cos(a), cy + q * math.sin(a), r.choice((2, 2, 2.5, 3, 4)))
        for k, t in enumerate(('A. P.', 'T. P.', 'H.', 'D.', 'C.', 'P.')):
            a = k * 1.05 + .3; x, y = cx + R_ * .56 * math.cos(a), cy + R_ * .56 * math.sin(a); P = [(x, y)]
            for _ in range(r.randint(4, 6)): x += r.uniform(-74, 74); y += r.uniform(-58, 58); P.append((x, y))
            d.line(P, fill=(120, 48, 34), width=3); [dot(u, v, r.choice((5, 6, 8))) for u, v in P]; d.text((P[-1][0] + 14, P[-1][1] - 40), t, font=FELL('i', 38), fill=ink)
    if title: d.text((cx, h - 58), title, font=FELL('i', 48), fill=ink, anchor='mm')
    return put(old(im, seed + 20), 'chart-' + name)

# ------------------------------------------------------------------------------------------------ Celandine's instruments
def telescope(at_, aimed, wood, brass):
    """a brass refractor on a wooden tripod: a tapering tube in bands, a dew cap, a finder, a focusing knob, the eyepiece at a height you could stoop to. at_: the head of the tripod; aimed: the way it looks"""
    tb = mat('tubebrass', (.68, .45, .16), metal=1, rough=.2, tex=gen_textures()['scratch'], scale=2, amt=.12); dk = mat('scopedark', (.015, .014, .014), rough=.4, coat=.3); x, y, z = at_; n = Vector(aimed).normalized(); c = Vector(at_) + Vector((0, 0, .1)); o = []
    for k in range(3):
        a = k * 2 * math.pi / 3 + .35; f = (x + .47 * math.cos(a), y + .47 * math.sin(a), 0); s = Vector((-math.sin(a), math.cos(a), 0)) * .024
        for q in (-1, 1): o.append(rod(tuple(Vector((x + .045 * math.cos(a), y + .045 * math.sin(a), z - .03)) + s * q), tuple(Vector((x + .27 * math.cos(a), y + .27 * math.sin(a), z * .48)) + s * q * .7), .0125, wood, 10))
        o += [rod((x + .24 * math.cos(a), y + .24 * math.sin(a), z * .54), f, .0135, wood, 10), aim_z(GL.turn([(.004, 0, 1), (.012, .03), (.0165, .075), (.0165, .1, 1), (0, .1, 1)], (0, 0, 0), brass, 14, 2, 'ferrule'), f, (x, y, z)), box((.07, .034, .03), (x + .26 * math.cos(a), y + .26 * math.sin(a), z * .5), brass, .004, rot=(0, 0, a + math.pi / 2)), rod((x, y, z * .52), (x + .235 * math.cos(a), y + .235 * math.sin(a), z * .52), .004, brass, 8)]
    o += [cyl(.016, .02, (x, y, z * .52), brass, verts=16), GL.turn([(0, -.05, 1), (.052, -.05, 1), (.056, -.04), (.05, -.012), (.03, 0), (.02, .02), (.02, .06), (.03, .07, 1), (0, .07, 1)], at_, brass, 28, 3, 'head')]
    side = n.cross(Vector((0, 0, 1))).normalized(); o += [rod(tuple(c + side * .072), tuple(c - side * .072), .018, brass, 18), ico(.02, tuple(c + side * .085), brass, 2)]
    P = [(.026, -.62, 1), (.027, -.5, 1), (.034, -.495, 1), (.034, -.36, 1), (.05, -.35), (.053, -.33, 1), (.053, -.04, 1), (.058, -.035), (.058, .035), (.054, .04, 1), (.058, .42, 1), (.062, .425), (.062, .45), (.058, .455, 1), (.062, .78, 1), (.069, .785), (.069, .8, 1), (.069, .955), (.073, .96), (.073, .975, 1), (.066, .975, 1), (.062, .8, 1)]
    o += [aim_z(GL.turn(P, (0, 0, 0), tb, 40, 2, 'tube'), c, c + n), aim_z(cyl(.0615, .006, (0, 0, 0), GL.glass_m('clearglass', (.62, .68, .66)), verts=32, bevel=0), c + n * .82, c + n * 2), aim_z(GL.turn([(0, 0, 1), (.02, 0, 1), (.0245, .012), (.0225, .035), (.0275, .045), (.0275, .055, 1), (0, .055, 1)], (0, 0, 0), dk, 24, 2, 'eyepiece'), c - n * .665, c + n)]
    u = n.cross(side).normalized() * (-1 if n.cross(side).z < 0 else 1); f0 = c + u * .096; o.append(aim_z(GL.turn([(0, -.4, 1), (.011, -.4, 1), (.011, -.36), (.0155, -.355, 1), (.0155, -.05), (.019, -.045), (.019, .0, 1), (.015, -.002, 1), (0, -.02, 1)], (0, 0, 0), tb, 20, 2, 'finder'), f0, f0 + n)); o += [rod(tuple(c + u * .05 + n * q), tuple(f0 + n * q), .006, brass, 8) for q in (-.32, -.1)]
    k = c - n * .43 + side * .034; o += [rod(tuple(k), tuple(k + side * .03), .005, brass, 8), rod(tuple(k + side * .028), tuple(k + side * .042), .017, brass, 20)]; return o

def armillary(loc, wood, brass, r=.29):
    """an armillary sphere: a horizon ring on a turned stand, the meridian, the tropics and polar circles, the band of the zodiac tilted across them, and the earth in the middle"""
    x, y, z = loc; h = z; o = [GL.turn([(0, 0, 1), (.17, 0, 1), (.178, .012), (.16, .03), (.09, .045), (.045, .07), (.03, .1), (.042, .16), (.05, .24), (.028, .36), (.024, h * .6), (.036, h * .64), (.03, h * .68), (.05, h * .72), (.03, h - r - .06), (.045, h - r - .04), (.02, h - r - .012, 1), (0, h - r - .012, 1)], (x, y, 0), wood, 36, 3, 'stand')]
    def band(R_, w, t, m, rot, off=0.): q = GL.turn([(R_, off - w / 2, 1), (R_ + t, off - w / 2, 1), (R_ + t, off + w / 2, 1), (R_, off + w / 2, 1), (R_, off - w / 2, 1)], (0, 0, 0), m, 72, 1, 'band'); q.rotation_euler = rot; return q
    lat = lambda a: (r * .965 * math.cos(math.radians(a)), r * .965 * math.sin(math.radians(a))); S = []; S.append(band(r * .97, .013, .003, brass, (0, 0, 0)))
    for a in (23.44, -23.44, 66.56, -66.56): q, s = lat(a); S.append(band(q, .008, .003, brass, (0, 0, 0), s))
    S += [band(r * .985, .009, .003, brass, (math.pi / 2, 0, k * math.pi / 2)) for k in (0, 1)]; im = Image.new('RGB', (2400, 90), (206, 188, 142)); d = ImageDraw.Draw(im); [d.text((k * 200 + 100, 44), SIGNS[k], font=SYM(70), fill=(40, 26, 18), anchor='mm') or d.line((k * 200, 0, k * 200, 90), fill=(90, 50, 30), width=5) for k in range(12)]
    zb = GL.turn([(r * 1.0, -.021, 1), (r * 1.0, .021, 1)], (0, 0, 0), imgmat('zodband-m', put(im, 'zodband'), .5), 72, 1, 'zodband', uv=(-.021, .021)); zb.rotation_euler = (math.radians(23.44), 0, 0); zi = band(r * .988, .043, .0025, brass, (math.radians(23.44), 0, 0)); S += [zb, zi, rod((0, 0, -r * 1.05), (0, 0, r * 1.05), .0035, brass, 8), ico(.009, (0, 0, r * 1.06), brass, 1), ico(.009, (0, 0, -r * 1.06), brass, 1)]
    e = sph(.048, (0, 0, 0), imgmat('earthglobe-m', os.path.join(HERE, 'room3d-art', 'globe-map.jpg'), .35)); S.append(e); bpy.context.view_layer.update(); T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Rotation(math.radians(90 - 42.36), 4, 'X')
    for q in S: q.matrix_world = T @ q.matrix_world
    m = band(r * 1.055, .012, .005, brass, (math.pi / 2, 0, 0)); m.location = (x, y, z); m.rotation_euler = (math.pi / 2, 0, .5 + math.pi / 2); H = GL.turn([(r * 1.09, -.004, 1), (r * 1.2, -.004, 1), (r * 1.2, .004, 1), (r * 1.09, .004, 1), (r * 1.09, -.004, 1)], (x, y, z), wood, 72, 1, 'horizon'); o += [m, H]
    for k in range(4): a = k * math.pi / 2 + .5 + math.pi / 4; c, s = math.cos(a), math.sin(a); o.append(CH.tube(CH.smooth([(x + c * q, y + s * q, z + zz) for q, zz in ((.02, -r - .05), (r * .7, -r * .93), (r * 1.1, -r * .5), (r * 1.15, -.004))], 5), [.008, .007, .006, .007], brass, 8, 'arm'))
    return o + S

def meteorites(x, y0, y1, z, n=5, seed=5):
    m = mat('meteorite', (.045, .035, .03), rough=.5, metal=.35, tex=gen_textures()['plaster'], scale=7, amt=.6, bump=.6); r = random.Random(seed); o = []
    for k in range(n): s = r.uniform(.034, .062); q = ico(s, (x, y0 + (y1 - y0) * (k + .5) / n, z + s * .72), m, 4, (1.05, r.uniform(1.05, 1.4), .85), .55, k + 3); o.append(q); q.rotation_euler = (0, 0, r.uniform(0, 3))
    for q in o:
        for v in q.data.vertices: v.co *= 1 - .13 * max(0, noise.noise(v.co * 46) - .12) * 2
    return o

def ephemeris_pages():
    """two pages of a printed ephemeris: the planets' marks along the top, columns of figures, and one line ringed in red"""
    r = random.Random(1871); out = []
    for side in 'lr':
        im = Image.new('RGB', (900, 1240), (226, 214, 184)); d = ImageDraw.Draw(im); ink = (44, 34, 30); d.text((450, 72), 'EPHEMERIS', font=FELL('c', 62), fill=ink, anchor='mm'); d.line((60, 112, 840, 112), fill=ink, width=4)
        for k, s in enumerate(('', '☉', '☽', '☿', '♀', '♂', '♃', '♄')):
            x = 60 + k * 98; d.text((x + 44, 152), s, font=SYM(46), fill=ink, anchor='mm'); d.line((x, 118, x, 1190), fill=(120, 100, 80), width=2)
            for q in range(31): y = 206 + q * 32; d.text((x + 46, y), str(q + 1) if k == 0 else '%d %02d' % (r.randint(0, 29), r.randint(0, 59)), font=FELL('r', 28), fill=ink, anchor='mm')
        d.line((60, 182, 840, 182), fill=ink, width=2); d.line((840, 118, 840, 1190), fill=(120, 100, 80), width=2)
        if side == 'r': q = 206 + 17 * 32; [d.arc((52 - j, q - 25 - j, 846 + j, q + 23 + j), 6, 372, fill=(160, 22, 20), width=5) for j in (0, 3)]
        out.append(put(old(im, 30 + len(out)), 'ephem-' + side))
    return out

def open_book(loc, ang, pages, w=.2, h=.275, cover=(.16, .03, .03), thick=.03):
    """a book lying open: two blocks of pages that swell from the gutter, on boards. The reader is at -y"""
    lt = mat('bookcover%d' % (len(bpy.data.materials)), cover, rough=.5, coat=.2); pg = mat('pageedge', (.6, .52, .36), rough=.9); o = [box((w * 2 + .024, h + .018, .006), (0, 0, .003), lt, .002)]; H = lambda t: .006 + thick * (.32 + .68 * math.sin(min(1, t * 2.6) * math.pi / 2)) * (1 - .32 * t * t) * (1 if t > .001 else .75)
    for s, p in ((-1, pages[0]), (1, pages[1])):
        o.append(PC._grid('page', 18, 1, lambda u, v, s=s: Vector((s * (1 - u if s < 0 else u) * w, (v - .5) * h, H(1 - u if s < 0 else u))), imgmat('page-m', p, .85), out=(0, 0, 1)))
        T_ = [k / 18 for k in range(19)]; V = [(s * t * w, y, zz) for y in (-h / 2, h / 2) for t in T_ for zz in (.006, H(t))]; n = 38; F = [(b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2) for b in (0, n) for k in range(18)] + [(36, 37, 37 + n, 36 + n)]; q = GL._mesh(V, F, pg, (0, 0, 0), False, 'edge'); q.modifiers.new('s', 'SOLIDIFY').thickness = .0008; o.append(q)
    return place(o, loc, ang)

def astrolabe(loc, ang, brass):
    """a brass astrolabe lying flat: the engraved plate, the pierced net of stars over it, the rule and the ring"""
    im = np.zeros((900, 900, 3), np.uint8); im[:] = (58, 128, 176); c = 450; dk = (20, 40, 58); A = cv2.LINE_AA; [cv2.circle(im, (c, c), r, dk, t, A) for r, t in ((440, 5), (392, 3), (360, 5))]; [cv2.line(im, (int(c + 392 * math.cos(a)), int(c + 392 * math.sin(a))), (int(c + (436 if k % 5 else 410) * math.cos(a)), int(c + (436 if k % 5 else 410) * math.sin(a))), dk, 3 if k % 5 == 0 else 1, A) for k, a in enumerate(np.linspace(0, 2 * math.pi, 121)[:-1])]
    [cv2.ellipse(im, (c, int(c - 60 - k * 22)), (int(330 - k * 38), int(330 - k * 38)), 0, 0, 360, dk, 2, A) for k in range(8)]; m = np.zeros((900, 900), np.uint8); cv2.circle(m, (c, c), 358, 255, -1); q = im.copy(); q[:] = (58, 128, 176); im[m == 0] = np.where((im[m == 0] == im[m == 0]), im[m == 0], 0); p = os.path.join(TEX, 'med-astrolabe.png'); cv2.imwrite(p, im)
    o = [cyl(.09, .008, (0, 0, .004), brass, verts=56, bevel=.0015), disc_img(p, .0875, (0, 0, .0083), (0, 0, 0), 'astrolabe', .3), torus(.05, .0028, (0, .012, .0105), brass, seg=40, minor=6), torus(.07, .0025, (0, 0, .0105), brass, seg=48, minor=6)]
    for k in range(9): a = k * .7 + .2; r = .05 + .02 * (k % 2); o.append(rod((r * math.cos(a), r * math.sin(a), .0108), ((r - .022) * math.cos(a + .25), (r - .022) * math.sin(a + .25), .0112), .0032, brass, 6, .0004))
    o += [box((.165, .009, .0025), (0, 0, .0145), brass, .0008, rot=(0, 0, .7)), cyl(.007, .016, (0, 0, .01), brass, verts=14, bevel=.001), box((.03, .02, .006), (0, .097, .004), brass, .002), torus(.0145, .0022, (0, .119, .0035), brass, seg=26, minor=6)]; return place(o, loc, ang)

def quill(loc, ang, ink_glass=True):
    """a goose quill standing in a glass inkwell"""
    x, y, z = loc; q = mat('quillwhite', (.6, .56, .47), rough=.75); sh = mat('quillshaft', (.55, .43, .24), rough=.4); ik = mat('inkblack', (.006, .007, .012), rough=.1, coat=1.); g = GL.glass_m('clearglass', (.62, .68, .66)); o = [GL.turn([(.0, 0, 1), (.027, 0, 1), (.029, .004), (.027, .03), (.013, .038), (.012, .046), (.0155, .049, 1), (.011, .049, 1), (.01, .04, 1)], loc, g, 24, 2, 'well'), GL.turn([(0, .004, 1), (.0245, .004, 1), (.0245, .024, 1), (0, .024, 1)], loc, ik, 20, 1, 'ink')]
    a = Vector((x, y, z + .02)); d = Vector((math.cos(ang) * .5, math.sin(ang) * .5, 1)).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); P = [tuple(a + d * t + s * (.02 * (t / .25) ** 2)) for t in np.linspace(0, .25, 9)]; o.append(CH.tube(P, [.0021, .0018, .0006], sh, 6, 'shaft')); V, F = [], []
    for k in range(17): t = .075 + .185 * k / 16; p = a + d * t + s * (.02 * (t / .25) ** 2); w = .0165 * math.sin(math.pi * min(1, (k + 1) / 9) / 2) * (1 - max(0, (k - 11) / 5.2)) ** .6; V += [tuple(p + s * w - d * .012), tuple(p), tuple(p - s * w * .62 - d * .012)]
    F = [q_ for k in range(16) for q_ in ((3 * k, 3 * k + 1, 3 * k + 4, 3 * k + 3), (3 * k + 1, 3 * k + 2, 3 * k + 5, 3 * k + 4))]; v = GL._mesh(V, F, q, (0, 0, 0), True, 'vane'); v.modifiers.new('s', 'SOLIDIFY').thickness = .0008; o.append(v); return o

def shawl(at_, ang, m, frm, w=.5, top=1.02, front=.34, back=.62, depth=.05):
    """a shawl hung over the back of a chair, long behind and short in front, with a knotted fringe. The chair faces +y (as balloon_chair's does); its back is at y = by"""
    by = -.262; L = front + back
    def fn(u, v):
        s = u * 2 - 1; q = v * L; f = .5 * math.sin(s * 9 + 1) + .5 * math.sin(s * 17 + 2.2); cp = top - .055 * s * s - .02 * abs(s) ** 3; x = s * w / 2 * (1 - .05 * math.sin(math.pi * min(1, q / front)))
        if q < front: k = front - q; return Vector((x, by + depth * .55 + min(1, k / .05) * .012 + f * .014 * min(1, k / .12) + (.08 * max(0, top - k - .0 - .56 < 0) if False else 0), cp - k))
        k = q - front; return Vector((x * (1 + .1 * k / back), by - depth * .5 - min(1, k / .05) * .014 - .05 * k - f * .022 * min(1, k / .12) * (.6 + k), cp - k))
    o = [PC._grid('shawl', 54, 56, fn, m, thick=.0035)]
    for v in (0, 1):
        for k in range(38): p = fn((k + .5) / 38, v); o.append(CH.tube([tuple(p), tuple(p + Vector((.002 * math.sin(k * 3), -.004 if v else .003, -.03))), tuple(p + Vector((.004 * math.sin(k * 5), -.004 if v else .003, -.062)))], [.0018, .0015, .0022], frm, 4, 'knot'))
    return place(o, at_, ang)

# ------------------------------------------------------------------------------------------------ bound books
def bound_books():
    """the library's own shelving (backs with bands, labels and gilding), in place of room3d's bookcase of plain blocks. Import library_bake before the room's own setup(): it calls setup() for itself.
    The room's `extra` needs SHEETS (roombake.sheets)"""
    import library_bake as LB
    def cases(x0, x1, wall, axis, z0, z1, n, m, seed, depth=.34): t = z1 - .015; return LB.shelving(wall, axis, x0, x1, [z0 + .05 + (t - z0 - .05) * k / n for k in range(n + 1)], m, seed, depth, cornice=True)
    return cases
SHEETS = {1: 1.5, 2: .35, 3: .4, 4: .4, 5: .4, 6: .4, 7: .5}

# ------------------------------------------------------------------------------------------------ behind the chained case
def chalk_line(P, w, m, seed=0, z=.002, step=.013):
    """a line drawn on the boards in chalk: broken where the boards dip, ragged at its edges"""
    r = random.Random(seed); V, F = [], []; P = [Vector((p[0], p[1])) for p in P]; run = []
    for a, b in zip(P, P[1:]): n = max(1, int((b - a).length / step)); run += [a.lerp(b, k / n) for k in range(n)]
    run.append(P[-1]); last = None
    for k, p in enumerate(run):
        t = (run[min(k + 1, len(run) - 1)] - run[max(k - 1, 0)]).normalized(); n = Vector((-t.y, t.x)); q = (.6 * noise.noise(Vector((p.x * 14, p.y * 14, seed))) + .6 * noise.noise(Vector((p.x * 47, p.y * 47, seed)))); ww = w * (1 + .35 * q); j = r.uniform(-.0012, .0012); V += [(p.x + n.x * (ww / 2 + j), p.y + n.y * (ww / 2 + j), z), (p.x - n.x * (ww / 2 - j), p.y - n.y * (ww / 2 - j), z)]; i = len(V) - 2
        if last is not None and q > -.5: F.append((last, last + 1, i + 1, i))
        last = i
    o = GL._mesh(V, F, m, (0, 0, 0), False, 'chalk')
    if o.data.polygons and o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    return o

def glyph(ch, loc, size, m, ang=0.):
    """a sign chalked on the floor"""
    bpy.ops.object.text_add(location=loc, rotation=(0, 0, ang)); o = bpy.context.active_object; f = bpy.data.fonts.get('DejaVu Sans Book') or bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'); o.data.font = f; o.data.body = ch; o.data.size = size; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = 0; o.data.resolution_u = 3; o.data.materials.append(m)
    bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object
    if o.data.polygons and o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    return o

def cards_png():
    """seven cards from the family's own pack, and their back: plain woodcut figures with a number and no name"""
    W_, H_ = 260, 430; ink = (32, 20, 16); red = (140, 28, 22); bl = (34, 54, 100); go = (178, 128, 42); out = []; F = FELL('r', 40)
    def base(n): im = Image.new('RGB', (W_, H_), (224, 212, 178)); d = ImageDraw.Draw(im); d.rectangle((10, 10, W_ - 11, H_ - 11), outline=ink, width=4); d.rectangle((18, 58, W_ - 19, H_ - 19), outline=ink, width=2); d.text((W_ / 2, 36), n, font=F, fill=ink, anchor='mm'); return im, d
    im, d = base('XIX'); [d.line((130 + 46 * math.cos(a), 190 + 46 * math.sin(a), 130 + (92 if k % 2 else 74) * math.cos(a), 190 + (92 if k % 2 else 74) * math.sin(a)), fill=red if k % 2 else go, width=7) for k, a in enumerate(np.linspace(0, 6.283, 17)[:-1])]; d.ellipse((86, 146, 174, 234), fill=go, outline=ink, width=4); [d.ellipse((x - 5, 178, x + 5, 188), fill=ink) for x in (114, 146)]; d.arc((108, 180, 152, 216), 20, 160, fill=ink, width=4); [d.polygon([(x, 400), (x + 18, 330), (x + 36, 400)], fill=(60, 90, 50)) for x in range(28, 220, 34)]; out.append(im)
    im, d = base('XVIII'); d.ellipse((80, 90, 180, 190), fill=(214, 200, 150), outline=ink, width=4); d.ellipse((108, 84, 200, 184), fill=(224, 212, 178)); [d.rectangle((x, 250, x + 40, 390), fill=bl, outline=ink, width=3) for x in (34, 186)]; [d.polygon([(x - 4, 250), (x + 20, 216), (x + 44, 250)], fill=red, outline=ink) for x in (34, 186)]; d.line((130, 400, 118, 340, 140, 290, 130, 246), fill=go, width=10); out.append(im)
    im, d = base('XVI'); d.rectangle((88, 170, 172, 396), fill=(150, 138, 116), outline=ink, width=4); d.polygon([(76, 170), (184, 170), (196, 120), (70, 138)], fill=red, outline=ink); d.line((222, 70, 168, 130, 196, 140, 132, 206), fill=go, width=9); [d.rectangle((118, y, 142, y + 34), fill=ink) for y in (210, 280)]; [d.line((x, y, x + 14, y + 22), fill=red, width=6) for x, y in ((44, 220), (206, 250), (52, 320), (212, 340))]; out.append(im)
    im, d = base('XIII'); d.ellipse((82, 90, 178, 186), fill=(236, 228, 204), outline=ink, width=4); [d.ellipse((x - 14, 124, x + 14, 154), fill=ink) for x in (112, 148)]; d.polygon([(130, 156), (122, 172), (138, 172)], fill=ink); d.rectangle((108, 182, 152, 206), fill=(236, 228, 204), outline=ink, width=3); [d.line((x, 182, x, 206), fill=ink, width=2) for x in (119, 130, 141)]; d.line((60, 396, 196, 214), fill=(96, 60, 30), width=9); d.arc((96, 190, 236, 330), 250, 350, fill=ink, width=12); out.append(im)
    im, d = base('X'); d.ellipse((44, 134, 216, 306), outline=ink, width=9); d.ellipse((104, 194, 156, 246), fill=go, outline=ink, width=4); [d.line((130 + 26 * math.cos(a), 220 + 26 * math.sin(a), 130 + 82 * math.cos(a), 220 + 82 * math.sin(a)), fill=red, width=7) for a in np.linspace(0, 6.283, 9)[:-1]]; out.append(im)
    im, d = base('VII'); d.polygon([(48, 300), (212, 300), (186, 356), (76, 356)], fill=(110, 66, 32), outline=ink); d.line((130, 300, 130, 96), fill=ink, width=6); d.polygon([(136, 110), (204, 270), (136, 280)], fill=(236, 228, 204), outline=ink); d.polygon([(124, 130), (68, 270), (124, 280)], fill=red, outline=ink); [d.arc((x, 350, x + 44, 386), 200, 340, fill=bl, width=6) for x in range(22, 220, 38)]; out.append(im)
    im, d = base('XVII'); [d.polygon([(x + (r if i % 2 == 0 else r * .4) * math.sin(i * math.pi / 8), y - (r if i % 2 == 0 else r * .4) * math.cos(i * math.pi / 8)) for i in range(16)], fill=go, outline=ink) for x, y, r in ((130, 170, 62), (62, 100, 22), (200, 104, 22), (56, 230, 20), (206, 236, 20))]; d.polygon([(30, 396), (90, 330), (170, 330), (230, 396)], fill=bl, outline=ink); out.append(im)
    bk = Image.new('RGB', (W_, H_), (112, 22, 24)); d = ImageDraw.Draw(bk); d.rectangle((10, 10, W_ - 11, H_ - 11), outline=(214, 180, 110), width=4); [d.line((x, 14, x + H_, 14 + H_), fill=(150, 60, 46), width=2) or d.line((x + H_, 14, x, 14 + H_), fill=(150, 60, 46), width=2) for x in range(-H_, W_, 26)]; d.rectangle((0, 0, 9, H_), fill=(112, 22, 24)); d.rectangle((W_ - 10, 0, W_, H_), fill=(112, 22, 24)); d.ellipse((90, 175, 170, 255), fill=(112, 22, 24), outline=(214, 180, 110), width=4); d.text((130, 212), 'P', font=FELL('r', 66), fill=(214, 180, 110), anchor='mm')
    return [put(old(q, 50 + i, False), 'card%d' % i) for i, q in enumerate(out)], put(bk, 'cardback')

def principles_png(w=1080, h=1560):
    """the chart of the three principles: salt, sulphur and mercury on a triangle, the four elements round it, a serpent with its tail in its mouth"""
    im = Image.new('RGB', (w, h), (214, 198, 158)); d = ImageDraw.Draw(im); ink = (42, 26, 18); red = (134, 30, 22); bl = (32, 50, 92); go = (176, 126, 44); d.rectangle((34, 34, w - 35, h - 35), outline=ink, width=8); d.rectangle((54, 54, w - 55, h - 55), outline=ink, width=3); cx, cy = w / 2, 790; R_ = 390
    d.text((cx, 158), 'TRIA PRIMA', font=FELL('c', 118), fill=ink, anchor='mm'); d.line((cx - 260, 226, cx + 260, 226), fill=red, width=5); P = [(cx + R_ * math.sin(a), cy - R_ * math.cos(a)) for a in (0, 2.0944, 4.1888)]
    for r, t in ((R_ + 34, 20), ): d.arc((cx - r, cy - r, cx + r, cy + r), 285, 268, fill=(58, 84, 48), width=t)
    for k in range(52): a = math.radians(288 + 336 * k / 51); r = R_ + 25; d.line((cx + (r - 9) * math.cos(a), cy + (r - 9) * math.sin(a), cx + (r + 9) * math.cos(a + .02), cy + (r + 9) * math.sin(a + .02)), fill=(24, 36, 20), width=3)
    a = math.radians(272); x, y = cx + (R_ + 26) * math.cos(a), cy + (R_ + 26) * math.sin(a); d.ellipse((x - 44, y - 30, x + 40, y + 30), fill=(58, 84, 48), outline=ink, width=4); d.ellipse((x - 8, y - 14, x + 6, y), fill=go)
    d.polygon(P, outline=ink); d.line(P + [P[0]], fill=ink, width=9, joint='curve'); d.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), outline=red, width=7); d.ellipse((cx - 74, cy - 74, cx + 74, cy + 74), fill=go, outline=ink, width=5); d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=ink)
    def salt(x, y, s): d.ellipse((x - s, y - s, x + s, y + s), outline=ink, width=9); d.line((x - s, y, x + s, y), fill=ink, width=9)
    def sulphur(x, y, s): d.polygon([(x, y - s * 1.1), (x - s * .85, y + s * .3), (x + s * .85, y + s * .3)], outline=ink, width=9); d.line((x, y + s * .3, x, y + s * 1.2), fill=ink, width=9); d.line((x - s * .4, y + s * .78, x + s * .4, y + s * .78), fill=ink, width=9)
    for (x, y), f, t, s, c in zip(P, (sulphur, None, salt), ('Sulphur', 'Mercury', 'Salt'), ('the soul', 'the spirit', 'the body'), (red, bl, (110, 84, 50))):
        d.ellipse((x - 122, y - 122, x + 122, y + 122), fill=(224, 210, 172), outline=c, width=12); f(x, y - 6, 58) if f else d.text((x, y), '☿', font=SYM(160), fill=ink, anchor='mm'); below = 180 if y > cy else 0
        if below: d.text((x, y + below), t, font=FELL('i', 74), fill=ink, anchor='mm'); d.text((x, y + below + 66), s, font=FELL('i', 50), fill=red, anchor='mm')
        else: d.text((x + 150, y - 40), t, font=FELL('i', 74), fill=ink, anchor='lm'); d.text((x + 150, y + 26), s, font=FELL('i', 50), fill=red, anchor='lm')
    for k, (up, bar) in enumerate(((1, 0), (1, 1), (0, 0), (0, 1))): x, y, s = cx + (k - 1.5) * 200, 1420, 48; d.polygon([(x, y - s), (x - s, y + s * .8), (x + s, y + s * .8)] if up else [(x, y + s), (x - s, y - s * .8), (x + s, y - s * .8)], outline=ink, width=8); bar and d.line((x - s * 1.05, y + (.1 if up else -.1) * s, x + s * 1.05, y + (.1 if up else -.1) * s), fill=ink, width=7)
    return put(old(im, 15), 'triaprima')

def grimoire_pages():
    out = []; r = random.Random(3); ink = (40, 24, 18); red = (136, 24, 20)
    for side in 'lr':
        im = Image.new('RGB', (900, 1240), (208, 190, 146)); d = ImageDraw.Draw(im)
        def lines(y0, y1, x0=90, x1=810):
            y = y0
            while y < y1:
                x = x0
                while x < x1 - 20: l = r.randint(18, 74); l = min(l, x1 - x); P = [(x + t, y + 6 * math.sin(t * .55 + x) * r.uniform(.5, 1)) for t in range(0, l, 5)]; len(P) > 1 and d.line(P, fill=ink, width=3); x += l + 16
                y += 38
        if side == 'l': d.text((150, 170), 'P', font=ImageFont.truetype(os.path.join(HERE, 'room3d-art', 'UnifrakturMaguntia.ttf'), 220), fill=red, anchor='mm'); lines(100, 270, 270); lines(300, 1150)
        else:
            c = (450, 420); [d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), outline=ink, width=t) for q, t in ((300, 7), (252, 4))]; P = [(c[0] + 250 * math.sin(k * 4 * math.pi / 5), c[1] - 250 * math.cos(k * 4 * math.pi / 5)) for k in range(6)]; d.line(P, fill=red, width=6, joint='curve'); [d.text((c[0] + 276 * math.cos(k * math.pi / 6), c[1] + 276 * math.sin(k * math.pi / 6)), SIGNS[k], font=SYM(38), fill=ink, anchor='mm') for k in range(12)]; lines(800, 1150)
        out.append(put(old(im, 60 + len(out)), 'grim-' + side))
    return out

def chalice(loc, m):
    return GL.turn([(0, 0, 1), (.052, 0, 1), (.055, .005), (.045, .014), (.018, .026), (.011, .045), (.01, .07), (.02, .08), (.02, .09), (.01, .1), (.012, .118), (.034, .134), (.05, .165), (.054, .2), (.056, .222, 1), (.053, .222, 1), (.049, .19), (.036, .15), (0, .138, 1)], loc, m, 40, 3, 'chalice')

def censer(loc, brass, coal):
    """a standing censer: a footed bowl, a pierced domed lid tipped back on it, three chains"""
    x, y, z = loc; o = [GL.turn([(0, 0, 1), (.04, 0, 1), (.043, .005), (.018, .018), (.016, .028), (.05, .045), (.066, .07), (.064, .092), (.068, .097, 1), (.06, .096, 1), (.05, .066), (0, .06, 1)], loc, brass, 36, 3, 'bowl')]
    q = [GL.turn([(.066, .0, 1), (.069, .004), (.063, .012), (.054, .05), (.03, .08), (.012, .094), (.012, .102), (.018, .11), (.009, .124), (0, .128, 1)], (0, 0, 0), brass, 36, 3, 'lid')]
    for k in range(8): a = k * math.pi / 4; q.append(ico(.0105, (.0585 * math.cos(a), .0585 * math.sin(a), .032), coal, 1, (1, 1, 1.5)))
    for k in range(6): a = k * math.pi / 3 + .3; q.append(ico(.007, (.042 * math.cos(a), .042 * math.sin(a), .066), coal, 1))
    o += place(q, (x, y, z + .097))
    return o

def rib_lantern(cx, cy, z, brass, panes, ceil, r=.175, h=.42):
    """a hanging lamp in the Cairo taste, shaped as a mosque lamp is: a foot, a round belly, a waist and a wide flaring mouth; brass ribs crossing over coloured glass, three chains from its
    shoulders, a little crescent on the boss they hang from. panes: glowing materials for the foot, the belly's lower and upper bands, the waist and the mouth"""
    n = 14; prof = [(.062, 0, 1), (.045, .028), (.09, .055), (.155, .1), (r, .15), (.158, .2), (.105, .243), (.088, .262, 1), (.1, .31), (.128, .37), (.16, h, 1)]; c = GL.curve(prof, 4); o, g = [], []; R_ = lambda zz: float(np.interp(zz, [q[1] for q in c], [q[0] for q in c]))
    for k in range(n):
        for s in (-1, 1): o.append(CH.tube([(cx + R_(t) * math.cos(2 * math.pi * k / n + s * (t - .055) * 4.2), cy + R_(t) * math.sin(2 * math.pi * k / n + s * (t - .055) * 4.2), z + t) for t in np.linspace(.055, .246, 11)], [.0038] * 3, brass, 5, 'rib'))
        a = 2 * math.pi * k / n; o.append(CH.tube([(cx + R_(t) * math.cos(a), cy + R_(t) * math.sin(a), z + t) for t in np.linspace(.262, h, 7)], [.0036] * 3, brass, 5, 'rib'))
    for zz, t in ((.004, .007), (.05, .0055), (.15, .005), (.252, .008), (.33, .004), (h, .0075)): o.append(torus(R_(zz) + .002, t, (cx, cy, z + zz), brass, seg=56, minor=6))
    for z0, z1, m in ((0, .052, panes[0]), (.052, .15, panes[1]), (.15, .254, panes[2]), (.254, .33, panes[3]), (.33, h, panes[4])):
        Z = [q[1] for q in c if z0 < q[1] < z1]; Z = [z0] + Z + [z1]; S = 56; V = [((R_(zz) - .005) * math.cos(2 * math.pi * i / S), (R_(zz) - .005) * math.sin(2 * math.pi * i / S), zz) for zz in Z for i in range(S)]; F = [(a * S + i, a * S + (i + 1) % S, (a + 1) * S + (i + 1) % S, (a + 1) * S + i) for a in range(len(Z) - 1) for i in range(S)]
        q = GL._mesh(V, F, m, (cx, cy, z), True, 'pane'); q.visible_shadow = False; g.append(q)
    o += [GL.turn([(0, -.05, 1), (.006, -.047), (.011, -.035), (.006, -.022), (.03, -.008), (.062, .002, 1), (0, .002, 1)], (cx, cy, z), brass, 28, 3, 'drop')]; zb = z + h + .34
    for k in range(3):
        a = k * 2 * math.pi / 3 + .3; e = Vector((cx + .168 * math.cos(a), cy + .168 * math.sin(a), z + .215)); o += [torus(.013, .0028, tuple(e), brass, (math.pi / 2, 0, a), seg=16, minor=5)]; P = [e.lerp(Vector((cx + .012 * math.cos(a), cy + .012 * math.sin(a), zb)), t) for t in np.linspace(0, 1, 26)]
        o += [torus(.0105, .0021, (0, 0, 0), brass, seg=10, minor=4) for _ in P[1:]]
        for q, (u, v) in zip(o[-25:], zip(P, P[1:])): T = (v - u).normalized().to_track_quat('X', 'Z').to_matrix().to_4x4(); q.matrix_world = Matrix.Translation((u + v) / 2) @ T @ Matrix.Rotation(math.pi / 2 * (o.index(q) % 2), 4, 'X') @ Matrix.Diagonal((1.25, .7, 1, 1))
    o += [GL.turn([(0, -.03, 1), (.014, -.028), (.03, -.01), (.026, .008), (.01, .018), (.007, .03, 1), (0, .03, 1)], (cx, cy, zb), brass, 24, 3, 'boss'), rod((cx, cy, zb + .02), (cx, cy, ceil), .0045, brass, 8), GL.turn([(.005, 0, 1), (.02, .01), (.05, .03), (.062, .045, 1), (0, .045, 1)], (cx, cy, ceil - .045), brass, 28, 2, 'rose')]; return o, g

def table_lamp_shade(cx, cy, z, r, m_shade, m_fringe, brass, ceil):
    """a silk shade hanging low over a table from the ceiling, scalloped and fringed"""
    V, F = [], []; S = 72; h = .19; rows = 9
    for j in range(rows + 1):
        t = j / rows
        for i in range(S): a = 2 * math.pi * i / S; c = abs(math.sin(a * 4)); q = r * (.24 + .76 * (1 - t) ** .72) * (1 + .025 * c * (1 - t)); V.append((cx + q * math.cos(a), cy + q * math.sin(a), z + h * t - (.016 * c * (1 - t) ** 2)))
    F = [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(rows) for i in range(S)]; q = GL._mesh(V, F, m_shade, (0, 0, 0), True, 'shade'); q.visible_shadow = False; g = [q]; o = []
    for k in range(8): a = k * math.pi / 4; P = [(cx + (r * (.24 + .76 * (1 - t) ** .72) + .003) * math.cos(a), cy + (r * (.24 + .76 * (1 - t) ** .72) + .003) * math.sin(a), z + h * t) for t in np.linspace(0, 1, 8)]; o.append(CH.tube(P, [.0032] * 3, m_fringe, 5, 'seam'))
    edge = lambda a: r * (1 + .025 * abs(math.sin(a * 4))); low = lambda a: z - .016 * abs(math.sin(a * 4)); n = 190; V, F = [], []; rnd = random.Random(4)
    for i in range(n):                                                         # the fringe: a cord at a time, each a thin three-sided drop
        a = 2 * math.pi * i / n; q, zz, L = edge(a) + rnd.uniform(-.001, .001), low(a), .07 + .012 * abs(math.sin(a * 4)) + rnd.uniform(-.003, .003); b = len(V); t = Vector((-math.sin(a), math.cos(a), 0)); u = Vector((math.cos(a), math.sin(a), 0)); p = Vector((cx, cy, 0)) + u * q
        for w, dz in ((.0032, 0), (.0024, -L * .8), (.0036, -L)): V += [tuple(p + t * w + Vector((0, 0, zz + dz))), tuple(p - t * w + Vector((0, 0, zz + dz))), tuple(p + u * w * 1.4 + Vector((0, 0, zz + dz)))]
        F += [q_ for j in (0, 3) for q_ in ((b + j, b + j + 3, b + j + 5, b + j + 2), (b + j + 2, b + j + 5, b + j + 4, b + j + 1), (b + j + 1, b + j + 4, b + j + 3, b + j))]
    f = few(GL._mesh(V, F, m_fringe, (0, 0, 0), False, 'fringe'), 99999); o.append(CH.tube([(cx + (edge(a) + .001) * math.cos(a), cy + (edge(a) + .001) * math.sin(a), low(a) + .002) for a in np.linspace(0, 2 * math.pi, 97)], [.0062] * 3, m_fringe, 6, 'braid'))
    o += [f, GL.turn([(0, 0, 1), (r * .25, 0, 1), (r * .26, .008), (.03, .02), (.016, .05), (.008, .07, 1), (0, .07, 1)], (cx, cy, z + h - .002), brass, 32, 3, 'crown'), rod((cx, cy, z + h + .06), (cx, cy, ceil), .005, brass, 8), GL.turn([(.006, 0, 1), (.02, .01), (.05, .03), (.06, .04, 1), (0, .04, 1)], (cx, cy, ceil - .04), brass, 28, 2, 'rose')]; return o, g
