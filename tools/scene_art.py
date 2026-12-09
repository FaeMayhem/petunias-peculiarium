# Draws the art for the study scene on the home page (assets/scene/*.png).
# Scene coordinates: 824 x 820 "design pixels" (2x a 412px phone). Every object is its own PNG;
# assets/scene.js places them, rotates them by date and makes them respond to taps.
# Run: python3 tools/scene_art.py   (needs Pillow + rsvg-convert)
import math, os, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'scene'); os.makedirs(OUT, exist_ok=True)
ST = os.path.join(ROOT, 'assets', 'stickers')
FD = '/home/claude/advert/fonts/'
W, H = 824, 820
INK = (30, 20, 14, 255)
def F(n, s):
    try: return ImageFont.truetype(FD + n, s)
    except Exception: return ImageFont.load_default()
def save(im, name): im.save(os.path.join(OUT, name + '.png'), optimize=True)
def sticker(name, w):
    p = os.path.join(ST, name)
    if p.endswith('.svg'):
        tmp = '/tmp/_st.png'; subprocess.run(['rsvg-convert', '-z', '4', p, '-o', tmp], check=True); im = Image.open(tmp)
    else: im = Image.open(p)
    im = im.convert('RGBA'); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def blank(w, h): im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

# ---------------- backdrop: wall, window frame (glass left clear), curtains, shelf, desk ----------------
WIN = (430, 80, 800, 548)          # glass area (sky shows through)
def backdrop(curtain=(112, 30, 46), paper=((46, 40, 44), (54, 46, 50), (84, 70, 76)), name='backdrop'):
    im, d = blank(W, H)
    c1, c2, m = paper
    d.rectangle((0, 0, W, H), fill=c1 + (255,))
    for x in range(0, W, 64): d.rectangle((x, 0, x + 32, 640), fill=c2 + (255,))
    for y in range(30, 640, 90):
        for x in range(16 + (y // 90 % 2) * 32, W, 64):
            d.ellipse((x - 7, y - 11, x + 7, y + 11), outline=m + (255,), width=2); d.line((x, y - 18, x, y + 18), fill=m + (255,), width=1)
    # picture rail
    d.rectangle((0, 56, W, 64), fill=(70, 46, 30, 255))
    # cut the glass, then the frame and mullions
    d.rectangle(WIN, fill=(0, 0, 0, 0))
    fr = (80, 52, 32, 255)
    d.rectangle((WIN[0] - 14, WIN[1] - 14, WIN[2] + 14, WIN[3] + 6), outline=fr, width=16)
    d.line((615, WIN[1], 615, WIN[3]), fill=fr, width=10); d.line((WIN[0], 314, WIN[2], 314), fill=fr, width=10)
    # inside sill (deepened 8 Dec so the radio and the cat sit clearly indoors): top surface, then a front edge
    d.polygon([(406, 548), (818, 548), (824, 576), (400, 576)], fill=(118, 80, 48, 255)); d.line((406, 548, 818, 548), fill=(60, 40, 22, 255), width=2)
    d.rectangle((398, 576, 824, 594), fill=(88, 56, 32, 255), outline=(50, 32, 18, 255), width=2); d.line((400, 579, 822, 579), fill=(140, 100, 64, 255), width=2)
    # curtains with tassels and a pelmet
    cu = curtain + (255,); cd = tuple(max(0, v - 30) for v in curtain) + (255,)
    for side in (0, 1):
        pts = [(404, 70), (474, 70), (446, 300), (452, 420), (404, 620)] if side == 0 else [(820, 70), (750, 70), (778, 300), (772, 420), (820, 620)]
        d.polygon(pts, fill=cu)
        for k in range(1, 4):
            x0 = pts[0][0] + (pts[1][0] - pts[0][0]) * k / 4
            d.line((x0, 72, x0 + (8 if side == 0 else -8), 600), fill=cd, width=3)
        tx = 450 if side == 0 else 774
        d.line((tx - 6, 300, tx + 6, 300), fill=(200, 160, 70, 255), width=8)
        d.ellipse((tx - 9, 300, tx + 9, 322), fill=(200, 160, 70, 255)); d.polygon([(tx - 10, 318), (tx + 10, 318), (tx + 14, 350), (tx - 14, 350)], fill=(190, 150, 60, 255))
    d.rectangle((396, 62, 824, 84), fill=(150, 116, 58, 255));
    for x in range(400, 824, 16): d.polygon([(x, 84), (x + 16, 84), (x + 8, 96)], fill=(150, 116, 58, 255))
    # shelf on the left wall (under the portrait)
    d.rectangle((6, 470, 394, 484), fill=(104, 66, 38, 255), outline=(50, 32, 18, 255), width=2)
    for x in (40, 360): d.polygon([(x - 6, 484), (x + 6, 484), (x, 520)], fill=(150, 116, 58, 255))
    # desk: top, front, kneehole, drawer
    d.rectangle((0, 640, W, 676), fill=(104, 64, 36, 255)); d.line((0, 640, W, 640), fill=(140, 92, 52, 255), width=3)
    d.rectangle((0, 676, W, 690), fill=(64, 40, 22, 255)); d.rectangle((0, 690, W, H), fill=(52, 34, 22, 255))
    for x in range(0, W, 40): d.line((x, 690, x + 6, H), fill=(58, 38, 24, 255), width=2)
    d.rectangle((120, 700, 330, H), fill=(14, 10, 10, 255))                                   # kneehole (dark)
    d.rectangle((420, 702, 650, 768), fill=(84, 54, 32, 255), outline=(40, 24, 14, 255), width=3)  # drawer
    d.rectangle((480, 726, 590, 744), outline=(150, 116, 58, 255), width=2)
    save(im, name)
backdrop()
backdrop(curtain=(40, 84, 66), paper=((40, 44, 40), (46, 52, 46), (72, 86, 74)), name='backdrop-weekend')

# ---------------- glass jar built in layers (back, organ goes between, front) ----------------
def jar_layers(w, h, liquid=(96, 150, 128), name='jar'):
    back, d = blank(w, h)
    d.rounded_rectangle((w * .08, h * .16, w * .92, h * .99), radius=int(w * .16), fill=(180, 210, 200, 70), outline=(210, 226, 220, 200), width=4)
    d.rounded_rectangle((w * .11, h * .36, w * .89, h * .97), radius=int(w * .13), fill=liquid + (190,))
    save(back, name + '-back')
    front, d = blank(w, h)
    d.rounded_rectangle((w * .08, h * .16, w * .92, h * .99), radius=int(w * .16), outline=(225, 236, 230, 230), width=4)
    d.line((w * .2, h * .24, w * .2, h * .88), fill=(255, 255, 255, 150), width=max(3, int(w * .05)))
    d.rectangle((w * .16, h * .02, w * .84, h * .17), fill=(176, 132, 74, 255), outline=(80, 52, 24, 255), width=2)   # cork
    for k in range(4): d.line((w * .2 + k * w * .16, h * .05, w * .24 + k * w * .16, h * .14), fill=(140, 100, 52, 255), width=2)
    d.rectangle((w * .55, h * .22, w * .9, h * .34), fill=(236, 226, 196, 255), outline=(90, 70, 50, 255), width=1)
    save(front, name + '-front')
jar_layers(120, 160, name='jar-s')                   # small, squat (the eye)
jar_layers(150, 230, (170, 150, 90), name='jar-l')   # tall (the heart)
jar_layers(120, 180, (110, 150, 130), name='jar-m')  # middle (rotating organ)
for org in ('eyeball', 'heart', 'brain', 'kidneys', 'tongue', 'larynx', 'spleen', 'hand-bones', 'stomach', 'lungs'):
    sticker(org + '.png', 90).save(os.path.join(OUT, 'org-' + org + '.png'))

# ---------------- desk things ----------------
def tv():
    w, h = 120, 186; im, d = blank(w, h)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=(92, 54, 28, 255), outline=(42, 23, 11, 255), width=4)
    for x in range(8, w - 8, 6): d.line((x, 6, x, h - 6), fill=(84, 48, 24, 255), width=1)
    d.rounded_rectangle((12, 12, w - 12, h - 44), radius=12, fill=(190, 150, 70, 255))
    d.rounded_rectangle((18, 18, w - 18, h - 50), radius=9, fill=(0, 0, 0, 0))
    d.rectangle((18, 18, w - 18, h - 50), fill=(0, 0, 0, 0))
    for x in (34, w - 34): d.ellipse((x - 10, h - 32, x + 10, h - 12), fill=(30, 22, 16, 255), outline=(10, 6, 4, 255), width=2)
    d.rectangle((50, h - 28, w - 50, h - 18), fill=(150, 116, 58, 255))
    save(im, 'tv')
tv()

def candle():
    im, d = blank(80, 150)
    d.ellipse((4, 128, 76, 148), fill=(196, 156, 70, 255), outline=(90, 60, 20, 255), width=2)
    d.arc((52, 120, 80, 146), 270, 90, fill=(196, 156, 70, 255), width=5)
    d.rectangle((26, 40, 54, 136), fill=(240, 232, 210, 255), outline=(150, 140, 120, 255), width=2)
    d.polygon([(26, 40), (34, 40), (30, 70)], fill=(250, 244, 226, 255)); d.line((40, 40, 40, 30), fill=(30, 20, 16, 255), width=3)
    save(im, 'candle')
candle()

def clock():
    im, d = blank(96, 132)
    d.arc((30, 0, 66, 34), 180, 360, fill=(170, 130, 50, 255), width=6)
    d.rectangle((8, 22, 88, 124), fill=(196, 156, 70, 255), outline=(90, 60, 20, 255), width=3)
    d.rectangle((14, 28, 82, 118), outline=(150, 110, 40, 255), width=2)
    d.rectangle((2, 118, 94, 130), fill=(170, 130, 50, 255), outline=(90, 60, 20, 255), width=2)
    d.ellipse((18, 36, 78, 96), fill=(245, 240, 225, 255), outline=(90, 60, 20, 255), width=3)
    for k in range(12):
        a = math.radians(k * 30); r1, r2 = 24, 28 if k % 3 else 22
        d.line((48 + math.sin(a) * r1, 66 - math.cos(a) * r1, 48 + math.sin(a) * 28, 66 - math.cos(a) * 28), fill=INK, width=2 if k % 3 else 3)
    save(im, 'clock')
clock()

def notebook():
    im, d = blank(190, 90)
    d.polygon([(4, 84), (94, 74), (96, 30), (10, 38)], fill=(236, 226, 196, 255), outline=(90, 70, 50, 255))
    d.polygon([(186, 84), (98, 74), (96, 30), (180, 38)], fill=(242, 234, 206, 255), outline=(90, 70, 50, 255))
    for k in range(5): d.line((18, 46 + k * 7, 86, 41 + k * 7), fill=(130, 110, 90, 255)); d.line((106, 41 + k * 7, 172, 46 + k * 7), fill=(130, 110, 90, 255))
    d.line((120, 70, 170, 6), fill=(245, 242, 232, 255), width=4)
    d.polygon([(170, 6), (188, 0), (176, 14)], fill=(245, 242, 232, 255)); d.polygon([(150, 34), (176, 4), (160, 40)], fill=(225, 220, 208, 255))
    save(im, 'notebook')
notebook()

def letter():
    im, d = blank(170, 110)
    d.polygon([(10, 100), (160, 90), (150, 20), (4, 30)], fill=(238, 228, 200, 255), outline=(110, 90, 60, 255))
    d.line((4, 30, 80, 66), fill=(150, 130, 100, 255), width=2); d.line((150, 20, 80, 66), fill=(150, 130, 100, 255), width=2)
    d.ellipse((64, 52, 98, 84), fill=(150, 20, 30, 255)); d.ellipse((70, 58, 92, 78), outline=(110, 10, 20, 255), width=2)
    d.text((81, 68), 'A', font=F('fell.ttf', 18), fill=(110, 10, 20, 255), anchor='mm')
    d.text((60, 42), 'Dr. P.', font=F('fell-i.ttf', 18), fill=(60, 40, 30, 255), anchor='mm')
    save(im, 'letter')
letter()

def stereoscope():
    im, d = blank(170, 120)
    d.rectangle((70, 30, 84, 116), fill=(90, 56, 30, 255))                       # handle
    d.rounded_rectangle((20, 10, 120, 50), radius=12, fill=(70, 44, 26, 255), outline=(30, 18, 10, 255), width=3)  # hood
    for x in (46, 94): d.ellipse((x - 14, 18, x + 14, 44), fill=(120, 150, 160, 255), outline=(200, 170, 90, 255), width=3)
    d.rectangle((84, 26, 160, 32), fill=(110, 70, 40, 255))                      # slide bar
    d.rectangle((138, 6, 166, 56), fill=(236, 226, 196, 255), outline=(90, 70, 50, 255), width=2)   # card
    d.rectangle((141, 10, 151, 50), fill=(150, 130, 100, 255)); d.rectangle((153, 10, 163, 50), fill=(150, 130, 100, 255))
    save(im, 'stereoscope')
stereoscope()

def planchette():
    im, d = blank(180, 80)
    d.rounded_rectangle((4, 30, 176, 78), radius=10, fill=(170, 130, 80, 255), outline=(80, 52, 24, 255), width=2)
    for i, ch in enumerate('ABCDEFG'): d.text((20 + i * 23, 46), ch, font=F('fellsc.ttf', 16), fill=(50, 30, 16, 255), anchor='mm')
    d.text((90, 66), 'YES   NO', font=F('fellsc.ttf', 13), fill=(50, 30, 16, 255), anchor='mm')
    d.polygon([(70, 34), (120, 34), (95, 0)], fill=(240, 230, 210, 255), outline=(80, 52, 24, 255))
    d.ellipse((88, 14, 102, 28), fill=(140, 170, 180, 200), outline=(80, 52, 24, 255), width=2)
    save(im, 'planchette')
planchette()

def frog():
    im, d = blank(220, 110)
    d.rounded_rectangle((6, 20, 214, 106), radius=10, fill=(150, 150, 150, 255), outline=(70, 70, 76, 255), width=3)   # tin tray
    d.rounded_rectangle((16, 28, 204, 98), radius=8, fill=(40, 36, 34, 255))                                        # black wax
    g = (120, 150, 80, 255); gd = (80, 110, 50, 255)
    cx, cy = 110, 62
    d.ellipse((cx - 34, cy - 20, cx + 34, cy + 22), fill=g, outline=gd, width=2)                                      # body
    d.ellipse((cx - 20, cy - 36, cx + 20, cy - 10), fill=g, outline=gd, width=2)                                       # head
    for s in (-1, 1):
        d.line((cx + s * 26, cy - 10, cx + s * 52, cy - 26), fill=g, width=9); d.line((cx + s * 52, cy - 26, cx + s * 60, cy - 14), fill=g, width=7)
        d.line((cx + s * 22, cy + 14, cx + s * 58, cy + 22), fill=g, width=11); d.line((cx + s * 58, cy + 22, cx + s * 74, cy + 8), fill=g, width=8)
        d.ellipse((cx + s * 10 - 5, cy - 32, cx + s * 10 + 5, cy - 24), fill=(20, 20, 16, 255))
    d.ellipse((cx - 18, cy - 12, cx + 18, cy + 16), fill=(200, 110, 110, 255), outline=(140, 60, 60, 255), width=2)     # opened
    d.ellipse((cx - 8, cy - 6, cx + 6, cy + 6), fill=(170, 60, 70, 255))
    for x, y in ((cx - 60, cy - 18), (cx + 60, cy - 18), (cx - 74, cy + 8), (cx + 74, cy + 8), (cx - 24, cy - 2), (cx + 24, cy - 2)):
        d.line((x, y, x + 4, y - 16), fill=(200, 200, 210, 255), width=2); d.ellipse((x + 1, y - 22, x + 9, y - 14), fill=(200, 40, 50, 255))
    d.line((150, 14, 210, 4), fill=(210, 214, 220, 255), width=4); d.rectangle((120, 12, 152, 20), fill=(90, 60, 40, 255))  # scalpel
    d.rectangle((20, 88, 70, 102), fill=(236, 226, 196, 255)); d.text((45, 95), 'Rana', font=F('fell-i.ttf', 12), fill=(60, 40, 30, 255), anchor='mm')
    save(im, 'frog')
frog()

def musicbox(opened):
    im, d = blank(150, 120)
    d.rectangle((10, 60, 140, 116), fill=(110, 64, 34, 255), outline=(40, 22, 10, 255), width=3)
    d.rectangle((14, 64, 136, 112), outline=(170, 130, 60, 255), width=2)
    d.ellipse((66, 78, 84, 96), fill=(200, 160, 70, 255))
    if opened:
        d.polygon([(10, 60), (140, 60), (134, 4), (16, 4)], fill=(120, 72, 38, 255), outline=(40, 22, 10, 255))
        d.rectangle((26, 14, 124, 54), fill=(150, 40, 60, 255))
        d.rectangle((16, 54, 134, 62), fill=(200, 160, 70, 255))
        # little gold turntable; the Petunia figure is its own PNG (musicbox-petunia) so it can turn
        d.ellipse((55, 51, 95, 59), fill=(212, 172, 80, 255), outline=(120, 86, 30, 255), width=1)
        g = sticker('ghost-petunia-happy.svg', 44); save(g, 'musicbox-petunia')
    else:
        d.rectangle((6, 44, 144, 62), fill=(124, 74, 40, 255), outline=(40, 22, 10, 255), width=3)
    d.rectangle((140, 82, 148, 90), fill=(200, 160, 70, 255))
    save(im, 'musicbox-open' if opened else 'musicbox')
musicbox(False); musicbox(True)

def wardian():
    im, d = blank(180, 170)
    d.rectangle((10, 150, 170, 168), fill=(70, 44, 26, 255), outline=(30, 18, 10, 255), width=2)
    for k in range(9):
        x = 30 + k * 15; d.line((x, 150, x + (k - 4) * 6, 90 - (k % 3) * 14), fill=(60, 120, 60, 255), width=6)
        for j in range(4): d.line((x + (k - 4) * 1.5 * j, 140 - j * 14, x + (k - 4) * 1.5 * j + 10, 134 - j * 14), fill=(80, 150, 70, 255), width=3)
    gl, g = blank(180, 170)
    g.polygon([(14, 150), (166, 150), (166, 70), (90, 20), (14, 70)], fill=(200, 230, 220, 50), outline=(200, 170, 90, 255))
    g.line((14, 70, 166, 70), fill=(200, 170, 90, 255), width=3); g.line((90, 20, 90, 150), fill=(200, 170, 90, 200), width=2)
    g.ellipse((84, 10, 96, 22), fill=(200, 170, 90, 255))
    im.alpha_composite(gl)
    save(im, 'wardian')
wardian()

def airplant(scale=1.0, name='airplant'):
    w = int(160 * scale); im, d = blank(w, w)
    cx, cy = w / 2, w * .62
    rnd = random.Random(7 + int(scale * 10))
    for k in range(11):
        a = math.radians(-170 + k * 16 + rnd.uniform(-6, 6)); L = w * rnd.uniform(.32, .46); curl = rnd.choice((-1, 1)) * rnd.uniform(.6, 1.4)
        pts = []
        for i in range(14):
            u = i / 13; ang = a + curl * u * u * 1.6
            pts.append((cx + math.cos(ang) * L * u, cy + math.sin(ang) * L * u * .9))
        for i in range(len(pts) - 1):
            d.line((pts[i], pts[i + 1]), fill=(150 + int(30 * i / 13), 176, 150, 255), width=max(2, int(9 * scale * (1 - i / 14))))
    d.ellipse((cx - 12 * scale, cy - 8 * scale, cx + 12 * scale, cy + 8 * scale), fill=(120, 150, 120, 255))
    save(im, name)
airplant(1.0, 'airplant'); airplant(0.8, 'airplant-s')

def globe():
    im, d = blank(110, 130)
    d.ellipse((5, 20, 105, 125), fill=(200, 230, 230, 40), outline=(210, 230, 230, 200), width=3)
    d.arc((20, 34, 60, 80), 200, 260, fill=(255, 255, 255, 180), width=5)
    d.rectangle((44, 10, 66, 24), fill=(170, 130, 60, 255))
    save(im, 'globe')
globe()

def shell():
    im, d = blank(150, 100)
    cx, cy = 80, 60
    for k in range(7, 0, -1):
        r = 6 + k * 6.5; d.pieslice((cx - r, cy - r, cx + r, cy + r), 180 - k * 8, 360, fill=(236 - k * 6, 210 - k * 8, 180 - k * 10, 255), outline=(150, 100, 70, 255))
    d.ellipse((cx - 50, cy - 14, cx + 60, cy + 38), outline=(150, 100, 70, 255), width=2)
    save(im, 'shell')
shell()

def radio():
    im, d = blank(124, 140)
    d.rounded_rectangle((4, 34, 120, 138), radius=10, fill=(112, 68, 34, 255), outline=(40, 22, 10, 255), width=3)
    d.pieslice((4, 4, 120, 96), 180, 360, fill=(112, 68, 34, 255), outline=(40, 22, 10, 255), width=3)
    d.pieslice((24, 22, 100, 96), 180, 360, fill=(58, 38, 24, 255)); d.rectangle((24, 58, 100, 96), fill=(58, 38, 24, 255))
    for x in range(32, 96, 10): d.line((x, 30, x, 96), fill=(150, 110, 60, 255), width=3)
    d.ellipse((48, 102, 76, 130), fill=(80, 60, 40, 255), outline=(40, 22, 10, 255), width=2)   # dial (lit by CSS)
    for x in (24, 100): d.ellipse((x - 9, 106, x + 9, 124), fill=(30, 20, 12, 255))
    save(im, 'radio')
radio()

# ---------------- shelf things ----------------
def bottles():
    im, d = blank(150, 110)
    for x, h, col, lab in ((28, 90, (90, 50, 30), 'LAUDANUM'), (72, 70, (40, 80, 110), 'ARSENIC'), (116, 80, (60, 100, 60), 'TONIC')):
        d.rounded_rectangle((x - 18, 108 - h, x + 18, 108), radius=8, fill=col + (230,), outline=(20, 14, 10, 255), width=2)
        d.rectangle((x - 6, 108 - h - 14, x + 6, 108 - h + 2), fill=col + (230,), outline=(20, 14, 10, 255), width=2)
        d.rectangle((x - 8, 108 - h - 20, x + 8, 108 - h - 12), fill=(150, 110, 60, 255))
        d.rectangle((x - 16, 108 - h * .6, x + 16, 108 - h * .6 + 18), fill=(236, 226, 196, 255))
        d.text((x, 108 - h * .6 + 9), lab, font=F('fellsc.ttf', 8), fill=(60, 30, 20, 255), anchor='mm')
    save(im, 'bottles')
bottles()

def belljar():
    im, d = blank(110, 140)
    d.rectangle((6, 120, 104, 138), fill=(80, 50, 30, 255), outline=(30, 18, 10, 255), width=2)
    d.rectangle((30, 70, 80, 120), fill=(236, 226, 196, 255), outline=(90, 70, 50, 255), width=2)
    m = sticker('moth.svg', 34)
    for x, y in ((32, 74), (52, 90), (40, 100)): im.alpha_composite(m.rotate(random.Random(x).randint(-20, 20), expand=True), (x - 6, y - 6))
    gl, g = blank(110, 140)
    g.rounded_rectangle((12, 10, 98, 124), radius=40, fill=(200, 230, 230, 40), outline=(220, 236, 236, 220), width=3)
    g.ellipse((46, 2, 64, 16), fill=(200, 230, 230, 120), outline=(220, 236, 236, 220), width=2)
    g.arc((22, 20, 52, 80), 200, 260, fill=(255, 255, 255, 180), width=4)
    im.alpha_composite(gl); save(im, 'belljar')
belljar()
sticker('moth.svg', 40).save(os.path.join(OUT, 'moth.png'))

def phreno():
    im, d = blank(100, 130)
    d.rectangle((24, 112, 76, 128), fill=(60, 40, 30, 255))
    d.polygon([(34, 112), (66, 112), (62, 96), (38, 96)], fill=(236, 232, 222, 255), outline=(120, 110, 100, 255))
    d.ellipse((14, 8, 86, 100), fill=(240, 236, 226, 255), outline=(120, 110, 100, 255), width=2)
    d.polygon([(14, 58), (6, 70), (16, 72)], fill=(240, 236, 226, 255))                       # nose (facing left)
    for k in range(5): d.arc((14 + k * 4, 8 + k * 9, 86 - k * 2, 100 - k * 4), 200, 340, fill=(60, 60, 70, 255), width=1)
    d.line((50, 10, 50, 60), fill=(60, 60, 70, 255), width=1); d.line((24, 40, 84, 40), fill=(60, 60, 70, 255), width=1)
    for x, y, t in ((36, 28, '1'), (62, 24, '2'), (70, 52, '3'), (40, 54, '4')): d.text((x, y), t, font=F('fell.ttf', 11), fill=(60, 60, 70, 255), anchor='mm')
    d.ellipse((24, 48, 30, 54), fill=(60, 60, 70, 255))
    save(im, 'phreno')
phreno()
sticker('skull.png', 70).save(os.path.join(OUT, 'skull.png'))

# ---------------- wall things ----------------
def silhouette(who):
    im, d = blank(76, 96)
    d.ellipse((2, 2, 74, 94), fill=(196, 156, 70, 255)); d.ellipse((8, 8, 68, 88), fill=(240, 232, 212, 255))
    k = (20, 16, 14, 255)
    if who == 'p':   # Petunia: big feathered hat, profile facing right
        d.ellipse((24, 36, 52, 70), fill=k); d.polygon([(50, 50), (58, 56), (50, 60)], fill=k)
        d.rectangle((32, 66, 46, 78), fill=k); d.pieslice((14, 70, 62, 110), 180, 360, fill=k)
        d.ellipse((10, 26, 64, 42), fill=k); d.ellipse((22, 16, 52, 36), fill=k); d.line((22, 22, 8, 8), fill=k, width=4)
    else:            # Atticus: top hat, profile facing left
        d.ellipse((24, 38, 52, 70), fill=k); d.polygon([(26, 52), (18, 58), (26, 62)], fill=k)
        d.rectangle((30, 66, 44, 78), fill=k); d.pieslice((14, 70, 62, 110), 180, 360, fill=k)
        d.rectangle((24, 12, 52, 38), fill=k); d.rectangle((16, 34, 60, 40), fill=k)
    save(im, 'sil-' + who)
silhouette('p'); silhouette('a')

def wreath():
    im, d = blank(90, 100)
    d.rectangle((2, 2, 88, 98), fill=(30, 22, 18, 255), outline=(196, 156, 70, 255), width=4)
    for a in range(0, 360, 20):
        x = 45 + math.cos(math.radians(a)) * 24; y = 50 + math.sin(math.radians(a)) * 24
        d.ellipse((x - 9, y - 6, x + 9, y + 6), outline=(120, 80, 50, 255), width=2)
    d.ellipse((38, 70, 52, 84), fill=(30, 30, 34, 255), outline=(196, 156, 70, 255))
    save(im, 'wreath')
wreath()
d0 = Image.new('RGBA', (66, 24), (0, 0, 0, 0)); dd = ImageDraw.Draw(d0)
dd.rectangle((0, 0, 65, 23), fill=(196, 160, 80, 255), outline=(90, 60, 20, 255), width=2); dd.text((33, 12), 'No. 1', font=F('fell-i.ttf', 16), fill=(50, 30, 10, 255), anchor='mm')
save(d0, 'plate')

# ---------------- outside the window ----------------
def branch():
    im, d = blank(300, 160); br = (34, 26, 26, 255)
    d.line((300, 50, 170, 100), fill=br, width=12); d.line((200, 88, 130, 50), fill=br, width=6); d.line((170, 100, 60, 116), fill=br, width=7)
    d.line((90, 112, 40, 86), fill=br, width=4); d.line((130, 50, 100, 30), fill=br, width=3); d.line((60, 116, 20, 126), fill=br, width=3)
    save(im, 'branch')
branch()
rv = sticker('raven.svg', 110); rv = rv.crop((0, 0, rv.width, int(rv.height * .9))); save(rv, 'raven')
im, d = blank(370, 50); d.polygon([(0, 50), (370, 50), (360, 8), (8, 14)], fill=(226, 232, 240, 255)); save(im, 'snowledge')
for n in ('spider.svg', 'skull-ornament.svg'):
    pass
sticker('spider.svg', 50).save(os.path.join(OUT, 'spider.png'))
sticker('candle.svg', 10)  # warm-up no-op

# ---------------- seasonal ----------------
for n, w in (('xmas-tree.svg', 110), ('present.svg', 56), ('present-green.svg', 50), ('pumpkin.svg', 90)):
    p = os.path.join(ROOT, 'assets', 'icons', n)
    if os.path.exists(p):
        tmp = '/tmp/_ic.png'; subprocess.run(['rsvg-convert', '-z', '4', p, '-o', tmp], check=True)
        im = Image.open(tmp).convert('RGBA'); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); save(im, n.replace('.svg', ''))
