"""The map room's charts, drawn in code from real coastlines (28 Dec 2026, for the realistic map room; the first ones, of 16 Dec, were rough outlines). Writes
tools/room3d-art/chart-newengland.png, chart-harbour.png, chart-capeann.png, chart-islands.png, tides-1910.png and sky-ceiling.png; map_bake.py hangs them.

Coastline, rivers and state lines: Natural Earth 1:10m (public domain). Boston's shore and wharves: the city's own neighbourhood outlines (Boston Redevelopment Authority's open
data, by way of the click_that_hood collection). Harbour of the 1790s: that shore with the later landfill taken out and the lost islands put back by hand, roughly. Lettering: IM Fell
English (OFL). Soundings, wrecks and tide figures are set dressing, not to be navigated by. Run where GitHub can be reached: it fetches its sources into /home/claude/scratch/ne.
    python3 tools/map_charts.py [newengland harbour capeann islands tides sky]"""
import json, os, sys, math, random, urllib.request
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, 'room3d-art'); SRC = '/home/claude/scratch/ne'; os.makedirs(SRC, exist_ok=True)
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/%s.geojson'
def get(n):
    u = NE % n if n.startswith('ne_') else 'https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/boston.geojson'; f = os.path.join(SRC, n + '.geojson')
    if not os.path.exists(f): urllib.request.urlretrieve(u, f)
    return json.load(open(f))['features']
F = lambda k, s: ImageFont.truetype(os.path.join(ART, {'r': 'IMFeENrm28P.ttf', 'i': 'IMFeENit28P.ttf', 'c': 'IMFeENsc28P.ttf'}[k]), int(s))
INK = (46, 34, 26); RED = (138, 32, 28); PAPER = (226, 208, 166); LAND = (219, 194, 142); SEA = (190, 203, 186)

