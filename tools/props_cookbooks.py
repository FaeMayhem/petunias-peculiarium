"""The kitchen's shelf of cookbooks (31 Dec 2026, Marie: "add some cookbooks to the kitchen, both old and new, meaning celandines and petunias... that go back to the 1800s from her era, and from previous to that for celandine.
Modern ones can be mixed in, and I also like the idea of an anatomy book being in the mix"). Real books, with their real dates; the words about them are in assets/shelves.js (the set `kitchen`), in the same order.
Celandine's (before 1800) are on the upper shelf in worn calf and vellum; Petunia's (the 1800s) on the lower in publishers' cloth, Gray's Anatomy among them; the modern ones are mixed in with both.
shelf(): stands against a wall at y = 0 behind it, faces -y, its lower board at z = 0, W wide."""
import math, os, random, bpy
from mathutils import Vector
from PIL import Image, ImageDraw
import room3d as R, props_spreads as SP, props_glass as GL, props_medium as PM
W, H, DEEP = .62, .66, .185; PX = 3600; UP = .33
# (words on the spine, thickness, height, depth, cover, lettering, kind)      kind: calf (raised bands, a label), vellum (ink by hand), cloth (gilt, publisher's), wrap (a modern paper jacket)
TOP = [(('WOOLLEY', 'QUEEN-LIKE', 'CLOSET'), .026, .165, .11, (62, 34, 18), 0, 'calf'), (('Culpeper', 'Herbal'), .042, .2, .14, (186, 166, 122), 0, 'vellum'), (('COMPLEAT', 'HOUSEWIFE', 'E. SMITH'), .034, .19, .125, (78, 42, 20), 1, 'calf'), (('ART OF', 'COOKERY', 'BY A LADY'), .038, .2, .13, (52, 28, 16), 0, 'calf'),
       (('CARTER', 'FRUGAL', 'HOUSEWIFE'), .022, .16, .105, (98, 58, 28), 2, 'calf'), (('American', 'Cookery'), .012, .16, .1, (150, 128, 90), 0, 'vellum'), (('Joy of Cooking', '1931'), .044, .215, .15, (38, 78, 112), 0, 'wrap'), (('KITCHINER', "COOK'S", 'ORACLE'), .034, .18, .115, (44, 52, 34), 0, 'calf'),
       (('Mastering the Art of French Cooking', ''), .052, .25, .17, (196, 188, 172), 3, 'wrap')]
LOW = [(('VIRGINIA', 'HOUSE-WIFE', '1824'), .024, .175, .11, (96, 40, 28), 0, 'cloth'), (('FRUGAL', 'HOUSEWIFE', 'MRS. CHILD'), .018, .165, .105, (92, 82, 54), 0, 'cloth'), (('MODERN', 'COOKERY', 'ACTON'), .04, .18, .12, (30, 58, 46), 0, 'cloth'), (('GRAY', 'ANATOMY'), .062, .25, .17, (58, 26, 18), 0, 'cloth'),
       (('BEETON', 'HOUSEHOLD', 'MANAGEMENT'), .064, .19, .13, (28, 36, 78), 0, 'cloth'), (('Unmentionable Cuisine', 'SCHWABE'), .032, .235, .16, (156, 42, 26), 0, 'wrap'), (('RUSSELL', 'DOMESTIC', 'COOK BOOK'), .01, .17, .11, (112, 92, 60), 0, 'cloth'), (("PARLOA'S", 'NEW', 'COOK BOOK'), .036, .195, .13, (102, 30, 34), 0, 'cloth'),
       (('OLD', 'SOUTHERN', 'COOKING', 'FISHER'), .02, .185, .12, (70, 50, 30), 0, 'cloth'), (('BOSTON', 'COOK BOOK', 'LINCOLN'), .042, .2, .135, (36, 66, 50), 0, 'cloth'), (('BOSTON', 'COOKING-SCHOOL', 'COOK BOOK', 'FARMER'), .044, .2, .135, (118, 88, 34), 0, 'cloth')]
TOP, LOW = [[(b[0], round(b[1] * 1.3, 4), *b[2:]) for b in L] for L in (TOP, LOW)]
GILT = (206, 164, 84); LAB = [(120, 26, 22), (26, 50, 36), (30, 24, 20)]
def fit(d, words, w, size, kind='c'):
    while size > 9 and d.textlength(words, font=GL.FELL(kind, size)) > w: size -= 1
    return GL.FELL(kind, size)