im, d = blank(400, 60)   # a garland for the window pelmet in December
pts = [(x, 18 + math.sin(x / 400 * math.pi * 3) * 14) for x in range(0, 401, 8)]
d.line(pts, fill=(40, 100, 50, 255), width=14)
for x in range(20, 400, 50): y = 18 + math.sin(x / 400 * math.pi * 3) * 14; d.ellipse((x - 7, y + 4, x + 7, y + 18), fill=(200, 30, 40, 255))
save(im, 'garland')
print('scene art written to', OUT, len(os.listdir(OUT)), 'files')

# ---------------- Vesalius, Petunia's cat ----------------
CAT = (24, 22, 26, 255); CAT_HI = (52, 48, 56, 255)
def cat_sit():
    """sitting, seen from behind, watching the window; tail drawn separately so it can swish"""
    im, d = blank(120, 150)
    d.ellipse((14, 56, 106, 148), fill=CAT)                     # body
    d.ellipse((30, 14, 90, 70), fill=CAT)                       # head
    d.polygon([(32, 34), (36, 2), (54, 22)], fill=CAT); d.polygon([(88, 34), (84, 2), (66, 22)], fill=CAT)   # ears
    d.polygon([(38, 28), (40, 10), (50, 22)], fill=(70, 50, 56, 255)); d.polygon([(82, 28), (80, 10), (70, 22)], fill=(70, 50, 56, 255))
    d.arc((22, 64, 98, 140), 200, 250, fill=CAT_HI, width=4)
    save(im, 'cat-sit')
    t, td = blank(80, 60)
    td.line((6, 52, 30, 50, 52, 40, 64, 22, 60, 8), fill=CAT, width=12, joint='curve')
    save(t, 'cat-tail')