class Chart:
    def __init__(s, ext, w, h, seed=1):
        s.lo0, s.lo1, s.la1 = ext; s.w, s.h = w, h; s.k = w / (s.lo1 - s.lo0); s.c = 1 / math.cos(math.radians(s.la1 - .5 * h / s.k * .73)); s.la0 = s.la1 - h / s.k / s.c; s.rnd = random.Random(seed); s.land = np.zeros((h, w), np.uint8)
    def xy(s, lo, la): return ((lo - s.lo0) * s.k, (s.la1 - la) * s.k * s.c)
    def arr(s, r): a = np.array([q[:2] for q in r], float); return np.c_[(a[:, 0] - s.lo0) * s.k, (s.la1 - a[:, 1]) * s.k * s.c]
    def inside(s, a): return a[:, 0].max() > -50 and a[:, 0].min() < s.w + 50 and a[:, 1].max() > -50 and a[:, 1].min() < s.h + 50
    def polys(s, feats, v=255):
        for f in feats:
            g = f['geometry'] if 'geometry' in f else f
            if not g: continue
            for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
                a = s.arr(p[0])
                if s.inside(a): cv2.fillPoly(s.land, [np.round(s.arr(r) * 8).astype(np.int32) for r in p], v, cv2.LINE_AA, 3)
    def shape(s, ring, v=255):
        a = s.arr(ring); r = np.random.default_rng(len(ring) * 7 + int(abs(ring[0][0]) * 1e4) % 97)                       # a hand-set outline: its corners rounded, its edges broken up like a shore
        for _ in range(2): b = np.roll(a, -1, 0); a = np.stack([a * .78 + b * .22, a * .22 + b * .78], 1).reshape(-1, 2)
        for k in range(3):
            b = np.roll(a, -1, 0); l = np.hypot(*(b - a).T)[:, None]; a = np.stack([a, (a + b) / 2 + r.normal(0, .09, a.shape) * np.minimum(l, 60)], 1).reshape(-1, 2)
        cv2.fillPoly(s.land, [np.round(a * 8).astype(np.int32)], v, cv2.LINE_AA, 3)
    def paint(s, lines=(3, 8, 14, 21, 29, 38, 48), unit=1.):
        """the sheet: laid paper, a wash on land and sea, the shore inked, and water lines following it out to sea, as the engravers did them"""
        w, h = s.w, s.h; rng = np.random.default_rng(s.rnd.randrange(999)); L = (s.land / 255.)[..., None]; im = np.array(SEA) * (1 - L) + np.array(LAND) * L; sea = (s.land < 128).astype(np.uint8); d = cv2.distanceTransform(sea, cv2.DIST_L2, 5) / unit
        din = cv2.distanceTransform(1 - sea, cv2.DIST_L2, 5) / unit; im -= (np.exp(-din / 9) * (1 - sea))[..., None] * np.array([16, 34, 44]) * .8; im += (np.exp(-d / 60) * sea)[..., None] * np.array([-26, -8, -6])
        for i, q in enumerate(lines): a = np.clip(1.15 - np.abs(d - q) * unit, 0, 1) * sea * (.62 - i * .07); im = im * (1 - a[..., None]) + np.array((70, 86, 92)) * a[..., None]
        a = np.clip(1.9 * unit ** .5 - np.abs(cv2.distanceTransform(sea, cv2.DIST_L2, 5) + cv2.distanceTransform(1 - sea, cv2.DIST_L2, 5) - 1), 0, 1)[..., None]; im = im * (1 - a) + np.array(INK) * a
        s.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im); s.sea = d
    def lines(s, feats, col, wd, dash=None, ok=lambda p: True):
        for f in feats:
            g = f['geometry']
            if not g or not ok(f['properties']): continue
            for r in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]):
                a = s.arr(r)
                if not s.inside(a): continue
                if not dash: s.d.line([tuple(p) for p in a], fill=col, width=wd, joint='curve'); continue
                run = 0.
                for p, q in zip(a, a[1:]):
                    l = float(np.hypot(*(q - p))); t = 0.
                    while t < l: e = min(l, t + 3); x = p + (q - p) * t / max(l, 1e-6); y = p + (q - p) * e / max(l, 1e-6); on = (run + t) % (dash * 2) < dash; on and s.d.line((*x, *y), fill=col, width=wd); t = e
                    run += l
    def word(s, t, lo, la, k='i', size=26, col=INK, ang=0, gap=0, dot=False, side=1):
        x, y = s.xy(lo, la) if lo is not None else la; f = F(k, size); wd = sum(f.getlength(c) + gap for c in t); W = int(wd + 40); H = int(size * 1.7); a = Image.new('L', (W, H)); d = ImageDraw.Draw(a); u = 20
        if gap:
            for c in t: d.text((u, size * .25), c, font=f, fill=255); u += f.getlength(c) + gap
        else: d.text((20, size * .25), t, font=f, fill=255)
        if dot: s.d.ellipse((x - size * .16, y - size * .16, x + size * .16, y + size * .16), fill=col); x += side * (wd / 2 + size * .45)
        a = a.rotate(ang, expand=True, resample=Image.BICUBIC); s.im.paste(Image.new('RGB', a.size, col), (int(x - a.width / 2), int(y - a.height / 2)), a); s.d = ImageDraw.Draw(s.im)
    def rose(s, x, y, r, rhumbs=True):
        d = s.d
        if rhumbs:
            for k in range(32):
                a = k * math.pi / 16
                for q in range(int(r * 1.25), int(math.hypot(s.w, s.h)), 4):
                    X, Y = x + q * math.sin(a), y - q * math.cos(a)
                    if not (0 <= X < s.w - 4 and 0 <= Y < s.h - 4) or s.land[int(Y), int(X)] > 100: break
                    if q % 8 == int(r * 1.25) % 8 or k % 4 == 0: d.point((X, Y), fill=(120, 122, 108)); d.point((X + 1, Y), fill=(120, 122, 108))
        for q in (1., .93, .6): d.ellipse((x - r * q, y - r * q, x + r * q, y + r * q), outline=INK, width=max(1, int(r / 60)))
        for k in range(64): a = k * math.pi / 32; d.line((x + r * math.sin(a), y - r * math.cos(a), x + r * .93 * math.sin(a), y - r * .93 * math.cos(a)), fill=INK, width=max(1, int(r / 70)))
        for (n, L, wd, o) in ((8, .52, .09, 1), (4, .74, .13, .5), (4, 1.12, .16, 0)):
            for k in range(n):
                a = (k + (o if o != 1 else .5)) * 2 * math.pi / n; P = lambda l, b: (x + r * l * math.sin(b), y - r * l * math.cos(b)); tip = P(L, a)
                d.polygon([tip, P(wd, a - math.pi / 4), (x, y)], fill=RED if (o == 0 and k == 0) else INK); d.polygon([tip, P(wd, a + math.pi / 4), (x, y)], fill=PAPER, outline=INK)
        f = F('r', r * .34); d.text((x - f.getlength('N') / 2, y - r * 1.12 - r * .4), 'N', font=f, fill=INK)
    def soundings(s, n, size, near=10, top=70, avoid=()):
        f = F('i', size); k = 0
        for _ in range(n * 6):
            x, y = s.rnd.uniform(50, s.w - 50), s.rnd.uniform(50, s.h - 50); q = s.sea[int(y), int(x)]
            if q < near or any(a <= x <= c and b <= y <= e for (a, b, c, e) in avoid): continue
            s.d.text((x, y), str(max(1, int(q * s.rnd.uniform(.14, .22)) + s.rnd.randint(0, 3)) if q < 400 else s.rnd.randint(50, 95)), font=f, fill=(78, 80, 78)); k += 1
            if k >= n: break
    def wreck(s, lo, la, r=9): x, y = s.xy(lo, la); s.d.line((x - r, y, x + r, y), fill=RED, width=3); s.d.line((x, y - r, x, y + r), fill=RED, width=3)
    def cartouche(s, box, rows):
        x0, y0, x1, y1 = box; d = s.d; d.rounded_rectangle((x0 + 7, y0 + 9, x1 + 7, y1 + 9), 16, fill=(150, 152, 134)); d.rounded_rectangle(box, 16, fill=PAPER, outline=INK, width=4); d.rounded_rectangle((x0 + 11, y0 + 11, x1 - 11, y1 - 11), 9, outline=INK, width=2)
        for (cx, cy) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=PAPER, outline=INK, width=4); d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=RED)
        y = y0 + 30
        for (t, k, size, col) in rows: f = F(k, size); d.text(((x0 + x1) / 2 - f.getlength(t) / 2, y), t, font=f, fill=col); y += size * 1.28
    def finish(s, name, step=1., tick=True, neat=46):
        d = s.d; w, h = s.w, s.h; d.rectangle((0, 0, w - 1, h - 1), outline=PAPER, width=neat); d.rectangle((neat, neat, w - neat, h - neat), outline=INK, width=4); d.rectangle((neat - 18, neat - 18, w - neat + 18, h - neat + 18), outline=INK, width=2); d.rectangle((14, 14, w - 14, h - 14), outline=INK, width=1)
        lo = math.ceil(s.lo0 / step) * step - step; k = 0                    # the scale of degrees round the edge, black and white by turns
        while lo < s.lo1:
            a, b = (np.clip(s.xy(q, 0)[0], neat, w - neat) for q in (lo, lo + step))
            if k % 2 and b > a: d.rectangle((a, neat - 16, b, neat - 4), fill=INK); d.rectangle((a, h - neat + 4, b, h - neat + 16), fill=INK)
            lo += step; k += 1
        la = math.floor(s.la0 / step) * step
        while la < s.la1:
            a, b = (np.clip(s.xy(0, q)[1], neat, h - neat) for q in (la + step, la))
            if k % 2 and b > a: d.rectangle((neat - 16, a, neat - 4, b), fill=INK); d.rectangle((w - neat + 4, a, w - neat + 16, b), fill=INK)
            la += step; k += 1
        age(s.im, name, folds=(3, 2))

