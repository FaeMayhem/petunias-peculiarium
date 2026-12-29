"""Penelope's room in the realistic style (29 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_penelope.py) through roombake.adopt().

4.6 by 5 m (15 ft by 16 ft 5), 3.2 m high (10 ft 6), off the landing's west wall. In the house -y here is EAST: the red door back to the landing is behind you as you
come in. +x is north, so the left wall (-x) faces SOUTH: her window, which gets the real sun (heading 180; step 17 of the recipe, after the bakes).
Ahead (+y, west): her desk under the case wall.

Put right: the door stands where the landing has it, 0.7 m (2 ft 4) north of the wall's middle (the pictures had it in the middle), so the coat stand moved to the other side
of it, next to the trunk.

Light, one bake each: `gas` (a ceiling light: an opal glass globe on a brass rod, new, because the pictures were lit by a soft light that wasn't there), `lamp` (the green
banker's lamp on the desk), `wall` (the lamp over the daybed), `sky`. Three and the sky, so the sun's bounce has the fourth place.

Made better than the pictures had it: the typewriter (tools/props_typewriter.py: it was three boxes and a roller), the banker's lamp (a green glass shade on a brass
stem; it was a green tube), the carpet, the window (a real opening, curtains in folds).

    python3 tools/penelope_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_penelope as M
import props_typewriter as TW
import props_china as CH
from PIL import ImageDraw, ImageFont

W, D, Hh = 4.6, 5.0, 3.2
SOURCES = ('gas', 'lamp', 'wall', 'sky')
WIN = (0., 1.1, .9, 1.7)                                                 # along the left wall: middle, width, sill, height
DX = .7                                                                  # the door, along the back wall (where the landing's west wall has it)
CX = -.4                                                                 # the coat stand
STANDS = {'door': ((DX, -1.85, 1.55), (-.25, 2.5, 1.2), 60),             # just inside the door, looking at the desk and the case wall (the first stand)
          'desk': ((0, .55, 1.5), (0, 2.5, 1.3), 58),                    # at the desk
          'window': ((-1.15, .1, 1.5), (2.3, -.75, .95), 62),            # by the window, looking at the daybed
          'bed': ((1.0, -.35, 1.5), (-2.3, -.25, 1.25), 62)}             # by the daybed, looking at the window and the bookcase
TAPS = {'door': [DX - .6, DX + .6, -D / 2 - .1, -D / 2 + .15, 0, 2.3], 'window': [-W / 2 - .05, -W / 2 + .06, -.55, .55, .9, 2.6], 'light': [-.3, .3, -.3, .3, 2.4, 3.2],
        'curtain0': [-W / 2 + .02, -W / 2 + .26, -1.1, -.6, .05, 2.9], 'curtain1': [-W / 2 + .02, -W / 2 + .26, .6, 1.1, .05, 2.9]}
SOLID = {'round': [[0, 1.35, .3], [CX, -2.05, .3], [-1.95, .95, .26]],     # her chair, the coat stand, the fern
         'box': [[-.85, .85, 1.75, 2.5], [1.35, 2.3, -1.95, .68], [1.9, 2.3, 1.15, 1.65], [-1.85, -.75, -2.5, -1.85], [-2.3, -1.93, -2.25, -1.15], [-2.3, -1.8, 1.38, 1.82]]}   # desk, daybed, radio, trunk, bookcase, gramophone
FINER = (('pic', 2.5), ('label', 2.5), ('carpet', 1.2), ('cork', 2.2), ('frontpage', 2.5), ('twkeys', 3.), ('twplate', 3.), ('twpage', 2.), ('quilt', 1.4), ('np', 1.5), ('radiodial', 3.), ('pressband', 3.), ('cigpack', 3.), ('radio', 1.4))
setup('penelope', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'Penelope’s room', 'heading': 180})


def named_(o): return o.data.materials[0].name if getattr(o.data, 'materials', None) and o.data.materials[0] else ''

def shift(objs, dx=0., dy=0.):
    bpy.context.view_layer.update()
    for o in objs:
        if o and not o.parent: o.matrix_world = Matrix.Translation((dx, dy, 0)) @ o.matrix_world


def wireless(at, face, wood, brass):
    """the cathedral wireless (as the picture room's, Marie's choice in December): a pointed-round walnut case, a fretted grille over gold cloth, a paper dial, two knobs; on a little table"""
    bpy.context.view_layer.update(); before = set(bpy.data.objects); fr = mat('radiofret', (.07, .035, .022), rough=.35, coat=.5); cl = mat('radiocloth', (.42, .3, .13), rough=.95, sheen=.4, tex=gen_textures()['nap'], scale=9, amt=.5); wd = mat('radiowood', (.17, .075, .035), rough=.28, tex=gen_textures()['wood'], scale=1.6, amt=.5, coat=.7); zt = .52
    top = [box((.46, .36, .025), (0, 0, zt - .0125), wood, .006), box((.4, .3, .05), (0, 0, zt - .05), wood, .004), box((.38, .28, .016), (0, 0, .16), wood, .004)]
    for sx in (-1, 1):
        for sy in (-1, 1): lathe([(.013, 0), (.018, .02), (.011, .05), (.016, .16), (.012, .2), (.017, .34), (.012, .4), (.02, .45)], (sx * .17, sy * .12, 0), wood, segs=14)
    def arch(w, h, y0, y1, z0, m, name, n=20):
        r = w / 2; P = [(-r, z0), (r, z0)] + [(r * math.cos(math.pi * k / n), z0 + h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)]; k_ = len(P); V = [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], [tuple(range(k_)), tuple(range(2 * k_ - 1, k_ - 1, -1))] + [(i, i + k_, (i + 1) % k_ + k_, (i + 1) % k_) for i in range(k_)]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); b = o.modifiers.new('b', 'BEVEL'); b.width = .003; b.segments = 2; b.limit_method = 'ANGLE'; return o
    arch(.33, .42, -.1, .1, zt + .018, wd, 'case'); box((.36, .235, .018), (0, 0, zt + .009), fr, .005); arch(.25, .215, -.1035, -.099, zt + .195, cl, 'cloth')
    def zc(x): return zt + .195 + .215 - .125 + math.sqrt(max(0, .125 ** 2 - x * x))
    for k in range(7): x = (k - 3) * .0335; z0 = zt + .197; box((.0075, .009, zc(x) - z0), (x, -.107, (zc(x) + z0) / 2), fr, .001)
    for z in (.245, .31): w = min(.246, 2 * math.sqrt(max(0, .125 ** 2 - max(0, z - .285) ** 2))); box((w, .007, .0075), (0, -.1075, zt + z), fr, .001)
    CH.tube([(.13 * math.cos(a), -.106, zt + .285 + .13 * math.sin(a)) for a in np.linspace(0, math.pi, 25)], [.0055] * 25, fr, 8, 'rim'); [box((.011, .011, .245), (sx * .13, -.106, zt + .1625), fr, .002) for sx in (-1, 1)]
    cyl(.043, .006, (0, -.103, zt + .115), brass, rot=(math.pi / 2, 0, 0), verts=36, bevel=.001)
    im = Image.new('RGB', (256, 256), (222, 196, 140)); d = ImageDraw.Draw(im)
    for k in range(41): a = math.radians(200 - k * 5.5); r0 = 96 if k % 5 else 84; d.line((128 + r0 * math.cos(a), 128 - r0 * math.sin(a), 128 + 110 * math.cos(a), 128 - 110 * math.sin(a)), fill=(60, 34, 20), width=3)
    d.line((128, 128, 172, 58), fill=(150, 24, 18), width=6); d.ellipse((118, 118, 138, 138), fill=(60, 34, 20)); q = os.path.join(TEX, 'pen-dial.png'); im.save(q); plane_img(q, .056, .056, (0, -.1067, zt + .115), (math.pi / 2, 0, 0), name='radiodial', rough=.3)
    for sx in (-1, 1): lathe([(.018, 0), (.018, .008), (.014, .012), (.0135, .024), (.01, .027), (0, .027)], (sx * .095, -.1, zt + .08), fr, segs=20, rot=(math.pi / 2, 0, 0))
    bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in before]; T = Matrix.Translation(Vector(at)) @ Matrix.Rotation(face, 4, 'Z')
    for o in new: o.matrix_world = T @ o.matrix_world
    return new

def telephone(x, y, z):
    """a candlestick telephone: japanned foot, stem, the transmitter's horn, the receiver on its hook, and a cloth cord"""
    blk = bpy.data.materials['black']; nk = mat('phonenickel', (.7, .7, .68), metal=1, rough=.25); cd = mat('phonecord', (.05, .03, .02), rough=.9)
    o = [lathe([(.07, 0), (.071, .012), (.062, .022), (.04, .03), (.02, .04), (.014, .06), (.0125, .2), (.017, .21), (.017, .226), (.0125, .232), (.0125, .258), (.02, .262), (.02, .272), (0, .274)], (x, y, z), blk, segs=32), lathe([(.0635, .0205), (.0645, .0235), (.061, .0245)], (x, y, z), nk, segs=32)]
    o += [cyl(.024, .036, (x, y - .008, z + .285), blk, rot=(math.pi / 2 - .15, 0, 0), verts=24), lathe([(.012, 0), (.013, .012), (.02, .026), (.0315, .038), (.033, .041), (.029, .0405), (.014, .02), (0, .016)], (x, y - .024, z + .288), blk, segs=28, rot=(math.pi / 2 - .15, 0, 0)), cyl(.0255, .004, (x, y - .0245, z + .2875), nk, rot=(math.pi / 2 - .15, 0, 0), verts=24)]
    o += [cyl(.003, .04, (x + .03, y, z + .222), nk, rot=(0, math.pi / 2, 0), verts=8, bevel=0)]
    o.append(lathe([(.0, 0), (.024, .001), (.025, .012), (.017, .022), (.0125, .034), (.0115, .1), (.0145, .118), (.0125, .126), (0, .128)], (x + .053, y, z + .108), blk, segs=24, rot=(0, .06, 0))); o.append(lathe([(.0175, .0215), (.0185, .024), (.0135, .028)], (x + .053, y, z + .108), nk, segs=20))
    P = CH.smooth([(x + .0605, y, z + .234), (x + .075, y + .01, z + .22), (x + .088, y + .03, z + .1), (x + .075, y + .06, z + .02), (x + .03, y + .085, z + .005), (x, y + .066, z + .012)], 6); o.append(CH.tube(P, [.0024] * len(P), cd, 6, 'cord')); return o

