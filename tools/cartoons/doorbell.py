# Atticus tries modern things, No. 4: the doorbell camera (detailed style, 15 Dec)
import sys, math
from hd import *

DUR = 20.5
GS = 1.6

def make_stoop():
    s, c = surf()
    # night sky between the houses
    lin(c, 0, 0, 0, 700, [(0, (20, 24, 34)), (1, (40, 44, 54))]); c.rectangle(0, 0, W, H); c.fill()
    # brick facade
    rgb(c, 92, 50, 40); c.rectangle(0, 0, W, 1500); c.fill()
    r = random.Random(2)
    for row in range(0, 1500, 38):
        off = 0 if (row // 38) % 2 else 60
        for x in range(-off, W, 120):
            v = r.randint(-14, 14)
            rgb(c, 110 + v, 58 + v // 2, 46 + v // 3); c.rectangle(x + 3, row + 3, 114, 32); c.fill()
    # door surround and the door, No. 13
    lin(c, 280, 0, 800, 0, [(0, (200, 196, 186)), (1, (150, 146, 138))]); c.rectangle(270, 220, 540, 1260); c.fill()
    lin(c, 330, 0, 750, 0, [(0, (28, 26, 30)), (.5, (52, 48, 54)), (1, (28, 26, 30))]); c.rectangle(330, 300, 420, 1180); c.fill()
    for (x0, y0, ww, hh) in [(360, 340, 160, 380), (560, 340, 160, 380), (360, 760, 160, 380), (560, 760, 160, 380)]:
        rgb(c, 16, 14, 18); c.set_line_width(6); c.rectangle(x0, y0, ww, hh); c.stroke()
    rgb(c, 200, 170, 90); c.arc(700, 760, 16, 0, 2 * math.pi); c.fill()
    c.select_font_face('Georgia', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(72)
    rgb(c, 210, 180, 100); c.move_to(498, 280); c.show_text('13')
    # fanlight
    rgb(c, 60, 56, 48); c.arc(540, 300, 210, math.pi, 2 * math.pi); c.fill()
    rgb(c, 230, 200, 120, .55); c.arc(540, 300, 190, math.pi, 2 * math.pi); c.fill()
    rgb(c, 60, 56, 48); c.set_line_width(5)
    for k in range(1, 8): a = math.pi + k * math.pi / 8; c.move_to(540, 300); c.line_to(540 + math.cos(a) * 190, 300 + math.sin(a) * 190); c.stroke()
    # gas lamp at the left
    rgb(c, 30, 30, 34); c.rectangle(120, 520, 14, 980); c.fill()
    rad(c, 127, 470, 0, 160, [(0, (255, 220, 150, .6)), (1, (255, 220, 150, 0))]); c.arc(127, 470, 160, 0, 2 * math.pi); c.fill()
    rgb(c, 30, 30, 34); c.move_to(80, 400); c.line_to(174, 400); c.line_to(160, 520); c.line_to(94, 520); c.close_path(); c.stroke()
    rgb(c, 255, 230, 170, .85); c.rectangle(98, 410, 58, 100); c.fill()
    # steps with snow
    for k, y in enumerate((1480, 1580, 1680, 1780)):
        lin(c, 0, y, 0, y + 100, [(0, (170, 166, 160)), (1, (120, 116, 110))]); c.rectangle(160 - k * 60, y, 760 + k * 120, 100); c.fill()
        rgb(c, 240, 244, 248); c.move_to(160 - k * 60, y + 4)
        for x in range(0, 760 + k * 120, 40): c.line_to(160 - k * 60 + x, y + r.uniform(-8, 6))
        c.line_to(160 - k * 60 + 760 + k * 120, y + 18); c.line_to(160 - k * 60, y + 18); c.close_path(); c.fill()
    rgb(c, 200, 204, 210); c.rectangle(0, 1880, W, 40); c.fill()
    return to_pil(s)
STOOP = make_stoop()

# fisheye remap, made once
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
rr = np.sqrt(nx ** 2 + ny ** 2); k = 1 + .10 * rr ** 2
MX = (nx / k * (W / 2) + W / 2).astype(np.float32); MY = (ny / k * (W / 2) + H / 2).astype(np.float32)
LENS = np.clip(1.25 - .55 * rr, 0, 1)[..., None].astype(np.float32)
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(40, 90)) for i in range(70)]

def nightvision(img, t, i):
    a = np.asarray(img.convert('RGB'), np.float32)
    a = cv2.remap(a, MX, MY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = a.mean(2, keepdims=True) * 1.15 + 10
    out = np.concatenate([g * .78, g * .98, g * .86], 2) * LENS
    out += GRAINS[i % 4] * 2.2
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')

def hud(f, t):
    d = ImageDraw.Draw(f)
    d.rectangle([0, 0, W, 210], fill=(0, 0, 0, 150))
    d.text((W / 2, 130), 'Front Door', font=F(FELL, 54), fill=(255, 255, 255), anchor='mm')
    blink = int(t * 2) % 2 == 0
    d.ellipse([60, 300, 84, 324], fill=(230, 40, 40) if blink else (120, 20, 20))
    d.text((100, 312), 'LIVE', font=F(FELLSC, 44), fill=(255, 255, 255), anchor='lm')
    secs = 2 * 60 + int(t)
    d.text((W - 60, 312), '3:%02d:%02d AM' % (secs // 60 % 60 + 0, secs % 60), font=F(FELL, 40), fill=(255, 255, 255), anchor='rm')

def att(t):
    bob = math.sin(t * 2.3) * 10
    # floats up the steps toward the camera, gets very close, then drifts into the wall
    if t < 4.5:
        k = ease((t - .8) / 3.4); return 'ghost-atticus-curious', lerp(540, 560, k), lerp(1560, 1780, k) + bob, lerp(.85, 1.55, k), 1.0
    if t < 11.6:
        name = 'ghost-atticus-curious'
        if t >= 6.6: name = 'ghost-atticus-surprised'
        if t >= 8.6: name = 'ghost-atticus-cross'
        if t >= 9.6: name = 'ghost-atticus-normal'
        return name, 560, 1780 + bob, 1.55, 1.0
    if t < 13.4:
        k = ease((t - 11.6) / 1.8); return 'ghost-atticus-normal', lerp(560, 1140, k), lerp(1780, 1500, k) + bob, lerp(1.55, 1.1, k), 1 - k * .7
    if t < 15.6: return None
    k = ease((t - 15.6) / .8)   # pokes his head back in through the wall, winking
    return 'ghost-atticus-wink', lerp(1280, 1000, k), 1300 + bob, 1.2, 1.0

BANNERS = [(2.0, 7.0, 'Front Door', 'Motion detected'), (13.6, 15.4, 'Front Door', 'No one is there')]
BUBS = [(4.8, 6.4, 'A', 'Hello? Little eye?'),
        (6.6, 8.4, 'S', 'Atticus. It is three\nin the morning.'),
        (8.6, 9.6, 'A', 'I live here.'),
        (9.8, 11.6, 'S', 'You haunt here. Use the wall\nlike a normal person.'),
        (16.4, 18.0, 'A', 'Goodnight, little eye.')]
END_T = 18.4

def frame(t, i=None):
    i = int(t * FPS) if i is None else i
    sc = STOOP.copy(); d = ImageDraw.Draw(sc)
    for (x, y, sp) in SNOW:
        yy2 = (y + t * sp) % H; xx2 = x + math.sin(t + y) * 10
        d.ellipse([xx2 - 4, yy2 - 4, xx2 + 4, yy2 + 4], fill=(255, 255, 255, 200))
    a = att(t)
    if a:
        name, x, b, sc_, al = a
        put(sc, ghost(name, sc_ * 1.0), x, b, rot=math.sin(t * 1.3) * 2, alpha=al)
    f = nightvision(sc, t, i)
    hud(f, t)
    for s, e, ti, sub in BANNERS:
        if s <= t < e:
            k = min(ease((t - s) / .3), ease((e - t) / .3))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            y = 380 - (1 - k) * 60
            dd.rounded_rectangle([40, y, W - 40, y + 150], 34, fill=(236, 236, 240, int(235 * k)))
            dd.rounded_rectangle([70, y + 34, 150, y + 114], 18, fill=(60, 60, 70, int(255 * k)))
            dd.text((175, y + 52), ti, font=F(FELL, 44), fill=(20, 20, 24, int(255 * k)), anchor='lm')
            dd.text((175, y + 104), sub, font=F(FELLI, 40), fill=(60, 60, 70, int(255 * k)), anchor='lm')
            f.alpha_composite(lay)
    for s, e, who, txt in BUBS:
        if s <= t < e:
            al = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            if who == 'S':   # Petunia through the doorbell's little speaker
                bubble(f, txt, 540, 560, 540, 760, al, 'P', size=52)
                if al > .5:
                    dd = ImageDraw.Draw(f); dd.rounded_rectangle([340, 500, 740, 560], 28, fill=(0, 0, 0, 170))
                    dd.text((540, 530), 'Petunia, on the speaker', font=F(FELLI, 34), fill=(255, 255, 255), anchor='mm')
            else:
                if t >= 15: bubble(f, txt, 960, 1000, 640, 760, al, 'A', size=56)
                else: bubble(f, txt, 540, 1000, 540, 760, al, 'A', size=56)
    plaque(f, ease((t - .1) / 0.6) * (1 - ease((t - 1.9) / 0.4)), 'Atticus tries modern things', 'No. 4: the doorbell camera')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Atticus tries', FELLSC, 80, (236, 214, 170), 100), ('modern things', FELLSC, 80, (236, 214, 170), 110),
                                             ('No. 4: the doorbell camera', FELLI, 54, (205, 180, 140), 80)])
    return f

def render_db(name):
    silent = OUT + 'db-silent.mp4'; wav = OUT + 'db.wav'; final = OUT + name + '.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-tune', 'grain', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(np.asarray(frame(i / FPS, i).convert('RGB')).tobytes())
    p.stdin.close(); p.wait()
    mix(EVENTS, DUR, wav)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', final], check=True)
    os.remove(silent); os.remove(wav); return final

def speaker_click(): return noise(.05, 3000, rel=.04, seed=8)
EVENTS = [(2.0, chime(), .5), (6.5, speaker_click(), .5), (9.7, speaker_click(), .5), (13.6, blip(), .4), (11.7, whoosh(), .35), (15.6, whoosh(), .25), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for tt in [float(x) for x in sys.argv[2:]]: frame(tt).convert('RGB').resize((540, 960)).save(f'{OUT}db-{tt:04.1f}.jpg', quality=82)
        sys.exit()
    print(render_db('Atticus tries modern things No4 - the doorbell camera (detailed)'))