def age(im, name, folds=(0, 0), seed=2):
    """years: foxing, browned edges, the creases where it was folded"""
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; rng = np.random.default_rng(seed); n = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 16 + 2, w // 16 + 2)).astype(np.float32), (0, 0), 5), (w, h), interpolation=cv2.INTER_CUBIC); a *= (1 + n * .32)[..., None] if n.std() < .3 else 1
    y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); a *= 1 - np.exp(-e / (w * .035))[..., None] * np.array([.14, .22, .36])
    for _ in range(int(w * h / 26000)): cx, cy, r = rng.integers(0, w), rng.integers(0, h), rng.uniform(1.5, 5); cv2.circle(a, (int(cx), int(cy)), int(r), tuple(float(v) for v in a[cy, cx] * np.array([.9, .82, .68])), -1, cv2.LINE_AA)
    for k in range(1, folds[0] + 1): c = w * k / (folds[0] + 1); a *= (1 - .1 * np.exp(-((x - c) / 3) ** 2) + .05 * np.exp(-((x - c - 6) / 4) ** 2))[..., None]
    for k in range(1, folds[1] + 1): c = h * k / (folds[1] + 1); a *= (1 - .1 * np.exp(-((y - c) / 3) ** 2) + .05 * np.exp(-((y - c - 6) / 4) ** 2))[..., None]
    a *= 1 + rng.normal(0, .018, (h, w, 1)); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(ART, name + '.png')); print(name, w, h)

