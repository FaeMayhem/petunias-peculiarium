"""Materials for the house's room faces (16 Dec 2026, Marie: "rehaul everything", "better textures").

The room art is drawn flat (tools/rooms_art*.py). This gives the flat fills a material without redrawing them: it finds the
wallpaper, the woodwork, the floorboards, rugs and plaster in a face by colour, and works a texture into just those pixels,
keeping the drawing's own light and shapes. Then tools/rooms_finish.py does the light, the rounding and the glow as before.

  textures: damask (tone-on-tone wallpaper), wood grain, plaster, stone, velvet/wool nap, marble veining, brass scratches
  masks:    by colour (near a sampled colour), cleaned up so small details (handles, picture frames, text) are left alone
  apply():  modulates the picture by a texture inside a mask

Used by tools/rooms_art18.py.  Needs numpy, OpenCV, Pillow.
"""
import math
import numpy as np, cv2
from PIL import Image

def _noise(h, w, scales, rng):
    t = np.zeros((h, w), np.float32)
    for s, a in scales:
        n = rng.normal(0, 1, (max(2, h // s), max(2, w // s))).astype(np.float32)
        t += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * a
    return t / (t.std() + 1e-6)

def norm(t):
    t = t - t.mean(); return t / (np.abs(t).max() + 1e-6)          # about -1..1, mean 0

# ---------------------------------------------------------------------------------------------- textures (-1..1, float32)
def wood(h, w, seed=1, vertical=True, ring=26.0, streak=1.0):
    """long grain: stretched noise warped into flowing lines, with the odd knot"""
    rng = np.random.default_rng(seed)
    H, Wd = (h, w) if vertical else (w, h)
    base = _noise(H, Wd // 8 + 2, [(20, 1), (5, .4)], rng)
    base = cv2.resize(base, (Wd, H), interpolation=cv2.INTER_CUBIC)            # streaky along the grain
    warp = _noise(H, Wd, [(60, 1), (18, .3)], rng) * 6
    xx = np.arange(Wd, dtype=np.float32)[None, :] + warp
    lines = np.sin(xx / ring * 2 * math.pi + base * 2.2)                         # the growth rings, seen edge on
    t = .55 * lines + .45 * base * streak
    fine = rng.normal(0, 1, (H, Wd)).astype(np.float32); fine = cv2.GaussianBlur(fine, (0, 0), sigmaX=.6, sigmaY=4)
    t = t + .25 * fine
    for _ in range(max(1, H * Wd // 220000)):                                   # knots
        cx, cy, r = rng.integers(0, Wd), rng.integers(0, H), rng.integers(6, 14)
        yy, xx2 = np.ogrid[:H, :Wd]; d = np.sqrt(((xx2 - cx) / 1.0) ** 2 + ((yy - cy) / 2.6) ** 2)
        t -= np.exp(-(d / r) ** 2) * 1.4 - np.sin(d / 3) * np.exp(-(d / (r * 2.5)) ** 2) * .5
    t = norm(t)
    return t if vertical else t.T.copy()

def damask(h, w, seed=1, cell=(96, 128)):
    """tone-on-tone damask: an ogee lattice with a stylised flower in every cell, the way flocked Victorian paper reads"""
    cw, ch = cell
    tile = np.zeros((ch, cw), np.float32)
    im = Image.new('L', (cw * 3, ch * 3), 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for oy in range(3):
        for ox in range(3):
            for (sx, sy) in ((0, 0), (.5, .5)):
                cx, cy = (ox + sx) * cw, (oy + sy) * ch
                # the flower: a teardrop with leaves either side and a little crown
                d.ellipse((cx - cw * .12, cy - ch * .2, cx + cw * .12, cy + ch * .1), fill=255)
                d.polygon([(cx, cy - ch * .34), (cx - cw * .07, cy - ch * .18), (cx + cw * .07, cy - ch * .18)], fill=255)
                for s in (-1, 1):
                    d.ellipse((cx + s * cw * .1 - cw * .1, cy - ch * .02, cx + s * cw * .1 + cw * .1, cy + ch * .08), fill=200)
                    d.arc((cx + s * cw * .05 - cw * .2, cy - ch * .3, cx + s * cw * .05 + cw * .2, cy + ch * .3), 90 - s * 60, 90 + s * 10 if s > 0 else 270, fill=170, width=3)
                d.ellipse((cx - 4, cy + ch * .14, cx + 4, cy + ch * .22), fill=220)
            # the ogee lattice between the flowers
            for k in range(2):
                x0 = ox * cw + k * cw / 2; y0 = oy * ch + k * ch / 2
                pts = [(x0 + cw * .5 + cw * .32 * math.sin(t / 20 * 2 * math.pi), y0 + ch * t / 20) for t in range(21)]
                d.line(pts, fill=150, width=2)
    tile = np.array(im, np.float32)[ch:ch * 2, cw:cw * 2] / 255
    tile = cv2.GaussianBlur(tile, (0, 0), 1.1)
    reps = (h // ch + 2, w // cw + 2)
    big = np.tile(tile, reps)[:h, :w]
    rng = np.random.default_rng(seed)
    flock = _noise(h, w, [(3, 1)], rng) * .25 + _noise(h, w, [(40, 1)], rng) * .25   # the nap of flock, and a little unevenness
    return norm(big * 1.0 + flock * .35)

def plaster(h, w, seed=1):
    rng = np.random.default_rng(seed)
    return norm(_noise(h, w, [(120, .5), (30, .3), (7, .35), (2, .2)], rng))

def stone(h, w, seed=1):
    rng = np.random.default_rng(seed)
    t = _noise(h, w, [(50, .4), (12, .4), (3, .5)], rng)
    pits = (rng.random((h, w)) > .995).astype(np.float32); pits = cv2.GaussianBlur(pits, (0, 0), 1.2) * -8
    return norm(t + pits)

def nap(h, w, seed=1, weave=True):
    """velvet or wool: a fine pile, and for a rug a woven cross-texture"""
    rng = np.random.default_rng(seed)
    t = _noise(h, w, [(2, .6), (14, .4), (60, .3)], rng)
    if weave:
        yy, xx = np.mgrid[:h, :w].astype(np.float32); t += .35 * (np.sin(xx * 1.6) * np.sin(yy * 1.6))
    return norm(t)

def marble(h, w, seed=1):
    rng = np.random.default_rng(seed)
    n = _noise(h, w, [(140, 1), (40, .5), (10, .25)], rng)
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    v = np.abs(np.sin((xx * .6 + yy * .8) / 70 + n * 2.4))
    veins = np.exp(-v * 9)                                                       # thin dark veins
    return norm(_noise(h, w, [(30, 1)], rng) * .3 - veins * 1.6)

def scratches(h, w, seed=1):
    rng = np.random.default_rng(seed); t = np.zeros((h, w), np.float32)
    for _ in range(h * w // 900):
        x, y = rng.integers(0, w), rng.integers(0, h); a = rng.uniform(0, math.pi); L = rng.integers(4, 18)
        cv2.line(t, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), 1, 1)
    return norm(cv2.GaussianBlur(t, (0, 0), .5) + _noise(h, w, [(20, .3)], rng))

# ---------------------------------------------------------------------------------------------- masks
def near(rgb, col, tol=26):
    """pixels whose colour is within tol of col (RGB), as 0..1 float"""
    d = np.sqrt(((rgb.astype(np.float32) - np.array(col, np.float32)[None, None]) ** 2).sum(-1))
    return np.clip(1 - (d - tol * .6) / (tol * .4 + 1e-6), 0, 1).astype(np.float32)

def clean(m, open_px=2, min_area=180, feather=1.2):
    """drop specks (small details stay untouched), soften the edge"""
    b = (m > .5).astype(np.uint8)
    if open_px: b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((open_px * 2 + 1, open_px * 2 + 1), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    keep = np.zeros(n, np.uint8); keep[1:] = (st[1:, cv2.CC_STAT_AREA] >= min_area)
    b = keep[lab].astype(np.float32)
    return cv2.GaussianBlur(b, (0, 0), feather) if feather else b

def dominant(rgb, y0, y1, x0=0, x1=None, k=5):
    z = rgb[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    _, lab, c = cv2.kmeans(z, k, None, (3, 10, 1), 2, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.ravel(), minlength=k); o = np.argsort(-cnt)
    return [(tuple(float(v) for v in c[i]), cnt[i] / len(z)) for i in o]

# ---------------------------------------------------------------------------------------------- applying
def apply(rgb, mask, tex, amount=.12, lift=0.):
    """multiply the picture by (1 + amount * tex) inside mask; lift adds a little brightness where tex is high (sheen)"""
    f = rgb.astype(np.float32)
    k = (1 + amount * tex)[..., None] + lift * np.clip(tex, 0, 1)[..., None]
    out = f * (1 + (k - 1) * mask[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)

def tint_to(rgb, mask, tex, dark, light, amount=1.):
    """replace a flat fill with a two-colour material (dark where tex is low, light where high), shaded like the original"""
    f = rgb.astype(np.float32); lum = f.mean(-1, keepdims=True); ref = np.median(lum[mask > .5]) if (mask > .5).any() else 128
    t = ((tex + 1) / 2)[..., None]
    col = np.array(dark, np.float32) * (1 - t) + np.array(light, np.float32) * t
    col = col * (lum / max(ref, 1))
    m = (mask * amount)[..., None]
    return np.clip(f * (1 - m) + col * m, 0, 255).astype(np.uint8)
