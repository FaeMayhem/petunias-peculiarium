"""Atticus's tunnels, rebuilt in 3D (16 Dec 2026). Damp stone under the cellar, opening from 3 January.

Ahead: the furnace (he keeps it), the tunnel running on into the dark (the dark walk; at its far end the brick culvert under the
street where the Lodger Below lives), and the bricked-up arch marked VAULT. Right: his long bench with leather straps, retorts and
an alembic over a spirit lamp, bottles, the sealed letter to P., a candle, tools on a rail. Behind: the steps up to the laboratory,
his father's cane, THE ANIMUS chalked on the brick with his tally, the notes he pins up in case he forgets (from the earlier art).
Left: a narrow cot, his trunk marked A. N., the coat rack (the long black coat, cloth-simulated, the top hat with its red band, a
red muffler), water dripping from the ceiling.

Run:  python3 tools/room3d_tunnels.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py tunnels
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import house_props2 as HP                  # 23 Dec 2026: the last primitive props remade (Marie: scan the house for anything that escaped)
QUICK = '--quick' in sys.argv

ROOM = 'tunnels'
W, D, Hh = 5.0, 5.0, 2.9
EYE = (0, 0, 1.55)
ART = os.path.join(HERE, 'room3d-art')

def rubble_png(name='rubble', px=1024, seed=21):
    """coursed rubble: rough stones of uneven length in low courses, in dark lime mortar, damp at the foot"""
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (46, 42, 36)); d = ImageDraw.Draw(im); y = 0
    while y < px:
        h = rnd.randint(46, 84); x = -rnd.randint(0, 60)
        while x < px:
            w = rnd.randint(70, 170); g = rnd.randint(70, 112); c = (g + rnd.randint(0, 10), g, g - rnd.randint(4, 14))
            pts = [(x + rnd.randint(3, 10), y + rnd.randint(3, 9)), (x + w - rnd.randint(3, 10), y + rnd.randint(3, 9)), (x + w - rnd.randint(2, 8), y + h // 2),
                   (x + w - rnd.randint(3, 10), y + h - rnd.randint(3, 9)), (x + rnd.randint(3, 10), y + h - rnd.randint(3, 9)), (x + rnd.randint(1, 6), y + h // 2)]
            d.polygon([(a % px if False else a, b) for (a, b) in pts], fill=c); x += w
        y += h
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    p = os.path.join(TEX, name + '.png'); im.save(p); return p

def build():
    s = reset(); T = gen_textures()
    stone = img_wall_mat(rubble_png(), .55, rough=.7, coat=.25)
    wet = img_floor_mat(flag_png('tfloor', seed=13), .55, rough=.3, coat=.6)
    brickc = img_floor_mat(brick_png('tbrickc', wash=False, seed=17), .55, rough=.85, coat=0)
    brick = img_wall_mat(brick_png('tbrick', wash=False, seed=14), .55, rough=.85)
    wood = mat('wood', (.2, .12, .07), rough=.6, tex=T['woodv'], scale=.9, amt=.45)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    glass = mat('glass', (.9, .97, 1), rough=.02, transmission=1)
    wax = mat('wax', (.88, .84, .72), rough=.5); flame = mat('flame', (1, .7, .3), emit=((1, .6, .2), 30))
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2
    box((W, D, .1), (0, 0, -.05), wet, 0)
    for (sx, sy, al) in ((0, FY, 'x'), (0, BY, 'x'), (RX, 0, 'y'), (LX, 0, 'y')):
        if al == 'x':                                                                         # front: the tunnel mouth; back: the stairwell up
            g = .65 if sy > 0 else .6; o = .05 if sy > 0 else -.05
            for (x0, x1) in ((-W / 2, -g), (g, W / 2)): box((x1 - x0, .1, Hh), ((x0 + x1) / 2, sy + o, Hh / 2), stone, 0)
            if sy > 0: box((2 * g, .1, Hh - 2.1), (0, sy + o, 2.1 + (Hh - 2.1) / 2), stone, 0)
        else:
            box((W, .1, Hh) if al == 'x' else (.1, D, Hh), (0, sy + (.05 if sy > 0 else -.05), Hh / 2) if al == 'x' else (sx + (.05 if sx > 0 else -.05), 0, Hh / 2), stone, 0)
    # the vaulted ceiling: brick ribs
    for k in range(6): box((W, .25, .2), (0, -2.2 + k * .88, Hh - .1), wood, .03)
    box((W, D, .1), (0, 0, Hh + .05), brickc, 0)
    box((W, .3, .12), (0, FY - .15, .05), mat('slime', (.06, .1, .05), rough=.3, coat=.8), .02)
    # ---------------------------------------------------------------- ahead: the furnace, the tunnel mouth, the bricked arch
    fu = [box((1.0, .8, 1.8), (-1.6, FY - .45, .9), img_wall_mat(brick_png('fbrick', wash=False, seed=15), 1.0, rough=.85, coat=0), .04),
          box((.5, .05, .45), (-1.6, FY - .86, .6), iron, .01), box((.4, .02, .32), (-1.6, FY - .89, .6), mat('glow', (1, .45, .1), emit=((1, .45, .1), 3.5)), .01),
          cyl(.12, 1.2, (-1.6, FY - .45, 2.3), iron)]
    point((-1.6, FY - 1.1, .6), 25, (1, .45, .12), .3); hot('furnace', *fu)
    tm = []
    for k in range(12):                                                                       # the tunnel, running on into the dark
        y = FY + .3 + k * .8
        tm.append(box((.15, .8, 2.1), (-.65, y, 1.05), stone, 0)); tm.append(box((.15, .8, 2.1), (.65, y, 1.05), stone, 0)); tm.append(box((1.4, .8, .12), (0, y, 2.1), brickc, 0))
        tm.append(box((1.3, .8, .1), (0, y, -.05), wet, 0))
    point((0, FY + 1.2, 1.6), 4, (1, .7, .4), .2)
    hot('tunnel', ghost(box((1.2, .02, 2.0), (0, FY + .4, 1.0), None, 0)))
    va = [box((1.3, .12, 2.2), (1.7, FY - .05, 1.1), img_wall_mat(brick_png('vbrick', wash=False, seed=16), 1.0, rough=.85, coat=0), .02)]
    va.append(plane_img(label_png('VAULT', 'not till the thaw', bg=(120, 110, 100), fg=(240, 236, 226), w=300, h=110), .5, .18, (1.7, FY - .115, 1.5), (math.pi / 2, 0, 0)))
    hot('vault', *va)
    # ---------------------------------------------------------------- right: the bench, the retorts, the letters, the candle, the tools
    bn = [box((.7, 3.2, .07), (RX - .4, 0, .85), wood, .01)] + [box((.06, .06, .85), (RX - .4 + sx, sy, .42), wood, .006) for sx in (-.3, .3) for sy in (-1.5, 1.5)]
    for sy in (-.8, .4): bn.append(box((.72, .05, .01), (RX - .4, sy, .89), mat('strap', (.3, .15, .07), rough=.5), .002))
    hot('bench', *bn)
    rt = [sph(.1, (RX - .45, -1.2, 1.0), glass), cyl(.015, .4, (RX - .45, -1.0, 1.1), glass, rot=(-1.2, 0, 0)), sph(.12, (RX - .45, -1.55, 1.03), mat('copper', (.75, .35, .2), metal=1, rough=.22))]
    rt.append(sph(.012, (RX - .45, -1.2, .9), mat('blue', (.3, .5, 1), emit=((.3, .5, 1), 15)), (1, 1, 2)))
    hot('retorts', *rt)
    hot('bottles', *[cyl(.035, .22, (RX - .45, -.5 + k * .1, 1.0), mat('tb%d' % k, [(.4, .2, .5), (.2, .5, .3), (.5, .3, .1), (.6, .6, .65)][k % 4], rough=.05, transmission=.7)) for k in range(6)])
    hot('letter', box((.18, .12, .004), (RX - .4, .45, .89), mat('letter', (.92, .88, .78), rough=.9), 0, rot=(0, 0, .2)), cyl(.015, .003, (RX - .4, .45, .893), mat('seal', (.6, .05, .05), rough=.4)))
    hot('letters', *[box((.15, .2, .004), (RX - .45, .7 + .04 * k, .89 + .003 * k), mat('lt%d' % k, (.88, .84, .72), rough=.9), 0, rot=(0, 0, .3 * k)) for k in range(4)])
    cd = [cyl(.025, .16, (RX - .45, 1.2, .96), wax), sph(.009, (RX - .45, 1.2, 1.05), flame, (1, 1, 2.2))]; point((RX - .45, 1.2, 1.07), 3, (1, .6, .28), .01); lamp_at('candle', (RX - .45, 1.2, 1.05), .9)
    hot('candle', *cd)
    tr = [cyl(.012, 2.2, (RX - .05, 0, 1.9), iron, rot=(math.pi / 2, 0, 0))]
    for k in range(7):
        y = -.95 + k * .32; tr.append(box((.02, .04 if k % 2 else .1, .35), (RX - .08, y, 1.7), mat('tool%d' % k, (.6, .6, .62), metal=1, rough=.3), .004))
    hot('tools', *tr)
    # ---------------------------------------------------------------- behind: the steps up, the cane, the chalk, the notes
    steps = []
    for k in range(12): steps.append(box((1.2, .3, .24), (0, BY - .15 - k * .3, .12 + k * .24), stone, .01))
    for sx in (-.65, .65): box((.1, 3.8, 4.0), (sx, BY - 1.9, 2.0), stone, 0)
    box((1.4, 3.8, .1), (0, BY - 1.9, 4.0), brick, 0); box((1.4, .1, 4.0), (0, BY - 3.75, 2.0), stone, 0)
    point((0, BY - 3.2, 3.2), 25, (1, .8, .55), .3)
    point((0, BY + .3, 2.2), 15, (1, .8, .55), .3); hot('steps', *steps)
    hot('cane', cyl(.012, .95, (.75, BY + .2, .48), mat('canewood', (.04, .03, .02), rough=.3, coat=.8), rot=(.1, 0, 0)), sph(.035, (.75, BY + .25, .96), mat('skullhead', (.8, .78, .7), metal=.6, rough=.3)))
    hot('animus', plane_img(os.path.join(ART, 'tunnels-animus.png'), 1.0, 1.64, (-1.55, BY + .06, 1.55), (math.pi / 2, 0, math.pi)))
    hot('notes', plane_img(os.path.join(ART, 'tunnels-notes.png'), .8, 1.56, (1.6, BY + .06, 1.55), (math.pi / 2, 0, math.pi)))
    # ---------------------------------------------------------------- left: the cot, the trunk, the coat rack, the drip
    tick = mat('ticking', (.7, .66, .58), rough=.85, tex=T['nap'], scale=3, amt=.3)
    ct = [box((.75, 1.8, .3), (LX + .45, -1.0, .35), wood, .01)] + HP.mattress(LX + .45, -1.0, .7, 1.75, .5, .11, tick, mat('blanket', (.3, .05, .2), rough=.9, sheen=.6, tex=T['nap'], scale=3, amt=.4), mat('pillow', (.85, .82, .75), rough=.85), seed=3, head=-1)
    hot('cot', *ct)
    hot('trunk', box((.6, .9, .5), (LX + .35, 1.9, .25), mat('trunkm', (.15, .08, .05), rough=.5, coat=.3), .02), plane_img(label_png('A. N.', bg=(176, 136, 64), fg=(50, 30, 10), w=200, h=80), .2, .08, (LX + .66, 1.9, .3), (math.pi / 2, 0, math.pi / 2)))
    cr = [lathe([(.25, 0), (.03, .05), (.025, 1.85), (.05, 1.9)], (LX + .5, 1.0, 0), wood)]
    cr += hung_coat((LX + .5, 1.0, 1.8), (.015, .012, .015), length=1.25, lining=(.4, .03, .05), facing=-math.pi / 2)
    cr.append(lathe([(.0, 0), (.2, .01), (.2, .03), (.12, .05), (.11, .12), (.12, .14), (.0, .15)], (LX + .5, 1.0, 1.9), mat('tophat', (.02, .02, .02), rough=.4)))
    cr.append(cyl(.118, .04, (LX + .5, 1.0, 1.97), mat('redband', (.6, .05, .05), rough=.6)))
    cr.append(cyl(.04, .7, (LX + .65, 1.25, 1.45), mat('muffler', (.55, .05, .05), rough=.9, sheen=.5), rot=(.2, 0, 0)))
    hot('coat', *cr)
    hot('drip', *[sph(.012, (LX + .9, -.1, 2.6 - k * .35), mat('drop', (.8, .9, 1), rough=.02, transmission=1), (1, 1, 1.6)) for k in range(5)], cyl(.2, .005, (LX + .9, -.1, .005), mat('puddle', (.1, .12, .1), rough=.02, coat=1)))
    area((0, 0, Hh - .2), 70, 3.6, (.85, .9, 1))
    settle_cloth(70)
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