HOODS_NOW = None
def inset(c, box, ext, kind):
    """Boston in a corner of the great chart: `town` or `harbour`. Returns where a longitude and latitude fall on the great chart, for the pins"""
    x0, y0, x1, y1 = box; s = Chart(ext, x1 - x0, y1 - y0, 7); hoods = get('boston-cod')
    if kind == 'harbour':
        s.shape([(-71.14, 42.353), (-71.105, 42.354), (-71.088, 42.3585), (-71.079, 42.3685), (-71.083, 42.378), (-71.07, 42.392), (-71.04, 42.3935), (-71.02, 42.41), (-71.14, 42.42)]); s.shape([(-70.985, 42.41), (-70.965, 42.39), (-70.972, 42.375), (-70.964, 42.362), (-70.962, 42.352), (-70.97, 42.35), (-70.978, 42.362), (-70.986, 42.378), (-70.995, 42.41)])
        s.shape([(-71.04, 42.27), (-71.033, 42.294), (-71.018, 42.304), (-71.006, 42.3), (-71.01, 42.285), (-70.985, 42.27)]); s.shape([(-70.955, 42.26), (-70.94, 42.27), (-70.915, 42.262), (-70.9, 42.25), (-70.96, 42.24)]); s.shape([(-70.92, 42.3), (-70.905, 42.306), (-70.88, 42.29), (-70.872, 42.27), (-70.862, 42.27), (-70.868, 42.295), (-70.89, 42.31), (-70.92, 42.306)])
    else: s.shape([(-71.09, 42.3595), (-71.0775, 42.3665), (-71.0735, 42.3705), (-71.08, 42.38), (-71.1, 42.38)])
    s.polys(hoods); s.paint((3, 7, 12, 18, 25), 1.)
    if kind == 'town':
        for f in hoods:
            g = f['geometry']
            for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]): a = s.arr(p[0]); s.inside(a) and s.d.line([tuple(q) for q in a], fill=(150, 118, 78), width=2)
        s.shape_ = None; common = s.arr([(-71.0705, 42.3563), (-71.0647, 42.3523), (-71.0622, 42.3562), (-71.0637, 42.3577)]); s.d.polygon([tuple(q) for q in common], fill=(178, 184, 128), outline=INK); s.word('The Common', -71.0655, 42.355, 'i', 19)
        s.word('North End', -71.0535, 42.3657, 'i', 24); s.word('Copp’s Hill', -71.0561, 42.3674, 'i', 19, dot=True); s.word('Beacon Hill', -71.066, 42.3588, 'i', 22); s.word('Charles River', -71.0775, 42.3605, 'i', 22, (60, 80, 90), 62); s.word('Charlestown', -71.0625, 42.3745, 'i', 24); s.word('The Harbor', -71.0445, 42.3625, 'i', 24, (60, 80, 90), 78); s.word('Chinatown', -71.0608, 42.3497, 'i', 20)
    else:
        s.word('BOSTON', -71.063, 42.342, 'r', 34, gap=4); s.word('East Boston', -71.028, 42.374, 'i', 24); s.word('Long I.', -70.975, 42.3065, 'i', 21); s.word('Georges I.', -70.918, 42.3165, 'i', 24); s.word('Castle I.', -71.0, 42.3365, 'i', 21); s.word('Deer I.', -70.947, 42.357, 'i', 21); s.word('Hull', -70.887, 42.297, 'i', 22); s.word('Dorchester Bay', -71.026, 42.3155, 'i', 22, (60, 80, 90)); s.word('to the sea', -70.897, 42.345, 'i', 24, (60, 80, 90)); s.soundings(26, 18, 18)
    d = ImageDraw.Draw(c.im); d.rectangle((x0 - 14, y0 - 14, x1 + 22, y1 + 22), fill=(150, 146, 124)); d.rectangle((x0 - 14, y0 - 14, x1 + 13, y1 + 13), fill=PAPER, outline=INK, width=4); c.im.paste(s.im, (x0, y0)); d.rectangle((x0, y0, x1, y1), outline=INK, width=3); c.d = d; t = {'town': 'The Town', 'harbour': 'Boston Harbor'}[kind]; f = F('r', 36); tw = f.getlength(t)
    d.rectangle((x0 + 14, y1 - 62, x0 + 40 + tw, y1 - 14), fill=PAPER, outline=INK, width=2); d.text((x0 + 27, y1 - 60), t, font=f, fill=INK)
    return lambda lo, la: (x0 + s.xy(lo, la)[0], y0 + s.xy(lo, la)[1])

