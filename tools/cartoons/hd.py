# Petunia's Peculiarium: the detailed cartoon style (15 Dec 2026).
# Same ghost stickers from the website; a richer set drawn with cairo, candle light that moves,
# dust in the air, soft auras and floor shadows, shadowed speech bubbles, a little grain.
# Social versions: no music, QUIET sound effects (Marie, 15 Dec) over room tone.
import math, random, subprocess, os, struct, wave
import numpy as np, cairocffi as cairo, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
G = '/home/claude/g/'
FD = '/home/claude/fonts/'
OUT = '/home/claude/vid/out/'
os.makedirs(OUT, exist_ok=True)
FLOOR = 1330          # where the wall meets the floor
VY = FLOOR + 290      # where the ghosts hover

def F(n, s): return ImageFont.truetype(FD + n, s)
FELL, FELLI, FELLSC = 'fell.ttf', 'felli.ttf', 'fellsc.ttf'
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

# ---------------------------------------------------------------- cairo helpers
def surf(w=W, h=H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def to_pil(s):
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w]
    # cairo is premultiplied BGRA
    rgba = a[..., [2, 1, 0, 3]].astype(np.float32)
    al = rgba[..., 3:4] / 255.0
    rgb = np.where(al > 0, rgba[..., :3] / np.maximum(al, 1e-6), 0)
    out = np.concatenate([np.clip(rgb, 0, 255), rgba[..., 3:4]], 2).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
def rgb(c, *v): c.set_source_rgba(*[x / 255 for x in v[:3]], (v[3] if len(v) > 3 else 1))
def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *[x / 255 for x in col[:3]], col[3] if len(col) > 3 else 1)
    c.set_source(g)
