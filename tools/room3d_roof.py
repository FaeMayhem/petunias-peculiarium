"""The roof, new (16 Dec 2026, Marie: "a roof with a view of the city"). Up through a hatch from the attic onto the widow's walk.

You stand on a railed platform among the chimney pots of a North End house near Copp's Hill. Everything above the rooftops is
left see-through, so the site's live Boston sky fills it (time of day, the real moon, stars, weather).
North (ahead): roofs falling away to the river, Charlestown beyond with the Bunker Hill Monument, and Copp's Hill burying ground
below on the left. East (right): the harbour, wharves and ships' lights. South (behind): the Old North Church steeple close by,
the Custom House tower (1915) beyond. West (left): the gold dome of the State House over Beacon Hill.
On the walk: the chimney stacks with their pots, a lightning rod, a weathervane, a washing line, a bench, a pot of something
that grows better in moonlight, Celandine's brass telescope, Bartholomew on the ridge, and the hatch back down.

Run:  python3 tools/room3d_roof.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py roof
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'roof'
EYE = (0, 0, 1.6)

def windows_png(seed):
    from PIL import Image, ImageDraw
    rnd = random.Random(seed); im = Image.new('RGB', (512, 512), (70, 40, 32)); d = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(6):
            lit = rnd.random() < .35; col = (255, 200, 120) if lit else (20, 22, 30)
            d.rectangle((20 + c * 82, 30 + r * 62, 60 + c * 82, 78 + r * 62), fill=col)
    p = os.path.join(TEX, 'win%d.png' % seed); im.save(p); return p

def build():
    s = reset(); T = gen_textures()
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.03, .04, .08, 1); w.inputs[1].default_value = .6
    s.render.film_transparent = True                                                      # the sky is the site's
    slate = mat('slate', (.1, .11, .13), rough=.6, tex=T['stone'], scale=3, amt=.4, coat=.3)
    deck = mat('deck', (.25, .17, .1), rough=.6, tex=T['planks'], scale=.4, amt=.5)
    iron = mat('iron', (.04, .04, .045), metal=.7, rough=.45)
    brick = img_wall_mat(brick_png('rbrick', wash=False, seed=20), .9, rough=.85)
    copper = mat('verdigris', (.25, .55, .45), metal=.5, rough=.5)
    gold = mat('gold', (1, .75, .3), metal=1, rough=.2, emit=((1, .7, .3), .4))
    white = mat('white', (.85, .85, .82), rough=.6)
    rnd = random.Random(7)
    # the widow's walk and the roof under it
    box((3.0, 3.0, .08), (0, 0, -.04), deck, .01)
    for k in range(13):
        for (x0, y0, x1, y1) in ((-1.5, -1.5, 1.5, -1.5), (-1.5, 1.5, 1.5, 1.5), (-1.5, -1.5, -1.5, 1.5), (1.5, -1.5, 1.5, 1.5)):
            t = k / 12; cyl(.018, .9, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .45), iron)
    for (sx, sy, rx) in ((0, -1.5, 1), (0, 1.5, 1), (-1.5, 0, 0), (1.5, 0, 0)):
        box((3.0, .06, .05) if rx else (.06, 3.0, .05), (sx, sy, .92), iron, .01)
    box((9, 9, .1), (0, 0, -.9), slate, 0, rot=(0, 0, 0))
    for sx in (-1, 1): box((9, 5, .1), (0, sx * 3.2, -1.6), slate, 0, rot=(sx * .5, 0, 0))
    # chimney stacks with pots
    ch = []
    for (cx, cy) in ((-2.6, .8), (2.4, -1.0)):
        ch.append(box((.9, .55, 2.2), (cx, cy, .2), brick, .02))
        for k in range(3): ch.append(lathe([(.1, 0), (.12, .2), (.09, .45), (.11, .5)], (cx - .3 + k * .3, cy, 1.3), mat('pot%d' % k, (.6, .35, .22), rough=.6)))
    hot('chimneys', *ch)
    hot('rod', cyl(.014, 2.2, (2.6, -1.0, 2.4), copper), sph(.035, (2.6, -1.0, 3.5), copper))
    # the weathervane, planted on the corner post of the railing: a brass pole, the compass letters, an arrow with a crow riding it
    wv = [cyl(.028, 2.2, (-1.5, -1.5, 1.1), copper), sph(.05, (-1.5, -1.5, 2.2), gold)]
    for k, lt in enumerate('NESW'):
        a = k * math.pi / 2; wv.append(box((.34, .018, .018), (-1.5 + .17 * math.sin(a), -1.5 + .17 * math.cos(a), 1.85), copper, .004, rot=(0, 0, -a)))
        t = text(lt, (-1.5 + .36 * math.sin(a), -1.5 + .36 * math.cos(a), 1.85), (math.pi / 2, 0, -a), .1, copper); wv.append(t)
    wv.append(box((.7, .015, .03), (-1.5, -1.5, 2.06), copper, .004, rot=(0, 0, .5)))
    wv.append(box((.16, .015, .14), (-1.5 + .3 * math.cos(.5), -1.5 + .3 * math.sin(.5), 2.06), copper, .004, rot=(0, 0, .5)))
    wv.append(sph(.07, (-1.5 - .08 * math.cos(.5), -1.5 - .08 * math.sin(.5), 2.15), copper, (1.6, .4, 1)))
    hot('vane', *wv)
    wl = [cyl(.02, 1.6, (x, 1.3, .8), iron) for x in (-1.3, 1.3)] + [cyl(.004, 2.6, (0, 1.3, 1.55), white, rot=(0, math.pi / 2, 0))]
    from plants3d import hung_sheet                                                          # 17 Dec: real hanging sheets, folded over the line (they were flat slabs)
    for k, x in enumerate((-.8, -.1, .6)): wl += hung_sheet(x - .27, x + .27, 1.3, 1.55, .72, mat('sheet%d' % k, (.92, .9, .86), rough=.9, sheen=.4), seed=k + 2, billow=.05 + .02 * k)
    hot('washing', *wl)
    hot('bench', box((1.0, .35, .05), (-.8, -1.15, .45), deck, .01), box((1.0, .05, .4), (-.8, -1.33, .7), deck, .01), *[box((.05, .3, .45), (-.8 + sx, -1.15, .22), iron, .005) for sx in (-.45, .45)])
    from plants3d import moonflower                                                          # 17 Dec: a real moonflower vine on a trellis (Marie: the old one didn't read as a plant)
    hot('moonplant', *moonflower((1.22, .35, 0), height=1.15, seed=4))
    ts = [cyl(.04, 1.0, (1.0, .9, 1.35), mat('brass', (.75, .52, .2), metal=1, rough=.25), rot=(-.7, 0, .6), r2=.055)]
    for k in range(3): a = k * 2.1; ts.append(cyl(.012, 1.2, (1.0 + .2 * math.cos(a), .9 + .2 * math.sin(a), .55), deck, rot=(.25 * math.sin(a), -.25 * math.cos(a), 0)))
    hot('telescope', *ts)
    hot('hatch', box((.8, .8, .05), (-.6, .4, .01), mat('hatch', (.18, .1, .06), rough=.6), .01), box((.8, .05, .5), (-.6, .8, .27), mat('hatchlid', (.2, .12, .07), rough=.6), .01, rot=(-.6, 0, 0)))
    point((-.6, .4, -.3), 15, (1, .75, .45), .2)
    hot('crow', sph(.09, (0, 3.2, -.55), mat('crow', (.01, .01, .02), rough=.3, coat=.6), (1, 1.6, 1)), sph(.05, (0, 3.08, -.45), mat('crowh', (.01, .01, .02), rough=.3, coat=.6)))
    # ---------------------------------------------------------------- the city around
    def town(cx, cy, n, r0, r1, seed, hmin=4, hmax=14, z0=-12):
        rr = random.Random(seed); out = []
        for k in range(n):
            a = rr.uniform(0, 2 * math.pi); d = rr.uniform(r0, r1); x, y = cx + d * math.cos(a), cy + d * math.sin(a); h = rr.uniform(hmin, hmax)
            out.append(box((rr.uniform(5, 10), rr.uniform(5, 10), h), (x, y, z0 + h / 2), img_wall_mat(windows_png(k % 6 + seed), .25, rough=.8) if k % 2 else brick, 0))
        return out
    # the ground under the whole city out to the horizon (16 Dec build had none, so the sky showed under the buildings)
    cyl(3000, .1, (0, 0, -12.2), mat('streets', (.025, .023, .025), rough=.9, tex=T['stone'], scale=.05, amt=.4), verts=96, bevel=0)
    lampm = mat('streetlamp', (1, .8, .5), emit=((1, .75, .45), 25))
    for k in range(140):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(12, 260); sph(.25, (d * math.cos(a), d * math.sin(a), -11.2), lampm)
    town(0, 0, 70, 14, 60, 1)                                                                 # the North End, all round
    # north: the river, Charlestown, Bunker Hill
    box((400, 60, .1), (0, 130, -12.1), mat('river', (.02, .04, .08), metal=.6, rough=.1), 0)
    town(0, 260, 60, 0, 90, 3, 6, 16, -14)
    hot('monument', box((8, 8, 70), (20, 250, 21), mat('granite', (.6, .58, .55), rough=.7), 0), cyl(5.6, 6, (20, 250, 59), mat('granite2', (.6, .58, .55), rough=.7), verts=4, r2=.1))
    # Copp's Hill burying ground, below to the north-west
    box((40, 30, 3), (-30, 40, -13), mat('grass', (.1, .14, .08), rough=.9), 0)
    for k in range(40): box((.6, .1, .9), (-45 + (k % 10) * 3.2, 30 + (k // 10) * 5, -11.1), mat('stone%d' % (k % 3), (.35 + .05 * (k % 3), .35, .33), rough=.8), .05)
    hot('burying', ghost(box((40, 30, .1), (-30, 40, -11.5), None, 0)))
    # east: the harbour, wharves, ships
    box((300, 400, .1), (190, 0, -12.1), mat('harbour', (.015, .03, .06), metal=.6, rough=.08), 0)
    for k in range(8):
        y = -120 + k * 32; box((40, 6, 3), (90, y, -11.4), mat('wharf', (.2, .14, .09), rough=.8), 0)
    sh = []
    for k in range(5):
        x, y = 150 + 30 * k, -60 + 35 * k
        sh += [box((18, 5, 4), (x, y, -12), mat('hull%d' % k, (.08, .06, .05), rough=.6), .3), cyl(.3, 22, (x, y, 0), mat('mast', (.2, .15, .1), rough=.7)), sph(.6, (x, y, 11), mat('masthead', (1, .85, .6), emit=((1, .8, .5), 20)))]
    hot('ships', *sh)
    # south: Old North, close; the Custom House tower beyond
    on = [box((9, 9, 30), (-10, -55, 3), brick, .1), box((7, 7, 8), (-10, -55, 22), white, .1), box((5.5, 5.5, 7), (-10, -55, 29.5), white, .1), cyl(3, 22, (-10, -55, 44), white, verts=8, r2=.2)]
    for sx in (-1.6, 1.6): on.append(box((1.6, .2, 2.4), (-10 + sx, -50.4, 22), mat('steeplelight', (1, .8, .5), emit=((1, .75, .4), 3)), 0))
    hot('steeple', *on)
    hot('customhouse', box((14, 14, 90), (35, -260, 33), mat('ch', (.7, .66, .58), rough=.7), 0), cyl(9.8, 20, (35, -260, 88), mat('chtop', (.3, .5, .45), metal=.3, rough=.5), verts=4, r2=.1),
        cyl(3, .5, (35, -252.9, 70), mat('clock', (1, .95, .8), emit=((1, .9, .7), 2)), rot=(math.pi / 2, 0, 0)))
    town(0, -150, 50, 0, 90, 5)
    # west: Beacon Hill and the State House dome
    box((60, 60, 14), (-230, -60, -7), brick, 0)
    hot('statehouse', box((40, 22, 16), (-210, -60, 7), mat('shbrick', (.55, .3, .22), rough=.7), 0), sph(9, (-210, -60, 18), gold, (1, 1, .9)), cyl(1, 6, (-210, -60, 29), gold))
    town(-200, 0, 50, 0, 90, 7)
    area((0, 0, 30), 6000, 60, (.6, .7, 1))                                                  # moonlight and city glow, soft
    point((0, 0, 3), 30, (1, .8, .55), 1)
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
