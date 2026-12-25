"""The street, winter 1871 (24 Dec 2026, Marie: it leads from Petunia's refuge office to Celandine's front door and kitchen).

You come up through the coal hole in the pavement over the refuge office (vault lights set in the flags around it, behind you).
Across the street, number 13: the same house Petunia lives in now, but it is Celandine's, with a light in the fanlight and the step
swept. Gas lamps, granite setts under snow, brick row houses, a few lit windows, no electric light anywhere. The street runs on to the
wharves one way and up toward the hill the other; neither end is open yet.

The real distance from Archway Street to Charter Street is about ten minutes on foot; the street is folded so the two doors face each
other (a draft; the walk between them can be built out later).

Run:  python3 tools/room3d_street1871.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py street1871
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d_outdoor import *              # noqa

def street_life(K):
    """25 Dec 2026: the street had been an empty grey floor. A winter evening in 1871: cart ruts and a trodden path through the snow,
    shovelled banks at the kerbs, a coal cart by the hole, barrels at the warehouse, a trough and hitching post, firewood at number 13."""
    rnd = random.Random(1871)
    rut = mat('rutdark', (.2, .21, .24), rough=.35, coat=.2); trod = mat('trodden', (.4, .43, .5), rough=.5)
    bank = mat('snowbank', (.8, .83, .9), rough=.6); wood = mat('cartwood', (.2, .13, .08), rough=.7, tex=K.T['woodv'], scale=2, amt=.4)
    for ry in (-1.6, -.25, .5, 1.85):                                                                                # cart ruts: they wander, break and cross, as wheels in snow do (straight ones read as tram rails)
        ph = rnd.uniform(0, 6)
        for k in range(150):
            x0 = -60 + k * .8
            if rnd.random() < .12: continue
            yy = ry + .16 * math.sin(x0 * .11 + ph) + .05 * math.sin(x0 * .47 + ph * 2)
            box((.95, rnd.uniform(.06, .12), .02), (x0, yy, -.06), rut, 0, rot=(0, 0, .16 * .11 * math.cos(x0 * .11 + ph)))
    for k in range(70): sph(.09, (rnd.uniform(-30, 30), rnd.uniform(-.1, .35) + rnd.choice((-.6, 1.2)), -.07), rut, (1.2, .8, .12))   # hoof marks between them
    a, b = Vector((1.6, -4.3, 0)), Vector((0, 6.2, 0)); n = 26                                                         # her path, coal hole to number 13
    for k in range(n):
        q = a + (b - a) * (k / (n - 1)); side = .11 if k % 2 else -.11
        z = .12 if abs(q.y) > 4.5 else -.05
        sph(.075, (q.x + side, q.y, z), trod, (.7, 1.5, .08))
    for sy in (-4.35, 4.35):                                                                                            # shovelled banks at the kerbs
        for k in range(46):
            x = -34 + k * 1.5 + rnd.uniform(-.3, .3)
            if abs(x) < 2.6: continue                                                                                   # left open where she crosses
            sph(rnd.uniform(.3, .5), (x, sy + rnd.uniform(-.12, .12), -.02), bank, (rnd.uniform(1.4, 2.2), rnd.uniform(.7, 1), rnd.uniform(.45, .8)))
    # the coal cart, standing by the hole it has just filled
    cx, cy = -2.6, -3.5; cart = [box((1.7, .95, .08), (cx, cy, .72), wood, .01)]
    for sy in (-.47, .47): cart.append(box((1.7, .04, .32), (cx, cy + sy, .9), wood, .008))
    for sx in (-.85, .85): cart.append(box((.04, .95, .32), (cx + sx, cy, .9), wood, .008))
    for sy in (-.56, .56):
        bpy.ops.mesh.primitive_torus_add(major_radius=.52, minor_radius=.03, location=(cx, cy + sy, .52), rotation=(math.pi / 2, 0, 0)); w = bpy.context.active_object; w.data.materials.append(K.iron); cart.append(w)
        cart.append(cyl(.07, .14, (cx, cy + sy, .52), wood, rot=(math.pi / 2, 0, 0), verts=12))
        for j in range(10): cart.append(box((.035, .03, 1.0), (cx, cy + sy, .52), wood, 0, rot=(0, j * math.pi / 10, 0)))
        cart.append(tube_line((cx - .85, cy + sy * .8, .76), (cx - 2.0, cy + sy * .8, .34), wood, .03))                 # the shafts, resting on the ground
    for k in range(5): cart.append(sph(.26, (cx - .5 + .27 * k + rnd.uniform(-.04, .04), cy + rnd.uniform(-.2, .2), .98 + (.12 if k % 2 else 0)), K.burlap, (1, 1.25, .62)))
    hot('coalcart', *cart)
    # barrels and a crate at the warehouse door
    for k, (bx, by) in enumerate(((4.2, -6.3), (4.95, -6.4), (4.55, -5.75))):
        lathe([(.24, 0), (.3, .22), (.32, .45), (.3, .68), (.24, .9), (0, .9)], (bx, by, .06), wood, segs=20)
        for hz in (.12, .32, .6, .8): cyl(.305 if hz in (.32, .6) else .268, .03, (bx, by, .06 + hz), K.iron, verts=20)
    box((.7, .55, .5), (5.9, -6.25, .33), wood, .01); box((.72, .04, .05), (5.9, -5.97, .33), K.iron, 0)
    # a granite trough and an iron hitching post on the far pavement; split firewood stacked by number 13's steps
    box((1.5, .6, .5), (5.2, 4.9, .3), K.granite, .03); box((1.34, .44, .02), (5.2, 4.9, .53), mat('troughwater', (.02, .03, .04), rough=.05, coat=1), 0)
    lathe([(.07, 0), (.05, .1), (.045, 1.0), (.07, 1.05), (.03, 1.15)], (6.6, 4.7, .06), K.iron, segs=12)
    bpy.ops.mesh.primitive_torus_add(major_radius=.06, minor_radius=.012, location=(6.6, 4.62, 1.0), rotation=(0, math.pi / 2, 0)); bpy.context.active_object.data.materials.append(K.iron)
    cutend = mat('woodend', (.55, .4, .24), rough=.8)
    for row in range(4):
        for k in range(7 - row):
            lx = -3.3 + .17 * k + .085 * row; cyl(.08, .5, (lx, 6.7, .16 + row * .15), K.bark, rot=(math.pi / 2, 0, 0), verts=8); cyl(.07, .01, (lx, 6.445, .16 + row * .15), cutend, rot=(math.pi / 2, 0, 0), verts=8)

def build_street1871():
    s = reset(); world(s, .5); K = Kit(); T = K.T
    K.lit = mat('glasslit1871', (.02, .012, .006), emit=((1, .5, .2), .12)); K.curtain = mat('curtain1871', (.03, .01, .006), emit=((.8, .2, .09), .09))   # gas and oil light, not electric
    box((120, 9, .1), (0, 0, -.12), K.cob, 0)
    cyl(2500, .05, (0, 0, -.2), mat('farstreets', (.035, .034, .036), rough=.85, tex=T['stone'], scale=.03, amt=.35), verts=96, bevel=0)
    for sy in (-5.5, 5.5): box((120, 2.0, .22), (0, sy, -.05), K.flag, .01)
    # behind you, on this pavement: the vault lights and the open coal hole you came up through, and the warehouse over the office
    vl = [box((1.6, 1.0, .03), (0, -5.0, .07), K.iron, .005)]
    lens = mat('lensglow', (.9, .8, .55), emit=((1, .7, .35), .3))
    for i in range(7):
        for j in range(4): vl.append(cyl(.05, .02, (-.66 + i * .22, -5.33 + j * .22, .09), lens, verts=12))
    hot('vaultlights', *vl)
    ch = [box((.9, .9, .02), (1.6, -4.9, .07), mat('holeblack', (.0, .0, .0), rough=1), 0),
          box((.95, .06, .9), (1.6, -5.36, .5), K.iron, .005, rot=(-.35, 0, 0))]          # the hatch, propped open
    point((1.6, -4.9, -.3), 25, (1, .7, .4), .1)                                        # her lamp, still lit below
    hot('coalhole', *ch)
    hot('warehouse', *facade(K, 0, -7.2, math.pi, 14, 3, 191, door=True, lit_p=.05, stoop=False, door_i=0))
    # across the street: number 13, Celandine's, with its neighbours
    acr = []
    for k in range(-6, 7):
        if k == 0: continue
        acr += facade(K, k * 7.6, 7.2, 0, 7.6, 3 + (abs(k) % 2), 80 + k, door=True, lit_p=.25)
    hot('across', *[o for o in acr if abs(o.location.x) < 12])
    hot('house', *facade(K, 0, 7.2, 0, 7.6, 3, 13, door=True, number='13', lit_p=.55, door_i=-1))
    hot('door13', *DOOR[:-1])
    for k in range(-5, 6):
        if k % 2: gas_lamp(K, k * 11 + 3, 4.8)
        else: gas_lamp(K, k * 11 + 3, -4.8)
    # the ends: down to the wharves, up toward the hill (closed for now)
    hot('towharves', ghost(box((4, 9, 3), (40, 0, 1.5), K.iron, 0)))
    hot('tohill', ghost(box((4, 9, 3), (-40, 0, 1.5), K.iron, 0)))
    street_life(K)
    s.render.use_freestyle = False
    area((0, 0, 30), 300, 40, (.55, .6, .8))
    import room3d; room3d.SNOW_SKIP = tuple(room3d.SNOW_SKIP) + ('rutdark', 'trodden')      # the ruts and footprints were made after the snow fell
    snowify()
    return s

if __name__ == '__main__': main('street1871', build_street1871)
