"""Kumar Method plates: Petunia figure renders -> 1620x2880 graded plates (28 Dec 2026).
Usage: python3 make_plates.py <dir with turn renders> [--recolor-sheet]
--recolor-sheet paints the white dust sheet near-black (undressed model only; a
dressed Petunia keeps her own clothes). Grade matches the Kumar reference: face
dim but readable, warm rim on hair/shoulders fading downward, dark warm bg."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage

SRC = sys.argv[1]
RECOLOR = '--recolor-sheet' in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plates')
os.makedirs(OUT, exist_ok=True)

def load(path):
    a = np.array(Image.open(path).convert('RGBA'), dtype=np.float32) / 255
    return a

def recolor_sheet(a):
    rgb, alpha = a[..., :3], a[..., 3]
    mx = rgb.max(-1); mn = rgb.min(-1); v = mx
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    warm = rgb[..., 0] - rgb[..., 2]
    H, W = v.shape; yy, xx = np.mgrid[0:H, 0:W]
    cand = (alpha > 0.05) & (v > 0.28) & (yy > 205) & (warm < 0.12) & (s < 0.25)
    cand &= ~((xx >= 250) & (xx <= 350) & (yy < 240) & ~((v > 0.75) & (warm < 0.08)))
    lab, n = ndimage.label(cand)
    sizes = ndimage.sum(cand, lab, range(1, n + 1))
    sheet = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= 100])
    shade = np.clip((v - 0.3) / 0.65, 0, 1) ** 1.1
    dark = np.stack([0.055 + 0.10 * shade, 0.05 + 0.09 * shade, 0.065 + 0.11 * shade], -1)
    m = np.array(Image.fromarray((sheet.astype(np.float32) * 255).astype('uint8'))
                 .filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32)[..., None] / 255
    a[..., :3] = rgb * (1 - m) + dark * m
    return a

def kumar_grade(a):
    rgb, alpha = a[..., :3].copy(), a[..., 3]
    warm = a[..., 0] - a[..., 2]
    skin = np.clip((warm - 0.04) / 0.10, 0, 1) * alpha
    rgb *= (0.78 - 0.26 * skin)[..., None]
    rgb[..., 2] *= 0.96; rgb[..., 0] *= 1.02
    am = Image.fromarray((alpha * 255).astype('uint8'))
    er = np.array(am.filter(ImageFilter.MinFilter(5)), dtype=np.float32) / 255
    edge = np.clip(alpha - er, 0, 1)
    H, W = alpha.shape
    ybias = np.linspace(1.0, 0.15, H)[:, None]
    g = np.array(Image.fromarray((edge * 255).astype('uint8'))
                 .filter(ImageFilter.GaussianBlur(1.4)), dtype=np.float32) / 255 * ybias
    rim = np.stack([g * 0.95, g * 0.75, g * 0.52], -1) * 0.9
    rgb = 1 - (1 - rgb) * (1 - np.clip(rim, 0, 1))
    a2 = a.copy(); a2[..., :3] = np.clip(rgb, 0, 1)
    return a2

def plate(a, crop, out, scale_h=None):
    fig = Image.fromarray((a * 255).astype('uint8'))
    bg = Image.new('RGB', (1620, 2880), (9, 6, 7))
    g = Image.new('L', (1620, 2880), 0); d = ImageDraw.Draw(g)
    d.ellipse((430, 60, 1190, 900), fill=52); g = g.filter(ImageFilter.GaussianBlur(270))
    bg = Image.composite(Image.new('RGB', bg.size, (52, 34, 26)), bg, g)
    if crop:
        c = fig.crop(crop); c = c.resize((1620, int(1620 * c.height / c.width)), Image.LANCZOS); y = 0
    else:
        c = fig.resize((int(scale_h * fig.width / fig.height), scale_h), Image.LANCZOS)
        y = 2880 - c.height - 120
    c = c.filter(ImageFilter.UnsharpMask(radius=2.2, percent=60, threshold=2))
    bg.paste(c, ((1620 - c.width) // 2, y), c)
    bg.save(os.path.join(OUT, out))

# view -> (source file, crop in source px or None for full figure)
CH = (110, 30, 490, 710)   # chest-up on the 600x1080 turn renders; retune for new renders
VIEWS = {
    'K-front.png':    ('00.webp', CH),
    'K-quarterL.png': ('03.webp', CH),
    'K-quarterR.png': ('33.webp', CH),
    'K-back.png':     ('18.webp', (110, 20, 490, 700)),
    'K-wide.png':     ('00.webp', None),
}
for out, (src, crop) in VIEWS.items():
    a = load(os.path.join(SRC, src))
    if RECOLOR: a = recolor_sheet(a)
    a = kumar_grade(a)
    plate(a, crop, out, scale_h=2500)
    print(out, 'ok')