def cat_curl():
    im, d = blank(150, 90)
    d.ellipse((6, 20, 144, 88), fill=CAT)                       # curled body
    d.ellipse((90, 18, 140, 62), fill=CAT)                      # head tucked
    d.polygon([(96, 30), (98, 4), (114, 20)], fill=CAT); d.polygon([(132, 30), (134, 6), (120, 20)], fill=CAT)
    d.arc((100, 34, 116, 46), 20, 160, fill=(90, 90, 96, 255), width=3); d.arc((118, 34, 134, 46), 20, 160, fill=(90, 90, 96, 255), width=3)   # closed eyes
    d.arc((10, 40, 120, 92), 150, 330, fill=CAT_HI, width=5)    # tail wrapped round
    d.ellipse((40, 30, 90, 50), fill=CAT_HI)
    save(im, 'cat-curl')
cat_sit(); cat_curl()
print('cat drawn')

# ---------------- v2 air plants (Marie, 8 Dec): dark green, thick aloe-like leaves, in small hanging pots ----------------
def leafy(w, seed):
    """a tuft of thick, tapering dark-green leaves, some curling like tentacles"""
    im, d = blank(w, w)
    rnd = random.Random(seed); cx, cy = w / 2, w * .78
    leaves = []
    for k in range(9):
        a = math.radians(-160 + k * 17.5 + rnd.uniform(-6, 6)); L = w * rnd.uniform(.38, .5)
        curl = rnd.choice((-1, 1)) * rnd.uniform(.3, 1.3); leaves.append((a, L, curl))
    leaves.sort(key=lambda l: abs(l[0] + math.pi / 2), reverse=True)   # back leaves first
    for a, L, curl in leaves:
        steps = 16; left, right = [], []
        for i in range(steps + 1):
            u = i / steps; ang = a + curl * u * u * 1.5
            x = cx + math.cos(ang) * L * u; y = cy + math.sin(ang) * L * u * .95
            half = w * .055 * (1 - u) ** 0.8 + 1
            nx, ny = -math.sin(ang), math.cos(ang)
            left.append((x + nx * half, y + ny * half)); right.append((x - nx * half, y - ny * half))
        d.polygon(left + right[::-1], fill=(34, 74, 46, 255), outline=(18, 44, 26, 255))
        d.line(left[2:-3], fill=(70, 120, 78, 255), width=2)      # pale edge
    save(im, 'aloe-' + str(seed)) if False else None
    return im
