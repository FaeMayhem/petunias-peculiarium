"""Pictures to hang in crowds (31 Dec 2026, Marie said yes to "fill the bare walls"). Drawn in code, or the plates of the 1918 Gray's Anatomy (public domain, tools/gray-src).
picture(name) returns the file of one; HANG says which room has which, and how big (metres, without its frame).   python3 tools/gallery.py     draws them all on one sheet to look at"""
from papers import *
from PIL import ImageDraw, ImageFont, ImageFilter
G = os.path.join(OUT, 'gallery'); os.makedirs(G, exist_ok=True); ART = os.path.join(ROOT, 'tools/room3d-art'); IT, RM, SC = (os.path.join(ART, 'IMFe%s28P.ttf' % k) for k in ('ENit', 'ENrm', 'ENsc'))
PAPER, INK = '#d9c9a2', '#2a211a'
class Card(Sheet):
    """a picture w by h, 0,0 in the middle, on old paper"""
    def __init__(s, w, h, paper=PAPER, px=620):
        s.w, s.h = w, h; k = px / max(w, h); s.k = k; s.px, s.py = int(w * k), int(h * k); s.im = cairo.ImageSurface(cairo.FORMAT_RGB24, s.px, s.py); s.c = cairo.Context(s.im); s.c.set_source_rgb(*rgb(paper)); s.c.paint(); s.c.translate(s.px / 2, s.py / 2); s.c.scale(k, -k); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.words = []
    def at(s, fn, x=0, y=0, k=1., a=0., flip=False): s.c.save(); s.c.translate(x, y); s.c.rotate(a); s.c.scale(-k if flip else k, k); fn(s.c); s.c.restore()
    def rule(s, inset, t=.004, col=INK): s.c.rectangle(-s.w / 2 + inset, -s.h / 2 + inset, s.w - 2 * inset, s.h - 2 * inset); line(s.c, col, t)
    def say(s, t, y, size, font=RM, col=INK, x=0): s.words.append((t, x, y, size, font, col))
    def save(s, name, age=1.):
        im = Image.fromarray((s.array() * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for t, x, y, size, font, col in s.words: f = ImageFont.truetype(font, max(6, int(size * s.k))); d.text((s.px / 2 + x * s.k, s.py / 2 - y * s.k), t, font=f, fill=tuple(int(q * 255) for q in rgb(col)), anchor='mm')
        a = np.asarray(im, np.float32) / 255; r = np.random.default_rng(abs(hash(name)) % 9999 if False else sum(map(ord, name))); n = cv2.GaussianBlur(r.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 22); n /= n.std(); yy, xx = np.mgrid[-1:1:a.shape[0] * 1j, -1:1:a.shape[1] * 1j]; edge = np.clip((np.maximum(abs(xx), abs(yy)) - .8) / .2, 0, 1) ** 2
        a = a * (1 - age * (.03 * np.clip(n, -1.5, 2.5) + .2 * edge))[..., None] * np.array([1, 1 - .012 * age, 1 - .05 * age]); p = os.path.join(G, name + '.png'); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p); return p
def gray(n, cap, w=.3, h=.4):
    c = Card(w, h, '#ddd0ad'); c.rule(.018, .0018); c.say(cap, -h / 2 + .036, .019, IT); p = Image.open(os.path.join(ROOT, 'tools/gray-src/%s.jpg' % n)).convert('RGB'); a = np.asarray(p.convert('L')); lit = a > 235; r_, c_ = np.where(lit.mean(1) > .15)[0], np.where(lit.mean(0) > .15)[0]; p = p.crop((c_.min() + 2, r_.min() + 2, c_.max() - 1, r_.max() - 1)); a = 255 - np.asarray(p.convert('L')); ys, xs = np.where(a > 24); p = p.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); f = c.save('gray-' + n); im = Image.open(f).convert('RGB'); k = min((c.px - .07 * c.k) / p.width, (c.py - .13 * c.k) / p.height); p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS)
    b = np.asarray(im, np.float32); y0 = int((c.py - .045 * c.k - p.height) / 2); x0 = (c.px - p.width) // 2; q = np.asarray(p, np.float32) / 255; b[y0:y0 + p.height, x0:x0 + p.width] *= q; Image.fromarray(b.astype(np.uint8)).save(f); return f