def newengland():
    c = Chart((-74.25, -66.65, 44.72), 2720, 1760); c.polys(get('ne_10m_land')); c.polys(get('ne_10m_minor_islands')); c.polys(get('ne_10m_lakes'), 0); c.shape([(-70.49, 43.127), (-70.462, 43.127), (-70.466, 43.112), (-70.485, 43.11)]); c.paint()
    riv = (92, 112, 118); c.lines(get('ne_10m_rivers_lake_centerlines_scale_rank'), riv, 3); c.lines(get('ne_10m_rivers_north_america'), riv, 2); c.lines(get('ne_10m_admin_1_states_provinces_lines'), (150, 84, 60), 3, 11, lambda p: p.get('adm0_a3', p.get('ADM0_A3')) == 'USA')
    for (t, lo, la, sz, g) in (('MAINE', -69.75, 44.45, 58, 26), ('NEW HAMPSHIRE', -71.32, 43.9, 28, 5), ('MASSACHUSETTS', -72.42, 42.47, 40, 9), ('CONNECTICUT', -72.72, 41.6, 36, 8)): c.word(t, lo, la, 'r', sz, gap=g, ang=78 if t == 'NEW HAMPSHIRE' else 0)
    c.word('RHODE I.', -71.57, 41.68, 'r', 22, ang=90); c.word('GULF OF MAINE', -68.65, 43.62, 'r', 54, (64, 82, 88), 14, 22); c.word('THE ATLANTIC', -68.35, 41.32, 'r', 56, (64, 82, 88), 0, 26); c.word('Cape Cod Bay', -70.28, 41.9, 'i', 24, (64, 82, 88)); c.word('Massachusetts Bay', -70.42, 42.36, 'i', 27, (64, 82, 88)); c.word('Long Island Sound', -72.65, 41.13, 'i', 27, (64, 82, 88), 9)
    for (t, lo, la, sd) in (('Boston', -71.06, 42.36, -1), ('Portland', -70.26, 43.66, -1), ('Portsmouth', -70.76, 43.07, -1), ('Salem', -70.89, 42.52, -1), ('Gloucester', -70.66, 42.61, 1), ('Provincetown', -70.18, 42.055, 1), ('Plymouth', -70.67, 41.96, -1), ('Newport', -71.31, 41.49, 1), ('Hartford', -72.68, 41.76, -1), ('Springfield', -72.59, 42.1, -1), ('Chicopee Falls', -72.58, 42.16, 1), ('Exeter', -70.95, 42.98, -1), ('York', -70.65, 43.16, -1), ('Boon Island', -70.476, 43.12, 1), ('Monhegan', -69.32, 43.76, 1), ('Rockland', -69.11, 44.1, -1), ('Bar Harbor', -68.2, 44.39, 1), ('Nantucket', -70.1, 41.28, 1), ('Block I.', -71.58, 41.17, 1), ('New Haven', -72.93, 41.31, 1), ('Worcester', -71.8, 42.27, -1)): c.word(t, lo, la, 'i', 36 if t in ('Boston', 'Boon Island', 'Chicopee Falls') else 27, dot=True, side=sd)
    B1, B2 = (96, 96, 926, 1000), (1700, 1010, 2624, 1600)
    c.rose(1640, 905, 130)
    c.soundings(170, 24, 26, avoid=[(B2[0] - 60, B2[1] - 60, B2[2] + 60, B2[3] + 60), (1980, 560, 2660, 960), (1480, 700, 1800, 1070), (1600, 420, 2400, 660)])
    for (lo, la) in ((-69.9, 41.55), (-70.02, 42.1), (-70.6, 42.68), (-69.25, 43.55), (-68.0, 43.95), (-70.35, 43.0)): c.wreck(lo, la)
    c.cartouche((2010, 590, 2624, 930), (('A Chart of', 'i', 40, INK), ('NEW ENGLAND', 'r', 64, INK), ('from the Sound to Passamaquoddy', 'i', 33, INK), ('The Route of Season One', 'i', 44, RED), ('P. P. del.', 'i', 28, INK)))
    town = inset(c, B1, (-71.0815, -71.0405, 42.3765), 'town'); harb = inset(c, B2, (-71.09, -70.862, 42.3935), 'harbour')
    c.finish('chart-newengland', .5)
    pins = {'Boston': c.xy(-71.06, 42.36), 'the Pickwick Club': town(-71.0608, 42.3513), 'Fort Warren, Georges Island': harb(-70.9283, 42.3197), 'the Ether Dome': town(-71.0682, 42.3634), 'the Medical College': town(-71.0702, 42.3622), 'the Dime Museum': town(-71.0597, 42.3599), 'Boon Island': c.xy(-70.476, 43.12), 'Chicopee Falls': c.xy(-72.58, 42.16), 'Mount Auburn': (B1[0] + 4, B1[1] + 150), 'the Charles': town(-71.0785, 42.3585)}      # Mount Auburn is off the inset's west edge, so its pin goes in the frame
    json.dump({k: [round(x / 2720, 4), round(y / 1760, 4)] for k, (x, y) in pins.items()}, open(os.path.join(ART, 'chart-pins.json'), 'w'), indent=1)      # fractions across and down the picture

