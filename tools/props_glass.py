"""Glass and china for the realistic rooms (28 Dec 2026; Marie: the bar cart's bottles, and the cups and glasses in the cabinets, "looked kind of rough"). Used by the library's cart,
the parlor's china cabinet and the hall's china cupboard.

Three things the old ones lacked: a shape drawn as a smooth curve through a few points (turn()), so a shoulder is round and a lip has thickness; cut glass that is really cut (flutes() and
diamonds(): flat facets, each catching the lamps on its own); and what is inside drawn as a drink, dark in the middle and clear at its edge, with a level.
Names matter to the page (assets/house3d/house.js, GLASS): clearglass, greenglass, brownglass are seen through, and more solid towards their edges; `liq...` is a drink.
"""
import math, os, random
from room3d import *                       # noqa
from PIL import Image, ImageDraw, ImageFont

FELL = lambda k, s: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room3d-art', {'r': 'IMFeENrm28P.ttf', 'i': 'IMFeENit28P.ttf', 'c': 'IMFeENsc28P.ttf'}[k]), int(s))

def glass_m(name, col, tint=.0):
    """clear or coloured glass. Thin (it doesn't bend what's behind it), with its shine as a coat, which is how the page draws it"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, rough=.03, transmission=1., coat=1.); b = m.node_tree.nodes['Principled BSDF']; b.inputs['IOR'].default_value = 1.12; b.inputs['Coat Roughness'].default_value = .02; return m

def liquid_m(name, deep, edge):
    """a drink: `deep` seen straight on, `edge` where the glass turns away and there is less of it to look through.
    This paint is for Cycles pictures and the plain fallback only. The house page draws a drink clear (drinkBody in assets/house3d/house.js), from `drink` in room.json or, without one, from this paint"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, deep, rough=.12, coat=.6); nt = m.node_tree; b = nt.nodes['Principled BSDF']; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(lw.outputs['Facing'], mx.inputs['Factor']); mx.inputs['A'].default_value = tuple(deep) + (1,); mx.inputs['B'].default_value = tuple(edge) + (1,); nt.links.new(mx.outputs['Result'], b.inputs['Base Color']); return m

def curve(pts, n=4):
    """a smooth line through (radius, height) points; a third value of 1 makes that point a corner"""
    P = [(p[0], p[1]) for p in pts]; hard = [len(p) > 2 and p[2] or i in (0, len(pts) - 1) for i, p in enumerate(pts)]; out = [P[0]]
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; p0 = P[i - 1] if not hard[i] else (2 * a[0] - b[0], 2 * a[1] - b[1]); p3 = P[i + 2] if not hard[i + 1] else (2 * b[0] - a[0], 2 * b[1] - a[1])
        if hard[i] and hard[i + 1]: out.append(b); continue
        for k in range(1, n + 1):
            t = k / n; out.append(tuple(max(0., .5 * (2 * a[q] + (b[q] - p0[q]) * t + (2 * p0[q] - 5 * a[q] + 4 * b[q] - p3[q]) * t * t + (3 * a[q] - p0[q] - 3 * b[q] + p3[q]) * t ** 3)) if q == 0 else .5 * (2 * a[q] + (b[q] - p0[q]) * t + (2 * p0[q] - 5 * a[q] + 4 * b[q] - p3[q]) * t * t + (3 * a[q] - p0[q] - 3 * b[q] + p3[q]) * t ** 3) for q in (0, 1)))
    return out