def bill(name, lines, w=.28, h=.42, paper='#d8c496', orn=None):
    """a printed bill or a music cover: rules, an ornament, and lines of (words, size, face)"""
    c = Card(w, h, paper); c.rule(.014, .003); c.rule(.02, .0012); y = h / 2 - .04; tall = sum(.024 if ln is None else ln[1] + .012 if callable(ln[0]) else min(ln[1], (w - .062) / max(1e-3, ImageFont.truetype(ln[2], 200).getlength(ln[0]) / 200)) * 1.3 for ln in lines); q_ = min(1, (h - .075) / tall)
    for ln in lines:
        if ln is None: c.c.move_to(-w * .22, y); c.c.line_to(w * .22, y); line(c.c, INK, .0015); c.at(lambda q: star(q, 0, 0, .008, 4, INK, .4), 0, y); y -= .024 * q_
        elif callable(ln[0]): c.at(ln[0], 0, y - ln[1] * q_ / 2, ln[2] * q_); y -= (ln[1] + .012) * q_
        else: z = min(ln[1], (w - .062) / max(1e-3, ImageFont.truetype(ln[2], 200).getlength(ln[0]) / 200)) * q_; c.say(ln[0], y - z / 2, z, ln[2]); y -= z * 1.3
    return c.save(name)
def motif(room, which=0):
    """a motif out of a room's paper, to draw by itself"""
    got = []; real = Sheet.put
    def spy(s, fn, x, y, a=0., k=1., flip=False): got.append(fn); 
    import papers as PP; was = PP.s_put; Sheet.put = spy; PP.s_put = lambda s, fn, *a: got.append(fn)
    try: PP.PAPERS[room]()
    finally: Sheet.put = real; PP.s_put = was
    seen = []; [seen.append(f) for f in got if getattr(f, '__name__', '') not in ('<lambda>',) and f.__name__ not in [q.__name__ for q in seen]]; return {f.__name__: f for f in seen}
def moths(name, n, m, seed):
    """a case of moths, pinned and labelled"""
    w, h = .5 if n > 2 else .3, .38; c = Card(w, h, '#e2d8bd'); mo = motif('wing')['moth']; r = random.Random(seed); pal = PAPERS
    for i in range(n):
        for j in range(m):
            x, y = (i + .5) / n * (w - .04) - (w - .04) / 2, (j + .5) / m * (h - .05) - (h - .05) / 2 + .012; k = min(w / n, h / m) * r.uniform(1.5, 1.95); c.at(lambda q: mo(q), x, y, k, r.uniform(-.04, .04)); c.c.rectangle(x - .02, y - h / m * .43, .04, .012); fill(c.c, '#f1ead6'); c.c.move_to(x - .014, y - h / m * .43 + .006); c.c.line_to(x + .014, y - h / m * .43 + .006); line(c.c, INK, .0012); c.c.arc(x, y + .004, .0022, 0, 2 * PI); fill(c.c, '#1a1512')
    a = c.array().copy(); on = np.abs(a - np.array(rgb('#e2d8bd'), np.float32)).sum(-1, keepdims=True) > .09; H_, W_ = a.shape[:2]
    for i in range(n):                                       # no two the same brown
        for j in range(m): t = (slice(int(j / m * H_), int((j + .74) / m * H_)), slice(int(i / n * W_), int((i + 1) / n * W_))); a[t] = np.where(on[t], a[t] * np.array(r.choice([(1, .95, .85), (.62, .52, .45), (.95, .7, .5), (.8, .78, .8), (.6, .66, .55), (1, .8, .72), (.5, .42, .4)]), np.float32) * r.uniform(.85, 1.05), a[t])
    c.array = lambda: np.clip(a, 0, 1); return c.save(name)
def plant(name, fn, cap, w=.26, h=.38, paper='#dccfac'):
    c = Card(w, h, paper); c.rule(.014, .0014); fn(c); c.say(cap, -h / 2 + .034, .018, IT); return c.save(name)