def presscamera(x, y, z, turn=.35):
    """a folding press camera: a leather box, its bed let down, the bellows out, the lens on its board, a wire finder and the flash in its dish"""
    bpy.context.view_layer.update(); before = set(bpy.data.objects); lt = mat('camleather', (.022, .019, .018), rough=.55, tex=gen_textures()['stone'], scale=9, amt=.4, coat=.2); bl = mat('cambellows', (.09, .018, .016), rough=.7); nk = bpy.data.materials['phonenickel']; gl = mat('spiritglass', (.5, .6, .62), rough=.03, transmission=1., coat=1.); wd = mat('cambed', (.16, .07, .03), rough=.35, coat=.5)
    box((.15, .06, .145), (0, .05, .0745), lt, .006); box((.118, .11, .008), (0, -.03, .012), wd, .002); [box((.004, .1, .004), (sx * .035, -.032, .018), nk, 0) for sx in (-1, 1)]; [cyl(.0025, .105, (sx * .063, -.02, .045), nk, rot=(1.05, 0, 0), verts=8, bevel=0) for sx in (-1, 1)]
    n = 9
    for k in range(n): t = k / (n - 1); w = .108 - .04 * t; box((w, .0045, w), (0, .018 - .064 * t, .074), bl, .0015); w -= .012; box((w, .0045, w), (0, .0145 - .064 * t, .074), bl, 0)
    box((.074, .006, .078), (0, -.054, .072), lt, .002); lathe([(.024, 0), (.024, .008), (.0205, .01), (.0205, .02), (.0225, .022), (.0225, .027), (.0165, .0275), (.0155, .012), (0, .012)], (0, -.057, .076), nk, segs=32, rot=(math.pi / 2, 0, 0)); sph(.0155, (0, -.0755, .076), gl, (1, .28, 1))
    for (a, b) in (((-.03, .03, .15), (-.03, .03, .195)), ((.03, .03, .15), (.03, .03, .195)), ((-.03, .03, .195), (.03, .03, .195))): d = Vector(b) - Vector(a); c = cyl(.0013, d.length, tuple((Vector(a) + Vector(b)) / 2), nk, verts=6, bevel=0); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    cyl(.012, .15, (.092, .05, .09), nk, verts=20); lathe([(.012, 0), (.03, .008), (.05, .024), (.0565, .038), (.0545, .0385), (.047, .026), (.028, .011), (0, .009)], (.092, .042, .19), nk, segs=36, rot=(math.pi / 2, 0, 0)); sph(.0125, (.092, .02, .19), gl, (1, 1.2, 1))
    box((.1, .02, .006), (0, .055, .153), lt, .002)
    bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in before]; T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
    for o in new: o.matrix_world = T @ o.matrix_world
    return new

