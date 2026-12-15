# Look test, 15 Dec: one moment (Gerald, t=10 of the vacuum short) at three 2D levels.
import math, sys
from hd import *
import vac

T = 10.0
OUTD = '/home/claude/vid/looks/'
os.makedirs(OUTD, exist_ok=True)

# ---------- 1. flat: the original plain style (from vac.py, 14 Dec)
def flat_bg():
    bg = Image.new('RGB', (W, H), (34, 24, 26)); d = ImageDraw.Draw(bg); FL = 1330
    for x in range(0, W, 90):
        d.rectangle([x, 0, x + 44, FL], fill=(40, 28, 31))
        for y in range(40, FL - 200, 120): d.ellipse([x + 14, y, x + 30, y + 16], fill=(52, 37, 38))
    d.rectangle([0, FL - 230, W, FL], fill=(48, 30, 24)); d.rectangle([0, FL - 236, W, FL - 222], fill=(70, 46, 34))
    for x in range(20, W, 210): d.rectangle([x, FL - 200, x + 170, FL - 30], outline=(62, 40, 30), width=4)
    d.rectangle([0, FL - 16, W, FL], fill=(30, 19, 15)); d.rectangle([0, FL, W, H], fill=(58, 38, 27))
    y = FL; h = 26; row = 0
    while y < H:
        d.line([0, y, W, y], fill=(40, 26, 18), width=3); off = (row * 173) % 260
        for x in range(-off, W, 260): d.line([x, y, x, y + h], fill=(40, 26, 18), width=3)
        y += h; h = int(h * 1.12) + 2; row += 1
    d.ellipse([60, FL + 170, 1020, FL + 400], fill=(80, 26, 30), outline=(120, 80, 40), width=6)
    d.rectangle([380, 380, 700, 760], fill=(26, 18, 16), outline=(150, 112, 50), width=14)
    d.ellipse([480, 450, 600, 590], fill=(60, 50, 46)); d.rectangle([470, 560, 610, 745], fill=(50, 40, 38))
    for cx in (200, 880):
        d.rectangle([cx - 6, 640, cx + 6, 720], fill=(150, 112, 50)); d.rectangle([cx - 12, 560, cx + 12, 640], fill=(230, 220, 196))
        d.ellipse([cx - 9, 528, cx + 9, 558], fill=(255, 214, 120))
    return bg.convert('RGBA')
def plain_ghost(name):
    im = Image.open(G + name + '.png').convert('RGBA'); return im.resize((int(im.width * 1.45), int(im.height * 1.45)), Image.LANCZOS)
def plain_bubble(f, text, tx, ty, cx, cy, who):
    fnt = F(FELLI, 54); lines = text.split('\n'); d = ImageDraw.Draw(f)
    bw = max(d.textlength(l, font=fnt) for l in lines) + 80; bh = len(lines) * 66 + 50
    x0, y0 = max(30, min(W - 30 - bw, cx - bw / 2)), cy - bh / 2
    d.polygon([(tx - 26, y0 + bh - 6), (tx + 26, y0 + bh - 6), (tx, ty)], fill=(246, 238, 220), outline=(42, 33, 27))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 34, fill=(246, 238, 220), outline=(42, 33, 27), width=5)
    d.polygon([(tx - 22, y0 + bh - 8), (tx + 22, y0 + bh - 8), (tx, ty - 8)], fill=(246, 238, 220))
    for i, l in enumerate(lines): d.text((x0 + bw / 2, y0 + 58 + 66 * i), l, font=fnt, fill=(120, 20, 30) if who == 'P' else (35, 30, 60), anchor='mm')