def harbour():
    c = Chart((-71.1, -70.85, 42.41), 1500, 1000, 4)
    c.shape([(-71.2, 42.5), (-71.2, 42.353), (-71.115, 42.352), (-71.1, 42.356), (-71.087, 42.362), (-71.078, 42.37), (-71.083, 42.379), (-71.073, 42.387), (-71.056, 42.39), (-71.045, 42.396), (-71.03, 42.4), (-71.0, 42.408), (-70.99, 42.43), (-71.0, 42.5)])
    c.shape([(-71.0735, 42.385), (-71.0655, 42.3735), (-71.058, 42.3712), (-71.0515, 42.3745), (-71.0555, 42.3815), (-71.067, 42.387)])                                              # Charlestown
    c.shape([(-71.0675, 42.341), (-71.0645, 42.345), (-71.0585, 42.3505), (-71.0525, 42.355), (-71.0497, 42.3595), (-71.0512, 42.3635), (-71.0498, 42.3668), (-71.0555, 42.3692), (-71.0575, 42.3655), (-71.061, 42.3645), (-71.0625, 42.3672), (-71.0675, 42.3665), (-71.071, 42.3605), (-71.0715, 42.3545), (-71.0695, 42.3475), (-71.071, 42.343)])       # the old peninsula, before the filling
    c.shape([(-71.2, 42.344), (-71.095, 42.345), (-71.083, 42.34), (-71.0725, 42.3425), (-71.066, 42.34), (-71.066, 42.333), (-71.062, 42.327), (-71.05, 42.325), (-71.045, 42.3165), (-71.037, 42.312), (-71.047, 42.303), (-71.04, 42.293), (-71.023, 42.303), (-71.012, 42.3), (-71.01, 42.28), (-71.0, 42.2), (-71.2, 42.2)])
    c.shape([(-71.0585, 42.3385), (-71.053, 42.3425), (-71.043, 42.3405), (-71.031, 42.3375), (-71.0235, 42.3365), (-71.028, 42.331), (-71.044, 42.3295), (-71.054, 42.331)])          # South Boston
    c.shape([(-71.045, 42.372), (-71.0405, 42.3645), (-71.0305, 42.3635), (-71.024, 42.3705), (-71.015, 42.372), (-71.016, 42.378), (-71.029, 42.3805), (-71.0405, 42.3785)]); c.shape([(-71.012, 42.3845), (-71.0, 42.3795), (-70.992, 42.3865), (-71.0, 42.394), (-71.01, 42.392)])     # Noddle's and Hog islands
    c.shape([(-71.0165, 42.3545), (-71.0075, 42.3495), (-71.001, 42.354), (-71.0075, 42.3585)]); c.shape([(-70.996, 42.3565), (-70.991, 42.3535), (-70.987, 42.357), (-70.992, 42.36)]); c.shape([(-71.0315, 42.3555), (-71.026, 42.354), (-71.024, 42.3568), (-71.029, 42.3582)])          # Governor's, Apple and Bird islands
    c.shape([(-70.985, 42.43), (-70.965, 42.39), (-70.972, 42.375), (-70.964, 42.362), (-70.97, 42.35), (-70.98, 42.364), (-70.988, 42.38), (-70.998, 42.41)]); c.shape([(-70.98, 42.2), (-70.965, 42.268), (-70.945, 42.272), (-70.915, 42.264), (-70.9, 42.25), (-70.9, 42.2)]); c.shape([(-70.92, 42.3), (-70.905, 42.306), (-70.88, 42.29), (-70.872, 42.25), (-70.85, 42.24), (-70.85, 42.27), (-70.868, 42.295), (-70.89, 42.31), (-70.92, 42.306)])
    c.polys([f for f in get('boston-cod') if f['properties']['name'] == 'Harbor Islands']); c.shape([(-71.0125, 42.3385), (-71.008, 42.3365), (-71.0105, 42.3398)]); c.paint((3, 7, 12, 18, 25, 33))
    for (t, lo, la, k, z, g) in (('BOSTON', -71.0603, 42.3575, 'r', 23, 0), ('Charlestown', -71.0635, 42.38, 'i', 23, 0), ('Noddle’s I.', -71.0305, 42.3725, 'i', 24, 0), ('Hog I.', -71.0015, 42.387, 'i', 22, 0), ('Governor’s I.', -71.007, 42.3627, 'i', 21, 0), ('Apple I.', -70.989, 42.3638, 'i', 20, 0), ('Bird I.', -71.027, 42.3515, 'i', 19, 0), ('The Castle', -71.0055, 42.333, 'i', 20, 0), ('Dorchester', -71.075, 42.318, 'i', 30, 0), ('Dorchester Neck', -71.041, 42.3355, 'i', 18, 0), ('Roxbury', -71.082, 42.33, 'i', 28, 0), ('Long I.', -70.975, 42.3065, 'i', 21, 0), ('George’s I.', -70.9185, 42.3155, 'i', 20, 0), ('Hull', -70.89, 42.2985, 'i', 21, 0), ('Pulling Point', -70.952, 42.374, 'i', 20, 0)): c.word(t, lo, la, k, z, gap=g)
    c.word('Broad Sound', -70.915, 42.3475, 'i', 32, (64, 82, 88), 0); c.word('Nantasket Road', -70.915, 42.3285, 'i', 24, (64, 82, 88), 8); c.soundings(120, 17, 12, avoid=[(1040, 40, 1460, 330)]); c.wreck(-70.94, 42.337); c.wreck(-70.89, 42.372); c.cartouche((1075, 640 - 560, 1420, 300), (('The Harbor of', 'i', 26, INK), ('BOSTON', 'r', 50, INK), ('with its islands, 1794', 'i', 25, INK), ('soundings in fathoms', 'i', 19, INK))); c.rose(1290, 480, 70, False); c.finish('chart-harbour', .01, neat=36)

def capeann():
    c = Chart((-71.02, -70.02, 42.86), 1060, 1000, 9); c.polys(get('ne_10m_land')); c.polys(get('ne_10m_minor_islands')); c.shape([(-70.63, 42.637), (-70.6, 42.64), (-70.605, 42.63)]); c.paint((3, 7, 12, 18, 25, 33, 42))
    for (t, lo, la, z) in (('Cape Ann', -70.7, 42.665, 27), ('Gloucester', -70.72, 42.625, 21), ('Salem', -70.93, 42.51, 23), ('Ipswich', -70.86, 42.69, 22), ('Newburyport', -70.9, 42.8, 20)): c.word(t, lo, la, 'i', z)
    c.word('Ipswich Bay', -70.66, 42.74, 'i', 24, (64, 82, 88)); c.word('Stellwagen Bank', -70.17, 42.42, 'i', 25, (64, 82, 88), 62); c.word('Norman’s Woe', -70.66, 42.565, 'i', 20, RED); c.soundings(130, 19, 12, avoid=[(600, 60, 1010, 330)])
    for (lo, la) in ((-70.69, 42.58), (-70.55, 42.66), (-70.57, 42.61), (-70.82, 42.5), (-70.42, 42.55), (-70.86, 42.36)): c.wreck(lo, la, 8)
    c.rose(800, 520, 95); c.cartouche((640, 90, 1000, 300), (('Soundings off', 'i', 27, INK), ('CAPE ANN', 'r', 48, INK), ('and the wrecks thereof', 'i', 25, INK))); c.finish('chart-capeann', .05, neat=36)

