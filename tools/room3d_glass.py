"""The glasshouse, rebuilt in 3D (16 Dec 2026). Off the kitchen: an iron-and-glass lean-to on a brick knee wall. Every pane is
see-through, so the site's live sky (day, dusk, the real moon) shows through the glass and the roof.

Ahead: foxglove, belladonna, the mandrake, and the thing with tentacles in its big pot (the site's swaying overlay sits on a-tent).
Right: red poppies, wolfsbane, pitcher plants, the seed cabinet with the sowing tray on top (a-tray), the watering can.
Behind: the glazed door back to the kitchen, aloe, feverfew, the sack of bone meal.
Left: the Wardian fern case, the tool board, three potions on the bench, a skull growing moss, seed packets and a trowel.

Run:  python3 tools/room3d_glass.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py glass
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'glass'
W, D, Hh = 4.6, 4.6, 3.4
EYE = (0, 0, 1.55)

def holdout():
    m = bpy.data.materials.new('holdout'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m

def stem(a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(r, d.length, tuple((a + b) / 2), m, verts=8); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o

def leafy(x, y, z, n, size, m, seed, spread=.12, up=.05):
    rnd = random.Random(seed); out = []
    for k in range(n):
        a = k * 2.39 + rnd.random() * .3; r = spread * (.4 + .6 * rnd.random())
        o = sph(size, (x + r * math.cos(a), y + r * math.sin(a), z + up * rnd.random()), m, (1.6, .6, .12)); o.rotation_euler = (rnd.uniform(-.5, .5), -.4, a); out.append(o)
    return out

def build():
    s = reset(); T = gen_textures()
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.35, .4, .5, 1); w.inputs[1].default_value = .8
    s.render.film_transparent = True
    iron = mat('iron', (.06, .09, .07), metal=.5, rough=.45)                 # painted green-black, as they were
    brick = img_wall_mat(brick_png('gbrick', wash=False, seed=41), .9, rough=.85)
    tiles = img_floor_mat(tiles_png('gtiles', n=8), 1.2, rough=.35, coat=.4)
    wood = mat('bench', (.3, .2, .12), rough=.7, tex=T['planks'], scale=.5, amt=.5, bump=.2)
    terracotta = mat('terracotta', (.55, .26, .15), rough=.8); soil = mat('soil', (.06, .04, .03), rough=1)
    leaf = mat('leaf', (.07, .16, .06), rough=.6, sheen=.3, coat=.2); leaf2 = mat('leaf2', (.12, .2, .08), rough=.6, sheen=.3)
    # the panes are real glass now (17 Dec), so the garden outside shows through them; where only sky is behind, the render
    # stays see-through (film_transparent_glass) and the site's live sky shows
    hold = bpy.data.materials.new('pane'); hold.use_nodes = True; _nt = hold.node_tree; _nt.nodes.clear()   # see-through, with only a faint glint of glass
    _tr = _nt.nodes.new('ShaderNodeBsdfTransparent'); _gl = _nt.nodes.new('ShaderNodeBsdfGlossy'); _gl.inputs['Roughness'].default_value = .05
    _mx = _nt.nodes.new('ShaderNodeMixShader'); _mx.inputs['Fac'].default_value = .05; _o = _nt.nodes.new('ShaderNodeOutputMaterial')
    _nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_gl.outputs[0], _mx.inputs[2]); _nt.links.new(_mx.outputs[0], _o.inputs[0]); s.cycles.film_transparent_glass = True
    cyl(400, .05, (0, 0, -.12), mat('garden', (.05, .07, .035), rough=.95, tex=T['nap'], scale=.4, amt=.5, bump=.3), verts=96, bevel=0)
    rg = random.Random(12)
    for k in range(40):   # shrubs and box hedging about the back garden
        a = rg.uniform(0, 2 * math.pi); d = rg.uniform(5, 25); sph(rg.uniform(.4, 1.1), (d * math.cos(a), d * math.sin(a), .2), mat('shrub%d' % (k % 3), (.03 + .01 * (k % 3), .07, .03), rough=.8, sheen=.3), (1, 1, .7))
    for (x, y, L_, rot) in ((0, 18, 40, 0), (0, -18, 40, 0), (-20, 0, 36, math.pi / 2), (20, 0, 36, math.pi / 2)):
        box((L_, .35, 2.4), (x, y, 1.2), brick, 0, rot=(0, 0, rot))       # the garden walls
    box((W, D, .1), (0, 0, -.05), tiles, 0)
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2; KN = .9
    # the knee walls and the glass
    for (nm, sx, sy, along) in (('front', 0, FY, 'x'), ('right', RX, 0, 'y'), ('left', LX, 0, 'y')):
        L = W if along == 'x' else D
        if along == 'x': box((L, .3, KN), (0, sy, KN / 2), brick, 0); box((L + .1, .36, .06), (0, sy, KN + .03), mat('coping', (.5, .48, .45), rough=.7), .01)
        else: box((.3, L, KN), (sx, 0, KN / 2), brick, 0); box((.36, L + .1, .06), (sx, 0, KN + .03), mat('coping', (.5, .48, .45), rough=.7), .01)
        n = 6
        for k in range(n + 1):
            t = -L / 2 + k * L / n
            box((.05, .06, Hh - KN) if along == 'x' else (.06, .05, Hh - KN), (t, sy, (Hh + KN) / 2) if along == 'x' else (sx, t, (Hh + KN) / 2), iron, .005)
        for z in (KN + .9, KN + 1.7, Hh - .05): box((L, .06, .05) if along == 'x' else (.06, L, .05), (0, sy, z) if along == 'x' else (sx, 0, z), iron, .005)
        box((L, .02, Hh - KN) if along == 'x' else (.02, L, Hh - KN), (0, sy + (.04 if sy > 0 else 0), (Hh + KN) / 2) if along == 'x' else (sx + (.04 if sx > 0 else -.04), 0, (Hh + KN) / 2), hold, 0)
    # behind: the house wall, with the glazed door to the kitchen
    box((W, .3, Hh + .5), (0, BY - .15, (Hh + .5) / 2), brick, 0)
    dg = [box((1.05, .08, 2.3), (0, BY + .02, 1.15), mat('doorframe', (.08, .12, .09), rough=.5, coat=.4), .01)]
    for (x0, z0, w_, h_) in ((-.27, 1.5, .4, 1.3), (.27, 1.5, .4, 1.3), (-.27, .5, .4, .8), (.27, .5, .4, .8)):
        dg.append(box((w_, .02, h_ * .8), (x0, BY + .07, z0 + .1), mat('doorglass', (1, .85, .55), emit=((1, .75, .45), 2.2)), 0))
    dg.append(sph(.04, (.42, BY + .1, 1.1), mat('brass', (.75, .52, .2), metal=1, rough=.25)))
    hot('door', *dg)
    point((0, BY + .5, 1.5), 40, (1, .7, .4), .3)
    # the roof: glass sloping up from the front to the house wall, iron ribs
    ang = math.atan2(.9, D)
    box((W, D + .1, .02), (0, 0, Hh + .45), hold, 0, rot=(-ang, 0, 0))
    for k in range(7): box((.05, D + .1, .08), (-W / 2 + k * W / 6, 0, Hh + .4), iron, .005, rot=(-ang, 0, 0))
    for y in (-1.2, 0, 1.2): box((W, .05, .06), (0, y, Hh + .45 - y * math.tan(ang)), iron, .005)
    box((W, .25, .9), (0, FY, Hh + .2), hold, 0)
    # benches round three sides
    for (bx, by, sw, sd) in ((0, FY - .45, 4.0, .6), (RX - .45, .3, .6, 2.6), (LX + .45, .3, .6, 2.6)):
        box((sw, sd, .05), (bx, by, .85), wood, .01)
        for (ax, ay) in ((-1, -1), (1, -1), (-1, 1), (1, 1)): box((.05, .05, .85), (bx + ax * (sw / 2 - .05), by + ay * (sd / 2 - .05), .42), wood, .005)
        box((sw - .1, sd - .1, .03), (bx, by, .25), wood, .005)
    def potted(x, y, z=.875, r=.13, h=.22):
        return [lathe([(0, 0), (r * .7, 0), (r, h), (r * 1.1, h + .02), (r * .95, h + .02)], (x, y, z), terracotta), cyl(r * .9, .02, (x, y, z + h - .01), soil)]
    # ---------------------------------------------------------------- ahead
    fx = potted(-1.6, FY - .45)
    for k in range(3):
        bx_, by_ = -1.6 + .05 * (k - 1), FY - .45 + .03 * k; top = 1.75 + .12 * k
        fx.append(stem((bx_, by_, 1.1), (bx_, by_, top), .01, leaf))
        for j in range(10): fx.append(sph(.028, (bx_ + .025, by_ - .02, 1.3 + j * (top - 1.35) / 10), mat('foxglove', (.62, .22, .5), rough=.5), (1, 1, 1.5)))
    fx += leafy(-1.6, FY - .45, 1.1, 8, .09, leaf, 1)
    hot('foxglove', *fx)
    bd = potted(-.85, FY - .45) + leafy(-.85, FY - .45, 1.2, 14, .07, leaf2, 2, spread=.16, up=.4)
    for k in range(9): bd.append(sph(.018, (-.85 + .12 * math.cos(k * 2.1), FY - .5 + .12 * math.sin(k * 2.1), 1.25 + .04 * k), mat('berry', (.02, .01, .02), rough=.1, coat=1)))
    hot('belladonna', *bd)
    md = potted(-.15, FY - .45, r=.15) + leafy(-.15, FY - .45, 1.1, 10, .1, mat('mandleaf', (.1, .2, .07), rough=.6, sheen=.3), 3, spread=.08, up=.02)
    face = mat('root', (.55, .42, .3), rough=.8, tex=T['woodv'], scale=4, amt=.5, bump=.5)
    md += [sph(.07, (-.15, FY - .55, 1.1), face, (1, .7, 1.1)), sph(.012, (-.17, FY - .61, 1.12), soil), sph(.012, (-.13, FY - .61, 1.12), soil), sph(.014, (-.15, FY - .61, 1.07), soil, (1.4, 1, .7))]
    hot('mandrake', *md)
    tp = [lathe([(0, 0), (.3, 0), (.42, .55), (.46, .6), (.4, .6)], (1.15, FY - .55, 0), mat('urn', (.3, .3, .28), rough=.6, tex=T['stone'], scale=3, amt=.4)), cyl(.38, .03, (1.15, FY - .55, .58), soil)]
    for k in range(0): tp.append(stem((1.15 + .1 * math.cos(k), FY - .55 + .1 * math.sin(k), .6), (1.15 + .35 * math.cos(k * 1.3), FY - .5 + .2 * math.sin(k), 1.0 + .15 * k), .05 - .005 * k, mat('tent', (.25, .12, .22), rough=.35, coat=.6)))
    hot('tentacle', *tp)
    hot('a-tent', ghost(box((.9, .4, 1.5), (1.15, FY - .55, 1.4), iron, 0)))
    # ---------------------------------------------------------------- right
    pp = []
    for k in range(5):
        y = 1.6 - .12 * k; pp.append(stem((RX - .45, y, .9), (RX - .45 + .03 * k, y, 1.35 + .05 * k), .006, leaf))
        pp.append(sph(.05, (RX - .45 + .03 * k, y, 1.37 + .05 * k), mat('poppy', (.85, .06, .05), rough=.5, sheen=.4), (1, 1, .5)))
    pp += [box((.35, .5, .12), (RX - .45, 1.4, .92), soil, .02)]
    hot('poppies', *pp)
    wb = potted(RX - .45, .8)
    for k in range(3):
        y = .8 + .05 * (k - 1); top = 1.55 + .1 * k; wb.append(stem((RX - .45, y, 1.1), (RX - .45, y, top), .008, leaf))
        for j in range(7): wb.append(sph(.03, (RX - .47, y, 1.25 + j * (top - 1.3) / 7), mat('aconite', (.25, .15, .6), rough=.5), (1, 1, 1.3)))
    hot('wolfsbane', *wb)
    pc = potted(RX - .45, .15, r=.16)
    for k in range(6):
        a = k * 1.05; pc.append(cyl(.03, .3 + .05 * (k % 3), (RX - .45 + .07 * math.cos(a), .15 + .07 * math.sin(a), 1.25), mat('pitcher', (.45, .25, .1) if k % 2 else (.5, .12, .1), rough=.4, coat=.5), r2=.05, verts=12, rot=(.15 * math.sin(a), .15 * math.cos(a), 0)))
    hot('pitchers', *pc)
    sc = [box((.55, 1.4, .82), (RX - .4, -.75, .41), mat('cabinet', (.22, .13, .08), rough=.4, coat=.5, tex=T['woodv'], scale=1, amt=.4), .01)]
    for r_ in range(3):
        for c in range(4):
            sc.append(box((.02, .3, .2), (RX - .68, -1.35 + c * .34 + .17, .14 + r_ * .26), mat('drawer', (.28, .17, .1), rough=.45, coat=.4), .005))
            sc.append(sph(.012, (RX - .7, -1.35 + c * .34 + .17, .14 + r_ * .26), mat('pull', (.75, .52, .2), metal=1, rough=.3)))
    hot('cabinet', *sc)
    hot('a-tray', box((.45, 1.0, .08), (RX - .4, -.75, .86), mat('tray', (.3, .2, .12), rough=.7), .01), box((.4, .95, .03), (RX - .4, -.75, .9), soil, 0))
    hot('can', lathe([(.0, 0), (.15, 0), (.16, .3), (.0, .31)], (RX - .45, -1.85, 0), mat('zinc', (.55, .56, .55), metal=.8, rough=.45)),
        cyl(.02, .4, (RX - .62, -1.85, .3), mat('zinc2', (.55, .56, .55), metal=.8, rough=.45), rot=(0, -.9, 0), r2=.035))
    # ---------------------------------------------------------------- behind
    al = potted(-1.5, BY + .45, r=.18, z=0, h=.4)
    # an aloe rosette (21 Dec 2026, Marie: it read as a little house, its leaves pointing the wrong way): thick tapering leaves spring from
    # the crown at the soil and arch up and outward, the inner ones more upright, the outer ones lower; flat on top, toothed in look
    am = mat('aloe', (.24, .4, .3), rough=.35, coat=.4); cx_, cy_, cz_ = -1.5, BY + .45, .43
    for ring, (n_, tilt, Ln) in enumerate(((5, .35, .32), (8, .75, .42), (10, 1.05, .4))):
        for k in range(n_):
            a = k * 2 * math.pi / n_ + ring * .4
            d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
            lf = cyl(.04 - ring * .004, Ln, (cx_ + d.x * Ln / 2, cy_ + d.y * Ln / 2, cz_ + d.z * Ln / 2), am, r2=.003, verts=8)
            lf.scale = (1, .42, 1); lf.rotation_mode = 'QUATERNION'
            lf.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d) @ __import__('mathutils').Quaternion((0, 0, 1), a + math.pi / 2)
            al.append(lf)
    hot('aloe', *al)
    fv = potted(1.5, BY + .45, r=.18, z=0, h=.4) + leafy(1.5, BY + .45, .42, 12, .06, leaf, 5, spread=.15, up=.25)
    for k in range(14): fv += [sph(.025, (1.5 + .16 * math.cos(k * 2.4), BY + .45 + .16 * math.sin(k * 2.4), .6 + .02 * (k % 4)), mat('daisy', (.95, .95, .9), rough=.6), (1, 1, .3)),
                               sph(.01, (1.5 + .16 * math.cos(k * 2.4), BY + .45 + .16 * math.sin(k * 2.4), .61 + .02 * (k % 4)), mat('eye', (.9, .75, .1), rough=.6))]
    hot('feverfew', *fv)
    hot('bonemeal', lathe([(0, 0), (.22, 0), (.25, .35), (.18, .55), (.05, .6)], (.85, BY + .4, 0), mat('sack', (.6, .52, .38), rough=1, tex=T['nap'], scale=3, amt=.4)),
        plane_img(label_png('BONE MEAL', 'finely ground', bg=(215, 200, 170)), .2, .15, (.85, BY + .63, .3), (math.pi / 2, 0, math.pi)))
    # ---------------------------------------------------------------- left
    fc = [box((.5, 1.0, .1), (LX + .45, 1.0, .92), mat('casebase', (.15, .1, .07), rough=.4, coat=.5), .01), box((.48, .98, .5), (LX + .45, 1.0, 1.22), mat('caseglass', (.9, .97, 1), rough=.02, transmission=1), 0)]
    fc.append(cyl(.02, 1.0, (LX + .45, 1.0, 1.55), iron, rot=(math.pi / 2, 0, 0)))
    for k in range(14): o = sph(.12, (LX + .45 + .12 * math.sin(k), .6 + k * .06, 1.05), mat('fern', (.08, .25, .08), rough=.5, sheen=.4), (1.5, .2, .05)); o.rotation_euler = (0, -.6, k * .9); fc.append(o)
    hot('ferns', *fc)
    tb = [box((.03, .8, .6), (LX + .17, -.05, 1.7), wood, .01)]
    for k, c in enumerate(((.5, .5, .52), (.4, .3, .2), (.5, .5, .52), (.6, .55, .45))): tb.append(box((.02, .05, .3 - .03 * k), (LX + .2, -.35 + .2 * k, 1.7), mat('tool%d' % k, c, metal=.6 if k % 2 == 0 else 0, rough=.4), .005))
    hot('tools', *tb)
    pt = []
    for k, c in enumerate(((.6, .1, .3), (.2, .6, .4), (.3, .3, .8))):
        pt += (bottle((LX + .45, -.15 + .12 * k, .875), [(.04, 0), (.045, .09), (.015, .14), (.015, .17)], mat('pglass%d' % k, (.9, .95, 1), rough=.03, transmission=1), mat('potion%d' % k, c, rough=.1, emit=(c, .8)), .7))
    hot('potions', *pt)
    sk = [sph(.08, (LX + .45, -.75, .95), mat('skull', (.78, .72, .58), rough=.55), (.9, 1.1, .95))]
    sk += leafy(LX + .45, -.75, 1.02, 10, .03, mat('moss', (.2, .35, .08), rough=1, sheen=.6), 7, spread=.05, up=.02)
    sk += [sph(.015, (LX + .47 + .02 * k, -.73, 1.06 + .01 * k), mat('yellow', (.95, .8, .1), rough=.5)) for k in range(3)]
    hot('skull', *sk)
    sp = [box((.07, .1, .005), (LX + .45 + .02 * (k % 2), -1.35 + .1 * k, .88 + .003 * k), mat('packet%d' % (k % 3), [(.8, .7, .5), (.6, .5, .4), (.75, .65, .55)][k % 3], rough=.8), 0, rot=(0, 0, .2 * k)) for k in range(6)]
    sp.append(box((.06, .25, .02), (LX + .5, -1.6, .89), mat('trowel', (.5, .5, .52), metal=.7, rough=.4), .005))
    hot('seeds', *sp)
    # light: daylight through the glass, a hanging lantern
    area((0, 0, Hh + 2), 250, 4.5, (.8, .85, 1))
    hot('lantern', cyl(.005, .6, (0, .4, Hh - .1), iron), cyl(.09, .22, (0, .4, Hh - .52), mat('lglass', (1, .8, .5), emit=((1, .72, .4), 5)), verts=6))
    point((0, .4, Hh - .55), 40, (1, .72, .42), .05); lamp_at('lantern', (0, .4, Hh - .52), 1)
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