def board_png(w=2000, h=1222):
    """the case wall, drawn finer than the pictures had it: clippings with columns of type, real little photographs of what they are about, notes in her hand, pins and red string.
    The middle is left clear: the page pins the week's story there"""
    from PIL import ImageFilter
    rn = random.Random(7); g = np.random.default_rng(7); n = cv2.GaussianBlur(g.normal(size=(h, w)), (0, 0), 1.6) * 34 + cv2.GaussianBlur(g.normal(size=(h, w)), (0, 0), 5) * 60; im = Image.fromarray(np.clip(np.array([150, 104, 58])[None, None] + n[..., None] * np.array([1, .85, .6]), 0, 255).astype(np.uint8)); pins = []
    FB = lambda n_: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', n_); FI = lambda n_: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', n_)
    def stick(card, x, y, a):
        c = card.convert('RGBA').rotate(a, expand=True, resample=Image.BICUBIC); sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.paste((20, 10, 4, 120), (0, 0), c.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(5)); im.paste(sh, (x + 5, y + 9), sh); im.paste(c, (x, y), c); pins.append((x + c.width // 2, y + 20))
    def clip(head, cw, ch, sub):
        c = Image.new('RGB', (cw, ch), (214 + rn.randint(-10, 8), 203, 172)); d = ImageDraw.Draw(c); s_ = 46
        while d.textlength(head, font=FB(s_)) > cw - 36: s_ -= 2
        d.text((cw / 2 - d.textlength(head, font=FB(s_)) / 2, 14), head, font=FB(s_), fill=(30, 24, 20)); y = 14 + s_ * 1.3; d.text((cw / 2 - d.textlength(sub, font=FI(20)) / 2, y), sub, font=FI(20), fill=(60, 46, 36)); y += 34; d.line((18, y, cw - 18, y), fill=(60, 46, 36), width=2); k = 3 if cw > 380 else 2; q = (cw - 36) / k
        for i in range(k):
            for yy in range(int(y) + 12, ch - 14, 9):
                x = 18 + i * q
                while x < 18 + (i + 1) * q - 16: l = rn.randint(8, 26); d.line((x, yy, min(18 + (i + 1) * q - 14, x + l), yy), fill=(86, 74, 62), width=3); x += l + 6
        return c
    def photo(kind, cw=330, ch=240):
        c = Image.new('L', (cw, ch), 206); d = ImageDraw.Draw(c); W_, H_ = cw, ch
        for y in range(H_): d.line((0, y, W_, y), fill=int(150 + 60 * y / H_))
        if kind == 'club':                                                 # a five-storey front with its middle fallen in
            d.rectangle((40, 40, 130, 200), fill=70); d.rectangle((215, 60, 290, 200), fill=62); [d.rectangle((x, y, x + 14, y + 20), fill=130) for x in (54, 82, 108, 228, 262) for y in (56, 92, 128, 164) if y > 56 or x < 200]
            for k in range(70): x = rn.gauss(172, 40); y = 200 - abs(rn.gauss(0, 34)) * max(.2, 1 - abs(x - 172) / 110); l = rn.randint(12, 44); a = rn.uniform(0, 3.1); d.line((x, y, x + l * math.cos(a), y - l * abs(math.sin(a)) * .6), fill=rn.randint(24, 100), width=rn.randint(3, 7))
        elif kind == 'tank':                                               # the molasses tank over the elevated line
            d.ellipse((90, 24, 250, 62), fill=96); d.rectangle((90, 43, 250, 182), fill=84); [d.line((90, y, 250, y), fill=58, width=2) for y in range(66, 182, 24)]; d.rectangle((0, 150, W_, 158), fill=50); [d.line((x, 158, x, 214), fill=50, width=5) for x in range(20, W_, 46)]
        elif kind == 'seance':                                             # hands on a table, something pale above
            d.rectangle((0, 0, W_, H_), fill=34); d.ellipse((40, 130, 290, 300), fill=78); [d.ellipse((x, 140 + 14 * abs(k - 2), x + 34, 160 + 14 * abs(k - 2)), fill=170) for k, x in enumerate((58, 104, 150, 196, 240))]; [d.ellipse((165 - r, 62 - r * .8, 165 + r, 62 + r * .8), fill=34 + int((46 - r) * 3.6)) for r in range(46, 0, -3)]
        else:                                                              # a man in a straw hat, outside a door with a queue
            d.rectangle((210, 40, 280, 214), fill=60); d.ellipse((104, 58, 152, 116), fill=176); d.ellipse((84, 60, 172, 78), fill=214); d.rectangle((104, 40, 152, 68), fill=214); d.rectangle((104, 58, 152, 66), fill=50); d.polygon([(70, 240), (84, 136), (172, 136), (186, 240)], fill=52); d.polygon([(118, 136), (138, 136), (128, 186)], fill=206); [d.ellipse((196 + k * 26, 118, 212 + k * 26, 138), fill=140) or d.rectangle((192 + k * 26, 138, 216 + k * 26, 214), fill=44 + 8 * k) for k in range(5)]
        a = np.array(c.filter(ImageFilter.GaussianBlur(1.6))).astype(float) + g.normal(0, 9, (ch, cw)); a = np.clip(a, 0, 255); c = Image.fromarray(np.stack([a, a * .92, a * .78], -1).astype(np.uint8)); f = Image.new('RGB', (cw + 26, ch + 26), (224, 216, 194)); f.paste(c, (13, 13)); return f
    def note(t, cw, ch, bg):
        c = Image.new('RGB', (cw, ch), bg); d = ImageDraw.Draw(c); [d.text((16, 12 + i * 34), l, font=FI(25), fill=(28, 36, 84)) for i, l in enumerate(t.split('\n'))]; return c
    stick(clip('PICKWICK CLUB COLLAPSES', 470, 290, 'Forty-four dead in Beach Street'), 60, 50, 2); stick(photo('club'), 590, 60, -3); stick(clip('CLUB INQUIRY OPENS', 390, 250, 'Builder and owners to answer'), 1010, 44, 1.5); stick(photo('ponzi'), 1530, 60, 2.5)
    stick(photo('tank'), 70, 440, -2); stick(clip('PONZI ARRESTED', 400, 300, 'Investors besiege School Street'), 1530, 430, -2); stick(clip('MOLASSES SUIT', 420, 300, 'Company blames “outside parties”'), 80, 850, 1.5); stick(photo('seance'), 600, 880, 3); stick(clip('MEDIUM EXPOSED', 400, 260, 'Lime Street sittings under test'), 1060, 890, -1.5); stick(clip('NO ONE TO BLAME?', 400, 270, 'by P. Pickman'), 1530, 870, 2)
    d = ImageDraw.Draw(im)
    for a, b in ((0, 1), (1, 2), (0, 4), (4, 6), (6, 9), (3, 5), (5, 9), (7, 8), (2, 5)):
        (x0, y0), (x1, y1) = pins[a], pins[b]; m = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 26 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 18)]; d.line([(x + 2, y + 5) for x, y in m], fill=(84, 50, 26), width=5); d.line(m, fill=(150, 16, 18), width=5)
    for x, y in pins: d.ellipse((x - 8, y - 5, x + 14, y + 17), fill=(80, 46, 24)); d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(168, 20, 22)); d.ellipse((x - 6, y - 8, x, y - 2), fill=(240, 170, 160))
    stick(note('Who?\nWhy?\nWhere next?', 210, 124, (226, 218, 190)), 1290, 1080, 2); p = os.path.join(TEX, 'pen-board.png'); im.save(p); return p