def rad(c, x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col in stops: g.add_color_stop_rgba(o, *[x / 255 for x in col[:3]], col[3] if len(col) > 3 else 1)
    c.set_source(g)

# ---------------------------------------------------------------- the parlour
SCONCES = (190, 890)
def make_room(seed=7, portrait=True, jar=True, drape=True, decor=None):
    rnd = random.Random(seed)
    s, c = surf()
    # wall: deep oxblood with a damask pattern
    lin(c, 0, 0, 0, FLOOR, [(0, (52, 26, 30)), (1, (40, 20, 24))]); c.rectangle(0, 0, W, FLOOR); c.fill()
    for row in range(0, 14):
        for col in range(0, 7):
            x = col * 180 + (90 if row % 2 else 0); y = 60 + row * 150
            if y > FLOOR - 300: continue
            c.save(); c.translate(x, y)
            rgb(c, 70, 36, 40, .55)
            for k in range(4):
                c.save(); c.rotate(k * math.pi / 2)
                c.move_to(0, 0); c.curve_to(14, -30, 40, -34, 34, -58); c.curve_to(22, -44, 8, -40, 0, -8); c.fill()
                c.restore()
            c.arc(0, 0, 7, 0, 2 * math.pi); c.fill()
            rgb(c, 82, 44, 46, .35); c.set_line_width(2)
            c.arc(0, 0, 46, 0, 2 * math.pi); c.stroke()
            c.restore()
    # picture rail
    lin(c, 0, 300, 0, 318, [(0, (120, 82, 44)), (1, (66, 42, 22))]); c.rectangle(0, 300, W, 18); c.fill()
    # wainscot with bevelled panels
    top = FLOOR - 250
    lin(c, 0, top, 0, FLOOR, [(0, (70, 42, 26)), (1, (44, 26, 16))]); c.rectangle(0, top, W, 250); c.fill()
    lin(c, 0, top - 14, 0, top + 6, [(0, (130, 90, 52)), (1, (70, 44, 24))]); c.rectangle(0, top - 14, W, 20); c.fill()
    for x in range(26, W, 212):
        c.rectangle(x, top + 34, 172, 170)
        lin(c, x, top + 34, x + 172, top + 204, [(0, (84, 52, 32)), (1, (52, 32, 20))]); c.fill_preserve()
        rgb(c, 28, 16, 10, .8); c.set_line_width(4); c.stroke()
        c.move_to(x + 3, top + 202); c.line_to(x + 3, top + 37); c.line_to(x + 170, top + 37)
        rgb(c, 140, 96, 60, .35); c.set_line_width(2); c.stroke()
    lin(c, 0, FLOOR - 22, 0, FLOOR, [(0, (34, 20, 12)), (1, (20, 12, 8))]); c.rectangle(0, FLOOR - 22, W, 22); c.fill()
    # floorboards in perspective with grain
    lin(c, 0, FLOOR, 0, H, [(0, (64, 40, 26)), (1, (92, 60, 38))]); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    VPX = W / 2
    for i in range(-12, 13):
        xb = VPX + i * 150
        c.move_to(VPX + i * 46, FLOOR); c.line_to(xb, H)
        rgb(c, 34, 20, 12, .8); c.set_line_width(3); c.stroke()
    y = FLOOR; h = 30
    while y < H:
        rgb(c, 34, 20, 12, .55); c.set_line_width(2); c.move_to(0, y); c.line_to(W, y); c.stroke()
        for _ in range(10):
            gx = rnd.uniform(0, W); gw = rnd.uniform(40, 160)
            rgb(c, 110, 74, 46, .18); c.set_line_width(1.2)
            c.move_to(gx, y + rnd.uniform(4, h - 4)); c.rel_curve_to(gw / 3, rnd.uniform(-3, 3), gw * 2 / 3, rnd.uniform(-3, 3), gw, 0); c.stroke()
        y += h; h = int(h * 1.13) + 2
    # oval rug with border and fringe
    cx, cy, rx, ry = W / 2, FLOOR + 290, 470, 120
    c.save(); c.translate(cx, cy); c.scale(1, ry / rx)
    rad(c, 0, 0, 0, rx, [(0, (120, 34, 38)), (.75, (96, 26, 32)), (1, (70, 20, 24))]); c.arc(0, 0, rx, 0, 2 * math.pi); c.fill()
    rgb(c, 196, 150, 80); c.set_line_width(14); c.arc(0, 0, rx - 30, 0, 2 * math.pi); c.stroke()
    rgb(c, 40, 50, 70); c.set_line_width(8); c.arc(0, 0, rx - 54, 0, 2 * math.pi); c.stroke()
    rgb(c, 196, 150, 80, .8); c.set_line_width(4)
    for k in range(14):
        a = k / 14 * 2 * math.pi; c.save(); c.rotate(a); c.move_to(rx - 180, 0); c.line_to(rx - 120, 22); c.line_to(rx - 70, 0); c.line_to(rx - 120, -22); c.close_path(); c.stroke(); c.restore()
    rgb(c, 210, 180, 120, .7); c.set_line_width(3)
    for k in range(120):
        a = k / 120 * 2 * math.pi; c.move_to(math.cos(a) * rx, math.sin(a) * rx); c.line_to(math.cos(a) * (rx + 16), math.sin(a) * (rx + 16)); c.stroke()
    c.restore()
    # gilt portrait of a stern sitter
    if portrait:
        px, py, pw, ph = 380, 380, 320, 400
        lin(c, px - 26, py - 26, px + pw + 26, py + ph + 26, [(0, (214, 170, 80)), (.5, (140, 100, 40)), (1, (220, 180, 96))])
        c.rectangle(px - 26, py - 26, pw + 52, ph + 52); c.fill()
        rgb(c, 90, 62, 24); c.set_line_width(4); c.rectangle(px - 10, py - 10, pw + 20, ph + 20); c.stroke()
        rad(c, px + pw / 2, py + ph * .35, 20, 320, [(0, (70, 62, 52)), (1, (22, 18, 16))]); c.rectangle(px, py, pw, ph); c.fill()
        # sitter: dark coat, pale face, side whiskers
        rgb(c, 30, 26, 26); c.move_to(px + 40, py + ph); c.curve_to(px + 60, py + 250, px + pw - 60, py + 250, px + pw - 40, py + ph); c.fill()
        rgb(c, 200, 180, 160); c.save(); c.translate(px + pw / 2, py + 180); c.scale(.8, 1); c.arc(0, 0, 62, 0, 2 * math.pi); c.restore(); c.fill()
        rgb(c, 60, 50, 44); c.save(); c.translate(px + pw / 2, py + 130); c.scale(1.1, .5); c.arc(0, 0, 56, math.pi, 2 * math.pi); c.restore(); c.fill()
        for sx in (-1, 1):
            c.move_to(px + pw / 2 + sx * 50, py + 165); c.curve_to(px + pw / 2 + sx * 58, py + 220, px + pw / 2 + sx * 40, py + 240, px + pw / 2 + sx * 22, py + 236); c.line_to(px + pw / 2 + sx * 40, py + 180); c.fill()
        rgb(c, 40, 30, 28); c.set_line_width(3)
        for sx in (-1, 1): c.move_to(px + pw / 2 + sx * 30, py + 172); c.line_to(px + pw / 2 + sx * 12, py + 174); c.stroke()
        c.move_to(px + pw / 2 - 16, py + 216); c.line_to(px + pw / 2 + 16, py + 216); c.stroke()
        rgb(c, 230, 225, 215); c.move_to(px + pw / 2 - 30, py + 262); c.line_to(px + pw / 2, py + 300); c.line_to(px + pw / 2 + 30, py + 262); c.fill()
        # picture cord to the rail
        rgb(c, 150, 112, 60); c.set_line_width(2); c.move_to(px + 40, py - 26); c.line_to(px + pw / 2, 318); c.line_to(px + pw - 40, py - 26); c.stroke()
    # brass sconces (flames drawn per frame)
    for sx in SCONCES:
        lin(c, sx - 30, 0, sx + 30, 0, [(0, (110, 80, 34)), (.5, (220, 180, 96)), (1, (110, 80, 34))])
        c.move_to(sx - 8, 760); c.curve_to(sx - 50, 740, sx - 46, 690, sx - 28, 686); c.line_to(sx + 28, 686); c.curve_to(sx + 46, 690, sx + 50, 740, sx + 8, 760); c.close_path(); c.fill()
        c.rectangle(sx - 6, 700, 12, 80); c.fill()
        lin(c, sx - 14, 0, sx + 14, 0, [(0, (200, 190, 168)), (.4, (246, 240, 226)), (1, (190, 178, 154))]); c.rectangle(sx - 13, 590, 26, 98); c.fill()
        rgb(c, 236, 226, 200); c.move_to(sx - 13, 594); c.curve_to(sx - 16, 620, sx - 8, 626, sx - 10, 640); c.line_to(sx - 13, 640); c.fill()
        rgb(c, 40, 30, 20); c.set_line_width(2); c.move_to(sx, 590); c.line_to(sx, 578); c.stroke()
    # velvet drape on the right with a gold tieback
    if drape:
        lin(c, 860, 0, W, 0, [(0, (90, 14, 24)), (.3, (150, 30, 40)), (.55, (96, 16, 26)), (.8, (140, 26, 36)), (1, (70, 10, 18))])
        c.move_to(860, 0); c.line_to(W, 0); c.line_to(W, FLOOR - 40); c.curve_to(1040, FLOOR - 200, 1000, 900, 1010, 760)
        c.curve_to(930, 700, 900, 400, 860, 0); c.close_path(); c.fill()
        rgb(c, 0, 0, 0, .25); c.set_line_width(3)
        for k in range(4): c.move_to(890 + k * 45, 0); c.curve_to(910 + k * 40, 300, 950 + k * 30, 600, 1010 + k * 15, 760); c.stroke()
        lin(c, 990, 740, 1060, 790, [(0, (230, 190, 90)), (1, (150, 110, 40))]); c.rectangle(990, 750, 90, 22); c.fill()
        rgb(c, 210, 170, 70); c.arc(1000, 800, 12, 0, 2 * math.pi); c.fill()
        c.set_line_width(2)
        for k in range(9): c.move_to(992 + k * 2.2, 810); c.line_to(988 + k * 3, 860); c.stroke()
        lin(c, 840, 0, W, 0, [(0, (190, 150, 70)), (1, (120, 90, 40))]); c.rectangle(830, 0, 250, 26); c.fill()
    # side table with a specimen jar, left
    if jar:
        tx = 70
        lin(c, tx, 0, tx + 190, 0, [(0, (60, 34, 20)), (.5, (110, 70, 40)), (1, (60, 34, 20))]); c.rectangle(tx - 10, 1180, 210, 22); c.fill()
        rgb(c, 52, 30, 18); c.rectangle(tx + 10, 1202, 14, 128); c.fill(); c.rectangle(tx + 166, 1202, 14, 128); c.fill()
        jx = tx + 95
        rgb(c, 150, 190, 170, .30); c.rectangle(jx - 50, 1040, 100, 140); c.fill()
        rad(c, jx, 1130, 4, 40, [(0, (196, 120, 110)), (1, (120, 60, 56))]); c.save(); c.translate(jx, 1120); c.scale(1, 1.2); c.arc(0, 0, 26, 0, 2 * math.pi); c.restore(); c.fill()
        rgb(c, 230, 240, 235, .5); c.set_line_width(3); c.rectangle(jx - 50, 1040, 100, 140); c.stroke()
        rgb(c, 255, 255, 255, .35); c.rectangle(jx - 40, 1050, 10, 110); c.fill()
        lin(c, jx - 56, 1020, jx + 56, 1044, [(0, (160, 120, 60)), (1, (90, 64, 30))]); c.rectangle(jx - 56, 1024, 112, 20); c.fill()
        rgb(c, 236, 224, 196); c.rectangle(jx - 30, 1094, 60, 26); c.fill()
        rgb(c, 60, 40, 30); c.set_line_width(1.5); c.move_to(jx - 22, 1103); c.line_to(jx + 22, 1103); c.move_to(jx - 22, 1111); c.line_to(jx + 14, 1111); c.stroke()
    img = to_pil(s)
    if decor: decor(img)
    return stage_room(img) if globals().get('STAGE', True) else img

# per-frame light: candle flames that flicker, a warm glow, drifting dust
_flick = [random.Random(3), random.Random(11)]
def light(f, t, motes=None):
    glow = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    s, c = surf(260, 120)   # flames drawn small then placed
    for i, sx in enumerate(SCONCES):
        k = 1 + .08 * math.sin(t * 9.1 + i * 2) + .05 * math.sin(t * 23 + i)
        a = int(60 * k)
        gd.ellipse([sx / 4 - 80 * k, 600 / 4 - 80 * k, sx / 4 + 80 * k, 600 / 4 + 80 * k], fill=(255, 170, 80, a))
    glow = glow.filter(ImageFilter.GaussianBlur(20)).resize((W, H), Image.BILINEAR)
    f.alpha_composite(glow)
    d = ImageDraw.Draw(f)
    for i, sx in enumerate(SCONCES):
        sway = math.sin(t * 6.3 + i * 1.7) * 3 + math.sin(t * 17 + i) * 1.5
        hgt = 34 + math.sin(t * 11 + i * 3) * 4
        d.ellipse([sx - 9 + sway * .3, 578 - hgt, sx + 9 + sway * .3, 584], fill=(255, 196, 90, 235))
        d.ellipse([sx - 5 + sway * .5, 578 - hgt * .7, sx + 5 + sway * .5, 582], fill=(255, 244, 200, 255))
    if motes:
        for (mx, my, sp, ph, r) in motes:
            x = (mx + math.sin(t * .3 + ph) * 40) % W; y = (my - t * sp) % (FLOOR - 200) + 100
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 230, 190, 70))