def islands():
    c = Chart((-71.0, -69.72, 41.95), 1060, 1000, 5); c.polys(get('ne_10m_land')); c.polys(get('ne_10m_minor_islands')); c.paint((3, 7, 12, 18, 25, 33))
    for (t, lo, la, z) in (('Nantucket', -70.05, 41.28, 23), ('Martha’s Vineyard', -70.64, 41.385, 20), ('Cape Cod', -70.3, 41.69, 26), ('Falmouth', -70.59, 41.6, 19), ('New Bedford', -70.9, 41.72, 20)): c.word(t, lo, la, 'i', z)
    c.word('Nantucket Sound', -70.25, 41.49, 'i', 26, (64, 82, 88)); c.word('Buzzards Bay', -70.8, 41.53, 'i', 20, (64, 82, 88), 42); c.word('Vineyard Sound', -70.78, 41.42, 'i', 18, (64, 82, 88), 34); c.soundings(130, 18, 10, avoid=[(50, 740, 470, 960)])
    for (lo, la) in ((-69.95, 41.57), (-69.9, 41.45), (-70.1, 41.38), (-70.83, 41.35), (-69.92, 41.2)): c.wreck(lo, la, 8)
    c.rose(620, 860, 78, False); c.cartouche((75, 775, 455, 925), (('NANTUCKET SHOALS', 'r', 27, INK), ('and the whalemen’s road home', 'i', 25, INK))); c.finish('chart-islands', .1, neat=36)