def trench(x, y, zt, L=1.12):
    """her trench coat on the stand, facing +y: broad collar and lapels, storm flap, two rows of buttons, a belt tied at the waist with its ends hanging, sleeves with straps, a skirt that falls in
    folds (the picture room's was a cloth simulation with no front to it); and her fedora with the press card in its band"""
    ck = mat('trenchcloth', (.29, .205, .105), rough=.88, sheen=.25, tex=gen_textures()['nap'], scale=2.4, amt=.3); dk = mat('trenchlining', (.1, .035, .03), rough=.7); bt = mat('trenchbutton', (.07, .035, .018), rough=.35, coat=.4); br = bpy.data.materials['brass']; o = []
    ss = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
    half = lambda v: .055 + .15 * ss(0, .13, v) - .045 * ss(.2, .44, v) + .085 * ss(.46, L, v)
    def deep(s, v): return (.045 + .075 * ss(0, .16, v) - .022 * ss(.25, .44, v) + .04 * ss(.46, L, v)) * np.sqrt(np.clip(1 - np.abs(s) ** 2.5, 0, 1))
    def folds_(s, v): return (np.sin(s * 8.5 + .4 + .4 * np.sin(v * 3)) + .5 * np.sin(s * 15 + 1.7 + v)) * .017 * ss(.46, .95, v) * (1 - np.abs(s) ** 6) + .005 * np.sin(s * 13 + v * 21) * np.exp(-((v - .43) / .09) ** 2)
    def front(s, v): return deep(s, v) + folds_(s, v) + .008 * ss(-.01, .01, s + .2) * ss(.2, .3, v) + .007 * (ss(.02, .05, s) * (1 - ss(.27, .285, v + .05 * s)) * ss(.05, .08, v))
    def grid(fn, nu, nv, m, name, out=1):
        u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1)); a, d, z = fn(u, v); P = np.stack([x + a, y + d, zt - z], -1).reshape(-1, 3); F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F); me.update()
        if sum(p.normal.y * p.area for p in me.polygons) * out < 0: me.flip_normals()
        me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; q = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(q); o.append(q); return q
    grid(lambda u, v: (u * half(v * L), front(u, v * L), v * L), 60, 60, ck, 'coatf'); grid(lambda u, v: (u * half(v * L), -.8 * deep(u, v * L) - folds_(-u * .97, v * L + .7), v * L), 40, 40, ck, 'coatb', -1)
    P3 = lambda s, v, lift=.004: (x + float(s * half(np.float64(v))), y + float(front(np.float64(s), np.float64(v))) + lift, zt - v)
    for s in (-1, 1):
        def sleeve(u, t, s=s, back=1):
            v = .1 + .66 * t; cx = s * (.158 + .066 * ss(0, .3, t) - .012 * t); w = .05 + .006 * np.sin(t * 9); r = np.sqrt(np.clip(1 - u ** 2, 0, 1)); c = .006 * np.sin(t * 30 + u * 2.5 * s) * np.exp(-((t - .5) / .2) ** 2); q = np.exp(-((t - .86) / .025) ** 2) * .006
            return cx + u * (w + q), .03 * ss(0, .2, t) * 0 + back * (.058 * r + c * r + q), v + .012 * u * s
        grid(sleeve, 16, 30, ck, 'sleevef'); grid(lambda u, t, s=s: sleeve(u, t, s, -1), 12, 24, ck, 'sleeveb', -1)
        c = [(x + s * .215 + .049 * math.cos(a), y + .056 * math.sin(a), zt - .757) for a in np.linspace(0, 2 * math.pi, 25)]; o.append(CH.tube(c, [.005] * 25, ck, 6, 'cuff')); o.append(cyl(.048, .002, (x + s * .215, y, zt - .752), dk, verts=20, bevel=0))
        # the lapel and the collar: flat leaves of cloth lying on the chest
        leaf = lambda pts, m, nm, lift: (lambda me: (me.from_pydata([P3(a_, b_, lift + (.006 if k % 2 else 0)) for k, (a_, b_) in enumerate(pts)], [], [tuple(range(len(pts)))]), me.update(), me.flip_normals() if me.polygons[0].normal.y < 0 else None, me.materials.append(m), o.append(bpy.data.objects.new(nm, me)), bpy.context.collection.objects.link(o[-1]), o[-1].modifiers.new('s', 'SOLIDIFY').__setattr__('thickness', .004)))(bpy.data.meshes.new(nm))
        leaf([(s * .08, .09), (s * .2, .1), (s * .42, .135), (s * .5, .17), (s * .37, .185), (s * .2, .29), (-.18 + s * .03, .39), (s * .03, .25)], ck, 'lapel', .012); leaf([(s * .1, .015), (s * .55, .02), (s * .75, .075), (s * .63, .15), (s * .36, .115), (s * .14, .07)], ck, 'collar', .02)
        o.append(box((.075, .034, .008), (x + s * .165, y + .012, zt - .093), ck, .003, rot=(0, s * .5, 0))); o.append(sph(.008, (x + s * .14, y + .03, zt - .078), bt, (1, .6, 1)))
        for v in (.35, .56, .68): o.append(cyl(.0125, .006, P3(-.2 + s * (.3 if v < .5 else .27), v, .006), bt, rot=(math.pi / 2, 0, 0), verts=18)); o[-1].name = 'button'
    n = 40; band = [(x + half(np.float64(.455)) * 1.03 * math.sin(a) , y + (float(deep(np.float64(math.sin(a) * .96), np.float64(.455))) + .009) * (1 if math.cos(a) > 0 else -.8), a) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; V = [(q[0], q[1], zt - .455 + dz) for q in band for dz in (-.021, .021)]; me = bpy.data.meshes.new('belt'); me.from_pydata(V, [], [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]); me.update()
    if sum((p.center.x - x) * p.normal.x + (p.center.y - y) * p.normal.y for p in me.polygons) < 0: me.flip_normals()
    me.materials.append(ck); q = bpy.data.objects.new('belt', me); bpy.context.collection.objects.link(q); q.modifiers.new('s', 'SOLIDIFY').thickness = .005; o.append(q); yb = P3(-.1, .455, .02)
    o.append(box((.046, .022, .05), (yb[0], yb[1], yb[2]), ck, .009, rot=(0, .25, 0)))
    for (dx, l, a) in ((-.022, .24, .1), (.02, .19, -.13)): c = Vector(P3(-.1, .455 + l / 2, .02)); o.append(box((.036, .005, l), (yb[0] + dx + a * l / 2, c.y, yb[2] - l / 2 - .01), ck, .002, rot=(.05, -a, 0)))
    # the fedora, on top of the stand, tipped
    ft = mat('fedorafelt', (.075, .055, .038), rough=.92, sheen=.4); rb = mat('fedoraband', (.02, .014, .012), rough=.5, sheen=.3); h = [lathe([(.098, 0), (.13, -.002), (.155, .001), (.168, .012), (.165, .016), (.13, .005), (.1, .008), (.097, .03), (.092, .07), (.082, .1), (.062, .112), (.035, .102), (0, .094)], (0, 0, 0), ft, segs=48), lathe([(.0995, .008), (.101, .012), (.0975, .034), (.0955, .036)], (0, 0, 0), rb, segs=48)]
    for v in h[0].data.vertices:
        if v.co.z > .05: k = (v.co.z - .05) / .06; v.co.x *= 1 - .14 * k * (1 if v.co.y > 0 else .3); v.co.z -= .016 * k * math.exp(-(v.co.x / .02) ** 2)
        elif v.co.xy.length > .12: v.co.z -= .016 * max(0, v.co.y / .16)
    im = Image.new('RGB', (150, 96), (226, 216, 190)); d = ImageDraw.Draw(im); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 40); d.rectangle((3, 3, 146, 92), outline=(90, 24, 20), width=3); d.text((75 - d.textlength('PRESS', font=F) / 2, 22), 'PRESS', font=F, fill=(110, 18, 16)); q = os.path.join(TEX, 'pen-press.png'); im.save(q); h.append(plane_img(q, .056, .036, (.052, .0885, .037), (math.pi / 2 - .1, .2, math.pi - .55), name='pressband', rough=.8)); bpy.context.view_layer.update()
    for k in h: k.matrix_world = Matrix.Translation((x, y, zt + .062)) @ Matrix.Rotation(.12, 4, 'Y') @ Matrix.Rotation(-.06, 4, 'X') @ k.matrix_world
    return o + h