def hangpot(name, seed, w=120):
    h = int(w * 1.35); im, d = blank(w, h)
    cx = w / 2; top = 4; py = h * .64                                   # pot rim height
    # three strings from the hook down to the pot
    for x in (cx - w * .3, cx, cx + w * .3): d.line((cx, top, x, py + 4), fill=(200, 184, 150, 255), width=2)
    d.ellipse((cx - 5, 0, cx + 5, 10), outline=(170, 140, 80, 255), width=2)
    plant = leafy(int(w * .95), seed)
    im.alpha_composite(plant, (int(cx - plant.width / 2), int(py - plant.height * .8)))
    d = ImageDraw.Draw(im)
    d.polygon([(cx - w * .32, py), (cx + w * .32, py), (cx + w * .24, h - 4), (cx - w * .24, h - 4)], fill=(150, 78, 50, 255), outline=(70, 34, 20, 255))
    d.rectangle((cx - w * .35, py - 6, cx + w * .35, py + 6), fill=(170, 92, 60, 255), outline=(70, 34, 20, 255), width=2)
    for x in (cx - w * .3, cx, cx + w * .3): d.line((x, py + 4, x, h - 8), fill=(200, 184, 150, 200), width=2)   # strings cradle the pot
    save(im, name)
hangpot('hangpot-a', 3); hangpot('hangpot-b', 8)
# the free-standing plants (shell, shelf) get the same dark green leaves
for nm, w, seed in (('airplant', 160, 11), ('airplant-s', 128, 12)):
    save(leafy(w, seed), nm)