def petunia_plate(c):
    m = motif('land')['climb']; c.c.save(); c.c.rectangle(-c.w / 2 + .02, -c.h / 2 + .06, c.w - .04, c.h - .085); c.c.clip(); c.at(m, 0, .025, .27); c.c.restore()
def fern_plate(c): f = motif('wing')['fern']; c.at(f, -.075, -.12, .62, .22); c.at(f, .05, -.12, .34, 0, True); c.at(f, .02, -.12, .26, -.1)
def poppy_plate(c):
    p = motif('occult')['poppy']; c.at(p, 0, .03, .75); c.at(p, -.07, -.03, .5, .15); c.at(p, .07, -.02, .5, -.15)
def feather_plate(c): f = motif('seance')['feather']; c.at(f, 0, .05, .42)
def lyre_cover(c): c.at(motif('music')['lyre'], 0, .0, .4)
def sil(name, seed, sex='f', label=None):
    import importlib; sys.path.insert(0, os.path.join(ROOT, 'tools')); f = os.path.join(G, name + '.png')
    if not os.path.exists(f): import room3d; p = room3d.silhouette_png('gal' + name, seed, sex, label); Image.open(p).convert('RGB').resize((450, 600), Image.LANCZOS).save(f)
    return f
def seascape(name, seed, w=.46, h=.32, night=True):
    """a small dark oil: a sea, a sky, something on the horizon"""
    r = np.random.default_rng(seed); X, Y = int(w * 1300), int(h * 1300); y = np.linspace(0, 1, Y)[:, None]; hz = .56; top, low, sea = ((np.array([26, 30, 44]), np.array([128, 104, 74]), np.array([30, 40, 46])) if night else (np.array([92, 96, 98]), np.array([176, 150, 108]), np.array([62, 74, 70])))
    sk = top + (low - top) * np.clip(y / hz, 0, 1)[..., None] ** 1.8; a = np.broadcast_to(sk, (Y, X, 3)).astype(np.float32).copy(); n = sum(cv2.resize(r.normal(0, 1, (max(2, int(Y / s)), max(2, int(X / s / 3)))).astype(np.float32), (X, Y), interpolation=cv2.INTER_CUBIC) * q for s, q in ((90, 1.), (40, .5), (16, .25))); a += (n * 11)[..., None] * (y < hz)[..., None]
    H = int(hz * Y); d = np.clip((y[H:] - hz) / (1 - hz), 0, 1); a[H:] = (low * .5 + sea * .5) * (1 - d ** .5)[..., None] + sea * .7 * (d ** .5)[..., None]
    for k in range(260): yy = H + int((Y - H) * r.random() ** 1.6); L = int(12 + 90 * (yy - H) / (Y - H)); x0 = r.integers(0, X - L); a[yy:yy + max(1, L // 22), x0:x0 + L] += r.uniform(-16, 26)
    mx = int(X * r.uniform(.25, .75)); my = int(H * r.uniform(.3, .55)); g = np.exp(-(((np.arange(X)[None] - mx) ** 2 + (np.arange(Y)[:, None] - my) ** 2) / (2 * (Y * .16) ** 2))); a += (g * 46)[..., None] * np.array([1, .88, .62]); a = a.astype(np.float32); cv2.circle(a, (mx, my), int(Y * .04), (214, 200, 160), -1, cv2.LINE_AA); [cv2.line(a, (mx - int(r.integers(2, 26)), q), (mx + int(r.integers(2, 26)), q), (150, 136, 100), 2) for q in range(H + 6, Y, 15)]
    bx, s = int(X * (.7 if mx < X / 2 else .3)), Y * .2; [cv2.fillPoly(a, [np.int32([(bx + p[0] * s, H + 4 + p[1] * s) for p in P])], (18, 17, 18), cv2.LINE_AA) for P in ([(-.7, -.1), (.75, -.13), (.55, .1), (-.55, .1)], [(-.3, -.12), (-.27, -1.1), (.05, -.2)], [(.12, -.14), (.16, -1.3), (.55, -.24)], [(-.34, -.16), (-.32, -.9), (-.6, -.2)])]
    a = cv2.GaussianBlur(a, (0, 0), 1.1) + r.normal(0, 3.2, (Y, X, 1)); a *= .93; f = os.path.join(G, name + '.png'); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f); return f
def diploma(name, w=.44, h=.34):
    c = Card(w, h, '#dccda4'); c.rule(.016, .003, '#6e5a3a'); c.rule(.024, .0012, '#6e5a3a'); cr = motif('society')['crest']; c.at(cr, 0, h / 2 - .078, .19); c.say('The Lantern & Lancet Society', .034, .028, IT); c.say('Boston', .006, .016, SC)
    r = random.Random(3)
    for i in range(3):
        y = -.022 - i * .02; x = -w * .33
        while x < w * .33: L = r.uniform(.008, .03); c.c.move_to(x, y); c.c.curve_to(x + L * .3, y + .005, x + L * .6, y - .005, x + L, y); line(c.c, INK, .0012); x += L + .007
    for sx in (-1, 1): c.c.move_to(sx * .13 - .05, -.115); c.c.line_to(sx * .13 + .05, -.115); line(c.c, INK, .001); scroll(c.c, sx * .13, -.106, .012, 0, 1.6, INK, .0016, .0008)
    c.at(lambda q: (star(q, 0, 0, .034, 18, '#8a2a24', .86), q.arc(0, 0, .022, 0, 2 * PI), line(q, '#5c1814', .002), star(q, 0, 0, .014, 5, '#5c1814')), 0, -.12); return c.save(name)
def tools_plate(name, w=.34, h=.44):
    """the surgeon's roll, engraved"""
    c = Card(w, h, '#ddd0ad'); c.rule(.016, .0016); r = random.Random(5); st, dk = '#8b8f8e', '#2f2c2a'
    for i in range(6):
        x = -w / 2 + .045 + i * (w - .09) / 5; y = .02; q = c.c; q.rectangle(x - .006, y - .14, .012, .12); fill(q, '#4a3524'); q.rectangle(x - .0075, y - .024, .015, .008); fill(q, '#a08a52')
        if i in (0, 3): q.move_to(x - .005, y - .016); q.curve_to(x - .012, y + .05, x - .006, y + .1, x + .003, y + .135); q.curve_to(x + .012, y + .08, x + .009, y + .03, x + .005, y - .016); fill(q, st)
        elif i == 1: [(q.arc(x + sx * .009, y + .118, .01, 0, 2 * PI), line(q, st, .003), q.move_to(x + sx * .004, y + .11), q.line_to(x - sx * .003, y - .016), line(q, st, .004)) for sx in (-1, 1)]
        elif i == 2: q.rectangle(x - .004, y - .016, .008, .06); fill(q, st); q.rectangle(x - .009, y + .044, .024, .09); fill(q, st); [(q.move_to(x + .015, y + .046 + k * .0088), q.line_to(x + .021, y + .05 + k * .0088), q.line_to(x + .015, y + .054 + k * .0088), fill(q, st)) for k in range(10)]
        elif i == 4: q.move_to(x, y - .016); q.line_to(x, y + .08); line(q, st, .005); q.arc(x + .012, y + .09, .014, 0, PI * 1.2); line(q, st, .005)
        else: q.move_to(x, y - .016); q.line_to(x, y + .1); line(q, st, .004); q.save(); q.translate(x, y + .115); q.scale(.6, 1); q.arc(0, 0, .018, 0, 2 * PI); q.restore(); line(q, st, .003)
        c.say('Fig. %d' % (i + 1), y - .162, .013, IT, x=x)
    c.say('INSTRUMENTS', h / 2 - .045, .024, SC); c.say('of the present day', -h / 2 + .034, .018, IT); return c.save(name)
def crest_banner(name): c = Card(.3, .36, '#40202a'); c.rule(.016, .004, '#b89d61'); c.at(motif('society')['crest'], 0, .0, .5); return c.save(name, .5)
def stars_plate(name): c = Card(.36, .36, '#22304f'); c.at(lambda q: (q.arc(0, 0, .16, 0, 2 * PI), line(q, '#c6ab69', .003), q.arc(0, 0, .152, 0, 2 * PI), line(q, '#7d90b8', .0012))); m = motif('astro'); c.at(m['comet'], .06, .05, .36, .3); c.at(m['saturn'], -.07, -.02, .45); c.at(m['signs'], .02, -.09, .45); c.at(m['signs'], -.05, .1, .35, 1.); return c.save(name, .6)
ALL = {
 'concert': lambda: bill('concert', [('GRAND', .028, SC), ('CONCERT', .05, SC), None, ('of Vocal & Instrumental', .02, IT), ('MUSICK', .036, RM), None, (lyre_cover_m, .115, .2), ('Doors at Eight.', .02, IT), ('Ladies are asked to remove their Hats', .0145, RM)]),
 'waltz': lambda: bill('waltz', [('The', .02, IT), ('MIDNIGHT', .038, SC), ('WALTZ', .05, SC), None, (lambda q: moonface(q), .1, .8), None, ('for the Piano Forte', .02, IT)], .27, .35, '#c9b7a6'),
 'nocturne': lambda: bill('nocturne', [('NOCTURNE', .036, SC), ('for an Empty House', .021, IT), None, (lambda q: motif('wing')['moth'](q), .125, .4), None, ('Price, Forty Cents', .016, RM)], .27, .35, '#b9c0ae'),
 'dirge': lambda: bill('dirge', [('A', .018, IT), ('DIRGE', .055, SC), ('in four sharps', .02, IT), None, (lambda q: motif('occult')['poppy'](q), .115, .4), None, ('BOSTON', .017, SC)], .25, .34, '#cbb98f'),
 'polka': lambda: bill('polka', [('THE', .018, SC), ('BONE POLKA', .036, SC), None, (lambda q: bones(q), .1, .72), None, ('as danced by', .016, IT), ('Persons of Taste', .022, IT)], .27, .35, '#d2b8a0'),
 'clefs': lambda: plant('clefs', lambda c: (c.at(motif('music')['clef'], 0, .03, .36)), 'The Clef', .2, .28), 'lyre': lambda: plant('lyre', lambda c: c.at(motif('music')['lyre'], 0, .04, .36), 'Lyra', .26, .3),
 'petunia': lambda: plant('petunia', petunia_plate, 'Petunia violacea', .28, .42), 'fern': lambda: plant('fern', fern_plate, 'Osmunda', .28, .36), 'poppy': lambda: plant('poppy', poppy_plate, 'Papaver somniferum', .27, .34), 'feather': lambda: plant('feather', feather_plate, 'Pavo cristatus', .2, .42),
 'moths-a': lambda: moths('moths-a', 3, 2, 4), 'moths-b': lambda: moths('moths-b', 2, 3, 9), 'moths-c': lambda: moths('moths-c', 4, 3, 14),
 'sea-a': lambda: seascape('sea-a', 4), 'sea-b': lambda: seascape('sea-b', 11, .4, .3, False), 'sea-c': lambda: seascape('sea-c', 23, .56, .34), 'diploma': lambda: diploma('diploma'), 'instruments': lambda: tools_plate('instruments'), 'crest': lambda: crest_banner('crest'), 'heavens': lambda: stars_plate('heavens'),
 **{'gray-' + n: (lambda n=n, t=t, w=w, h=h: gray(n, t, w, h)) for n, t, w, h in (('skull', 'The Skull', .32, .36), ('hand', 'The Hand', .28, .46), ('heart', 'The Heart', .3, .36), ('spine', 'The Column', .2, .5), ('lungs', 'The Lungs', .32, .38), ('brain', 'The Brain', .38, .32), ('eye', 'The Eye', .34, .28), ('foot', 'The Foot', .24, .42), ('ribs', 'The Cage', .32, .38), ('larynx', 'The Voice', .24, .34))},
 **{'sil%d' % i: (lambda i=i: sil('sil%d' % i, 100 + i * 7, 'fm'[i % 2])) for i in range(8)}}
def lyre_cover_m(q): motif('music')['lyre'](q)
def moonface(q): q.arc(0, 0, .055, 0, 2 * PI); fill(q, INK); q.arc(.022, .008, .048, 0, 2 * PI); fill(q, '#c9b7a6'); [star(q, .03 * math.cos(a) + .045, .04 * math.sin(a), .008, 5, INK) for a in (0, 1.4, 2.8, 4.4)]
def bones(q):
    for a in (.6, PI - .6): q.save(); q.rotate(a); q.rectangle(-.06, -.006, .12, .012); fill(q, INK); [(q.arc(sx * .062, sy * .009, .011, 0, 2 * PI), fill(q, INK)) for sx in (-1, 1) for sy in (-1, 1)]; q.restore()
# what hangs where: big ones first. (picture, width, height, frame)
HANG = {
 'music': [('concert', .36, .54, 'gilt'), ('sea-c', .62, .377, 'gilt'), ('waltz', .3, .39, 'black'), ('nocturne', .3, .39, 'gilt'), ('lyre', .3, .346, 'walnut'), ('polka', .29, .376, 'walnut'), ('dirge', .27, .367, 'black'), ('sil1', .21, .28, 'black'), ('clefs', .2, .28, 'gilt'), ('sil4', .21, .28, 'gilt'), ('sea-b', .4, .3, 'gilt'), ('feather', .18, .378, 'black'), ('sil6', .18, .24, 'walnut'), ('fern', .22, .283, 'walnut')],
 'land': [('petunia', .4, .6, 'gilt'), ('sea-a', .56, .39, 'gilt'), ('sil0', .3, .4, 'gilt'), ('sil3', .27, .36, 'black'), ('poppy', .28, .353, 'walnut'), ('sil5', .24, .32, 'black'), ('fern', .28, .36, 'gilt'), ('sil2', .24, .32, 'walnut'), ('moths-a', .42, .319, 'black'), ('sil7', .21, .28, 'gilt'), ('sea-b', .36, .27, 'gilt'), ('feather', .18, .378, 'black'), ('sil4', .18, .24, 'black'), ('heavens', .26, .26, 'gilt'), ('sil6', .18, .24, 'gilt')],
 'wing': [('moths-c', .6, .456, 'walnut'), ('moths-b', .36, .456, 'black'), ('fern', .3, .386, 'gilt'), ('sea-a', .46, .32, 'gilt'), ('moths-a', .46, .35, 'black'), ('poppy', .27, .34, 'black'), ('petunia', .27, .405, 'walnut'), ('sil2', .2, .267, 'walnut'), ('feather', .17, .357, 'black'), ('sea-b', .32, .24, 'gilt'), ('sil5', .18, .24, 'gilt'), ('gray-eye', .24, .198, 'black')],
 'society': [('instruments', .44, .57, 'walnut'), ('gray-spine', .26, .65, 'black'), ('diploma', .56, .433, 'gilt'), ('gray-hand', .33, .542, 'black'), ('gray-skull', .38, .4275, 'gilt'), ('gray-heart', .32, .384, 'black'), ('gray-lungs', .34, .404, 'walnut'), ('gray-brain', .38, .32, 'gilt'), ('crest', .32, .384, 'gilt'), ('gray-eye', .3, .247, 'black'), ('gray-foot', .24, .42, 'walnut'), ('gray-ribs', .32, .38, 'black'), ('gray-larynx', .22, .312, 'black'), ('poppy', .26, .327, 'gilt'), ('moths-a', .42, .319, 'black'), ('sil3', .2, .267, 'black'), ('heavens', .28, .28, 'gilt')]}
def picture(n): return ALL[n]()
if __name__ == '__main__':
    F = [(n, Image.open(picture(n))) for n in ALL]; S = Image.new('RGB', (1840, 5 * 260), '#333'); x = y = 0
    for n, i in F:
        i = i.resize((int(i.width * 250 / i.height), 250), Image.LANCZOS)
        if x + i.width > 1840: x = 0; y += 258
        S.paste(i, (x, y)); x += i.width + 6
    S.save(os.path.join(OUT, 'gallery.jpg'), quality=88)