def ashtray(x, y, z):
    """on the sill (21 Dec, Marie): her pack of Harbour Lights, a glass ashtray with three ends in it and one still burning, the matches"""
    g = mat('trayglass', (.55, .6, .6), rough=.04, transmission=1., coat=1.); w_ = mat('cigpaper', (.82, .8, .74), rough=.8); tip = mat('cigcork', (.5, .3, .13), rough=.8); ash = mat('cigash', (.22, .21, .2), rough=1.); red = mat('cigred', (.4, .02, .02), rough=.45, coat=.3)
    o = [lathe([(.036, 0), (.041, .004), (.044, .02), (.04, .022), (.036, .009), (0, .007)], (x, y, z), g, segs=36), lathe([(.03, .0072), (.02, .0095), (0, .0105)], (x, y, z), ash, segs=18)]
    im = Image.new('RGB', (180, 260), (228, 220, 200)); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', n); d.rectangle((0, 0, 180, 96), fill=(140, 18, 20))
    for t, f, y_, c in (('HARBOUR', 28, 14, (236, 214, 160)), ('LIGHTS', 34, 48, (236, 214, 160)), ('TURKISH', 20, 206, (110, 20, 20)), ('BLEND', 20, 228, (110, 20, 20))): d.text((90 - d.textlength(t, font=F(f)) / 2, y_), t, font=F(f), fill=c)
    d.polygon([(78, 196), (102, 196), (97, 138), (83, 138)], fill=(150, 30, 28)); d.rectangle((84, 124, 96, 138), fill=(210, 160, 60)); [d.line((90, 131, 90 + s * 62, 131 + k * 16), fill=(210, 160, 60), width=3) for s in (-1, 1) for k in (-1, 0, 1)]; q = os.path.join(TEX, 'pen-pack.png'); im.save(q)
    M_ = Matrix.Translation((x + .005, y - .1, z)) @ Matrix.Rotation(.25, 4, 'Z'); b = box((.022, .055, .08), (0, 0, .0401), w_, .002); f = plane_img(q, .054, .079, (.0114, 0, .0401), (math.pi / 2, 0, math.pi / 2), name='cigpack', rough=.4); bpy.context.view_layer.update()
    for k in (b, f): k.matrix_world = M_ @ k.matrix_world
    o += [b, f, box((.035, .05, .012), (x + .015, y + .075, z + .0061), red, .001, rot=(0, 0, .5))]
    def cig(p, a, tilt, l, lit=False):
        d_ = Vector((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt))); R_ = Vector((0, 0, 1)).rotation_difference(d_); p = Vector(p)
        for (s0, s1, m) in ((0, .3 * l, ash if not lit else ash), (.12 * l, l - .012, w_), (l - .012, l, tip)):
            c = cyl(.0036 if m is not ash else .0034, s1 - s0, tuple(p + d_ * (s0 + s1) / 2), m, verts=12, bevel=0); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = R_; o.append(c)
    cig((x - .012, y + .005, z + .014), .9, .24, .07, True); cig((x + .012, y - .012, z + .012), 2.6, .06, .024); cig((x - .006, y - .02, z + .012), 4.4, .05, .022)
    return o


