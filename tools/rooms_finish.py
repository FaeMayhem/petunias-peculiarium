# Gives the house's 360 rooms the "mix" look from the cartoons (16 Dec 2026, Marie: "less flat", "roundness where it looks angular").
# Works on the finished face pictures, so every room drawn by rooms_art*.py can go through it.
#   python3 tools/rooms_finish.py parlor [--out DIR] [--q 80]
# What it adds, all of it seam-safe (the same value on both sides of every edge where two faces meet):
#   1. soft corners: light falls off into the corners and along the floor and ceiling lines, so the box reads as a room
#   2. room light: warm and brighter at sitting height, dimmer up by the ceiling, a pool of light in the middle of the floor
#   3. relief: shapes in the drawing get a faint top-left light and soft shadow, from their own brightness, so flat fills read as rounded
#   4. glow: bright things (candles, lamps, windows) bloom softly
#   5. texture: plaster/paper tooth and a fine grain
import sys, os, argparse
import numpy as np, cv2

FACES = ['front', 'right', 'back', 'left', 'floor', 'ceiling']
WALLS = FACES[:4]

def edge_d(n):  # 0 at the edge, 1 in the middle
    x = np.linspace(0, 1, n, dtype=np.float32); return np.minimum(x, 1 - x) * 2

def corner(d, depth=.28, dark=.42):
    # soft falloff into an edge: 1 - dark at the edge, 1 from `depth` inward, smooth (round, not a hard stripe)
    t = np.clip(d / depth, 0, 1); s = t * t * (3 - 2 * t)
    return (1 - dark) + dark * s

def light_map(face, h, w, P):
    dx = edge_d(w)[None, :]; dy = edge_d(h)[:, None]
    if face in WALLS:
        v = np.linspace(0, 1, h, dtype=np.float32)[:, None]           # 0 top, 1 bottom
        m = corner(dx, P.cd, P.cdark) * corner(dy, P.cd * .7, P.cdark * .8)
        # brighter at sitting height (about 60% down), dimmer near the ceiling; equals the floor/ceiling edge values at v=1 / v=0
        band = np.exp(-((v - .58) / .33) ** 2)
        top, bot = P.ceil, P.floor_edge
        base = top + (bot - top) * v
        m = m * (base + P.band * band * (1 - np.abs(v - .5) * 2) ** .5)
    else:
        m = corner(dx, P.cd * .7, P.cdark * .8) * corner(dy, P.cd * .7, P.cdark * .8)
        r = np.sqrt((dx - 1) ** 2 + (dy - 1) ** 2)                      # 0 centre, ~1.4 corners
        pool = np.exp(-(r / .75) ** 2)
        if face == 'floor': m = m * (P.floor_edge + P.pool * pool)
        else: m = m * (P.ceil + P.cpool * pool)
    return m.astype(np.float32)

def tint(face, h, w, P):
    # warm candle colour where it is lit, a cooler shade in the corners
    m = light_map(face, h, w, P)
    k = np.clip((m - m.min()) / (m.max() - m.min() + 1e-6), 0, 1)[..., None]
    warm = np.array(P.warm, np.float32)[None, None]; cool = np.array(P.cool, np.float32)[None, None]
    return m[..., None] * (cool + (warm - cool) * k)

def relief(img, P):
    # light from the top left, from the picture's own shapes: flat fills get a rounded edge
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    b = cv2.GaussianBlur(g, (0, 0), P.rsig)
    gx = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3)
    sh = -(gx + gy) * P.rel                 # lit on the top-left side of a rise, shaded on the far side
    # a soft inner shade: things look slightly domed in the middle and darker at their outlines
    edges = cv2.GaussianBlur(np.abs(cv2.Laplacian(b, cv2.CV_32F)), (0, 0), P.rsig)
    sh -= edges * P.rim
    return np.clip(1 + sh, .75, 1.25)[..., None]