def spine(b, seed):
    words, t, h, _, col, lab, kind = b; w_, h_ = max(24, int(t * PX * 1.25)), int(h * PX); im = Image.new('RGB', (w_, h_), col); d = ImageDraw.Draw(im); rnd = random.Random(seed); q = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in c)
    for _ in range(900): x, y = rnd.randrange(w_), rnd.randrange(h_); r = rnd.randint(1, 9); d.line((x, y, x + rnd.randint(-2, 2), y + r), fill=q(col, rnd.uniform(.78, 1.16)))
    if kind == 'calf':
        for k in range(1, 6): y = h_ * k // 6; d.rectangle((0, y - 7, w_, y + 7), fill=q(col, .7)); d.rectangle((0, y - 6, w_, y - 1), fill=q(col, 1.5)); [d.line((0, y + s, w_, y + s), fill=q(GILT, .75), width=2) for s in (-11, 11)]
        y0, y1 = h_ // 6 + 14, h_ // 3 + h_ // 12 - 2; d.rectangle((3, y0, w_ - 4, y1), fill=LAB[lab % 3]); d.rectangle((6, y0 + 4, w_ - 7, y1 - 4), outline=GILT, width=1); n = len(words)
        for i, s in enumerate(words): d.text((w_ / 2, y0 + (y1 - y0) * (i + .6) / (n + .2)), s, font=fit(d, s, w_ * .8, 34), fill=GILT, anchor='mm')
    elif kind == 'vellum':
        for i, s in enumerate(words): L = Image.new('L', (int(h_ * .38), w_)); e = ImageDraw.Draw(L); e.text((L.width / 2, w_ / 2), s, font=fit(e, s, L.width * .94, int(w_ * .62), 'i'), fill=210, anchor='mm'); L = L.rotate(-90, expand=True); im.paste((66, 40, 22), (0, int(h_ * (.12 + .38 * i))), L)
        [d.rectangle((0, y, w_, y + 9), fill=q(col, .8)) for y in (int(h_ * .1), int(h_ * .9))]
    elif kind == 'cloth':
        for y in (18, 30, h_ - 32, h_ - 20): d.line((0, y, w_, y), fill=GILT, width=4 if y in (18, h_ - 20) else 2)
        if t < .021:
            s = '  '.join(words); L = Image.new('L', (int(h_ * .86), w_)); e = ImageDraw.Draw(L); e.text((L.width / 2, w_ / 2), s, font=fit(e, s, L.width * .94, int(w_ * .6)), fill=255, anchor='mm'); im.paste(GILT, (0, int(h_ * .07)), L.rotate(-90, expand=True))
        else:
            for i, s in enumerate(words): d.text((w_ / 2, h_ * .13 + i * 58), s, font=fit(d, s, w_ * .84, 54), fill=GILT, anchor='mm')
            cy = h_ * .68; r = w_ * .26; d.ellipse((w_ / 2 - r, cy - r * 1.4, w_ / 2 + r, cy + r * 1.4), outline=GILT, width=4); d.ellipse((w_ / 2 - r * .5, cy - r * .7, w_ / 2 + r * .5, cy + r * .7), fill=GILT); [d.line((w_ / 2, cy + s * r * 1.4, w_ / 2, cy + s * r * 2.6), fill=GILT, width=4) for s in (-1, 1)]
    else:
        ink = (120, 24, 24) if lab == 3 else (238, 226, 196); L = Image.new('L', (int(h_ * .92), w_)); e = ImageDraw.Draw(L); e.text((8, w_ * .5), words[0], font=fit(e, words[0], L.width * (.94 if not words[1] else .7), int(w_ * .66), 'r'), fill=255, anchor='lm')
        if words[1]: e.text((L.width - 8, w_ * .5), words[1], font=fit(e, words[1], L.width * .24, int(w_ * .4), 'c'), fill=255, anchor='rm')
        im.paste(ink, (0, int(h_ * .04)), L.rotate(-90, expand=True)); d.rectangle((0, 0, w_, 10), fill=q(ink, .8)); d.rectangle((0, h_ - 11, w_, h_), fill=q(ink, .8))
    return im