def make_motes(n=26, seed=5):
    r = random.Random(seed); return [(r.uniform(0, W), r.uniform(0, H), r.uniform(6, 18), r.uniform(0, 6), r.uniform(1.2, 2.6)) for _ in range(n)]

# vignette and grain, made once
def make_finish():
    v = Image.new('L', (W // 4, H // 4), 0); vd = ImageDraw.Draw(v)
    vd.ellipse([-70, -50, W // 4 + 70, H // 4 + 50], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(42)).resize((W, H))
    vig = np.array(v, np.float32)[..., None] / 255.0
    vig = .30 + .70 * vig
    grains = [np.random.default_rng(i).normal(0, 5, (H // 2, W // 2)).astype(np.float32) for i in range(4)]
    grains = [cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] for g in grains]
    return vig, grains
VIG, GRAINS = make_finish()
def finish(f, i):
    a = np.asarray(f.convert('RGB'), np.float32)
    a = a * VIG + GRAINS[i % 4]
    return np.clip(a, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- ghosts
_gc = {}
def ghost(name, scale):
    k = (name, scale)
    if k not in _gc:
        im = Image.open(G + name + '.png').convert('RGBA')
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        P = 70   # room for the glow so it never gets cut off square
        padded = Image.new('RGBA', (im.width + 2 * P, im.height + P), (0, 0, 0, 0)); padded.alpha_composite(im, (P, P)); im = padded
        # a soft pale aura behind each ghost
        a = im.getchannel('A').filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(26))
        aura = Image.new('RGBA', im.size, (210, 230, 255, 0)); aura.putalpha(a.point(lambda v: int(v * .62)))
        pad = Image.new('RGBA', im.size, (0, 0, 0, 0)); pad.alpha_composite(aura); pad.alpha_composite(im)
        _gc[k] = pad
    return _gc[k]
def shadow(f, cx, bottom, w, alpha):
    if alpha <= 0: return
    sh = Image.new('RGBA', (int(w), int(w * .22)), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, int(140 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    f.alpha_composite(sh, (int(cx - sh.width / 2), int(bottom - sh.height / 2)))
def put(f, im, cx, bottom, rot=0, alpha=1.0, flip=False, squash=0.0, floor_y=None):
    if floor_y is not None:
        lift = max(0, floor_y - bottom)
        shadow(f, cx, floor_y + 10, im.width * (.8 - min(.4, lift / 900)), 1 - min(.8, lift / 600))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if squash:
        im = im.resize((int(im.width * (1 + squash)), int(im.height * (1 - squash))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    f.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))

# ---------------------------------------------------------------- words
def bubble(f, text, tail_x, tail_y, cx, cy, a=1.0, who='A', size=54):
    if a <= 0: return
    fnt = F(FELLI, size); lines = text.split('\n')
    dd = ImageDraw.Draw(f)
    ws = [dd.textlength(l, font=fnt) for l in lines]
    lh = int(size * 1.22); bw = max(ws) + 84; bh = len(lines) * lh + 52
    cy = max(cy, 380 + bh / 2); cy = min(cy, FLOOR - 40 - bh / 2) if cy > FLOOR else cy
    x0, y0 = cx - bw / 2, cy - bh / 2
    x0 = max(34, min(W - 34 - bw, x0))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bx = max(x0 + 54, min(x0 + bw - 54, tail_x))
    # drop shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + 8, y0 + 12, x0 + bw + 8, y0 + bh + 12], 34, fill=(0, 0, 0, 120))
    sd.polygon([(bx - 24 + 8, y0 + bh), (bx + 24 + 8, y0 + bh), (tail_x + 8, tail_y + 10)], fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    lay.alpha_composite(sh)
    fill = (248, 240, 222, 255); line = (52, 38, 28, 255)
    d.polygon([(bx - 26, y0 + bh - 6), (bx + 26, y0 + bh - 6), (tail_x, tail_y)], fill=fill, outline=line)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 34, fill=fill, outline=line, width=5)
    d.rounded_rectangle([x0 + 9, y0 + 9, x0 + bw - 9, y0 + bh - 9], 26, outline=(200, 170, 120, 150), width=2)
    d.polygon([(bx - 22, y0 + bh - 9), (bx + 22, y0 + bh - 9), (tail_x, tail_y - 9)], fill=fill)
    col = (128, 22, 34) if who == 'P' else (36, 32, 66) if who == 'A' else (40, 40, 40)
    for i, l in enumerate(lines):
        d.text((x0 + bw / 2, y0 + 26 + lh * i + lh / 2), l, font=fnt, fill=col + (255,), anchor='mm')
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    f.alpha_composite(lay)

def plaque(f, a, title, sub):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([96, 130, W - 96, 340], 22, fill=(16, 11, 10, 215), outline=(196, 156, 74, 255), width=4)
    d.rounded_rectangle([108, 142, W - 108, 328], 16, outline=(196, 156, 74, 120), width=2)
    for x in (122, W - 122):
        d.ellipse([x - 7, 228, x + 7, 242], fill=(196, 156, 74, 255))
    d.text((W / 2, 205), title, font=F(FELLSC, 62), fill=(238, 216, 170, 255), anchor='mm')
    d.text((W / 2, 280), sub, font=F(FELLI, 50), fill=(208, 182, 140, 255), anchor='mm')
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    f.alpha_composite(lay)

def endcard(f, a, lines):
    if a <= 0: return
    ov = Image.new('RGBA', (W, H), (14, 10, 10, int(236 * a))); od = ImageDraw.Draw(ov); c = int(255 * a)
    y = 720
    for txt, font, size, col, gap in lines:
        od.text((W / 2, y), txt, font=F(font, size), fill=col + (c,), anchor='mm'); y += gap
    od.line([(W / 2 - 160, y + 10), (W / 2 + 160, y + 10)], fill=(196, 156, 74, c), width=2)
    od.text((W / 2, y + 90), "Petunia's Peculiarium", font=F(FELLI, 60), fill=(226, 200, 160, c), anchor='mm')
    od.text((W / 2, y + 160), 'on Spotify', font=F(FELLSC, 40), fill=(196, 156, 74, c), anchor='mm')
    f.alpha_composite(ov)

def caption(f, text, a=1.0, y=1520, size=50):
    """white TikTok-style step caption at the bottom (kept above the app's buttons)"""
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fnt = F(FELLSC, size)
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)):
        d.text((W / 2 + dx, y + dy), text, font=fnt, fill=(20, 12, 10, 255), anchor='mm')
    d.text((W / 2, y), text, font=fnt, fill=(252, 246, 236, 255), anchor='mm')
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    f.alpha_composite(lay)

# ---------------------------------------------------------------- sound (quiet by default)
SR = 44100
def tone_arr(dur): return np.zeros(int(dur * SR), np.float32)
def add(buf, t, snd, vol):
    i = int(t * SR); j = min(len(buf), i + len(snd))
    if i < len(buf): buf[i:j] += snd[:j - i] * vol
def env(n, att=.01, rel=.2):
    e = np.ones(n, np.float32); a = int(att * SR); r = int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def sine(freq, dur, att=.005, rel=.2, glide=None):
    n = int(dur * SR); tt = np.arange(n) / SR
    fr = freq if glide is None else np.linspace(freq, glide, n)
    ph = 2 * np.pi * np.cumsum(np.full(n, fr) if np.isscalar(fr) else fr) / SR
    return (np.sin(ph) * env(n, att, rel)).astype(np.float32)
def noise(dur, lp=4000, att=.005, rel=.1, seed=1):
    n = int(dur * SR); x = np.random.default_rng(seed).normal(0, 1, n).astype(np.float32)
    k = max(1, int(SR / lp)); x = np.convolve(x, np.ones(k) / k, 'same')
    return (x * env(n, att, rel) / (np.abs(x).max() + 1e-6)).astype(np.float32)
def sumx(*parts):
    n = max(len(p) for p in parts); out = np.zeros(n, np.float32)
    for p in parts: out[:len(p)] += p
    return out
def chime(): return sumx(sine(1320, .6, rel=.5) * .6, sine(1980, .5, rel=.45) * .3)
def blip(): return sumx(sine(880, .12, rel=.08), sine(1320, .12, rel=.08) * .4)
def bonk(): return sumx(sine(140, .25, rel=.22, glide=90), noise(.08, 1500, rel=.07) * .5)
def whoosh(): return noise(.5, 2500, att=.15, rel=.3, seed=4)
def room_tone(dur):
    x = noise(dur, 300, att=.5, rel=.5, seed=9) * .5
    return x
def mix(events, dur, path, room=.25):
    """events: list of (time, sound array, vol). Effects are kept QUIET (Marie, 15 Dec)."""
    buf = tone_arr(dur); add(buf, 0, room_tone(dur), room * .08)
    for t, snd, vol in events: add(buf, t, snd, vol * .35)
    pk = np.abs(buf).max()
    if pk > .5: buf *= .5 / pk
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

# ---------------------------------------------------------------- render
def render(name, frame_fn, dur, events, start=0, end=None):
    silent = OUT + name + '-silent.mp4'; wav = OUT + name + '.wav'; final = OUT + name + '.mp4'
    n = int(dur * FPS); a, b = start, (end if end is not None else n)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-tune', 'grain', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(finish(frame_fn(i / FPS), i).tobytes())
    p.stdin.close(); p.wait()
    mix(events, dur, wav)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', final], check=True)
    os.remove(silent); os.remove(wav)
    return final

def stills(name, frame_fn, times):
    for t in times:
        Image.fromarray(finish(frame_fn(t), int(t * FPS))).resize((540, 960)).save(f'{OUT}{name}-{t:04.1f}.jpg', quality=82)

# ---------------------------------------------------------------- a phone, blown up
def phone_frame(w=560, h=1000):
    s, c = surf(w + 40, h + 40)
    c.translate(20, 20)
    def rr(x, y, ww, hh, r):
        c.new_sub_path(); c.arc(x + ww - r, y + r, r, -math.pi / 2, 0); c.arc(x + ww - r, y + hh - r, r, 0, math.pi / 2)
        c.arc(x + r, y + hh - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()
    rgb(c, 0, 0, 0, .45); rr(10, 16, w, h, 70); c.fill()
    lin(c, 0, 0, w, h, [(0, (70, 70, 78)), (.5, (24, 24, 28)), (1, (60, 60, 68))]); rr(0, 0, w, h, 70); c.fill()
    rgb(c, 10, 10, 12); rr(16, 16, w - 32, h - 32, 56); c.fill()
    return to_pil(s), (36, 36, w - 32, h - 32)     # image, screen box (x, y, w, h) inside it
def rounded_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255); return m
def show_phone(f, screen, cx, cy, scale=1.0, a=1.0, frame_cache={}):
    if a <= 0: return
    if 'p' not in frame_cache: frame_cache['p'] = phone_frame()
    pf, (sx, sy, sw, sh) = frame_cache['p']
    lay = pf.copy()
    scr = screen.resize((sw, sh)).convert('RGBA'); scr.putalpha(rounded_mask(sw, sh, 52))
    lay.alpha_composite(scr, (sx, sy))
    d = ImageDraw.Draw(lay); d.rounded_rectangle([sx + sw / 2 - 60, sy + 16, sx + sw / 2 + 60, sy + 44], 14, fill=(0, 0, 0, 255))
    if scale != 1: lay = lay.resize((int(lay.width * scale), int(lay.height * scale)), Image.LANCZOS)
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    f.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
def small_phone(f, cx, cy, rot=0):
    s, c = surf(90, 160)
    lin(c, 0, 0, 90, 160, [(0, (70, 70, 78)), (1, (30, 30, 34))]); c.rectangle(8, 4, 74, 150); c.fill()
    rgb(c, 140, 200, 255, .5); c.rectangle(14, 12, 62, 134); c.fill()
    im = to_pil(s)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    f.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def banner(img, text, y, a=1.0, sub=None):
    """a phone notification banner drawn on a screen image"""
    if a <= 0: return
    w = img.width
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([24, y, w - 24, y + (120 if sub else 88)], 26, fill=(236, 236, 240, int(240 * a)))
    d.rounded_rectangle([44, y + 20, 92, y + 68], 12, fill=(60, 60, 70, int(255 * a)))
    d.text((112, y + 44), text, font=F(FELL, 36), fill=(20, 20, 24, int(255 * a)), anchor='lm')
    if sub: d.text((112, y + 88), sub, font=F(FELLI, 30), fill=(70, 70, 80, int(255 * a)), anchor='lm')
    img.alpha_composite(lay)

# ---------------------------------------------------------------- "the mix" (Marie, 15 Dec): stage lighting from look 3,
# floor reflections and candlelight on the walls from look 5. Kept bright enough to see the room.
STAGE = True
def stage_room(room, beam=True):
    """light the static room once: warm pools on the wall round each candle, a cool moonbeam, glossy floor"""
    L = np.full((H // 4, W // 4), .46, np.float32)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    for sx in SCONCES:   # candlelight washing the wall, strongest just above the flame
        L += .95 * np.exp(-(((xx - sx / 4) ** 2) / (2 * 62 ** 2) + ((yy - 140) ** 2) / (2 * 95 ** 2)))
    L += .22 * np.exp(-(((xx - W / 8) ** 2) / (2 * 150 ** 2) + ((yy - 400) ** 2) / (2 * 120 ** 2)))   # the middle of the floor where they act
    B = np.zeros_like(L)
    if beam:
        B = np.clip(1 - np.abs(xx - (yy * .5 + 8)) / 40, 0, 1) * np.clip(1 - yy / 420, 0, 1) * .45
        L += B
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    Bf = cv2.resize(B, (W, H))[..., None]
    warm = np.array([1.06, .97, .86], np.float32); cool = np.array([.82, .92, 1.10], np.float32)
    tint = warm * (1 - np.clip(Bf * 2, 0, 1)) + cool * np.clip(Bf * 2, 0, 1)
    a = np.asarray(room.convert('RGB'), np.float32) * L * tint
    # candle flames reflected in the polished floor: soft warm streaks
    for sx in SCONCES:
        streak = np.zeros((H, W), np.float32)
        cv2.ellipse(streak, (int(sx), FLOOR + 120), (26, 150), 0, 0, 360, 1.0, -1)
        streak = cv2.GaussianBlur(streak, (0, 0), 22)
        a += streak[..., None] * np.array([90, 60, 26], np.float32)
    # a faint sheen across the floorboards
    sheen = np.zeros((H, W), np.float32); sheen[FLOOR:, :] = np.linspace(.10, 0, H - FLOOR)[:, None]
    a += sheen[..., None] * 120 * np.array([1, .85, .7], np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def reflect(f, im, cx, bottom, floor_y, alpha=1.0):
    """the figure mirrored in the floor, fading and blurring with distance"""
    gap = max(0, floor_y - bottom)
    r = im.transpose(Image.FLIP_TOP_BOTTOM)
    h = min(r.height, 420); r = r.crop((0, 0, r.width, h))
    fade = np.linspace(.42, 0, h, dtype=np.float32)[:, None] * alpha * max(0, 1 - gap / 420)
    if fade.max() <= 0.01: return
    A = np.asarray(r.getchannel('A'), np.float32) * fade
    r.putalpha(Image.fromarray(A.astype(np.uint8)))
    r = r.filter(ImageFilter.GaussianBlur(5))
    f.alpha_composite(r, (int(cx - r.width / 2), int(floor_y + gap * .5)))

_put_plain = put
def put(f, im, cx, bottom, rot=0, alpha=1.0, flip=False, squash=0.0, floor_y=None):
    if STAGE and floor_y is not None:
        rim = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
        reflect(f, rim, cx, bottom, floor_y + 10, alpha)
    _put_plain(f, im, cx, bottom, rot=rot, alpha=alpha, flip=flip, squash=squash, floor_y=floor_y)

_finish_plain = finish
VIG2 = (VIG ** 1.35).astype(np.float32)
def finish(f, i):
    if not STAGE: return _finish_plain(f, i)
    a = np.asarray(f.convert('RGB'), np.float32)
    small = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = cv2.GaussianBlur(np.clip(small - 190, 0, 255), (0, 0), 6)       # bloom on candles and glows
    a = a + cv2.resize(hi, (W, H), interpolation=cv2.INTER_LINEAR) * 1.1
    a = a * VIG2 + GRAINS[i % 4]
    return np.clip(a, 0, 255).astype(np.uint8)