def tides():
    w, h = 1000, 1400; im = Image.new('RGB', (w, h), PAPER); d = ImageDraw.Draw(im); d.rectangle((30, 30, w - 30, h - 30), outline=INK, width=5); d.rectangle((42, 42, w - 42, h - 42), outline=INK, width=2)
    for (t, k, z, y) in (('Tide Tables', 'r', 92, 60), ('High water at Commercial Wharf, Boston', 'i', 40, 172), ('for the Year 1910', 'c', 44, 226)): f = F(k, z); d.text((w / 2 - f.getlength(t) / 2, y), t, font=f, fill=INK)
    x0, y0 = 66, 312; cw = (w - 2 * x0) / 13; rh = 31.2; f = F('r', 21); fb = F('c', 23); d.line((x0, y0 - 6, w - x0, y0 - 6), fill=INK, width=4); d.line((x0, y0 + 32, w - x0, y0 + 32), fill=INK, width=2)
    for m, t in enumerate(('', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')): d.text((x0 + m * cw + cw / 2 - fb.getlength(t) / 2, y0), t, font=fb, fill=INK); m and d.line((x0 + m * cw, y0 - 6, x0 + m * cw, y0 + 40 + 31 * rh), fill=(150, 124, 90), width=1)
    t = 8 * 60 + 20
    for m, n in enumerate((31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)):
        for k in range(n):
            y = y0 + 38 + k * rh; m == 0 and d.text((x0 + 20, y), str(k + 1), font=fb, fill=RED if k % 7 == 1 else INK); s = '%d.%02d' % ((t // 60 - 1) % 12 + 1, t % 60); d.text((x0 + (m + 1) * cw + cw / 2 - f.getlength(s) / 2, y), s, font=f, fill=INK); t = (t + 50 + (k * 7 % 3)) % 1440
    f = F('i', 30); s = 'Allow for the wind. Allow for the moon. Allow for error.'; d.text((w / 2 - f.getlength(s) / 2, h - 82), s, font=f, fill=INK); age(im, 'tides-1910', (0, 1))

def sky():
    """the ceiling: the real sky over Boston at midnight as the 1st of November 2026 began, the night the first story was told; painted blue, the stars gilded by brightness. Room frame: x to
    the right is SOUTH, y up the picture is EAST (map_bake lays it on by position), so every star is overhead where it belongs"""
    import re
    P = 1900; S = 3; rng = np.random.default_rng(6); im = Image.new('RGB', (P, P), (15, 27, 66)); d = ImageDraw.Draw(im); g1, g2, g3 = (212, 164, 74), (160, 112, 40), (240, 212, 140); c = P / 2; R0 = P * .43
    raw = re.search(r'PEC_STARS\s*=\s*\[([^\]]*)\]', open(os.path.join(HERE, '..', 'assets', 'sky-stars.js')).read()).group(1); s = np.array([float(v) for v in raw.split(',') if v.strip()]).reshape(-1, 4) / 100
    jd = 2461345.5 + 4 / 24 ; T = jd - 2451545.0; lst = math.radians((280.46061837 + 360.98564736629 * T - 71.06) % 360); lat = math.radians(42.36); ra, de = np.radians(s[:, 0]), np.radians(s[:, 1]); H = lst - ra
    alt = np.arcsin(np.sin(lat) * np.sin(de) + np.cos(lat) * np.cos(de) * np.cos(H)); az = np.arctan2(-np.cos(de) * np.sin(H), np.sin(de) * np.cos(lat) - np.cos(de) * np.cos(H) * np.sin(lat))
    def at(al, z): r = (math.pi / 2 - al) / (math.pi / 2) * R0; return c - r * np.cos(z), c - r * np.sin(z)               # north to the left, east to the top
    for k in range(24): a = k * math.pi / 12; d.line((c + R0 * .08 * math.cos(a), c + R0 * .08 * math.sin(a), c + R0 * math.cos(a), c + R0 * math.sin(a)), fill=(30, 44, 84), width=2)
    for q in (1 / 3, 2 / 3): d.ellipse((c - R0 * q, c - R0 * q, c + R0 * q, c + R0 * q), outline=(38, 54, 96), width=3)
    ec = math.radians(23.44); L = np.radians(np.arange(0, 361, 2)); er, ed = np.arctan2(np.sin(L) * math.cos(ec), np.cos(L)), np.arcsin(math.sin(ec) * np.sin(L)); hh = lst - er; ea = np.arcsin(np.sin(lat) * np.sin(ed) + np.cos(lat) * np.cos(ed) * np.cos(hh)); ez = np.arctan2(-np.cos(ed) * np.sin(hh), np.sin(ed) * np.cos(lat) - np.cos(ed) * np.cos(hh) * np.sin(lat)); pts = [at(a, z) if a > 0 else None for a, z in zip(ea, ez)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])): p and q and i % 2 == 0 and d.line((*p, *q), fill=(150, 112, 50), width=4)
    n = 0
    for (a, z, m) in zip(alt, az, s[:, 2]):
        if a < math.radians(1.5): continue
        x, y = at(a, z); r = 1.5 * max(3.2, 21 - 4.2 * (m + 1.44) - (3 if m > 2 else 0)); k = 8 if m < 1.6 else 6 if m < 2.7 else 0; n += 1
        if not k: d.ellipse((x - r * .6, y - r * .6, x + r * .6, y + r * .6), fill=g1); continue
        r *= 1.25; t0 = float(rng.uniform(0, 1)); pp = [(x + (r if i % 2 == 0 else r * .4) * math.cos(t0 + i * math.pi / k), y + (r if i % 2 == 0 else r * .4) * math.sin(t0 + i * math.pi / k)) for i in range(2 * k)]; d.polygon(pp, fill=g1)
        for i in range(0, 2 * k, 2): d.polygon([(x, y), pp[i], pp[i + 1]], fill=g3)
    for (q, wd, col) in ((1.0, 9, g1), (1.035, 3, g2), (1.085, 9, g1)): d.ellipse((c - R0 * q, c - R0 * q, c + R0 * q, c + R0 * q), outline=col, width=wd)
    for k in range(72): a = k * math.pi / 36; q = 1.06; x, y = c + R0 * q * math.cos(a), c + R0 * q * math.sin(a); r = 7 if k % 6 == 0 else 3; d.ellipse((x - r, y - r, x + r, y + r), fill=g1)
    f = F('r', 66)
    for (t, z) in (('N', 0), ('E', 90), ('S', 180), ('W', 270)):
        z = math.radians(z); x, y = c - R0 * 1.06 * math.cos(z), c - R0 * 1.06 * math.sin(z); d.ellipse((x - 52, y - 52, x + 52, y + 52), fill=(15, 27, 66), outline=g1, width=6); b = Image.new('L', (100, 100)); ImageDraw.Draw(b).text((50, 48), t, font=f, fill=255, anchor='mm'); b = b.rotate({'N': 90, 'E': 0, 'S': 270, 'W': 180}[t]).transpose(Image.FLIP_LEFT_RIGHT if t in 'EW' else Image.FLIP_TOP_BOTTOM); im.paste(Image.new('RGB', b.size, g3), (int(x - 50), int(y - 50)), b)
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                      # the corners: a quarter sun, plain rays, no face
        x, y = c + sx * P * .47, c + sy * P * .47
        for k in range(10):
            a = math.atan2(-sy, -sx) + (k - 4.5) * math.radians(9.6); q = 220 if k % 2 else 165; w_ = .05; d.polygon([(x + 78 * math.cos(a - w_ * 2.2), y + 78 * math.sin(a - w_ * 2.2)), (x + q * math.cos(a), y + q * math.sin(a)), (x + 78 * math.cos(a + w_ * 2.2), y + 78 * math.sin(a + w_ * 2.2))], fill=g1 if k % 2 else g2)
        d.ellipse((x - 66, y - 66, x + 66, y + 66), fill=g1, outline=g3, width=5)
    for (i, wd, col) in ((0, 34, (90, 58, 22)), (34, 8, g1), (50, 3, g2)): d.rectangle((i, i, P - 1 - i, P - 1 - i), outline=col, width=wd)
    a = np.asarray(im).astype(np.float32); m = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (120, 120)).astype(np.float32), (0, 0), 6), (P, P), interpolation=cv2.INTER_CUBIC); a *= (1 + m * 1.3)[..., None]; a *= 1 + rng.normal(0, .03, (P, P, 1)); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(ART, 'sky-ceiling.png')); print('sky', n, 'stars')

if __name__ == '__main__':
    for k in sys.argv[1:] or ('newengland', 'harbour', 'capeann', 'islands', 'tides', 'sky'): globals()[k]()