print('hanging pots drawn')

# ---------------- v2 hairwork (Marie, 8 Dec): make it unmistakably HAIR, with a plaque saying so ----------------
def hairwork():
    w, h = 120, 170; im, d = blank(w, h)
    d.rectangle((0, 0, w - 1, h - 1), fill=(196, 156, 70, 255)); d.rectangle((6, 6, w - 7, h - 7), fill=(150, 110, 44, 255))
    d.rectangle((12, 12, w - 13, h - 40), fill=(22, 18, 20, 255))                         # deep black shadow box
    rnd = random.Random(21)
    cols = [(122, 72, 40), (150, 96, 54), (196, 150, 90), (80, 50, 34), (170, 70, 40)]   # browns, blond, auburn
    cx, cy = w / 2, (12 + h - 40) / 2
    # flowers made of looped strands of hair around the wreath
    for k in range(9):
        a = k / 9 * math.tau; fx, fy = cx + math.cos(a) * 30, cy + math.sin(a) * 30
        col = cols[k % len(cols)]
        for p in range(5):                                                               # five petals, each a loop of fine strands
            pa = a + p / 5 * math.tau
            for s in range(5):
                pts = []
                for i in range(21):
                    t = i / 20 * math.pi
                    r = 8 * math.sin(t) + s * 0.4
                    pts.append((fx + math.cos(pa) * r * 1.4 + math.cos(pa + math.pi / 2) * math.sin(t * 2) * (2 + s * .3),
                                fy + math.sin(pa) * r * 1.4 + math.sin(pa + math.pi / 2) * math.sin(t * 2) * (2 + s * .3)))
                d.line(pts, fill=tuple(min(255, c + s * 8) for c in col) + (255,), width=1)
    # a braided ring of hair in the middle
    for i in range(40):
        a = i / 40 * math.tau
        x, y = cx + math.cos(a) * 14, cy + math.sin(a) * 14
        d.ellipse((x - 3, y - 2, x + 3, y + 2), outline=(160, 100, 60, 255), width=1)
    # loose wavy strands trailing down
    for s in range(7):
        pts = [(cx - 10 + s * 3 + math.sin(i / 3 + s) * 3, cy + 40 + i * 1.6) for i in range(12)]
        d.line(pts, fill=cols[s % 5] + (255,), width=1)
    # engraved plaque
    d.rectangle((14, h - 34, w - 15, h - 12), fill=(214, 182, 110, 255), outline=(90, 60, 20, 255), width=1)
    d.text((w / 2, h - 28), 'IN MEMORIAM', font=F('fellsc.ttf', 11), fill=(50, 30, 10, 255), anchor='mm')
    d.text((w / 2, h - 18), 'wrought in their hair', font=F('fell-i.ttf', 10), fill=(50, 30, 10, 255), anchor='mm')
    save(im, 'wreath')