def bevel(img, P):
    """16 Dec 2026 (Marie: "the nicest possible", uniform across every room): every flat shape gets a rounded, pillowed edge.
    Find the drawing's own outlines, measure each pixel's distance in from the nearest one, and turn that into a soft
    height: low at the outline, rising to a plateau inside. Light it from the top left, and shade the hollows along the
    outlines. Works on any face, so nothing has to be redrawn to match."""
    if P.bev <= 0: return 1.0
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.0), 18, 54)
    e = cv2.dilate(e, np.ones((2, 2), np.uint8))
    d = cv2.distanceTransform(255 - e, cv2.DIST_L2, 5).astype(np.float32)
    hgt = 1 - np.exp(-d / P.brad)                              # 0 at an outline, ~1 a few pixels in
    hgt = cv2.GaussianBlur(hgt, (0, 0), 1.2)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
    lit = -(gx * .7 + gy * .7) * P.bev                         # faces turned toward the top-left light brighten
    ao = (1 - P.bao) + P.bao * hgt                             # hollows along the outlines darken a little
    return np.clip((1 + lit) * ao, .7, 1.3)[..., None]

def texture(h, w, seed, P):
    rng = np.random.default_rng(seed)
    t = np.zeros((h, w), np.float32)
    for s, a in ((90, .25), (24, .3), (6, .3)):           # plaster: large soft mottling + finer tooth
        n = rng.normal(0, 1, (max(2, h // s), max(2, w // s))).astype(np.float32)
        t += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * a
    t = t / (t.std() + 1e-6) * P.tex
    g = rng.normal(0, P.grain, (h, w)).astype(np.float32)
    return (1 + t)[..., None], g[..., None]

def bloom(img, P):
    f = img.astype(np.float32) / 255
    lum = f.max(axis=2)
    # only warm light glows (flames, lamps, lit windows); white tiles, paper and pillows stay as they are
    warm = np.clip((f[..., 2] - f[..., 0]) / .22, 0, 1)
    hi = (np.clip((lum - P.bth) / (1 - P.bth), 0, 1) * warm)[..., None] * f
    small = cv2.resize(hi, (f.shape[1] // 4, f.shape[0] // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), P.bsig)
    return cv2.resize(small, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR) * P.bamt

def soften(img, P):
    # take the hard digital edge off the drawn lines, keep them sharp enough to read
    if P.soft <= 0: return img
    b = cv2.GaussianBlur(img, (0, 0), P.soft)
    return cv2.addWeighted(img, .55, b, .45, 0)

def finish(img, face, seed, P):
    h, w = img.shape[:2]
    img = soften(img, P)
    f = img.astype(np.float32) / 255
    f = f * relief(img, P) * bevel(img, P)
    lm = tint(face, h, w, P)
    f = f * lm
    f = f + bloom(np.clip(f * 255, 0, 255).astype(np.uint8), P) * np.clip(lm, 0, 1.2)
    tx, gr = texture(h, w, seed, P)
    lum = f.max(axis=2, keepdims=True)
    k = 1 - .75 * np.clip(lum, 0, 1)            # pale surfaces (tiles, a bathtub, paper) get much less tooth than dark ones
    f = f * (1 + (tx - 1) * k) + gr * (.5 + .5 * k)
    f = np.where(f > .85, .85 + (1 - np.exp(-(f - .85) / .15)) * .15, f)   # soft shoulder: whites don't clip into flat glare
    return np.clip(f * 255, 0, 255).astype(np.uint8)

class P:  # "medium", Marie's pick on 16 Dec 2026 (light and rich were the other two tested)
    cd, cdark = .30, .38          # how far the corner shade reaches, how dark it gets
    ceil, floor_edge = .88, 1.04  # light near the ceiling line / the floor line
    band, pool, cpool = .22, .20, .08
    warm, cool = (1.05, 1.0, .9), (.92, .93, .98)   # BGR multipliers (OpenCV order)
    # The rounding (relief, rim, bevel, softened lines) was made on 16 Dec for flat drawings. The rooms have been real 3D renders since
    # 17 Dec, where it dented the wallpaper and brick, so Marie had it switched off (21 Dec 2026). The room light, glow and grain stay.
    rsig, rel, rim = 3.0, 0, 0
    bth, bsig, bamt = .72, 6, .75
    tex, grain, soft = .05, 3.2 / 255, 0
    bev, brad, bao = 0, 7.0, .16   # the rounded-edge pass (16 Dec): off

class POpen(P):
    """open-air rooms with nothing round them but distance (23 Dec 2026, Marie: the clearing behind the linen cupboard showed "the room
    shape"): no corner shade, no floor or ceiling lines, no pool of lamplight, so the cube's edges vanish and it reads as outdoors.
    Grain and glow stay, so it still matches the house."""
    cdark, ceil, floor_edge, band, pool, cpool = 0., 1., 1., 0., 0., 0.
    warm = cool = (1., 1., 1.)
OPEN = {'beyond', 'street1871', 'street', 'gatel', 'gater'}   # 25 Dec 2026: the streets too (corner shading drew dark bars across the snow where the faces meet)

def finish_file(src, dst, face, seed, q=80, PP=P):
    """One picture, keeping any transparency (the guest rooms' windows, the study's fireplace opening)."""
    im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    alpha = im[..., 3] if im.ndim == 3 and im.shape[2] == 4 else None
    rgb = im[..., :3].copy() if alpha is not None else im
    if alpha is not None:   # keep see-through pixels from bleeding dark edges into the finish
        rgb[alpha == 0] = cv2.blur(rgb, (9, 9))[alpha == 0]
    out = finish(rgb, face, seed, PP)
    if alpha is not None: out = np.dstack([out, alpha])
    cv2.imwrite(dst, out, [cv2.IMWRITE_WEBP_QUALITY, q] if alpha is None else [cv2.IMWRITE_WEBP_QUALITY, 90])
    return os.path.getsize(dst)

def others():
    """The guest rooms (every wallpaper and rug) and the walk-in study's three painted walls, floor and ceiling."""
    tot = 0
    for f in sorted(os.listdir('assets/society')):
        if f.startswith('gwall-') and f.endswith('.png'):
            face = f[:-4].rsplit('-', 1)[1]; tot += finish_file('assets/society/' + f, 'assets/society/' + f[:-4] + '.webp', face, sum(map(ord, f)))
        elif f.startswith('floor-') and f.endswith('.png'):
            tot += finish_file('assets/society/' + f, 'assets/society/' + f[:-4] + '.webp', 'floor', sum(map(ord, f)))
    for f, face in (('wall-books', 'left'), ('wall-door', 'back'), ('wall-fire', 'right'), ('wall-fire-open', 'right'), ('floor', 'floor'), ('ceiling', 'ceiling')):
        tot += finish_file('assets/house/' + f + '.png', 'assets/house/' + f + '.webp', face, sum(map(ord, f)))
    print('guest rooms and study:', tot // 1024, 'KB')

if __name__ == '__main__':
    # reads the drawn PNGs (kept as the source) and writes the finished WebP next to them, which the site loads
    ap = argparse.ArgumentParser(); ap.add_argument('rooms', nargs='*'); ap.add_argument('--src', default='assets/rooms'); ap.add_argument('--q', type=int, default=80)
    ap.add_argument('--others', action='store_true')
    a = ap.parse_args()
    if a.others: others(); sys.exit()
    rooms = a.rooms or sorted({f.rsplit('-', 1)[0] for f in os.listdir(a.src) if f.endswith('-front.png')})
    for room in rooms:
        tot = 0
        for face in FACES:
            base = room.split('_')[0]   # a seasonal variant (out_snow, gatel_autumn) keeps its room's grain, and may have only some faces
            PP = POpen if base in OPEN else P
            seed = (sum(map(ord, base + face)) * 2654435761) & 0xffff; dst = f'{a.src}/{room}-{face}.webp'
            if not os.path.exists(f'{a.src}/{room}-{face}.png'): continue
            src = cv2.imread(f'{a.src}/{room}-{face}.png', cv2.IMREAD_UNCHANGED)
            if src.ndim == 3 and src.shape[2] == 4 and src[..., 3].min() < 255:   # see-through sky (outdoors, the glasshouse): keep it, so the live sky shows
                tot += finish_file(f'{a.src}/{room}-{face}.png', dst, face, seed, a.q, PP); continue
            out = finish(src[..., :3] if src.ndim == 3 and src.shape[2] == 4 else src, face, seed, PP)
            cv2.imwrite(dst, out, [cv2.IMWRITE_WEBP_QUALITY, a.q]); tot += os.path.getsize(dst)
        print(f'{room}: {tot // 1024} KB')