def level1():
    f = flat_bg()
    an, ax, ab, aa, ar, sq = vac.att(T); p = vac.pet(T)
    g = plain_ghost(p[0]).transpose(Image.FLIP_LEFT_RIGHT); f.alpha_composite(g, (int(p[1] - g.width / 2), int(p[2] - g.height)))
    g = plain_ghost(an); f.alpha_composite(g, (int(ax - g.width / 2), int(ab - g.height)))
    v = vac.vac_img(True, T).resize((420, 162)); f.alpha_composite(v, (int(vac.vac_x(T) - 210), int(VY - 150)))
    plain_bubble(f, "That's Gerald.\nHe eats the dust.", p[1] - 60, p[2] - 700, p[1] - 60, p[2] - 870, 'P')
    return f.convert('RGB')

# ---------- 2. detailed 2D (tonight's style)
def level2(): return Image.fromarray(finish(vac.frame(T), int(T * FPS)))

# ---------- 3. lit stage: same drawings, theatrical light and depth
def level3():
    f = vac.ROOM.copy()
    # depth: soften the far wall a touch
    f = f.filter(ImageFilter.GaussianBlur(1.6))
    an, ax, ab, aa, ar, sq = vac.att(T); p = vac.pet(T)
    # a light map: dark room, warm pools from the candles, a cool moonbeam from high left, a soft spot on the actors
    L = np.full((H // 4, W // 4), .26, np.float32)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    for sx in SCONCES: L += .9 * np.exp(-(((xx - sx / 4) ** 2) / (2 * 55 ** 2) + ((yy - 150) ** 2) / (2 * 75 ** 2)))
    beam = np.clip(1 - np.abs((xx - (yy * .55 + 10))) / 45, 0, 1) * (yy < 400 / 1) * .35
    L += beam
    for (cx, cy) in ((ax, ab - 300), (p[1], p[2] - 300)):
        L += .55 * np.exp(-(((xx - cx / 4) ** 2) + ((yy - cy / 4) ** 2)) / (2 * 70 ** 2))
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    warm = np.array([1.08, .96, .82], np.float32); cool = np.array([.80, .90, 1.12], np.float32)
    B = cv2.resize(beam, (W, H))[..., None]
    tint = warm * (1 - np.clip(B * 2, 0, 1)) + cool * np.clip(B * 2, 0, 1)
    a = np.asarray(f.convert('RGB'), np.float32) * L * tint
    f = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    light(f, T, vac.MOTES)
    # dust caught in the moonbeam
    d = ImageDraw.Draw(f); r = random.Random(2)
    for _ in range(90):
        y = r.uniform(0, 1500); x = y * .55 * 4 / 4 * 1 + 40 + r.uniform(-120, 120)
        if 0 < x < W: d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(220, 235, 255, r.randint(40, 120)))
    # actors: stronger glow, rim light, contact shadows
    def actor(name, x, b, flip, rot):
        g = ghost(name, 1.45)
        if flip: g = g.transpose(Image.FLIP_LEFT_RIGHT)
        al = g.getchannel('A')
        glow = Image.new('RGBA', g.size, (200, 225, 255, 0)); glow.putalpha(al.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * .6)))
        f.alpha_composite(glow, (int(x - g.width / 2), int(b - g.height)))
        put(f, g, x, b, rot=rot, floor_y=VY + 20)
    actor(p[0], p[1], p[2], True, p[3]); actor(an, ax, ab, False, ar)
    v = vac.vac_img(True, T); f.alpha_composite(v, (int(vac.vac_x(T) - 220), int(VY - 150)))
    bubble(f, "That's Gerald.\nHe eats the dust.", p[1] - 60, p[2] - 700, p[1] - 60, p[2] - 870, 1, 'P')
    # bloom on the bright bits
    a = np.asarray(f.convert('RGB'), np.float32)
    hi = np.clip(a - 200, 0, 255); hi = cv2.GaussianBlur(hi, (0, 0), 22)
    a = a + hi * 1.2
    vig = VIG ** 1.6
    a = a * vig + GRAINS[0]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

for i, fn in ((1, level1), (2, level2), (3, level3)):
    fn().save(f'{OUTD}look{i}.png')
print('ok')