hairwork()
print('hairwork redrawn')

# ---------------- Petunia's desk chair, seen from behind, pushed in at the kneehole (9 Dec) ----------------
def chair():
    S = 3
    w, h = 180 * S, 230 * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    WD, WM, WL = (34, 20, 12, 255), (70, 42, 24, 255), (110, 72, 42, 255)
    VEL, VEL_D = (104, 22, 34, 255), (66, 12, 22, 255)
    def P(*pts): return [(x * S, y * S) for (x, y) in pts]
    # back legs (front legs hidden in the dark of the kneehole, a hint only)
    for x in (32, 140):
        d.rectangle(P((x, 150), (x + 9, 228)), fill=WM, outline=WD, width=S)
        d.line(P((x + 2, 154), (x + 2, 224)), fill=WL, width=S)
    for x in (52, 120):
        d.rectangle(P((x, 160), (x + 7, 228)), fill=(40, 26, 16, 255))
    d.rectangle(P((38, 196), (146, 201)), fill=WM, outline=WD, width=S)                # stretcher
    # seat back rail with a velvet seat edge peeking over it
    d.rounded_rectangle(P((20, 138), (160, 152)), 3 * S, fill=VEL_D)
    d.rectangle(P((24, 146), (156, 162)), fill=WM, outline=WD, width=S)
    for x in range(30, 154, 10): d.ellipse(P((x, 141), (x + 3, 144)), fill=(200, 160, 80, 255))    # brass nails
    # uprights and the balloon back
    for x in (34, 138):
        d.rectangle(P((x, 70), (x + 9, 150)), fill=WM, outline=WD, width=S)
    d.ellipse(P((22, 6), (158, 104)), fill=WM, outline=WD, width=2 * S)
    d.ellipse(P((32, 16), (148, 94)), fill=VEL, outline=VEL_D, width=2 * S)            # back of the upholstered pad
    d.ellipse(P((46, 26), (110, 60)), fill=(124, 34, 46, 255))                         # worn sheen
    d.arc(P((22, 6), (158, 104)), 200, 330, fill=WL, width=S)
    # carved crest on top
    d.polygon(P((78, 2), (90, -4), (102, 2), (96, 10), (84, 10)), fill=WM, outline=WD)
    d.ellipse(P((86, 0), (94, 8)), fill=WL)
    im = im.resize((w * 2 // S, h * 2 // S), Image.LANCZOS)    # 2x design px
    save(im, 'chair')
chair()