def _mesh(V, F, m, loc, smooth, name, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    if uv:
        l = me.uv_layers.new(name='UVMap'); i = 0
        for f in uv:
            for q in f: l.data[i].uv = q; i += 1
    return o

def turn(pts, loc, m, segs=32, n=4, name='turned', uv=None):
    """a turned shape through a smooth line, from the bottom up on the outside (and down again on the inside, if the line comes back). uv=(z0, z1): a picture wrapped round it, once, between those heights"""
    c = curve(pts, n); V, F, U = [], [], []
    for (r, z) in c: V += [(max(r, 1e-5) * math.cos(2 * math.pi * i / segs), max(r, 1e-5) * math.sin(2 * math.pi * i / segs), z) for i in range(segs)]
    for k in range(len(c) - 1):
        for i in range(segs):
            j = (i + 1) % segs; F.append((k * segs + i, k * segs + j, (k + 1) * segs + j, (k + 1) * segs + i))
            if uv: h = lambda q: (c[q][1] - uv[0]) / (uv[1] - uv[0]); U.append([(i / segs, h(k)), ((i + 1) / segs, h(k)), ((i + 1) / segs, h(k + 1)), (i / segs, h(k + 1))])
    o = _mesh(V, F, m, loc, True, name, U if uv else None); return o

def flutes(z0, r0, z1, r1, loc, m, n=14, deep=.1, name='flutes'):
    """a band of upright cuts: hollow facets between sharp edges"""
    V, F = [], []; s = n * 2
    for (r, z) in ((r0, z0), (r1, z1)): V += [(r * (1 - deep * (i % 2)) * math.cos(2 * math.pi * i / s), r * (1 - deep * (i % 2)) * math.sin(2 * math.pi * i / s), z) for i in range(s)]
    for i in range(s): F.append((i, (i + 1) % s, s + (i + 1) % s, s + i))
    return _mesh(V, F, m, loc, False, name)

def diamonds(rows, loc, m, n=18, name='diamonds'):
    """a band cut in diamonds: each ring of points is turned half a step from the last. rows = [(radius, z), ...]"""
    V, F = [], []
    for k, (r, z) in enumerate(rows): V += [(r * math.cos(2 * math.pi * (i + .5 * (k % 2)) / n), r * math.sin(2 * math.pi * (i + .5 * (k % 2)) / n), z) for i in range(n)]
    for k in range(len(rows) - 1):
        for i in range(n):
            j = (i + 1) % n; a, b, c, d = k * n + i, k * n + j, (k + 1) * n + i, (k + 1) * n + j
            F += [(a, b, c), (b, d, c)] if k % 2 == 0 else [(a, d, c), (a, b, d)]
    return _mesh(V, F, m, loc, False, name)

def stopper(kind, r, loc, m):
    """ball (cut all over), mushroom, or disc (a chemist's)"""
    x, y, z = loc; neck = turn([(r * .42, 0), (r * .36, r * .5), (r * .3, r * .8, 1)], loc, m, 16, 2, 'stopper')
    if kind == 'ball':
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z + r * 1.6)); o = bpy.context.active_object; o.data.materials.append(m); return [neck, o]
    if kind == 'disc': return [neck, turn([(r * .3, 0, 1), (r * .95, .001, 1), (r, r * .12), (r, r * .4), (r * .95, r * .52, 1), (0, r * .52, 1)], (x, y, z + r * .75), m, 24, 2, 'stopper')]
    return [neck, diamonds([(r * .3, 0), (r * .95, r * .3), (r * 1.02, r * .55), (r * .7, r * .95), (r * .02, r * 1.1)], (x, y, z + r * .75), m, 12, 'stopper')]

def paper_label(name, rows, w=300, h=230, bg=(222, 206, 168), fg=(54, 30, 20), skull=False, px=2):
    """a printed label: IM Fell type in a double rule, a little foxed. rows = [(words, 'r'|'i'|'c', size), ...]"""
    W, H = w * px, h * px; im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); d.rectangle((9 * px, 9 * px, W - 10 * px, H - 10 * px), outline=fg, width=3 * px); d.rectangle((16 * px, 16 * px, W - 17 * px, H - 17 * px), outline=fg, width=px)
    for (cx, cy) in ((9, 9), (w - 10, 9), (9, h - 10), (w - 10, h - 10)): d.ellipse(((cx - 7) * px, (cy - 7) * px, (cx + 7) * px, (cy + 7) * px), fill=bg, outline=fg, width=2 * px)
    if skull:
        x, y = W / 2, 52 * px; q = px; d.ellipse((x - 24 * q, y - 24 * q, x + 24 * q, y + 18 * q), fill=fg); d.rectangle((x - 13 * q, y + 10 * q, x + 13 * q, y + 26 * q), fill=fg); [d.ellipse((x + s * 11 * q - 7 * q, y - 6 * q, x + s * 11 * q + 7 * q, y + 8 * q), fill=bg) for s in (-1, 1)]; [d.line((x + k * 6 * q, y + 16 * q, x + k * 6 * q, y + 26 * q), fill=bg, width=q) for k in (-1, 0, 1)]
    tot = sum(s * 1.16 for (_, _, s) in rows); y = (h - tot) / 2 + (26 if skull else 0)
    for (t, k, s) in rows:
        if t == '-': d.line((W * .32, (y + s / 2) * px, W * .68, (y + s / 2) * px), fill=fg, width=2 * px); d.ellipse((W / 2 - 4 * px, (y + s / 2 - 4) * px, W / 2 + 4 * px, (y + s / 2 + 4) * px), fill=fg); y += s; continue
        f = FELL(k, s * px); d.text((W / 2 - f.getlength(t) / 2, (y - s * .1) * px), t, font=f, fill=fg); y += s * 1.16
    a = np.asarray(im).astype(np.float32); rng = np.random.default_rng(len(name)); n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 14 * px); a *= (1 + n / (abs(n).max() + 1e-6) * .13)[..., None]; e = np.minimum(np.minimum(*np.mgrid[0:H, 0:W]), np.minimum(H - np.mgrid[0:H, 0:W][0], W - np.mgrid[0:H, 0:W][1])); a *= 1 - np.exp(-e / (9. * px))[..., None] * np.array([.16, .24, .34])
    p = os.path.join(TEX, 'paper-%s.png' % name); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p); return p