def build():
    keep = {}
    M.window = lambda LX, axis, wt, ww, wh, sill, trim_, curt=None, name=None: keep.update(curt=curt, trim=trim_)
    def place(loc, e):
        return ('L_lamp0', 13) if loc[1] > 1 else ('L_wall0', 17)          # the desk lamp; the lamp over the daybed
    G = {'back': [(DX - .575, DX + .575, 2.27)], 'left': [(WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])]}
    look = {'cloche': {'col': (.1, .022, .075)}, 'floor': {'col': (.2, .11, .055), 'coat': .35}, 'dial': {'emit': None}, 'greenglass': {'emit': None}, 'curt': {'rough': .85, 'sheen': .5}}
    shell, brass = adopt(M, G, dado=1.0, rail=2.3, look=look, place=place, rose=True, glows={'wlshade': ('glow_wall_shade', (.96, .9, .76), (1, .82, .56), 2.2)})
    B = bpy.data.materials; wall, wains, trim, oak = (B[k] for k in ('wall', 'wains', 'trim', 'oak')); LX, FY, BY = -W / 2, D / 2, -D / 2
    drop(M, lambda o, lo, hi: named_(o).startswith(('coat', 'lin', 'fedora')) and lo[1] < -1.2); M.HOT['coat'] = [o for o in M.HOT['coat'] if o]
    shift(M.HOT['door'], dx=DX); shift(M.HOT['coat'], dx=CX - 1.3); M.hot('coat', *trench(CX, BY + .5, 1.82))
    shell += under_window(LX, WIN, wall, wains, trim, 1.0)
    M.hot('sash', *open_window(M, LX, WIN, trim, brass, keep['curt'], cw=.36, floor=.03))
    # the carpet (it was a flat slab), in her blue
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'rug']: bpy.data.objects.remove(o)
    M.hot('carpet', plane_img(carpet('penelope', 2.6, 2.0, (26, 48, 92), (52, 80, 132), (112, 30, 44), gold=(196, 170, 110)), 2.6, 2.0, (0, 0, .008), (0, 0, 0), name='carpet', rough=.95))
    # the quilt's patchwork: its map layer had no name, and was lost when everything was joined
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('quilt')]:
        o.data.uv_layers[0].name = 'UVMap'; nt = B['quilt'].node_tree; tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; nt.links.new(u.outputs['UV'], tx.inputs['Vector'])
    # the cloche, right way up on the bedpost; the wireless; the pearls in fewer pieces; the ashtray; the papers squared up on the desk
    RX = W / 2; drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('cloche', 'clocheband')); hx, hy, hz = RX - .85, .6, .785; fl, bd_ = B['cloche'], B['clocheband']
    hat = [lathe([(.142, -.035), (.15, -.03), (.137, .005), (.126, .04), (.121, .08), (.108, .12), (.082, .15), (.045, .165), (0, .168)], (0, 0, 0), fl, segs=44), lathe([(.13, .012), (.1335, .018), (.1285, .05), (.1245, .052)], (0, 0, 0), bd_, segs=44)]
    for a, l in ((.35, .05), (-.35, .05), (0., .02)): hat.append(sph(.5, (-.134, -.02 + .07 * a, .034), bd_, (.018, l, .034))); hat[-1].rotation_euler = (a * .9, 0, 0)
    bpy.context.view_layer.update()
    for o in hat: o.matrix_world = Matrix.Translation((hx, hy, hz)) @ Matrix.Rotation(-.16, 4, 'Y') @ Matrix.Rotation(.12, 4, 'X') @ Matrix.Diagonal((1.02, 1.02, .86, 1)) @ o.matrix_world
    M.hot('daybed', *hat)
    drop(M, keys=('radio',)); M.hot('radio', *wireless((RX - .27, 1.4, 0), -math.pi / 2, oak, brass))
    for o in [o for o in M.HOT['pearls'] if o and o.data.materials[0].name == 'pearl']:
        c = o.matrix_world.translation.copy(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.0085, location=c); q = bpy.context.active_object; q.data.materials.append(B['pearl']); bpy.ops.object.shade_smooth(); M.HOT['pearls'][M.HOT['pearls'].index(o)] = q; bpy.data.objects.remove(o)
    M.hot('ashtray', *ashtray(LX + .13, .3, .906))
    drop(M, keys=('papers',)); rn = random.Random(3); M.hot('papers', *[box((.3, .38, .016 + .004 * (k % 3)), (-.63 + rn.uniform(-.012, .012), FY - .32 + rn.uniform(-.012, .012), .795 + k * .0215), mat('np%d' % (k % 3), ((.72, .69, .6), (.78, .75, .67), (.68, .64, .54))[k % 3], rough=.95), .003, rot=(0, 0, rn.uniform(-.1, .1))) for k in range(7)], plane_img(M.frontpage_png(), .27, .36, (-.63, FY - .32, .786 + 7 * .0215 + .003), (0, 0, .05), name='nptop', rough=.95))
    drop(M, keys=('phone', 'camera', 'board')); M.hot('phone', *telephone(-.34, FY - .3, .785)); M.hot('camera', *presscamera(.36, FY - .5, .785))
    q = plane_img(board_png(), 1.8, 1.1, (0, FY - .057, 1.95), (math.pi / 2, 0, 0), name='cork', rough=.9); M.hot('casewall', q)
    # the typewriter, with a sheet in it
    drop(M, keys=('typewriter',)); M.hot('typewriter', *TW.typewriter((0, FY - .5, .785), 0., name='CORRESPONDENT', seed=5))
    # the banker's lamp: a brass foot and stem, a long green glass shade
    drop(M, keys=('banker',)); lx, ly, lz = .62, FY - .36, .785; sh = glow('glow_lamp_green', (.02, .2, .08), (.04, .42, .15), .8)
    lp = [lathe([(.075, 0), (.075, .01), (.045, .026), (.014, .04), (.012, .2), (.02, .215), (.012, .23), (.012, .265)], (lx, ly, lz), brass, segs=28)]
    bm = bmesh.new(); rows = []                                                            # the shade: half a barrel, open underneath, tipped forward a little
    for j in range(13):
        a = math.radians(-8 + 196 * j / 12); rows.append([bm.verts.new((u * (.13 - .012 * abs(u) ** 3), -.062 * math.cos(a) * (1 - .12 * u * u), .062 * math.sin(a) * (1 - .12 * u * u))) for u in [k / 8 * 2 - 1 for k in range(9)]])
    for j in range(12):
        for i in range(8): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new('bankshade'); bm.to_mesh(me); bm.free(); so = bpy.data.objects.new('bankshade', me); bpy.context.collection.objects.link(so); me.materials.append(sh); [setattr(p, 'use_smooth', True) for p in me.polygons]
    s_ = so.modifiers.new('s', 'SOLIDIFY'); s_.thickness = .004; so.location = (lx, ly - .02, lz + .285); so.rotation_euler = (.12, 0, 0); so.visible_shadow = False
    lp += [so, cyl(.006, .27, (lx, ly - .02, lz + .29), brass, rot=(0, math.pi / 2, 0), verts=10, bevel=0)]; M.hot('banker', *lp)
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name == 'L_lamp0']: o.location = (lx, ly - .03, lz + .27)
    # the ceiling light: an opal globe on a brass rod
    globe = glow('glow_gas_globe', (.95, .93, .86), (1, .84, .62), 2.4); gz = 2.55
    cl = [cyl(.012, Hh - gz - .1, (0, 0, (Hh + gz + .1) / 2), brass, verts=14), lathe([(.02, 0), (.06, .02), (.075, .05), (.03, .07), (.014, .09)], (0, 0, gz + .02), brass, segs=28), lathe([(.07, 0), (.06, .03), (.02, .05)], (0, 0, Hh - .05), brass, segs=24)]
    g = sph(.13, (0, 0, gz - .08), globe, (1, 1, .92)); g.visible_shadow = False; cl.append(g); M.hot('light', *cl); light('L_gas0', (0, 0, gz - .08), 60, (1, .84, .62), .12)
    boxes_from_hot(M, skip=('door', 'window', 'sash', 'carpet', 'light')); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
