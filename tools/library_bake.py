"""The library in the realistic style (28 Dec 2026, segment 5 of the rebuild), made through roombake.adopt() from the picture room's own script
(tools/room3d_library.py), as the music room was.

6 by 6.4 m (20 by 21 ft), 3.8 m (12 ft 6) high. The house plan puts it west of the hall: +y (ahead as you come in) is west, the window's wall (-x) is SOUTH, the wall of the
wing chair and the bar cart (+x) is north, the doors to the hall are behind you (-y).
Light, one bake each: `gas` (a five-light gasolier over the reading table, new: the pictures were lit by a soft light that wasn't there), `sconce` (two gas brackets), `lamp`
(the standing lamp by the wing chair and the brass lamp on the table), `sky` (the window). The window faces south, so real sun comes in: its patch is NOT baked here (that needs
a method the recipe doesn't have yet); the sky's light is.

THE DUNGEON DOOR (Marie, 28 Dec: "you have to use a bookshelf to get to it. Very gothic horror"): in the north wall, between the bar cart and the card catalogue, a section of the
bookcase 0.99 m wide and 2.26 m high (3 ft 3 by 7 ft 5) is a door, locked. The clues, none of them pointed out: a dark crack all round it, hinges in the shelf's edge, a scrape in
the floorboards where it swings, and one book, The Castle of Otranto, with a keyhole in its spine. The tap is `dungeon`; the wall behind it is really open.

    python3 tools/library_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_library as M
import props_furniture as PF
import props_glass as GL
import hall_bake                           # the hall's side of the double doors (its setup() is overwritten by ours, below)

W, D, Hh = 6.0, 6.4, 3.8
SOURCES = ('gas', 'sconce', 'lamp', 'sky')
WIN = (-1.3, 1.3, .7, 2.4)                                              # along the left wall: middle, width, sill, height
DG = (.13, 1.12, 2.26)                                                  # the dungeon door: from, to, top (along the right wall)
ZS = [.1, .52, .9, 1.26, 1.6, 1.94, 2.26, 2.58, 2.9, 3.22, 3.55]        # every shelf on the big walls, folios at the bottom
TX, TY = -.2, .3                                                        # the reading table
STANDS = {'doors': ((.75, -2.45, 1.55), (-.35, 3.2, 1.45), 60),         # just inside the doors, facing the wall of books (the first stand)
          'chair': ((.1, -1.3, 1.5), (3, -.1, 1.2), 62),                # looking at the wing chair, the cart and the north shelves
          'dungeon': ((1.3, .62, 1.5), (3, .62, 1.15), 62),             # at the shelf that opens
          'window': ((1.6, -.35, 1.5), (-3, -.35, 1.35), 60),           # looking at the window and the chained case
          'swing': ((-1.75, -2.2, 1.5), (.2, 3, 1.4), 60),
          'ladder': ((-.1, 1.9, 1.5), (.3, -3.2, 1.4), 60)}               # by the ladder, looking back at the doors
TAPS = {'gasolier': [TX - .65, TX + .65, TY - .65, TY + .65, 2.25, 3.4], 'window': [-3.05, -2.9, -1.95, -.65, .95, 3.1], 'curtain0': [-2.98, -2.72, -2.48, -2.02, .05, 3.35], 'curtain1': [-2.98, -2.72, -.58, -.12, .05, 3.35],
        'dungeon': [2.68, 3.02, DG[0], DG[1], .02, DG[2]]}
PILES = [(1.62, -2.42, 9, 3, -2.1, 1.), (1.36, -2.02, 4, 8, -1.8, .8),                       # by the wing chair and its lamp
         (-2.35, 2.56, 12, 5, .15, 1.08), (-2.0, 2.5, 5, 12, -.35, .85), (-.62, 2.62, 7, 21, .2, 1.),      # against the wall of books
         (1.42, 2.62, 10, 31, -.2, 1.05), (1.8, 2.52, 3, 33, .5, .85),
         (.2, 2.5, 4, 41, .3, .8),                                                              # at the foot of the ladder
         (-1.42, -.12, 5, 52, .9, .95),                                                         # on the carpet's edge by the table
         (-2.58, .02, 11, 61, 1.45, 1.05), (-2.66, -2.5, 6, 64, .8, 1.)]                        # between the window and the chained case; the corner by the curtain
SOLID = {'round': [[-1.4, 2.2, .5], [2.1, -1.5, .62], [2.3, -2.3, .3], [TX - .1, TY + .85, .38]] + [[x, y, .17 + .02 * (n > 8)] for (x, y, n, *_) in PILES],               # the lectern, the wing chair, its lamp, the chair at the table, the piles of books
         'box': [[-3, 3, 2.62, 3.2], [.1, 1.0, 2.05, 3.2], [1.5, 2.4, -1.08, .22], [2.5, 3, -3.2, 1.2], [2.2, 3, 1.0, 2.8], [TX - 1.0, TX + 1.0, TY - .68, TY + .68],
                 [-3, -2.2, -2.3, -.3], [-3, -2.25, .35, 2.15], [-3, -.45, -3.2, -2.62]]}
FINER = (('spine-otranto', 5.), ('etched', 1.6), ('pic', 2.5), ('page', 2.), ('label', 3.), ('carpet', 1.1), ('bookmat', 1.25), ('pilebook', 1.7), ('leather', 1.3), ('decanterglass', .6), ('clearglass', .5), ('greenglass', .5), ('brownglass', .5), ('ticket', 3.), ('spiritglass', .5))
setup('library', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='doors', win=WIN, extra={'name': 'The library', 'heading': 180, 'strict': True, 'eyes': [(x / 10, 2.45, z) for x in range(-27, 28, 4) for z in (1.35, 1.65)] + [(2.35, y / 10, z) for y in range(-29, 28, 4) for z in (1.35, 1.65)] + [(x / 10, -2.5, z) for x in range(-27, -4, 4) for z in (1.35, 1.65)] + [(-2.15, y, 1.6) for y in (.7, 1.25, 1.8)],      # noses close to the shelves, so that no book top a visitor could look down on is taken away
              'sheets': {1: 1.5, 2: .35, 3: .4, 4: .4, 5: .4, 6: .4, 7: .5}})
WOOD = {'col': (.11, .055, .035), 'rough': .35, 'amt': .45, 'coat': .5}; TRIM = {'col': (.09, .045, .03), 'rough': .35, 'amt': .4, 'coat': .5}      # the hall's and the parlor's woodwork, so the rooms match


# ---------------------------------------------------------------- drawn in code: the books' backs, the carpet, the pages
def spines_png():
    """sixteen book backs side by side: red = gilding, green = a leather label, blue = shade (raised bands, wear). The last is plain, for the covers"""
    from PIL import ImageDraw, ImageFont
    cw, ch = 128, 640; r = random.Random(12); im = Image.new('RGB', (cw * 16, ch), (0, 0, 205)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 19)
    names = ['GRAY', 'LAW', 'FOLK\nLORE', 'HOMER', 'ETHER', 'WHITMORE', 'MATHER', 'SERMONS', 'HERBAL', 'POE', 'VOYAGES', 'SALEM', 'BONES', 'TIDES', 'SHELLEY']
    for i in range(15):
        x = i * cw; n = r.choice((4, 5, 5, 6)); gold = (225, 0, 205)
        for k in range(ch): d.line((x, k, x + 8, k), fill=(0, 0, 150)); d.line((x + cw - 9, k, x + cw - 1, k), fill=(0, 0, 150))
        ys = [int(ch * (.07 + .86 * k / n)) for k in range(n + 1)]
        for y in ys[1:-1] if i % 3 else ys:
            if i % 4 != 3: d.rectangle((x, y - 7, x + cw - 1, y + 6), fill=(0, 0, 250)); d.rectangle((x, y + 7, x + cw - 1, y + 12), fill=(0, 0, 120))       # a raised band and its shadow
            d.rectangle((x, y - 13, x + cw - 1, y - 11), fill=gold); d.rectangle((x, y + 15, x + cw - 1, y + 17), fill=gold)
        if i % 5 != 4:
            y0, y1 = ys[1] + 20, ys[2] - 16; d.rectangle((x + 6, y0, x + cw - 7, y1), fill=(0, 255, 205), outline=gold, width=3); t = names[i].split('\n')
            for q, ln in enumerate(t): d.text((x + cw / 2 - d.textlength(ln, font=f) / 2, (y0 + y1) / 2 - 12 * len(t) + q * 24), ln, font=f, fill=(255, 255, 205))
        for k in range(n):                                                                    # a small tool in the other panels
            if k == 1: continue
            c = (x + cw // 2, (ys[k] + ys[k + 1]) // 2); s_ = 15
            if i % 3 == 0: d.polygon([(c[0], c[1] - s_ * 1.5), (c[0] + s_, c[1]), (c[0], c[1] + s_ * 1.5), (c[0] - s_, c[1])], outline=gold, width=4)
            elif i % 3 == 1:
                for q in range(6): a = q * math.pi / 3; d.ellipse((c[0] + 13 * math.cos(a) - 5, c[1] + 13 * math.sin(a) - 5, c[0] + 13 * math.cos(a) + 5, c[1] + 13 * math.sin(a) + 5), fill=gold)
    a = np.asarray(im).astype(np.float32); rng = np.random.default_rng(3); n_ = cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 3) * 130; a[..., 2] += n_; a[..., 0] *= np.clip(1.05 - np.abs(n_) / 40, .35, 1)      # rubbed leather, worn gilding
    p = os.path.join(TEX, 'library-spines.png'); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p); return p

def bookmat():
    m = bpy.data.materials.get('bookmat')
    if m: return m
    m = bpy.data.materials.new('bookmat'); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .48; b.inputs['Coat Weight'].default_value = .0
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(spines_png()); im.image.colorspace_settings.name = 'Non-Color'
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; L(u.outputs['UV'], im.inputs['Vector']); s = nt.nodes.new('ShaderNodeSeparateColor'); L(im.outputs['Color'], s.inputs['Color'])
    def mix(kind, fac, A, B):
        n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kind
        for (k, v) in (('Factor', fac), ('A', A), ('B', B)):
            if hasattr(v, 'links'): L(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n.outputs['Result']
    cc = nt.nodes.new('ShaderNodeCombineColor'); [L(s.outputs['Blue'], cc.inputs[i]) for i in range(3)]
    c = mix('MULTIPLY', 1., a.outputs['Color'], cc.outputs['Color']); c = mix('MIX', s.outputs['Green'], c, (.16, .025, .02, 1)); c = mix('MIX', s.outputs['Red'], c, (.62, .41, .15, 1)); L(c, b.inputs['Base Color']); return m

LEATHERS = [(.26, .05, .04), (.07, .1, .16), (.24, .14, .06), (.05, .12, .07), (.14, .06, .12), (.11, .075, .05), (.3, .2, .1), (.03, .028, .03), (.36, .27, .17), (.17, .035, .05), (.2, .1, .05)]
SECT = [0]; SIDE = {}                                                       # every section of bookcase goes on the map as a few flat sheets (roombake.sheets): 1 its front (backs of books, shelf edges), 2 the books' tops, 3 the back boards, 4 undersides, 5 shelf tops, 6 post sides, 7 the bits of cover that show
def tag(me, kinds, uvs):
    sv = me.uv_layers.new(name='strip'); at = me.attributes.new('sheet', 'INT', 'FACE'); i = 0
    for n, (k, q) in enumerate(zip(kinds, uvs)):
        at.data[n].value = k and SECT[0] * 8 + k
        for c in q: sv.data[i].uv = c; i += 1

def books(P, t0, t1, z, depth, room_z, seed, row, skip=()):
    """a shelf of books as one mesh: rounded backs with bands, labels and gilding, paper on top, here and there one leaning or a gap.
    P(t, off, z) places a point: t along the shelf, off out from the wall. `row`: which shelf. `skip`: stretches left empty"""
    rd = (Vector(P(0, 0, 0)) - Vector(P(0, 1, 0))).cross(Vector((0, 0, 1))).dot(Vector(P(1, 0, 0)) - Vector(P(0, 0, 0))) < 0          # on the north and east walls t runs right to left: the titles are turned to read
    rnd = random.Random(seed); V, F, C, U, K, ST, ROW = [], [], [], [], [], [], []; p0, p1 = (15.02) / 16, (15.98) / 16; pap = (.62, .54, .4, 1)
    def add(pts, c, uv, k, st): n0 = len(V); V.extend(pts); F.append(list(range(n0, n0 + len(pts)))); C.append(c); U.append(uv); K.append(k); ST.append(st)       # every part has corners of its own, so the parts nobody sees can be taken away
    def book(t, w, h, d, c, tilt, des, need):
        b_ = min(.009, w * .22); prof = [(0, d - b_), (w * .22, d), (w * .78, d), (w, d - b_)]; u0, u1 = ((des + .02) / 16, (des + .98) / 16)[::-1 if rd else 1]; st, ct = math.sin(tilt), math.cos(tilt)
        def at(u, off, v): return P(t + u * ct + v * st, .02 + off, z + v * ct)
        us = [u0, u0 + (u1 - u0) * .22, u0 + (u1 - u0) * .78, u1]; n0 = len(V); V.extend([at(u, off, 0) for (u, off) in prof] + [at(u, off, h) for (u, off) in prof])
        for i in range(3):
            F.append([n0 + i, n0 + i + 1, n0 + 5 + i, n0 + 4 + i]); C.append(c); U.append([(us[i], 0), (us[i + 1], 0), (us[i + 1], 1), (us[i], 1)]); K.append(1)
            ST.append([(t + u * ct + v * st, z + v * ct) for (u, v) in ((prof[i][0], 0), (prof[i + 1][0], 0), (prof[i + 1][0], h), (prof[i][0], h))])
        tp = [(0, 0), (w, 0), (w, d - b_), (w * .78, d), (w * .22, d), (0, d - b_)]; add([at(u, off, h) for (u, off) in tp], pap, [(p0, .5)] * 6, 2, [(t + u * ct + h * st, row * .36 + off) for (u, off) in tp]); ROW.append((at, w, h, d - b_, c, tilt, t, need))
    t = t0 + .004; run = 0; c = rnd.choice(LEATHERS); des = rnd.randrange(15); h = w = 0
    while True:
        for (a, b) in skip:
            if t < b and t + w * 1.12 > a: t = b
        if run <= 0:                                                       # a set: the same binding, a few volumes, or one odd book
            run = rnd.choice((1, 1, 1, 2, 3, 3, 5, 8)); c = rnd.choice(LEATHERS); k = rnd.uniform(.75, 1.3); c = tuple(min(1, v * k) for v in c) + (1,); des = rnd.randrange(15); h = room_z * rnd.uniform(.6, .9); w = rnd.uniform(.02, .048) * (1.35 if room_z > .37 else 1)
            if rnd.random() < .07: t += rnd.uniform(.03, .1)
        run -= 1; w_ = w * rnd.uniform(.92, 1.08); tilt = rnd.uniform(.08, .2) if run == 0 and rnd.random() < .09 else 0; need = w_ + h * math.sin(tilt)
        if t + need > t1 - .004: break
        book(t, w_, h * rnd.uniform(.985, 1.), depth * rnd.uniform(.82, .93), c, tilt, des, need); t += need + rnd.uniform(.0005, .003)
    for k, (at, w, h, d, c, tilt, t, need) in enumerate(ROW):              # the covers: beside another book, only what stands above it or in front of it
        for (u, nb) in ((0, ROW[k - 1] if k else None), (w, ROW[k + 1] if k + 1 < len(ROW) else None)):
            close = nb and not tilt and not nb[5] and abs((t - nb[6] - nb[7]) if u == 0 else (nb[6] - t - need)) < .006; rects = [(0, d, 0, h)]
            if close: rects = [r for r in ((0, d, nb[2] - .004, h), (nb[3] - .004, d, 0, nb[2] - .004)) if r[1] - r[0] > .0045 and r[3] - r[2] > .0045]
            for (o0, o1, v0, v1) in rects:
                q = [at(u, o0, v0), at(u, o1, v0), at(u, o1, v1), at(u, o0, v1)]; l, g = o1 - o0, v1 - v0; col_ = SIDE.setdefault(SECT[0], [0, 0.])        # laid on their sheet in columns a foot wide, the narrow way up
                if col_[1] > 3.: col_[0] += 1; col_[1] = 0.
                x, y = col_[0] * .4, col_[1]; r = [(x, y), (x + l, y), (x + l, y + g), (x, y + g)] if l > g else [(x, y), (x, y + l), (x + g, y + l), (x + g, y)]; col_[1] += min(l, g) + .002; pl = [(p0, .5), (p1, .5), (p1, .6), (p0, .6)]
                add(q if u == 0 else q[::-1], c, pl, 7, r if u == 0 else r[::-1])
    me = bpy.data.meshes.new('books'); me.from_pydata(V, [], F); o = bpy.data.objects.new('books', me); bpy.context.collection.objects.link(o)
    uv = me.uv_layers.new(name='UVMap'); col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); i = 0
    for (c, u) in zip(C, U):
        for q in u: uv.data[i].uv = q; col.data[i].color = c; i += 1
    tag(me, K, ST); me.materials.append(bookmat())
    for p, k in zip(me.polygons, K): p.use_smooth = k == 1                # round backs
    v0 = Vector(P(1, 0, 0)) - Vector(P(0, 0, 0)); v1 = Vector(P(0, 1, 0)) - Vector(P(0, 0, 0))
    if v0.cross(Vector((0, 0, 1))).dot(v1) < 0: me.flip_normals()                                    # a shelf on the other side of the room is the mirror image: turn every face over
    return o

def shelving(wall, axis, t0, t1, zs, m, seed, depth=.34, ups=None, cornice=False, plinth=True, skip=None):
    """one section of bookcase: a back, posts, a shelf at every height in zs, books on each, a toe board. Sections stand side by side with a sliver between them"""
    SECT[0] += 1; sgn = -1 if wall > 0 else 1; L = t1 - t0; c = (t0 + t1) / 2; z0, z1 = zs[0], zs[-1]; wood = []; out = []
    def P(t, off, z): return (t, wall + sgn * off, z) if axis == 'x' else (wall + sgn * off, t, z)
    def S(l, th, h): return (l, th, h) if axis == 'x' else (th, l, h)
    n = ups or max(1, round(L / .95)); post = [t0 + .0175 + k * (L - .035) / n for k in range(n + 1)]
    for t in post: wood.append(box(S(.035, .05, z1 - z0 + .024), P(t, depth - .025, (z0 + z1) / 2), m, .004)); wood.append(box(S(.033, depth - .052, z1 - z0 + .02), P(t, depth / 2 - .025, (z0 + z1) / 2), m, 0))       # a front edge, and the rest behind it: what the books cover is left out of the map
    for k, z in enumerate(zs):
        for q, (a, b) in enumerate(zip(post, post[1:])):
            wood.append(box(S(b - a - .034, .04, .024), P((a + b) / 2, depth - .032, z), m, .003)); [wood.append(box(S(b - a - .034, (depth - .053) / 2 - .001, .0235), P((a + b) / 2, (depth - .053) * (.25 + .5 * j) + .0005, z), m, 0)) for j in range(2)]
            if k == len(zs) - 1: continue
            zb = zs[k + 1]; hz = z + (zb - z) * .55; [wood.append(box(S(b - a - .034, .015, v1 - v0), P((a + b) / 2, .0085, (v0 + v1) / 2), m, 0)) for (v0, v1) in ((z + .012, hz), (hz, zb - .012))]
            out.append(books(P, a + .02, b - .02, z + .0125, depth - .05, zb - z - .03, seed * 100 + k * 10 + q, k, skip=(skip or {}).get(k, ())))
    if plinth and z0 < .2: wood.append(box(S(L, depth - .03, z0 - .013), P(c, (depth - .03) / 2, (z0 - .013) / 2 + .0005), m, .004))
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in wood]; bpy.context.view_layer.objects.active = wood[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
    o = bpy.context.active_object; o.name = 'bookcase'; me = o.data; kinds, uvs = [], []; inw = Vector(P(0, 1, 0)) - Vector(P(0, 0, 0)); al = Vector(P(1, 0, 0)) - Vector(P(0, 0, 0)); g = depth + .03
    for p in me.polygons:
        a, b, u = p.normal.dot(inw), p.normal.dot(al), p.normal.z; ce = p.center; off = abs((ce.y if axis == 'x' else ce.x) - wall); q = [(v.x, abs(v.y - wall), v.z) if axis == 'x' else (v.y, abs(v.x - wall), v.z) for v in (me.vertices[i].co for i in p.vertices)]; tc = ce.x if axis == 'x' else ce.y; k = min(range(len(zs)), key=lambda i: abs(zs[i] - ce.z)); j = min(range(len(post)), key=lambda i: abs(post[i] - tc))
        if abs(a) >= max(abs(b), abs(u)): kinds.append(3 if off < .05 else 1 if a > 0 and off > depth - .045 else 0); uvs.append([(v[0], v[2]) for v in q])
        elif abs(u) >= abs(b): kinds.append((5 if u > 0 else 4) if abs(ce.z - zs[k]) < .013 else 0); uvs.append([(v[0], k * g + v[1]) for v in q])
        else: kinds.append(6 if max(v[2] for v in q) - min(v[2] for v in q) > .1 else 0); uvs.append([((2 * j + (b > 0)) * g + v[1], v[2]) for v in q])
    tag(me, kinds, uvs); out.append(o)
    if cornice:
        out.append(box(S(L + .06, depth + .05, .07), P(c, depth / 2 + .02, z1 + .05), m, .012)); out.append(box(S(L + .02, depth + .02, .03), P(c, depth / 2 + .005, z1 + .1), m, .008))
    return out

def carpet_png():
    """a Persian carpet, drawn in code: an indigo field of flowers, a claret medallion and corners, a wide border of rosettes between gold guards"""
    w, h = 1900, 1500; A = cv2.LINE_AA; ind, clar, gold, ivory, teal, rust = (50, 26, 16), (32, 18, 92), (70, 128, 176), (118, 152, 172), (70, 70, 30), (44, 66, 140)       # BGR
    im = np.zeros((h, w, 3), np.uint8); im[:] = ind; rnd = random.Random(8)
    def flower(c, r, a, b, n=8, k=0.):
        for q in range(n): t = q * 2 * math.pi / n + k; cv2.ellipse(im, (int(c[0] + r * .62 * math.cos(t)), int(c[1] + r * .62 * math.sin(t))), (max(2, int(r * .42)), max(1, int(r * .22))), math.degrees(t), 0, 360, a, -1, A)
        cv2.circle(im, (int(c[0]), int(c[1])), max(2, int(r * .3)), b, -1, A)
    def leaf(c, t, l, col): cv2.ellipse(im, (int(c[0] + l * math.cos(t)), int(c[1] + l * math.sin(t))), (int(l), max(2, int(l * .3))), math.degrees(t), 0, 360, col, -1, A)
    cx, cy = w // 2, h // 2; step = 92
    for j in range(0, h // 2 // step + 1):                                 # a quarter of the field, turned over for the other three
        for i in range(0, w // 2 // step + 1):
            x, y = 200 + i * step + (j % 2) * step // 2, 200 + j * step; col = [rust, gold, ivory, teal][(i + 2 * j) % 4]
            for t in (.7, 2.3, 3.9, 5.5): leaf((x, y), t, 21, teal)
            flower((x, y), 23 if (i + j) % 3 else 31, col, clar if col != rust else ivory, 8 if (i + j) % 2 else 6)
            cv2.line(im, (x, y), (x + step // 2, y + step), teal, 3, A)
    def lobed(rx, ry, col, n=16, d=.07):
        t = np.linspace(0, 2 * math.pi, 720, endpoint=False); k = 1 + d * np.abs(np.sin(n / 2 * t)); p = np.stack([cx + rx * np.cos(t) * k, cy + ry * np.sin(t) * k], 1).astype(np.int32); cv2.fillPoly(im, [p], col, A)
    for (rx, ry, col) in ((500, 385, gold), (490, 375, clar), (330, 255, gold), (322, 247, ind), (150, 118, gold), (143, 111, rust)): lobed(rx, ry, col)
    for (rx, ry, n, r, a, b) in ((410, 314, 24, 27, ivory, rust), (240, 184, 16, 27, gold, clar), (88, 68, 8, 20, ivory, ind)):
        for q in range(n): t = 2 * math.pi * q / n; c = (cx + rx * math.cos(t), cy + ry * math.sin(t)); leaf(c, t + 1.57, 12, teal); leaf(c, t - 1.57, 12, teal); flower(c, r, a, b)
    flower((cx, cy), 46, ivory, clar, 12)
    for (sx, sy) in ((0, 0), (1, 0), (0, 1), (1, 1)):                      # the corners
        c = (170 + sx * (w - 340), 170 + sy * (h - 340)); cv2.circle(im, c, 330, gold, -1, A); cv2.circle(im, c, 320, clar, -1, A)
        for r, n in ((255, 24), (160, 16), (70, 8)):
            for q in range(n): t = 2 * math.pi * q / n; flower((c[0] + r * math.cos(t), c[1] + r * math.sin(t)), 24, ivory if r != 160 else gold, rust)
    def band(a, b, col): cv2.rectangle(im, (a, a), (w - 1 - a, h - 1 - a), col, 1); [cv2.rectangle(im, (k, k), (w - 1 - k, h - 1 - k), col, 2) for k in range(a, b)]
    for (a, b, c) in ((0, 14, clar), (14, 20, gold), (20, 40, ind), (40, 46, gold), (46, 140, clar), (140, 146, gold), (146, 164, ind), (164, 170, gold)): band(a, b, c)
    for (n, fn) in ((17, lambda k: (93 + k * (w - 186) / 17, 93)), (17, lambda k: (93 + k * (w - 186) / 17, h - 93)), (13, lambda k: (93, 93 + k * (h - 186) / 13)), (13, lambda k: (w - 93, 93 + k * (h - 186) / 13))):
        for k in range(n + 1):
            c = fn(k); along = 0 if c[1] in (93, h - 93) else 1.571; leaf((c[0] + (30 if not along else 0), c[1] + (30 if along else 0)), along, 15, teal); flower(c, 34, gold if k % 2 else ivory, ind, 8); flower(c, 13, rust, gold, 6)
    im = im.astype(np.float32); rng = np.random.default_rng(4); im *= 1 + cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 40)[..., None] * 3.2; im *= (1 + rng.normal(0, .07, (h, w, 1)))      # uneven dye, and the pile
    p = os.path.join(TEX, 'library-carpet.png'); cv2.imwrite(p, np.clip(im, 0, 255).astype(np.uint8)); return p

def page_png(name, seed, title=None, plate=None, w=620, h=820):
    """a page of an old book: a title, lines of type (too small to read), and perhaps a plate"""
    from PIL import ImageDraw, ImageFont
    r = random.Random(seed); im = Image.new('RGB', (w, h), (226, 214, 184)); d = ImageDraw.Draw(im); ink = (52, 40, 32); y = 70
    if title:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34)
        for ln in title.split('\n'): d.text((w / 2 - d.textlength(ln, font=f) / 2, y), ln, font=f, fill=ink); y += 46
        d.line((w * .35, y + 8, w * .65, y + 8), fill=ink, width=3); y += 34
    if plate == 'moon':
        for k in range(8):
            a = k * math.pi / 4; cx, cy = w / 2 + 150 * math.sin(a), y + 190 - 150 * math.cos(a); d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=ink); q = math.cos(a)
            if k != 0: d.chord((cx - 28, cy - 28, cx + 28, cy + 28), 90 if k > 4 else -90, 270 if k > 4 else 90, fill=(226, 214, 184)); d.ellipse((cx - 28 * abs(q), cy - 28, cx + 28 * abs(q), cy + 28), fill=(226, 214, 184) if q < 0 else ink)
        d.ellipse((w / 2 - 50, y + 140, w / 2 + 50, y + 240), outline=ink, width=4); d.ellipse((w / 2 - 34, y + 156, w / 2 + 34, y + 224), outline=ink, width=2); y += 420
    while y < h - 70:
        x = 60 + (30 if r.random() < .15 else 0); end = w - 60 - (r.randint(60, 300) if r.random() < .12 else 0)
        while x < end: l = r.randint(12, 58); d.line((x, y, min(x + l, end), y), fill=(96, 80, 64), width=5); x += l + 10
        y += 19
    p = os.path.join(TEX, 'library-%s.png' % name); im.save(p); return p

def curtains(LX, m):
    wt, ww, sill, wh = WIN
    for sy in (-1, 1):                                                     # the parlor's: drawn back each side, hanging in folds
        bm = bmesh.new(); nu, nv = 60, 24; cw = .42; rows = []
        for j in range(nv + 1):
            v = j / nv; z = sill + wh + .2 - v * (sill + wh + .17)
            rows.append([bm.verts.new((LX + .16 + math.sin(i / nu * math.pi * 9) * (.022 + .02 * v) + math.sin(i / nu * math.pi * 4 + 1) * .012, wt + sy * (ww / 2 + .08 + i / nu * cw), z)) for i in range(nu + 1)])
        for j in range(nv):
            for i in range(nu): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        me = bpy.data.meshes.new('curtain'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('curtain', me); bpy.context.collection.objects.link(o)
        for p in me.polygons: p.use_smooth = True
        me.materials.append(m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .008

# ---------------------------------------------------------------- books out of their shelves (Marie, 28 Dec: "scattered piles of books throughout")
def loose(vols, name='pile'):
    """books lying about, as one mesh in the shelves' own bindings. vols = [(matrix, length, depth, thickness, leather, design), ...]; in its own frame a book lies flat, its back
    towards -y, its length along x. Two boards, pages set in from them on three sides, a round back"""
    V, F, C, U, SM = [], [], [], [], []; p0, p1 = 15.02 / 16, 15.98 / 16; pap = (.62, .54, .4, 1)
    for (mx, h, d, w, c, des) in vols:
        def add(pts, col, uv, sm=False): n0 = len(V); V.extend(mx @ Vector(q) for q in pts); F.append(tuple(range(n0, n0 + len(pts)))); C.append(col); U.append(uv); SM.append(sm)
        pl = [(p0, .5), (p1, .5), (p1, .6), (p0, .6)]; b = .0032; x0, x1, y0, y1 = -h / 2, h / 2, -d / 2 + .006, d / 2
        for (z0, z1) in ((0, b), (w - b, w)):                                                            # the boards
            add([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], c, pl); add([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], c, pl)
            add([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], c, pl); add([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], c, pl); add([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], c, pl)
        g = .0045; q = [(p0, .5)] * 4; add([(x1 - g, y1 - g, b), (x0 + g, y1 - g, b), (x0 + g, y1 - g, w - b), (x1 - g, y1 - g, w - b)], pap, q); add([(x1 - g, y0, b), (x1 - g, y1 - g, b), (x1 - g, y1 - g, w - b), (x1 - g, y0, w - b)], pap, q); add([(x0 + g, y1 - g, b), (x0 + g, y0, b), (x0 + g, y0, w - b), (x0 + g, y1 - g, w - b)], pap, q)
        u0, u1 = (des + .02) / 16, (des + .98) / 16; prof = [(y0, 0), (y0 - .0045, w * .14), (y0 - .008, w * .36), (y0 - .008, w * .64), (y0 - .0045, w * .86), (y0, w)]
        for (a, e) in zip(prof, prof[1:]): ta, te = a[1] / w, e[1] / w; add([(x0, a[0], a[1]), (x1, a[0], a[1]), (x1, e[0], e[1]), (x0, e[0], e[1])], c, [(u0 + (u1 - u0) * ta, 1), (u0 + (u1 - u0) * ta, 0), (u0 + (u1 - u0) * te, 0), (u0 + (u1 - u0) * te, 1)], True)
        for (x, rev) in ((x1, 0), (x0, 1)): ring = [(x, y, z) for (y, z) in prof]; add(ring[::-1] if not rev else ring, c, [(p0, .5)] * 6)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); uv = me.uv_layers.new(name='UVMap'); col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); i = 0
    for (c, u) in zip(C, U):
        for q in u: uv.data[i].uv = q; col.data[i].color = c; i += 1
    for p, k in zip(me.polygons, SM): p.use_smooth = k
    m = bpy.data.materials.get('pilebook')
    if not m: m = bookmat().copy(); m.name = 'pilebook'
    me.materials.append(m); return o

def top(x, y, z=2.2):
    """how high the first thing under this spot is"""
    bpy.context.view_layer.update(); hit, at, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, z)), Vector((0, 0, -1))); return at.z if hit else 0.

def pile(x, y, n, seed, face=0., big=1., z=None, messy=1.):
    """n books on top of one another, the largest at the bottom, no two quite square. face: the way most of the backs look (0 = towards -y, the doors)"""
    rnd = random.Random(seed); z = top(x, y) + .0012 if z is None else z; z0 = z; v = []; L = .33 * big; run = None
    for k in range(n):
        h = L * rnd.uniform(.9, 1.04); w = rnd.uniform(.022, .058) * (1.15 if k < n * .4 else .9); d = h * rnd.uniform(.66, .76)
        if run is None or rnd.random() < .7: q = rnd.uniform(.75, 1.3); run = (tuple(min(1, c * q) for c in rnd.choice(LEATHERS)) + (1,), rnd.randrange(15))
        a = face + rnd.uniform(-.2, .2) * messy + (math.pi if rnd.random() < .2 else 0) + (rnd.choice((-1, 1)) * rnd.uniform(.35, .7) if messy > .5 and rnd.random() < .14 else 0)
        v.append((Matrix.Translation((x + rnd.uniform(-.014, .014) * messy, y + rnd.uniform(-.014, .014) * messy, z)) @ Matrix.Rotation(a, 4, 'Z'), h, d, w, run[0], run[1])); z += w + .0008; L = max(.17, L * rnd.uniform(.92, .995))
    return loose(v), z

def leaning(x, y, n, seed, face):
    """a few books stood on the floor, leaning back against what's behind them. face: the way their front boards look"""
    rnd = random.Random(seed); v = []; off = 0.; tilt = .2
    for k in range(n):
        h, w = rnd.uniform(.27, .36), rnd.uniform(.028, .045); d = h * .72; q = rnd.uniform(.75, 1.3); c = tuple(min(1, e * q) for e in rnd.choice(LEATHERS)) + (1,)
        R_ = Matrix.Rotation(face, 4, 'Z') @ Matrix.Translation((rnd.uniform(-.05, .05), -off, .004)) @ Matrix.Rotation(-tilt, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((h / 2, 0, 0))
        v.append((Matrix.Translation((x, y, 0)) @ R_, h, d, w, c, rnd.randrange(15))); off += w + .006; tilt += .035
    return loose(v, 'leaning')

def tent(at, rz, h, d, w, half, seed):
    """a book hung open over something (a rung), its back uppermost. half: how far each side hangs out from straight down"""
    rnd = random.Random(seed); q = rnd.uniform(.9, 1.3); c = tuple(min(1, e * q) for e in rnd.choice(LEATHERS)) + (1,); v = []
    for s in (-1, 1): v.append((Matrix.Translation(at) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(s * (math.pi / 2 - half), 4, 'X') @ Matrix.Rotation(0 if s < 0 else math.pi, 4, 'Z') @ Matrix.Translation((0, d / 2, -w / 2 if s < 0 else -w / 2)), h, d, w, c, 14))
    return loose(v, 'tent')

def spread(x, y, rz, w, h, seed, title=None):
    """a book lying open, face up"""
    z = top(x, y) + .001; R_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z'); out = []; c = LEATHERS[seed % 11]; bd = box((w * 2 + .012, h + .012, .006), (0, 0, .003), mat('openboard%d' % seed, c, rough=.5), .001); bd.matrix_world = R_; out.append(bd)
    for sx in (-1, 1):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); nu = 10; vs = [[bm.verts.new((sx * w * u / nu, dy, .009 + .022 * math.sin(math.pi * min(1, (u / nu) * 1.02) ** .55) * (1 - .25 * u / nu))) for dy in (-h / 2, h / 2)] for u in range(nu + 1)]
        for u in range(nu):
            q = (vs[u][0], vs[u + 1][0], vs[u + 1][1], vs[u][1]); f_ = bm.faces.new(q if sx > 0 else q[::-1])
            for lp in f_.loops: k = next(k for k in range(nu + 1) if lp.vert in vs[k]); a = k / nu; lp[uvl].uv = (a if sx > 0 else 1 - a, 0 if lp.vert is vs[k][0] else 1)
        me = bpy.data.meshes.new('open'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('open', me); bpy.context.collection.objects.link(o); o.matrix_world = R_; [setattr(p, 'use_smooth', True) for p in me.polygons]
        me.materials.append(imgmat('page-open%d%d' % (seed, sx), page_png('open%d%d' % (seed, sx), 60 + seed * 2 + sx, title if sx < 0 else None), rough=.9)); out.append(o)
    return out


def build():
    extra = []; made = {}
    def coffers(*a, **k):
        before = set(bpy.data.objects); coffered0(*a, **{**k, 'rose_at': (TX, TY)}); extra.extend(o for o in bpy.data.objects if o not in before)
    coffered0 = M.coffered; M.coffered = coffers
    def fewer(r, loc, m, scale=(1, 1, 1), name=None):                      # the drawers' little brass knobs were spheres of 512 faces each
        if m.name == 'crystal': return None                                 # the old decanters' ball stoppers: props_glass makes its own
        if r > .02: return sph(r, loc, m, scale, name)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=12, ring_count=7); o = bpy.context.active_object; o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
    M.sph = fewer; box0, lathe0 = M.box, M.lathe                           # the same for the other tiny brass: label plates without rounded edges, thin turned posts with fewer sides, chain links with 84 faces, not 280
    M.box = lambda size, loc, m, bevel=.006, rot=(0, 0, 0), name=None: box0(size, loc, m, 0 if max(size) < .07 else bevel, rot, name)
    M.lathe = lambda profile, loc, m, segs=40, name=None, rot=(0, 0, 0): lathe0(profile, loc, m, 16 if max(r for r, z in profile) < .03 else segs, name, rot)
    def lathe_(profile, loc, m, segs=40, name=None, rot=(0, 0, 0)):          # the absinthe glass on the cart
        if m.name == 'crystal': g = GL.absinthe_glass(loc); M.hot('absinthe', *g[1:]); return g[0]
        return few(profile, loc, m, segs, name, rot)
    few = M.lathe; M.lathe = lathe_
    def bottled(loc, profile, glass_m, liquid=None, level=.6, label=None, label_size=None, name=None):       # the cart's bottles, remade (28 Dec, Marie): their labels look out into the room
        o = GL.cart_glass(name, loc, math.pi + .42 + .16 * math.sin(loc[1] * 40), made.get('brass')); M.hot(name, *o); return o
    M.bottle = bottled
    def link(m, loc, rot, R=.03, r=.0075, stretch=1.55):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=14, minor_segments=6, location=loc); o = bpy.context.active_object; o.scale = (1, stretch, 1); o.rotation_euler = rot; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
    M.PB.link = link
    def cases(x0, x1, wall, axis, z0, z1, n, m, seed, depth=.34):
        if seed == 11: return shelving(wall, axis, x0, x1, ZS, m, 11, .34, cornice=True)
        if seed == 31: return shelving(wall, axis, x0, x1, ZS, m, 31, .34, ups=2, cornice=True)
        if seed == 41: return shelving(wall, axis, x0, x1, [.27, .73, 1.19, 1.65, 2.11, 2.56], m, 41, .34, ups=1)
        made['wood'] = m; k = dict(axis='y', depth=.3); X = lambda *a, **q: shelving(wall, 'y', *a, **{'depth': .3, **q}); i = ZS.index(DG[2]); out = []             # the right wall: full height to the catalogue, with the door in it
        out += X(-3.15, DG[0] - .012, ZS, m, 21); out += X(DG[0], DG[1], [DG[2] + .016] + ZS[i + 1:], m, 22, ups=1); out += X(DG[1] + .012, 2.8, ZS[4:], m, 23, ups=2)
        for (o, z, th) in ((.02, 3.612, .07), (.005, 3.662, .03)): out.append(box((.3 + .05 - o, 6.0, th), (wall - .15 - .02 + o / 2, -.175, z), m, .01))      # one cornice along it all
        return out
    M.bookcase = cases
    def glazed(LX, axis, wt, ww, wh, sill, trim_, curt, name=None):
        ws = window(LX, 'y', wt, ww, wh, sill, trim_); bpy.data.objects.remove(ws[0])
        cyl(.016, ww + .9, (LX + .16, wt, sill + wh + .22), made['brass'], rot=(math.pi / 2, 0, 0), verts=14); [sph(.03, (LX + .16, wt + sy * (ww / 2 + .45), sill + wh + .22), made['brass']) for sy in (-1, 1)]
        curtains(LX, curt); sky_light((LX - .2, wt, sill + wh / 2), (0, -math.pi / 2, 0), ww, wh)
    M.window = glazed
    def standing(loc, brass, col, height=1.55, name=None):
        x, y, z = 2.3, -2.3, 0; made['brass'] = brass; sm = glow('glow_lamp_shade', (.6, .36, .16), (1, .5, .2), 1.05)
        p = [lathe([(.16, 0), (.14, .03), (.03, .07), (.018, .1), (.018, height - .1), (.03, height - .05)], (x, y, z), brass), lathe([(.28, 0), (.27, .02), (.14, .3), (.13, .32)], (x, y, z + height - .25), sm)]
        for k in range(12): a = k * math.pi / 6; p.append(sph(.012, (x + .272 * math.cos(a), y + .272 * math.sin(a), z + height - .27), brass))
        light('L_lamp0', (x, y, z + height - .12), 24, (1, .72, .42), .08); M.hot('lamp0', *p); return p
    M.floor_lamp = standing
    def doors(BY, axis, t, w, h, m, frame, knob, name):
        p = door(BY, axis, t, 1.5, h, m, frame, knob, name); p.append(box((.05, .03, h - .02), (t, BY + .096, h / 2), m, .006)); p.append(sph(.035, (t - .11, BY + .12, h * .48), knob)); p.append(sph(.035, (t + .11, BY + .12, h * .48), knob))
        bpy.data.objects.remove(p[8]); del p[8]
        for o in p[4:8]: bpy.data.objects.remove(o)                          # etched glass over the bottom panels, as the hall's side of the same doors has it (Marie, 29 Dec: "glass on the hall but wood inside the library?")
        del p[4:8]; from hall_bake import etched_png as etched; pth = etched()
        for sx in (-.34, .34):
            p.append(plane_img(pth, .5, 1.5, (t + sx, BY + .112, 1.48), (math.pi / 2, 0, math.pi), name='etched', rough=.28))
            for (w_, h_, dx, dz) in ((.56, .035, 0, .765), (.56, .035, 0, -.765), (.035, 1.5, -.2675, 0), (.035, 1.5, .2675, 0)): p.append(box((w_, .05, h_), (t + sx + dx, BY + .095, 1.48 + dz), frame, .012))
        M.HOT[name] = p; return p
    M.door = doors
    G = {'left': [(WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])], 'back': [(.7 - .85, .7 + .85, 2.62)], 'right': [(DG[0] - .01, DG[1] + .01, DG[2] + .012)]}
    shell, brass = adopt(M, G, dado=.95, rail=2.6, look={'wood': WOOD, 'trim': TRIM, 'ctrim': WOOD, 'leather': {'col': (.17, .022, .018), 'rough': .5, 'coat': .1, 'amt': .35}, 'iron': {'col': (.13, .12, .115)}, 'wall': {'col': (.21, .045, .036)}, 'curtain': {'col': (.2, .025, .04), 'sheen': .5}})
    shell += extra; made['brass'] = brass; wood, trim = (bpy.data.materials[k] for k in ('wood', 'trim')); wall = bpy.data.materials['wall']
    for o in [o for o in shell if o.data.materials[0].name.startswith('rose') and abs(o.location.x) < 1e-4]: shell.remove(o); bpy.data.objects.remove(o)          # adopt's own rose: the coffered ceiling has one
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith('L_candle')]: bpy.data.objects.remove(o)                                     # a light with nothing to give it
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('rug', 'rugb')]: bpy.data.objects.remove(o)
    LX, RX, FY = -W / 2, W / 2, D / 2; wt, ww, sill, wh = WIN
    # the wall under the window, with its wainscot, skirting and rail carried across (the shell's opening runs to the floor)
    shell += [box((.1, ww, sill), (LX - .05, wt, sill / 2), wall, 0), box((.03, ww, sill), (LX + .015, wt, sill / 2), wood, .004), box((.05, ww, .18), (LX + .025, wt, .09), trim, .006)]
    bg = plane_img(carpet_png(), 3.8, 3.0, (TX, TY, .012), (0, 0, 0), name='carpet', rough=.95); bpy.data.materials['carpet-m'].name = 'carpet'; M.hot('carpet', bg)

    # ---------------------------------------------------------------- the shelf that is a door
    dark = mat('behind', (.008, .007, .006), rough=1); iron = bpy.data.materials['iron']; i = ZS.index(DG[2]); y0, y1, top = DG; mid = (y0 + y1) / 2; X = RX - .3
    box((.05, y1 - y0 + .08, top + .06), (RX + .045, mid, (top + .06) / 2), dark, 0)                                            # what shows through the crack
    otr = (mid + .13, mid + .17); parts = shelving(RX, 'y', y0, y1, ZS[:i] + [top - .013], wood, 24, .3, ups=1, skip={3: (otr,)})
    zb = ZS[3] + .0125; t = 'THE CASTLE\nOF OTRANTO'
    from PIL import ImageDraw, ImageFont
    im = Image.new('RGB', (200, 1240), (86, 20, 18)); d = ImageDraw.Draw(im); gold = (206, 160, 78); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 31)
    for y in (60, 330, 560, 960, 1160): d.rectangle((0, y, 200, y + 26), fill=(104, 28, 24)); d.rectangle((0, y + 27, 200, y + 38), fill=(48, 10, 10)); d.rectangle((0, y - 10, 200, y - 5), fill=gold); d.rectangle((0, y + 46, 200, y + 51), fill=gold)
    for k, ln in enumerate(('THE', 'CASTLE', 'OF', 'OTRANTO')): d.text((100 - d.textlength(ln, font=f) / 2, 392 + k * 38), ln, font=f, fill=gold)
    for (y, ln) in ((1040, '1764'),): d.text((100 - d.textlength(ln, font=f) / 2, y), ln, font=f, fill=gold)
    pth = os.path.join(TEX, 'library-otranto.png'); im.save(pth); red = mat('otranto', (.09, .015, .013), rough=.5)
    parts.append(box((.25, .04, .285), (RX - .015 - .125, mid + .15, zb + .1425), red, .004)); parts.append(plane_img(pth, .036, .27, (RX - .2665, mid + .15, zb + .1425), (math.pi / 2, 0, -math.pi / 2), name='spine-otranto', rough=.5)); bpy.data.materials['spine-otranto-m'].name = 'spine-otranto'
    kz = zb + .092; knob = mat('keybrass', (.62, .43, .16), metal=1, rough=.35); parts.append(cyl(.0145, .004, (RX - .268, mid + .15, kz), knob, rot=(0, math.pi / 2, 0), verts=24, bevel=.001))
    parts.append(cyl(.004, .002, (RX - .2705, mid + .15, kz + .003), dark, rot=(0, math.pi / 2, 0), verts=14, bevel=0)); parts.append(box((.002, .0038, .011), (RX - .2705, mid + .15, kz - .004), dark, 0))          # the keyhole, 2.5 cm of brass round it
    for z in (.3, 1.09, 2.02):                                                                                                  # hinges, let into the edge by the catalogue
        parts.append(cyl(.011, .13, (X - .002, y1 + .006, z), iron, verts=14)); [parts.append(sph(.012, (X - .002, y1 + .006, z + s_ * .068), iron)) for s_ in (-1, 1)]
    M.HOT['dungeon'] = parts
    bm = bmesh.new(); n = 40; R0 = .82; rows = []                                                                                # where it drags on the boards when it opens: a worn arc
    for k in range(n + 1):
        a = math.radians(3 + 84 * k / n); rr = [R0 + .01 * math.sin(k * .9), R0 + .055 + .012 * math.sin(k * 1.7)] ; rows.append([bm.verts.new((X - r_ * math.sin(a), y1 - r_ * math.cos(a), .004)) for r_ in rr])
    for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.faces.ensure_lookup_table()
    if bm.faces[0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new('scrape'); bm.to_mesh(me); bm.free(); sc = bpy.data.objects.new('scrape', me); bpy.context.collection.objects.link(sc); me.materials.append(mat('scrape', (.3, .19, .1), rough=.8, tex=gen_textures()['woodv'], scale=2, amt=.5)); M.HOT['scrape'] = [sc]

    # ---------------------------------------------------------------- the reading table under the gasolier (the house plan had one; the pictures were taken from where it stands)
    leather = bpy.data.materials['leather']; paper = bpy.data.materials['paper']; tz = .76
    M.hot('table', *PF.turned_table((TX, TY, 0), 0, wood, w=1.6, d=.9, h=tz, drawer=True, pull_m=brass)); box((1.3, .64, .004), (TX, TY, tz + .003), mat('baize', (.03, .09, .05), rough=.95, sheen=.4), .001)
    M.hot('tablechair', *chair((TX - .1, TY + .72, 0), math.pi, wood, leather))
    fol = [box((.62, .42, .018), (TX - .1, TY + .02, tz + .015), leather, .005)]
    for sx in (-1, 1):                                                       # the pages rise to the fold and fall to the edge
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); nu = 14; vs = [[bm.verts.new((TX - .1 + sx * .29 * u / nu, TY + .02 + dy, tz + .028 + .03 * math.sin(math.pi * min(1, (u / nu) * 1.02) ** .55) * (1 - .25 * u / nu))) for dy in (-.195, .195)] for u in range(nu + 1)]
        for u in range(nu):
            q = (vs[u][0], vs[u + 1][0], vs[u + 1][1], vs[u][1]); f_ = bm.faces.new(q if sx > 0 else q[::-1])
            for lp in f_.loops: k = next(k for k in range(nu + 1) if lp.vert in vs[k]); a = k / nu; lp[uvl].uv = (a if sx > 0 else 1 - a, 0 if lp.vert is vs[k][0] else 1)
        me = bpy.data.meshes.new('folio'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('folio', me); bpy.context.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]
        me.materials.append(imgmat('page%d' % sx, page_png('folio%d' % sx, 5 + sx, 'OF THE MOON\nAND THE TIDES' if sx < 0 else None, 'moon' if sx < 0 else None), rough=.9)); fol.append(o)
    M.hot('folio', *fol); M.hot('stack', pile(TX - .57, TY + .1, 6, 71, .25, .92)[0]); M.hot('stack2', pile(TX + .62, TY - .24, 2, 74, -.5, .72)[0])
    lx, ly = TX + .5, TY + .1; sh = glow('glow_lamp_green', (.02, .2, .08), (.04, .42, .15), .75)                                   # a brass lamp with a green shade
    lp = [lathe([(.085, 0), (.085, .012), (.05, .03), (.016, .05), (.014, .2), (.05, .23), (.055, .27), (.03, .3), (.014, .31), (.014, .36)], (lx, ly, tz + .006), brass, segs=32), lathe([(.156, 0), (.155, .01), (.147, .035), (.13, .062), (.106, .085), (.078, .102), (.05, .112), (.03, .116)], (lx, ly, tz + .33), sh, segs=40), lathe([(.012, 0), (.018, .012), (.006, .03)], (lx, ly, tz + .45), brass, segs=16)]
    M.hot('lamp1', *lp); light('L_lamp1', (lx, ly, tz + .36), 13, (1, .74, .44), .05)
    gl = [cyl(.05, .006, (TX + .24, TY - .23, tz + .014), bpy.data.materials['crystal'], verts=32, bevel=0), cyl(.008, .11, (TX + .335, TY - .275, tz + .014), wood, rot=(0, math.pi / 2, -.44), verts=12)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.052, minor_radius=.005, major_segments=40, minor_segments=8, location=(TX + .24, TY - .23, tz + .014)); o = bpy.context.active_object; o.data.materials.append(brass); gl.append(o); M.hot('glass', *gl)
    # the lectern's book, which had blank pages
    for sx in (-1, 1):
        o = plane_img(page_png('foot%d' % sx, 30 + sx, 'THE FOOTNOTES' if sx < 0 else None), .245, .33, (0, 0, 0), (0, 0, 0), name='page-foot%d' % sx, rough=.9); from mathutils import Euler
        e = Euler((.35, sx * .08, 0)); o.rotation_euler = e; o.location = Vector((-1.4 + sx * .14, FY - 1.0, 1.1)) + e.to_matrix() @ Vector((0, 0, .0165)); M.hot('lectern', o)

    # ---------------------------------------------------------------- books out of their shelves, wherever she put them down (Marie, 28 Dec). The ways to the doors, the swinging bookcase and the dungeon's scrape are kept clear
    for k, (x, y, n, seed, face_, big) in enumerate(PILES):
        o, z = pile(x, y, n, seed, face_, big); M.hot({0: 'pilechair', 2: 'pileshelf', 9: 'pilecase'}.get(k, 'piles%d' % k), o)
        if k in (4,): M.hot('piles4', *spread(x + .02, y - .02, .35, .15, .23, 3))
    M.hot('piles22', leaning(-1.62, 2.72, 3, 15, 0.), leaning(2.12, 2.72, 2, 17, -.1))
    M.hot('piles21', pile(LX + .3, wt - .42, 4, 81, 1.2, .82)[0], *spread(LX + .33, wt + .3, 1.35, .14, .21, 5, 'OF BODIES'))
    M.hot('ladderbook', tent((.55, FY - .62 - (1.65 - (.25 + 4 * .28)) * math.tan(.16), .25 + 4 * .28 + .0225), 0., .22, .15, .016, .2, 4))
    M.hot('piles20', pile(RX - .3, 2.2, 5, 91, -1.4, .85)[0])

    # ---------------------------------------------------------------- the lights
    globe = glow('glow_gas_globe', (.95, .9, .78), (1, .78, .5), 2.5); gasolier((TX, TY, 2.62), brass, globe, Hh - .06, arms=5, reach=.5, watts=34)
    shade = bpy.data.materials['glow_sconce_shade']; M.hot('sconce1', *sconce((LX + .006, .22, 2.05), (1, 0), brass, shade, 'L_sconce1'))
    # glass by name (the page draws it see-through and the bakes let light through it); the drinks are ordinary matt things inside
    for (a, b) in (('crystal', 'decanterglass'),):
        m = bpy.data.materials[a]; m.name = b
    for m in bpy.data.materials:
        if m.name.startswith('liq'): m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.
    boxes_from_hot(M, skip=('window', 'carpet', 'dungeon', 'scrape', 'swing')); t_ = json.loads(bpy.context.scene['taps']); t_['swing'] = [-2.9, -.6, -3.22, -2.83, .02, 3.6]; t_['scrape'] = [X - .9, X, y1 - .9, y1, -.01, .02]; bpy.context.scene['taps'] = json.dumps(t_)
    print('faces before joining', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
