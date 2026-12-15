# Atticus tries modern things, No. 3: the vape (detailed style, 15 Dec). A plain cartoon stick (Marie: "This is a cartoon").
import sys, math
from hd import *

DUR = 22.0
ROOM = make_room(seed=9)
MOTES = make_motes(seed=7)
GS = 1.45

def cloud_of(name):
    g = Image.open(G + name + '.png').convert('RGBA'); g = g.resize((int(g.width * GS), int(g.height * GS)), Image.LANCZOS)
    base = g.getchannel('A').point(lambda v: 255 if v > 40 else 0)
    # billowy edge: little round puffs along the outline
    m = base.copy(); d = ImageDraw.Draw(m); A = np.array(base); r = random.Random(5)
    ys, xs = np.nonzero(A)
    low = [k for k in range(len(ys)) if ys[k] > g.height * .42]
    for _ in range(60):
        i = r.choice(low); rr = r.uniform(12, 30); d.ellipse([xs[i] - rr, ys[i] - rr, xs[i] + rr, ys[i] + rr], fill=255)
    a = m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(min(255, v * 1.1) * .84))
    rng = np.random.default_rng(3)
    tex = cv2.resize((rng.normal(0, 1, (g.height // 60 + 2, g.width // 60 + 2)) * 14 + 232).clip(0, 255).astype(np.uint8), g.size, interpolation=cv2.INTER_CUBIC)
    tex = Image.fromarray(tex)
    return Image.merge('RGBA', (tex, tex, tex.point(lambda v: min(255, v + 8)), a))
CLOUD = cloud_of('ghost-atticus-normal'); CLOUD_TIP = cloud_of('ghost-atticus-tip')

def stick(f, x, y, glow=0.0, rot=-30):
    s, c = surf(60, 160)
    lin(c, 0, 0, 60, 0, [(0, (40, 40, 46)), (.5, (110, 110, 124)), (1, (40, 40, 46))]); c.rectangle(22, 10, 16, 140); c.fill()
    rgb(c, 230, 120, 60); c.rectangle(22, 10, 16, 18); c.fill()
    if glow > 0:
        rad(c, 30, 148, 0, 20, [(0, (140, 220, 255, glow)), (1, (140, 220, 255, 0))]); c.arc(30, 148, 20, 0, 2 * math.pi); c.fill()
    rgb(c, 120, 200, 255, .5 + .5 * glow); c.arc(30, 140, 4, 0, 2 * math.pi); c.fill()
    im = to_pil(s).rotate(rot, resample=Image.BICUBIC, expand=True)
    f.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def puffs(f, x, y, k):
    """a billow of fog growing from the stick"""
    if k <= 0: return
    lay = Image.new('RGBA', (W // 2, H // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = random.Random(4)
    for i in range(14):
        a = r.uniform(0, 2 * math.pi); dist = r.uniform(0, 1) * 170 * k
        px, py = (x + math.cos(a) * dist) / 2, (y + math.sin(a) * dist * .8 - 80 * k) / 2
        rr = (30 + r.uniform(0, 50)) * k / 2 + 6
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(236, 236, 240, int(150 * min(1, k * 1.5))))
    lay = lay.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    f.alpha_composite(lay)

AX0 = 290
def att(t):
    bob = math.sin(t * 2.3) * 10
    name = 'ghost-atticus-curious'; x = AX0; b = VY - 10 + bob; rot = math.sin(t * 1.4) * 2; sq = 0
    if t >= 6.0: name = 'ghost-atticus-normal'
    if t >= 9.0: name = 'ghost-atticus-surprised'
    if 10.4 <= t < 11.0: name = 'ghost-atticus-sleepy'           # the puff
    if t >= 11.0:                                                 # coughing, drifting off to the right
        name = 'ghost-atticus-cross'; k = ease((t - 11.0) / 1.8)
        x = lerp(AX0, 1010, k); rot = math.sin(t * 30) * 6 * (1 - k) + math.sin(t * 1.4) * 2; sq = math.sin(t * 25) * .03 * (1 - k)
    if t >= 15.0: name = 'ghost-atticus-normal'
    if t >= 18.8: name = 'ghost-atticus-surprised'
    return name, x, b, rot, sq
def pet(t):
    bob = math.sin(t * 2 + 1) * 10
    name = 'ghost-petunia-happy'
    if t >= 7.6: name = 'ghost-petunia-wink'
    if t >= 9.0: name = 'ghost-petunia-curious'
    if t >= 13.0: name = 'ghost-petunia-happy'
    if t >= 15.2: name = 'ghost-petunia-surprised'
    if t >= 16.8: name = 'ghost-petunia-curious'
    if t >= 18.8: name = 'ghost-petunia-surprised'
    return name, 730, VY - 110 + bob, math.sin(t * 1.3) * 2

BUBS = [(1.0, 3.2, 'A', 'Petunia. Someone left\na little flute.'),
        (3.4, 5.8, 'P', 'A guest dropped it. You\nbreathe in and blow out fog.'),
        (6.0, 7.4, 'A', 'Is it laudanum?'),
        (7.6, 8.8, 'P', "It's mango."),
        (9.0, 10.2, 'A', '...Mango?'),
        (13.0, 15.0, 'P', 'You look very well\ntonight, Atticus.'),
        (15.2, 16.6, 'A', "I'm over here."),
        (16.8, 18.6, 'P', '...Then who is that?')]
END_T = 19.9

def frame(t):
    f = ROOM.copy(); light(f, t, MOTES)
    an, ax, ab, ar, sq = att(t); pn, px, pb, pr = pet(t)
    # the cloud Atticus, where he stood
    ck = ease((t - 11.6) / 1.4)
    if ck > 0:
        cl = CLOUD_TIP if t >= 19.0 else CLOUD
        cl = cl.copy(); cl.putalpha(cl.getchannel('A').point(lambda v: int(v * ck)))
        put(f, cl, AX0, VY - 10 + math.sin(t * 1.7) * 14, rot=math.sin(t * .9) * 3)
    # Atticus drifts behind Petunia at the right edge
    if t >= 12.0: put(f, ghost(an, GS), ax, ab, rot=ar, squash=sq, floor_y=VY + 20)
    put(f, ghost(pn, GS), px, pb, rot=pr, flip=True, floor_y=VY + 20)
    if t < 12.0: put(f, ghost(an, GS), ax, ab, rot=ar, squash=sq, floor_y=VY + 20)
    if t < 11.2:
        hold = t >= 10.0
        stick(f, ax + (40 if hold else 110), ab - (300 if hold else 230), glow=1.0 if 10.4 <= t < 11.0 else 0.0, rot=-70 if hold else -30)
    puffs(f, AX0 + 30, VY - 360, ease((t - 10.8) / .8) * (1 - ease((t - 12.4) / .8)))
    for s, e, who, txt in BUBS:
        if s <= t < e:
            a = min(ease((t - s) / 0.2), ease((e - t) / 0.2))
            if who == 'A':
                if t >= 12: bubble(f, txt, ax - 60, ab - 600, ax - 160, ab - 790, a, 'A')
                else: bubble(f, txt, ax + 50, ab - 600, ax + 80, ab - 780, a, 'A')
            else: bubble(f, txt, px - 60, pb - 650, px - 60, pb - 830, a, 'P')
    plaque(f, ease(t / 0.6) * (1 - ease((t - 2.4) / 0.5)), 'Atticus tries modern things', 'No. 3: the vape')
    if t >= END_T:
        endcard(f, ease((t - END_T) / 0.6), [('Atticus tries', FELLSC, 80, (236, 214, 170), 100), ('modern things', FELLSC, 80, (236, 214, 170), 110),
                                             ('No. 3: the vape', FELLI, 54, (205, 180, 140), 80)])
    return f

def cough(seed): return noise(.18, 1200, att=.01, rel=.12, seed=seed)
EVENTS = [(10.4, noise(.6, 800, att=.2, rel=.3, seed=6), .35), (11.0, cough(1), .7), (11.35, cough(2), .6), (11.7, cough(3), .5),
          (11.2, whoosh(), .4), (12.2, whoosh(), .3), (19.0, sine(520, .3, rel=.25), .35), (END_T, chime(), .4)]

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': stills('vape', frame, [float(x) for x in sys.argv[2:]]); sys.exit()
    print(render('Atticus tries modern things No3 - the vape (detailed)', frame, DUR, EVENTS))
