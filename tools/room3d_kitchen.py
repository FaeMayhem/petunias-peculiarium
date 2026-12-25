"""The kitchen, rebuilt in 3D (16 Dec 2026). Warmest room in the house.

Ahead: the black range with its firebox (the fire is the site's own moving piece), the kettle, copper pans, the sampler
("Home is where the heart is", and smaller: the icebox, second shelf), the kitchen clock; Vesalius sleeps on the warm end.
Right: the glazed door to the glasshouse, the dresser of willow-pattern china, the bread crock.
Left: the icebox with the kerosene lamp on top, herbs and a ham hanging, and the scrubbed table, whose spread changes through
the day (Marie, 16 Dec: "items that change every day on the counter, or even every few hours"): five times of day, two
versions of each, one picked by the day, plus Saturday night beans. Petunia's own food is in the rotation: beets, tripe, kidneys,
liver and onions, a calf's heart, marrow bones, and now and then a meat pie of uncertain filling.
Behind: the green baize door to the hall, the dumbwaiter in its shaft, the stone sink and the hand pump.

Anchors (hidden boxes) tell assets/rooms.js where its moving pieces go: a-fire, a-steam, a-cat, a-catdown, a-dw, a-sink, a-gush, a-handle.
Run:  python3 tools/room3d_kitchen.py [face ...] [--quick] [--hot-only] [--spreads]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_furniture as PF          # 25 Dec 2026: furniture that had been plain boxes
import house_props2 as HP                  # 23 Dec 2026: the last primitive props remade (Marie: scan the house for anything that escaped)
QUICK = '--quick' in sys.argv
from PIL import Image

ROOM = 'kitchen'
W, D, Hh = 5.2, 5.2, 3.2
EYE = (0, 0, 1.55)
SPREADS = ['morning0', 'morning1', 'midday0', 'midday1', 'afternoon0', 'afternoon1', 'evening0', 'evening1', 'night0', 'night1', 'saturday']
SP = {}

def ktile_png():
    """cream glazed kitchen tiles, a little uneven, grey grout"""
    from PIL import ImageDraw
    rnd = random.Random(6); im = Image.new('RGB', (1024, 1024), (150, 146, 136)); d = ImageDraw.Draw(im)
    for r in range(16):
        off = 0 if r % 2 == 0 else -64
        for c in range(-1, 9):
            g = rnd.randint(-10, 8); d.rectangle((c * 128 + off + 4, r * 64 + 4, c * 128 + off + 124, r * 64 + 60), fill=(226 + g, 218 + g, 196 + g))
    p = os.path.join(TEX, 'ktile.png'); im.save(p); return p

def anchor(key, size, loc):
    o = box(size, loc, None, 0); o.hide_render = True; hot(key, o); return o

def build():
    s = reset(); T = gen_textures()
    plaster = mat('plaster', (.66, .58, .44), rough=.85, tex=T['plaster'], scale=.6, amt=.5, bump=.3)
    wood = mat('wood', (.35, .22, .12), rough=.5, tex=T['woodv'], scale=.9, amt=.4)
    floor = img_floor_mat(flag_png('kflags', seed=8), .6, rough=.55, coat=.2)
    ceil = mat('ceil', (.6, .55, .45), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    iron = mat('iron', (.04, .04, .045), metal=.7, rough=.45, tex=T['stone'], scale=4, amt=.3)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15)
    copper = mat('copper', (.75, .35, .2), metal=1, rough=.22, tex=T['scratch'], scale=3, amt=.2)
    china = mat('china', (.92, .92, .95), rough=.2, coat=.6); blue = mat('willow', (.15, .25, .6), rough=.2, coat=.6)
    scrub = mat('scrub', (.75, .68, .55), rough=.8, tex=T['wood'], scale=.8, amt=.3)
    teal = mat('teal', (.08, .2, .2), rough=.45, coat=.35, tex=T['woodv'], scale=1.2, amt=.4, bump=.15)
    stone = mat('stone', (.24, .24, .23), rough=.45, tex=T['stone'], scale=2.5, amt=.5, coat=.3, bump=.25)   # soapstone
    room_shell(W, D, Hh, plaster, img_wall_mat(ktile_png(), 1.6, rough=.15, coat=.8), floor, ceil, wood, dado=1.2, rail=2.3, wains_panels=False)
    for k in range(6): box((.14, D, .2), (-W / 2 + .45 + k * (W - .9) / 5, 0, Hh - .1), mat('beam', (.2, .13, .07), rough=.7, tex=T['wood'], scale=.8, amt=.5), .02)
    # ---------------------------------------------------------------- ahead: the range in its brick recess
    FY = D / 2
    box((2.6, .5, 2.1), (0, FY - .2, 1.05), img_wall_mat(brick_png('kbrick', wash=False, seed=4), .9, rough=.8), 0)
    rg = [box((2.1, .65, .85), (0, FY - .6, .43), iron, .02), box((2.2, .7, .05), (0, FY - .6, .87), mat('steel', (.5, .5, .52), metal=.9, rough=.3), .01)]
    for sx in (-.6, .6): rg.append(box((.55, .02, .45), (sx, FY - .93, .45), iron, .01)); rg.append(box((.2, .03, .03), (sx, FY - .95, .62), brass, .004))
    rg.append(box((.4, .02, .3), (0, FY - .93, .35), mat('firedoor', (.08, .05, .04), rough=.5), .01))
    anchor('a-fire', (.36, .02, .28), (0, FY - .95, .35))
    rg.append(box((2.3, .24, .05), (0, FY - .37, 1.62), scrub, .01))                                    # the mantel shelf, scrubbed pine on iron brackets (it had read as a black slot)
    for bx in (-.95, 0, .95): rg.append(box((.03, .2, .16), (bx, FY - .36, 1.52), iron, .006))
    for k in range(5): rg.append(cyl(.09 + .02 * (k % 2), .14, (-.9 + k * .45, FY - .6, .96), copper))  # pans on the range
    hot('range', *rg)
    pans = [cyl(.012, 2.1, (0, FY - .4, 1.95), brass, rot=(0, math.pi / 2, 0))]
    for k in range(6): pans.append(cyl(.1 + .015 * k, .02, (-.85 + k * .34, FY - .42, 1.72), copper, rot=(math.pi / 2, 0, 0))); pans.append(cyl(.008, .15, (-.85 + k * .34, FY - .42, 1.88), copper))
    hot('pans', *pans)
    kt = [lathe([(.11, 0), (.13, .05), (.12, .14), (.05, .2), (.02, .22)], (.25, FY - .55, .9), copper), cyl(.015, .18, (.4, FY - .55, 1.0), copper, rot=(0, -1.0, 0))]
    hot('kettle', *kt); anchor('a-steam', (.25, .02, .3), (.5, FY - .55, 1.25))
    cat = box((.42, .25, .2), (.78, FY - .6, 1.0), None, 0); cat.hide_render = True; hot('a-cat', cat)
    anchor('a-catdown', (.5, .02, .3), (1.6, FY - 1.3, .15))
    sp = [box((.55, .04, .42), (-1.75, FY - .03, 1.75), wood, .01)]
    im = Image.new('RGB', (440, 340), (236, 228, 206)); from PIL import ImageDraw, ImageFont; d = ImageDraw.Draw(im)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34); F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 18)
    for k, t in enumerate(('HOME IS WHERE', 'THE HEART IS')): d.text((220 - d.textlength(t, font=F) / 2, 60 + k * 50), t, font=F, fill=(140, 30, 40))
    d.text((220 - d.textlength('(the icebox, 2nd shelf)', font=F2) / 2, 190), '(the icebox, 2nd shelf)', font=F2, fill=(90, 60, 40))
    for x in range(20, 420, 24): d.text((x, 250), '♥', font=F, fill=(160, 40, 50))
    d.rectangle((8, 8, 432, 332), outline=(60, 100, 60), width=6); p = os.path.join(TEX, 'sampler.png'); im.save(p)
    sp.append(plane_img(p, .5, .38, (-1.75, FY - .055, 1.75), (math.pi / 2, 0, 0))); hot('sampler', *sp)
    ck = [cyl(.17, .06, (1.75, FY - .03, 1.85), wood, rot=(math.pi / 2, 0, 0)), cyl(.14, .01, (1.75, FY - .065, 1.85), mat('face', (.94, .92, .86), rough=.4), rot=(math.pi / 2, 0, 0))]
    ck.append(box((.008, .005, .1), (1.75, FY - .075, 1.88), iron, 0, rot=(0, .5, 0))); ck.append(box((.008, .005, .07), (1.77, FY - .075, 1.84), iron, 0, rot=(0, 2.1, 0)))
    hot('clock', *ck)
    # ---------------------------------------------------------------- right: the glasshouse door, the dresser, the bread crock
    RX = W / 2
    gd = door(RX, 'y', -1.9, .9, 2.2, wood, wood, brass, 'glassdoor')
    hot('glassdoor', box((.02, .6, 1.0), (RX - .09, -1.9, 1.6), mat('gglass', (.6, .9, .7), rough=.1, transmission=.6, emit=((.4, .8, .5), .4)), .004))
    dr = [box((.5, 1.9, .9), (RX - .25, .45, .45), teal, .015), box((.3, 1.9, 1.3), (RX - .15, .45, 1.6), teal, .015), box((.35, 2.0, .08), (RX - .17, .45, 2.3), teal, .02)]
    for z in (1.25, 1.65, 2.05):
        dr.append(box((.32, 1.85, .03), (RX - .2, .45, z), teal, .004))
        for k in range(8):
            pr = (0, math.pi / 2 - .2, 0); pl = (RX - .3, -.35 + k * .23, z + .09)
            dr.append(cyl(.075, .012, pl, china, rot=pr))
            bpy.ops.mesh.primitive_torus_add(major_radius=.066, minor_radius=.006, location=(pl[0] - .007, pl[1], pl[2])); t = bpy.context.active_object; t.rotation_euler = pr; t.data.materials.append(blue); dr.append(t)
            dr.append(cyl(.03, .002, (pl[0] - .008, pl[1], pl[2]), blue, rot=pr))
    for k in range(6): dr.append(cyl(.04, .07, (RX - .52, -.3 + k * .3, .94), china))
    hot('dresser', *dr)
    hot('crock', lathe([(.15, 0), (.18, .15), (.16, .38), (.12, .42), (0, .44)], (RX - .3, 2.0, 0), mat('crock', (.55, .45, .3), rough=.4, coat=.6)))
    # ---------------------------------------------------------------- left: the icebox, herbs and a ham, the scrubbed table and its spread
    LX = -W / 2
    nickel = mat('iceboxnickel', (.75, .75, .72), metal=1, rough=.25)
    oak = mat('oakbox', (.4, .25, .12), rough=.4, tex=T['woodv'], scale=1, amt=.4, coat=.4)
    ib = PF.panel_case((.9, .65, 1.7), (LX + .35, 1.8, 0), math.pi / 2, oak, oak, cols=1, rows=2, pull_m=nickel, cornice=.07, plinth=.1, feet=True)
    for z in (.5, 1.28):                                              # nickel hinges and the lever latch on each door
        for q in (-.25, .25): ib.append(box((.012, .07, .09), (LX + .7, 1.42, z + q), nickel, .003))
        ib.append(box((.02, .05, .16), (LX + .71, 2.2, z), nickel, .006)); ib.append(box((.035, .03, .03), (LX + .725, 2.2, z + .05), nickel, .006))
    ib.append(box((.006, .2, .1), (LX + .685, 1.8, 1.6), mat('iceplate', (.8, .6, .25), metal=1, rough=.35), .002))          # the maker's brass plate
    hot('icebox', *ib)
    ol = [lathe([(.08, 0), (.06, .06), (.07, .14), (.03, .18), (.03, .2)], (LX + .35, 1.8, 1.7), brass), lathe([(.03, 0), (.05, .08), (.04, .2), (.03, .22)], (LX + .35, 1.8, 1.9), mat('chimney', (1, .9, .7), rough=.1, transmission=.7, emit=((1, .75, .4), 6)))]
    point((LX + .35, 1.8, 2.0), 22, (1, .72, .4), .05); lamp_at('oil', (LX + .35, 1.8, 2.0), 1); hot('icebox', *ol)
    hb = [cyl(.01, 2.2, (LX + .5, -.2, 2.45), wood, rot=(math.pi / 2, 0, 0))]
    rnd_h = random.Random(11)
    for k in range(7):                                                                         # bunches drying upside down, tied with string
        y0 = -1.2 + k * .3; hm = mat('herb%d' % k, (.16 + .04 * (k % 3), .22 + .03 * (k % 2), .09), rough=.9, sheen=.4)
        hb.append(cyl(.012, .05, (LX + .5, y0, 2.4), mat('string', (.7, .62, .45), rough=1)))
        for j in range(9):
            a = j * .7; L = .22 + .06 * rnd_h.random(); dx, dy = .06 * math.cos(a) * rnd_h.random(), .06 * math.sin(a) * rnd_h.random()
            hb.append(cyl(.004, L, (LX + .5 + dx / 2, y0 + dy / 2, 2.38 - L / 2), hm, rot=(-dy * 2, dx * 2, 0), verts=6))
            for q in range(3): hb.append(sph(1, (LX + .5 + dx * (1 + q * .2), y0 + dy * (1 + q * .2), 2.38 - L * (.5 + .2 * q)), hm, (.018, .018, .03)))
    hb += HP.ham(LX + .5, 1.0, 2.32, QUICK)       # a cured ham in its twine net, hung by the shank
    hot('herbs', *hb)
    tb = PF.turned_table((LX + 1.15, -.2, 0), math.pi / 2, scrub, w=1.9, d=.95, h=.855, pull_m=wood)
    hot('table', *tb)
    T0 = .855; tx = LX + 1.15
    def bowl(x, y, r, m, fill=None, fz=.6):
        o = [lathe([(r * .55, 0), (r, r * .6), (r * 1.02, r * .62)], (x, y, T0), m)]
        if fill: o.append(sph(r * .85, (x, y, T0 + r * .45), fill, (1, 1, fz)))
        return o
    M = lambda n, c, **k: mat(n, c, **k)
    cloth = M('tea', (.9, .88, .82), rough=.9); egg = M('egg', (.85, .72, .55), rough=.6); beet = M('beet', (.35, .02, .12), rough=.4, coat=.5)
    meat = M('meat', (.5, .12, .12), rough=.5, coat=.3); tripe = M('tripe', (.85, .8, .7), rough=.7); pastry = M('pastry', (.75, .5, .25), rough=.6)
    jelly = M('jelly', (.7, .05, .1), rough=.05, transmission=.6); bonem = M('bones', (.85, .8, .68), rough=.6); glassm = M('jarglass', (.9, .97, 1), rough=.02, transmission=1)
    def spread(name, objs): SP[name] = objs; hot('spread-' + name, *objs)
    spread('morning0', bowl(tx, -.7, .22, china, M('dough', (.9, .85, .7), rough=.8), 1.1) + [box((.4, .4, .01), (tx, -.7, T0 + .22), cloth, .0)] +
           [lathe([(.07, 0), (.09, .1), (.06, .22), (.03, .26)], (tx + .2, .2, T0), M('coffeepot', (.6, .6, .62), metal=1, rough=.2))] + bowl(tx - .2, .55, .12, china) +
           [sph(.035, (tx - .2 + .03 * math.cos(k * 2), .55 + .03 * math.sin(k * 2), T0 + .08), egg, (1, 1, 1.25)) for k in range(4)])
    spread('morning1', [cyl(.08, .2, (tx, -.6, T0 + .1), glassm), cyl(.07, .14, (tx, -.6, T0 + .07), beet)] + [box((.3, .18, .12), (tx + .15, .3, T0 + .06), pastry, .04), box((.12, .08, .05), (tx - .2, .5, T0 + .025), M('butter', (.95, .85, .4), rough=.5), .01)])
    # a goose, half plucked (21 Dec 2026, Marie: no goose could be seen): it lies on its side on a board, the near half bare pink-grey
    # skin with goosebumps, the far half still in white feathers, its long neck and head trailing over the board's edge, orange feet,
    # and drifts of plucked feathers on the table
    def goose(x, y):
        skin = M('gskin', (.86, .7, .64), rough=.55, coat=.2, tex=T['nap'], scale=30, amt=.15); fth = M('feather', (.95, .94, .9), rough=.9, sheen=.6)
        g = [box((.62, .42, .03), (x, y, T0 + .015), M('gboard', (.55, .38, .2), rough=.7, tex=T['woodv'], scale=2, amt=.4), .01)]
        g.append(sph(.15, (x, y, T0 + .12), skin, (1.45, .95, .72)))                                           # the body
        g.append(sph(.15, (x + .01, y + .04, T0 + .15), fth, (1.35, .7, .62)))                                  # its feathered far side
        for k in range(14): a = k * .45; g.append(sph(.03, (x - .14 + .02 * k, y + .1 + .02 * math.sin(a), T0 + .2 + .02 * math.cos(a)), fth, (1.6, .8, .5)))
        for k in range(9):                                                                                      # the long neck, trailing across the table
            t = k / 8; g.append(sph(.042 - .012 * t, (x + .02 * t, y + .2 + .32 * t, T0 + .1 - .07 * t), skin if k < 4 else fth))
        g.append(sph(.045, (x + .03, y + .55, T0 + .04), fth, (1.1, 1.35, 1)))                                     # the head, lying on the table
        g.append(cyl(.014, .08, (x + .03, y + .63, T0 + .035), M('gbill', (.95, .55, .12), rough=.4), rot=(-math.pi / 2, 0, 0), r2=.005))
        g.append(sph(.007, (x - .01, y + .56, T0 + .06), M('geye', (.02, .02, .02), rough=.1, coat=1)))
        for sy in (-.06, .06): g.append(box((.07, .05, .01), (x + .24, y + sy, T0 + .05), M('gfoot', (.95, .5, .1), rough=.5), .006, rot=(0, -.6, 0)))
        g += [sph(.025, (x + .3 * math.cos(k * 1.3), y + .32 * math.sin(k * 1.3), T0 + .006), fth, (2.2, .7, .2)) for k in range(12)]
        return g
    spread('midday0', goose(tx, -.5) +
           [sph(.05, (tx - .2 + .07 * k, .45, T0 + .05), M('onion', (.75, .5, .25), rough=.5)) for k in range(4)] + [box((.25, .08, .01), (tx + .1, .2, T0 + .005), M('cleaver', (.6, .6, .62), metal=1, rough=.25), .002)])
    spread('midday1', bowl(tx, -.5, .2, china, tripe, .5) + [sph(.05, (tx - .2 + .07 * k, .45, T0 + .05), M('onion2', (.75, .5, .25), rough=.5)) for k in range(3)] + [lathe([(.06, 0), (.08, .12), (.05, .25)], (tx + .25, .2, T0), M('jug', (.85, .8, .7), rough=.3, coat=.5))])
    spread('afternoon0', [cyl(.18, .07, (tx, -.4, T0 + .035), pastry), sph(.17, (tx, -.4, T0 + .07), pastry, (1, 1, .25))] + [box((.4, .3, .02), (tx, .45, T0 + .01), M('tray', (.4, .4, .42), metal=.8, rough=.4), .005)] +
           [cyl(.04, .05, (tx - .12 + .08 * (k % 4), .38 + .1 * (k // 4), T0 + .045), pastry) for k in range(8)])
    spread('afternoon1', [lathe([(.12, 0), (.14, .05), (.1, .14), (.06, .18), (0, .19)], (tx, -.4, T0), jelly)] + [box((.45, .3, .03), (tx, .45, T0 + .015), M('rtray', (.2, .2, .2), metal=.7, rough=.4), .005)] +
           [sph(.05, (tx - .15 + .1 * (k % 4), .38 + .12 * (k // 4), T0 + .06), beet) for k in range(8)])
    spread('evening0', [lathe([(.15, 0), (.18, .05), (.18, .22), (.19, .23)], (tx, -.45, T0), iron), sph(.16, (tx, -.45, T0 + .2), M('soup', (.5, .3, .12), rough=.2), (1, 1, .05))] +
           [box((.4, .3, .02), (tx, .45, T0 + .01), china, .005), sph(.15, (tx, .45, T0 + .11), M('roast', (.45, .2, .08), rough=.5, coat=.3), (1.3, 1, .7))])
    spread('evening1', [cyl(.17, .04, (tx, -.45, T0 + .02), iron), box((.25, .15, .03), (tx, -.45, T0 + .05), meat, .02)] + [sph(.04, (tx + .1 * math.cos(k), -.45 + .1 * math.sin(k), T0 + .07), M('onion3', (.8, .6, .35), rough=.5), (1, 1, .4)) for k in range(5)] +
           [box((.35, .25, .03), (tx, .45, T0 + .015), scrub, .01), sph(.08, (tx, .45, T0 + .1), meat, (1, .9, 1.2))])
    spread('night0', [cyl(.1, .25, (tx, -.5, T0 + .125), glassm), cyl(.09, .18, (tx, -.5, T0 + .09), M('leechwater', (.3, .35, .2), rough=.05, transmission=.7))] +
           [sph(.025, (tx + .04 * math.cos(k), -.5 + .04 * math.sin(k), T0 + .05 + .025 * k), M('leech', (.05, .05, .04), rough=.2, coat=1), (2.5, 1, 1)) for k in range(5)] +
           [lathe([(.12, 0), (.14, .2), (.12, .3)], (tx, .45, T0), M('crockb', (.6, .55, .45), rough=.4, coat=.5))])
    spread('night1', [box((.45, .32, .02), (tx, -.4, T0 + .01), M('tray2', (.5, .5, .5), metal=.8, rough=.4), .005)] + [cyl(.006, .05 + .02 * (k % 3), (tx - .18 + .05 * (k % 8), -.5 + .1 * (k // 8), T0 + .03), bonem, rot=(0, math.pi / 2, .3 * k)) for k in range(16)] +
           [cyl(.035, .12, (tx + .15 * (k - 1), .45, T0 + .04), bonem, rot=(0, math.pi / 2, 0)) for k in range(3)] +
           [cyl(.16, .07, (tx - .1, .05, T0 + .035), pastry), sph(.15, (tx - .1, .05, T0 + .07), pastry, (1, 1, .25)), box((.06, .04, .002), (tx + .07, .05, T0 + .02), M('tag', (.9, .85, .7), rough=.9), 0)])
    spread('saturday', [lathe([(.1, 0), (.15, .1), (.14, .25), (.1, .3)], (tx, -.45, T0), M('beanpot', (.45, .25, .12), rough=.4, coat=.6))] + [cyl(.07, .18, (tx, .45, T0 + .09), M('brownbread', (.25, .12, .05), rough=.7), rot=(0, math.pi / 2, 0))])
    for n, objs in SP.items():
        for o in objs: o.hide_render = (n != 'morning0')
    # ---------------------------------------------------------------- behind: the baize door, the dumbwaiter, the sink and pump
    BY = -D / 2
    door(BY, 'x', -1.7, .95, 2.2, mat('baize', (.05, .2, .08), rough=.95, sheen=.7, tex=T['nap'], scale=2, amt=.3), wood, brass, 'baize')
    dw = [box((.65, .1, .9), (-.5, BY + .05, 1.55), wood, .01), box((.5, .05, .7), (-.5, BY + .02, 1.55), mat('shaft', (.04, .03, .02), rough=.9), 0)]
    dw.append(plane_img(label_png('DUMBWAITER', bg=(176, 136, 64), fg=(50, 30, 10), w=360, h=70), .4, .07, (-.5, BY + .11, 2.06), (math.pi / 2, 0, math.pi)))
    hot('dumbwaiter', *dw); anchor('a-dw', (.48, .02, .68), (-.5, BY + .1, 1.55))
    import props_sink as PS                  # 25 Dec 2026: a carved soapstone sink and a real pitcher pump (it had been a box and three rods)
    sk = PS.sink(.8, BY + .35, stone, iron, brass, mat('rubber', (.05, .04, .035), rough=.7), mat('drainhole', (.01, .01, .01), rough=.9), wood,
                 mat('yellowsoap', (.85, .7, .3), rough=.5, coat=.2), mat('enamel', (.92, .92, .88), rough=.2, coat=.8))
    sk += [PS.curtain(.8, BY + .66, .67, .84, .64, imgmat('gingham', PS.gingham_png(), rough=.85)),
           cyl(.008, .9, (.8, BY + .66, .672), brass, rot=(0, math.pi / 2, 0))]                       # a gingham curtain on a rod under the sink
    sk += [box((.08, .5, .67), (.8 + sx, BY + .35, .335), stone, .02) for sx in (-.45, .45)]
    anchor('a-sink', (.8, .45, .02), (.8, BY + .35, .91))
    pm, tip, hend = PS.pump(1.12, BY + .13, mat('pumpiron', (.07, .1, .075), metal=.6, rough=.38, coat=.35, tex=T['stone'], scale=6, amt=.2), brass)
    hot('sink', *(sk + pm)); anchor('a-gush', (.05, .02, .42), (tip.x, tip.y, tip.z - .225)); anchor('a-handle', (.12, .02, .15), (hend.x, hend.y, hend.z - .02))
    window(BY, 'x', .8, 1.1, .95, 1.35, wood, name='window')
    area((0, 0, Hh - .1), 105, 4, (1, .82, .62)); area((0, -2, 2.2), 25, 3, (1, .82, .62), rot=(math.pi / 2, 0, 0))
    point((0, FY - .9, .4), 45, (1, .5, .15), .2); point((0, FY - 1.2, 1.2), 25, (1, .62, .3), .3)
    s.render.use_freestyle = False
    return s

def render_spreads():
    """the left wall once for each spread on the table: kitchen-left-<spread>.png and .webp"""
    import rooms_finish as RF, cv2 as _cv
    s = bpy.context.scene; cam = face_cam(EYE, 'left'); s.camera = cam
    import room3d as _R; only = os.environ.get('PEC_SPREAD')     # write where the room's faces go (a quick preview stays in scratch)
    for n in (only.split(',') if only else SPREADS):       # PEC_SPREAD takes one name or several, comma-separated
        for m, objs in SP.items():
            for o in objs: o.hide_render = (m != n)
        p = os.path.join(_R.OUT, 'kitchen-left-%s.png' % n); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        im = _cv.imread(p, _cv.IMREAD_UNCHANGED); _cv.imwrite(p, _cv.resize(im, (824, 820), interpolation=_cv.INTER_AREA))
        if _R.OUT.startswith('/home/claude/scratch'): continue
        RF.finish_file(p, p[:-4] + '.webp', 'left', (sum(map(ord, 'kitchenleft')) * 2654435761) & 0xffff)
        print('spread', n, flush=True)

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    elif '--spreads-only' in sys.argv:                 # the left wall's spreads without the six faces (with PEC_SPREAD, a few at a time)
        s.cycles.samples = 40; render_spreads()
    else:
        render_room(ROOM, EYE, faces, samples=16 if quick else 40)
        if ('--spreads' in sys.argv or not quick) and '--no-spreads' not in sys.argv: render_spreads()