def volume(b, img, uv, seed):
    """one book, standing: its spine at y = -DEEP side (-y), its foot at z = 0, middle x = 0"""
    words, t, h, dp, col, _, kind = b; c = tuple((v / 255) ** 2.2 for v in col); m = R.mat('book-%s-%d' % (kind, seed), c, rough=.45 if kind == 'wrap' else .7, coat=.2 if kind == 'calf' else 0.); pg = bpy.data.materials.get('cookpages') or R.mat('cookpages', (.55, .46, .3), rough=.95)
    rise = min(.007, t * .22); e = .0022; o = [R.box((t - .002, dp - .006, h - .006), (0, dp / 2 + .002, h / 2), pg, .0006)] + [R.box((e, dp, h), (s * (t / 2 - e / 2), dp / 2, h / 2), m, .0006) for s in (-1, 1)]; n = 8; V, F, U = [], [], []
    for i in range(n + 1): a = -1 + 2 * i / n; V += [(a * t / 2, -rise * (1 - a * a), z) for z in (0, h)]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; x0, x1, y0, y1 = uv; U = [[(x0 + (x1 - x0) * (k / n), y) for k, y in ((i, y0), (i + 1, y0), (i + 1, y1), (i, y1))] for i in range(n)]; q = GL._mesh(V, F, img, (0, 0, 0), True, 'label-spine', U); o.append(q)
    for z in (0, h): v = [(a / n * t - t / 2, -rise * (1 - (2 * a / n - 1) ** 2), z) for a in range(n + 1)]; f = tuple(range(n + 1)); o.append(GL._mesh(v, [f[::-1] if z else f], m, (0, 0, 0), False, 'spine-end'))
    return o
def shelf(wood):
    ims = [spine(b, k) for k, b in enumerate(TOP + LOW)]; g = 10; w_ = sum(i.width + g for i in ims); h_ = max(i.height for i in ims); at = Image.new('RGB', (w_, h_), (40, 30, 22)); x = 0; uv = []
    for i in ims: at.paste(i, (x, h_ - i.height)); uv.append(((x + .5) / w_, (x + i.width - .5) / w_, 0., i.height / h_)); x += i.width + g
    p = os.path.join(SP.TEX, 'cookspines.png'); at.save(p); im = R.imgmat('label-cookspines', p, .6); T = .018
    o = [R.box((W, DEEP, T), (0, -DEEP / 2, z), wood, .003) for z in (-T / 2, UP - T / 2)] + [R.box((T, DEEP, H + .06), (s * (W / 2 + T / 2), -DEEP / 2, H / 2 - .02), wood, .004) for s in (-1, 1)] + [R.box((W, .01, H + .03), (0, -.005, H / 2 - .005), wood, .001), R.box((W + .07, DEEP + .02, T), (0, -DEEP / 2 - .004, H + .015), wood, .004)]
    for j, L in enumerate((TOP, LOW)):
        z = UP + .0005 if j == 0 else .0005; x = -W / 2 + .012; rnd = random.Random(j + 3)
        for k, b in enumerate(L):
            i = k + (len(TOP) if j else 0); q = volume(b, im, uv[i], i); t, h, dp = b[1:4]; tilt = 0.
            if k == len(L) - 1: tilt = math.atan2(.03, h); x += .004
            o += PM.place(q, (x + t / 2 + (h * math.sin(tilt) if tilt else 0), -DEEP + .012 + rnd.uniform(0, .012), z + (t / 2 * math.sin(tilt))), 0, (0, -tilt, 0)); x += t + .0015
        if j == 0:
            q = mortar((.225, -.1, z)); q[1].matrix_world = __import__('mathutils').Matrix.Translation((.215, -.1, z + .036)) @ __import__('mathutils').Euler((.1, .5, 0)).to_matrix().to_4x4(); o += q
        print('row', j, 'ends', round(x, 3), 'of', W / 2)
    return o
def mortar(at):
    """Celandine's: a stone mortar and its pestle, at the end of her row"""
    m = bpy.data.materials.get('mortarstone') or R.mat('mortarstone', (.34, .33, .3), rough=.8, tex=SP.gen_textures()['plaster'], scale=9, amt=.5)
    return PM.place([GL.turn([(0, 0, 1), (.042, 0, 1), (.045, .008), (.036, .02), (.05, .045), (.058, .085, 1), (.056, .09), (.049, .088, 1), (.04, .05), (0, .028, 1)], (0, 0, 0), m, 28, 3, 'turned-mortar'), GL.turn([(0, 0, 1), (.017, .003), (.02, .016), (.011, .04), (.0095, .1), (.014, .122), (0, .13, 1)], (0, 0, 0), m, 16, 3, 'turned-pestle')], at, 0)