def wrap(path, r, z, h, wide, face, loc, name, rough=.8, m=None):
    """a label pasted round a bottle of radius r, its middle at height z, `wide` metres along the curve, facing the angle `face`"""
    n = 9; a0 = wide / r / 2; V, F, U = [], [], []
    for zz in (z - h / 2, z + h / 2): V += [((r + .0006) * math.cos(face - a0 + 2 * a0 * i / n), (r + .0006) * math.sin(face - a0 + 2 * a0 * i / n), zz) for i in range(n + 1)]
    for i in range(n): F.append((i, i + 1, n + 2 + i, n + 1 + i)); U.append([(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)])
    return _mesh(V, F, m or imgmat('label-' + name, path, rough), loc, True, 'label-' + name, U)

def ticket(name, word, r, z, face, loc, silver, flip=False):
    """a silver bottle ticket hung round a decanter's neck on its chain"""
    W, H = 460, 200; im = Image.new('RGB', (W, H), (188, 186, 178)); d = ImageDraw.Draw(im); [d.rounded_rectangle((k, k, W - 1 - k, H - 1 - k), 40 - k, outline=c, width=5) for k, c in ((4, (120, 118, 112)), (13, (226, 224, 216)), (22, (110, 108, 102)))]
    f = FELL('r', 88 if len(word) < 6 else 50); d.text((W / 2 - f.getlength(word) / 2, H / 2 - f.size * .62), word, font=f, fill=(38, 34, 32)); p = os.path.join(TEX, 'ticket-%s.png' % name); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; im.save(p); o = [wrap(p, r, z, .022, .05, face, loc, 'ticket-' + name, .35)]; o[0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .6; return o

def chain(pts, m, r=.0011):
    V, F = [], []
    for k, p in enumerate(pts): V += [(p[0] + r * math.cos(a), p[1] + r * math.sin(a) * .6, p[2] + r * math.sin(a)) for a in (0, 2.09, 4.19)]
    for k in range(len(pts) - 1):
        for i in range(3): j = (i + 1) % 3; F.append((k * 3 + i, k * 3 + j, k * 3 + 3 + j, k * 3 + 3 + i))
    return _mesh(V, F, m, (0, 0, 0), True, 'chain')

def cork(r, loc, m, up=.012): return turn([(r * .92, -.004, 1), (r, up * .8), (r * .93, up, 1), (0, up, 1)], loc, m, 16, 2, 'cork')

def drink(outer, level, loc, m, gap=.0035, base=.007, n=2, segs=24):
    """what's in the bottle: the bottle's own line, a little inside it, up to `level`, and the flat top with its rim drawn up the glass"""
    c = [(r - gap, z) for (r, z) in curve(outer, n) if z <= level and r > gap]; r1 = c[-1][0]; pts = [(0, base, 1), (max(.004, c[0][0] * .82), base, 1)] + [(r, max(z, base + .003)) for (r, z) in c[1:]] + [(r1, level, 1), (r1 * .93, level - .0014), (0, level - .0014, 1)]
    return turn(pts, loc, m, segs, 1, 'drink')

# ---------------------------------------------------------------------------------------------------------------- the drinking glasses
def wineglass(loc, m, h=.135, r=.031, fill=None, kind='sherry', cut=True, segs=18, bowl_m=None, gilt=None):
    """a small stemmed glass: a foot with a rise to it, a knopped stem, a bowl cut in flutes at its base"""
    b = h * .46; top = {'sherry': r * .92, 'coupe': r, 'rummer': r * 1.02}[kind]; o = [turn([(r * .98, 0, 1), (r, .0016), (r * .7, .0045), (.0055, .012), (.0036, b * .45), (.0064, b * .54), (.0064, b * .62), (.0036, b * .72), (.0045, b * .93), (.011, b + .003, 1)], loc, m, segs, 1, 'glassfoot')]
    bowl = [(.011, b + .003, 1), (r * .78, b + (h - b) * .28), (r, b + (h - b) * .62), (top, h, 1), (top - .0013, h + .0004, 1)]; o.append(turn(bowl, loc, bowl_m or m, segs, 3, 'bowl'))
    if gilt: o.append(turn([(top + .0002, h - .0032, 1), (top + .0005, h - .001), (top - .0002, h + .0006), (top - .0015, h + .0004, 1)], loc, gilt, segs, 1, 'giltrim'))
    if cut: o.append(flutes(b + .004, .0125, b + (h - b) * .3, r * .845, loc, bowl_m or m, 9, .06))
    if fill: o.append(drink(bowl, b + (h - b) * .55, loc, fill, .0016, b + .006, 3, segs))
    return o

# ---------------------------------------------------------------------------------------------------------------- the bar cart
def cart_glass(name, loc, face, brass, flip=False):
    """one of the ten bottles on Petunia's bar cart, by its name in rooms.js. `face`: which way its label looks; `flip` for a room built mirrored (the parlor), so the word reads right"""
    clear, green, brown = glass_m('clearglass', (.62, .68, .66)), glass_m('greenglass', (.05, .13, .05)), glass_m('brownglass', (.13, .05, .015)); silver = bpy.data.materials.get('silver') or mat('silver', (.8, .8, .78), metal=1, rough=.2); ck = bpy.data.materials.get('corkm') or mat('corkm', (.42, .26, .13), rough=.9); x, y, z = loc; o = []
    if name in ('port', 'sherry'):                                                      # a ship's-shouldered decanter: flutes at the base, a belt of diamonds, three rings on the neck
        L = [(.052, 0, 1), (.066, .006), (.0785, .045), (.082, .085), (.079, .12), (.055, .15), (.026, .17), (.0195, .19), (.0195, .2, 1)]; neck = [(.0195, .2, 1), (.0265, .204), (.0195, .209, 1), (.0265, .213), (.0195, .218, 1), (.0265, .222), (.0195, .227, 1), (.0185, .24), (.031, .254, 1), (.0305, .2565, 1), (.015, .254, 1)]
        o = [turn(L, loc, clear, 26, 3), turn(neck, loc, clear, 24, 2), flutes(.004, .0675, .05, .0812, loc, clear, 18, .05), diamonds([(.0832, .056), (.0852, .069), (.086, .082), (.0858, .095), (.0845, .108)], loc, clear, 24), drink(L, .118, loc, liquid_m('liq-port', (.15, .007, .014), (.5, .02, .04)) if name == 'port' else liquid_m('liq-sherry', (.9, .55, .03), (1, .72, .08)))] + stopper('mushroom', .027, (x, y, z + .243), clear)
        o += ticket(name, name.upper(), .0655, .142, face, loc, silver, flip); o.append(chain([(x + (.034 + .032 * abs(math.cos(t / 2)) ** 3) * math.cos(face + t), y + (.034 + .032 * abs(math.cos(t / 2)) ** 3) * math.sin(face + t), z + .168 - .017 * abs(math.cos(t / 2)) ** 3) for t in np.linspace(.35, 2 * math.pi - .35, 22)], silver))
    elif name == 'amontillado':                                             # tall and tapering, cut in long panels
        L = [(.056, 0, 1), (.066, .005), (.068, .025), (.058, .085), (.041, .14), (.026, .185), (.021, .205, 1)]
        o = [turn(L, loc, clear, 26, 3), turn([(.021, .205, 1), (.028, .21), (.021, .216, 1), (.0195, .232), (.029, .247, 1), (.0285, .2495, 1), (.014, .247, 1)], loc, clear, 24, 2), flutes(.03, .0698, .12, .0495, loc, clear, 12, .035), diamonds([(.0705, .008), (.0715, .018), (.0705, .028)], loc, clear, 24), drink(L, .112, loc, liquid_m('liq-sherry', (.34, .15, .022), (.75, .4, .08)))] + stopper('ball', .021, (x, y, z + .236), clear)
        o += ticket(name, 'AMONTILLADO', .0345, .158, face, loc, silver); o.append(chain([(x + .031 * math.cos(face + t), y + .031 * math.sin(face + t), z + .183 - .012 * abs(math.cos(t / 2)) ** 3) for t in np.linspace(.5, 2 * math.pi - .5, 20)], silver))
    elif name in ('absinthe', 'madeira', 'resurrect', 'cherry', 'chartreuse'):
        L, g, lq, lv, lb = {'absinthe': ([(.034, 0, 1), (.039, .004), (.0395, .02), (.0395, .165), (.036, .19), (.021, .228), (.0145, .25), (.0135, .29, 1)], green, None, 0, (.062, .078, .1)),
            'madeira': ([(.036, 0, 1), (.0415, .004), (.041, .02), (.042, .16), (.036, .186), (.0175, .207), (.0145, .23), (.0135, .272, 1)], brown, liquid_m('liq-madeira', (.1, .034, .01), (.3, .11, .03)), .19, (.066, .07, .085)),
            'resurrect': ([(.036, 0, 1), (.0415, .004), (.042, .02), (.042, .118), (.037, .137), (.019, .15), (.0155, .165), (.015, .195, 1)], brown, liquid_m('liq-res', (.11, .01, .006), (.3, .03, .015)), .12, (.07, .058, .068)),
            'cherry': ([(.033, 0, 1), (.0385, .004), (.039, .02), (.036, .09), (.038, .15), (.033, .172), (.0165, .196), (.0135, .215), (.013, .258, 1)], clear, liquid_m('liq-cherry', (.22, .006, .018), (.55, .02, .05)), .168, (.06, .054, .1)),
            'chartreuse': ([(.037, 0, 1), (.043, .004), (.0435, .02), (.0435, .125), (.038, .15), (.02, .172), (.0155, .19), (.015, .236, 1)], clear, liquid_m('liq-chartreuse', (.3, .34, .03), (.6, .66, .12)), .128, (.07, .056, .072))}[name]; r, t = L[-1][0], L[-1][1]
        o = [turn(L, loc, g, 24, 3), turn([(r, t - .001, 1), (r + .0042, t + .002), (r + .0045, t + .009), (r + .001, t + .013), (r - .001, t + .0145, 1), (r - .0045, t + .0142, 1), (r - .005, t + .006, 1)], loc, g, 20, 2)]
        if lq: o.append(drink(L, lv, loc, lq, segs=22))
        else: o.append(drink(L, .205, loc, liquid_m('liq-absinthe', (.07, .13, .02), (.22, .38, .07)), segs=28))
        o.append(cork(r - .003, (x, y, z + t + .012), ck))
        if name == 'resurrect':                                             # dipped in red wax, with the runs
            wx = mat('sealwax', (.2, .007, .007), rough=.35, coat=.5); o.append(turn([(r + .0055, t - .012, 1), (r + .0062, t - .004), (r + .006, t + .012), (r + .003, t + .024), (0, t + .0265, 1)], loc, wx, 20, 2)); o += [turn([(0, -l, 1), (.0022, -l + .003), (.002, 0), (0, .003, 1)], (x + (r + .0045) * math.cos(a), y + (r + .0045) * math.sin(a), z + t - .008), wx, 7, 1) for a, l in ((face + .5, .022), (face - .3, .013), (face + 2.4, .018), (face - 1.7, .026))]
        if name == 'cherry': o.append(flutes(.006, .0405, .038, .0402, loc, g, 12, .04))
        rows, kw = {'absinthe': ([('ABSINTHE', 'r', 52), ('-', '', 20), ('Pontarlier', 'i', 36), ('72 degrees', 'i', 26)], {'h': 330, 'bg': (214, 212, 170), 'fg': (24, 50, 26)}), 'madeira': ([('MADEIRA', 'r', 52), ('Malmsey', 'i', 36), ('-', '', 16), ('1820', 'r', 44)], {'h': 310}),
            'resurrect': ([('The', 'i', 26), ('RESURRECTIONIST', 'r', 29), ('-', '', 18), ('P. P.', 'i', 40)], {'bg': (24, 16, 20), 'fg': (206, 176, 118), 'h': 240}), 'cherry': ([('CHERRY', 'r', 50), ('BRANDY', 'r', 50), ('-', '', 16), ('Boston', 'i', 32)], {'h': 270, 'fg': (110, 16, 22)}), 'chartreuse': ([('CHARTREUSE', 'r', 41), ('-', '', 18), ('des Pères', 'i', 34)], {'h': 235, 'fg': (40, 56, 20)})}[name]
        r_ = max(p[0] for p in curve(L) if abs(p[1] - lb[2]) < lb[1] / 2 + .01); o.append(wrap(paper_label(name, rows, **kw), r_ + (.0004 if name != 'cherry' else .001), lb[2], lb[1], lb[0], face, loc, name))
    elif name == 'gin':                                                     # a stoneware flagon, dipped in brown to the shoulder, with a strap handle
        a_ = bpy.data.materials.get('stoneware') or mat('stoneware', (.62, .55, .42), rough=.45, coat=.5); d_ = mat('stonedip', (.2, .085, .03), rough=.3, coat=.7, tex=gen_textures()['plaster'], scale=6, amt=.35)
        o = [turn([(.046, 0, 1), (.05, .004), (.051, .03), (.0505, .135, 1)], loc, a_, 32, 3), turn([(.0505, .135, 1), (.049, .155), (.034, .185), (.019, .2), (.017, .215), (.023, .221), (.023, .231), (.015, .234, 1), (.011, .228, 1)], loc, d_, 32, 3), cork(.012, (x, y, z + .232), ck, .014)]
        t = face + 2.5; o.append(chain([(x + math.cos(t) * q, y + math.sin(t) * q, z + h) for q, h in curve([(.019, .207), (.036, .213), (.052, .198), (.053, .17), (.045, .152)], 4)], d_, .0062)); o.append(wrap(paper_label('gin', [('OLD TOM', 'r', 54), ('-', '', 20), ('London Gin', 'i', 38)]), .0512, .078, .062, .08, face, loc, 'gin'))
    elif name == 'ethanol':                                                 # a chemist's bottle: a square shoulder, a ground stopper, a skull on the label
        L = [(.043, 0, 1), (.047, .004), (.0475, .012), (.0475, .16), (.0445, .172), (.022, .181), (.0185, .188), (.0185, .206), (.026, .212, 1), (.026, .216, 1), (.013, .214, 1)]; pale = glass_m('spiritglass', (.5, .6, .62))
        o = [turn(L, loc, clear, 26, 3), drink([p for p in L if p[1] < .175], .142, loc, pale)] + stopper('disc', .021, (x, y, z + .205), clear) + [wrap(paper_label('ethanol', [('SPIRITS of WINE', 'r', 34), ('190 proof', 'i', 32)], h=250, bg=(228, 222, 204), fg=(112, 14, 12), skull=True), .0479, .085, .075, .09, face, loc, 'ethanol')]
    elif name == 'dust':                                                    # a corked jar, a third full, the powder slumped to one side
        L = [(.046, 0, 1), (.052, .005), (.053, .02), (.053, .1), (.049, .118), (.036, .128), (.034, .136), (.039, .142, 1), (.039, .147, 1), (.031, .1455, 1)]; du = mat('gravedust', (.2, .175, .16), rough=1., tex=gen_textures()['plaster'], scale=9, amt=.6)
        o = [turn(L, loc, clear, 26, 3), cork(.0315, (x, y, z + .143), ck, .016)]; q = turn([(0, .008, 1), (.043, .008, 1), (.049, .016), (.0492, .062, 1), (.03, .071), (0, .078, 1)], loc, du, 28, 3)
        for v in q.data.vertices: v.co.z += (v.co.x * .32 - v.co.y * .15) * (v.co.z > .05)
        o += [q, wrap(paper_label('dust', [('GRAVEYARD', 'r', 38), ('DUST', 'r', 46), ('-', '', 18), ('P. P.', 'i', 36)], bg=(24, 16, 20), fg=(206, 176, 118)), .0534, .06, .058, .078, face, loc, 'dust')]
    return o

def absinthe_glass(loc, spoon=True):
    """the absinthe glass: a heavy foot, a bubble at the bottom for the dose, a tall flared bowl"""
    g = glass_m('clearglass', (.62, .68, .66)); L = [(.031, 0, 1), (.0325, .0025), (.024, .006), (.0085, .012), (.0065, .022), (.009, .032), (.0165, .041), (.0165, .052), (.0135, .061), (.022, .075), (.033, .105), (.0385, .145, 1), (.037, .1455, 1)]
    return [turn(L, loc, g, 24, 3), drink([(.0085, .033), (.0165, .041), (.0165, .052), (.0145, .059)], .057, loc, liquid_m('liq-absinthe', (.07, .13, .02), (.22, .38, .07)), .0014, .034, 2, 20)]
