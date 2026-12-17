"""The cellar laboratory, rebuilt in 3D (16 Dec 2026). Limewashed brick, flagstones, low joists.

Ahead: the upright zinc slab where the Subject's frame assembles (the bones are the site's own pieces, laid over it), the
operating lamp, the chalkboard tally, the electrical panel (its great lever is a separate piece that moves), and iron rings let into
the flagstones either side of the slab with chains and open shackles (Marie: prominent, on the floor).
Right: the induction coil, three shelves for the twelve jars of the works (the jars are the site's own pieces), the copper alembic.
Behind: the stairs up to the hall, the arched door to Atticus's tunnels, chained; and the lab kit on its pegs (Marie, 16 Dec):
a long holland lab coat, a leather apron, gauntlets, goggles, two face shields, and wader boots "for reasons that won't be explained".
Left: the workbench: the instrument rack, the retort over its spirit lamp, scales, the ether bottle and mask, the mortar, a
bleeding bowl, a shelf of books, a stone demijohn, the crate of parts to follow.

Run:  python3 tools/room3d_lab.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py lab
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_blender as PB

ROOM = 'lab'
W, D, Hh = 6.0, 6.0, 3.0
EYE = (0, -.2, 1.55)

def build():
    s = reset(); T = gen_textures()
    brick = img_wall_mat(brick_png(), .55, rough=.85)
    flags = img_floor_mat(flag_png(), .3, rough=.6, coat=.2)
    joist = mat('joist', (.12, .07, .04), rough=.7, tex=T['wood'], scale=.8, amt=.5)
    wood = mat('wood', (.22, .14, .08), rough=.6, tex=T['woodv'], scale=.9, amt=.45)
    zinc = mat('zinc', (.5, .52, .52), metal=.9, rough=.35, tex=T['scratch'], scale=2, amt=.25)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15, bump=.02)
    copper = mat('copper', (.75, .35, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.2)
    glass = mat('glass', (.9, .97, 1), rough=.02, transmission=1)
    slate = mat('slate', (.07, .09, .08), rough=.8, tex=T['plaster'], scale=2, amt=.3)
    leather = mat('leather', (.25, .14, .07), rough=.6, tex=T['nap'], scale=3, amt=.2, coat=.2)
    rubber = mat('rubber', (.03, .03, .03), rough=.4, coat=.6)
    holland = mat('holland', (.72, .66, .52), rough=.85, sheen=.3)
    paper = mat('paper', (.86, .8, .66), rough=.9)
    # ---------------------------------------------------------------- the cellar: brick walls, flagstones, joists
    box((W, D, .1), (0, 0, -.05), flags, 0)
    box((W, D, .1), (0, 0, Hh + .05), mat('boards', (.15, .1, .06), rough=.8, tex=T['planks'], scale=.4, amt=.5), 0)
    for (sx, sy, along) in ((0, D / 2, 'x'), (0, -D / 2, 'x'), (W / 2, 0, 'y'), (-W / 2, 0, 'y')):
        L = W if along == 'x' else D
        box((L, .1, Hh) if along == 'x' else (.1, L, Hh), (0 if along == 'x' else sx + (.05 if sx > 0 else -.05), sy + (.05 if sy > 0 else -.05) if along == 'x' else 0, Hh / 2), brick, 0)
        box((L, .12, .25) if along == 'x' else (.12, L, .25), (0 if along == 'x' else sx * .99, sy * .99 if along == 'x' else 0, .12), mat('damp', (.08, .1, .07), rough=.9), .01)
    for k in range(7): box((.18, D, .24), (-W / 2 + .4 + k * (W - .8) / 6, 0, Hh - .12), joist, .02)
    # ---------------------------------------------------------------- ahead: the slab, the lamp, the chalkboard, the panel
    FY = D / 2
    slab = [box((1.0, .08, 2.05), (0, FY - .7, 1.2), zinc, .02, rot=(.12, 0, 0))]
    for sx in (-1, 1): slab.append(box((.06, .12, 2.1), (sx * .53, FY - .68, 1.2), wood, .01, rot=(.12, 0, 0)))
    slab.append(box((.8, .3, .12), (0, FY - .65, .12), iron, .01)); slab.append(cyl(.06, .3, (0, FY - .6, .3), iron))
    slab.append(cyl(.08, .03, (.6, FY - .66, 1.1), iron, rot=(0, math.pi / 2, 0))); slab.append(box((.03, .03, .2), (.63, FY - .6, 1.0), iron, .004, rot=(.6, 0, 0)))
    hot('slab', slab[0])
    hot('slabframe', *slab)
    lamp = [cyl(.01, .6, (0, FY - 1.0, Hh - .3), iron), lathe([(.3, 0), (.26, .05), (.12, .2), (.04, .26)], (0, FY - 1.0, Hh - .86), mat('lampgreen', (.12, .25, .18), rough=.4, coat=.6))]
    lamp.append(sph(.05, (0, FY - 1.0, Hh - .88), mat('bulb', (1, .9, .7), emit=((1, .85, .6), 25))))
    point((0, FY - 1.05, Hh - .95), 70, (1, .9, .72), .1); lamp_at('lamp', (0, FY - 1.0, Hh - .9), 1.5)
    hot('lamp', *lamp)
    ch = [box((1.0, .05, 1.35), (-1.9, FY - .03, 1.55), wood, .015), box((.88, .02, 1.23), (-1.9, FY - .055, 1.55), slate, 0)]
    hot('chalk', ch[1]); hot('chalkboard', *ch)
    pn = [box((1.0, .2, 1.6), (1.9, FY - .1, 1.45), mat('panel', (.12, .08, .06), rough=.4, coat=.5), .01)]
    for k, dx in enumerate((-.25, .25)):
        pn.append(cyl(.12, .04, (1.9 + dx, FY - .21, 1.9), brass, rot=(math.pi / 2, 0, 0))); pn.append(cyl(.1, .01, (1.9 + dx, FY - .235, 1.9), paper, rot=(math.pi / 2, 0, 0)))
        pn.append(box((.006, .005, .08), (1.9 + dx + .02, FY - .24, 1.92), iron, 0, rot=(0, .6 + k, 0)))
    for k in range(4): pn.append(sph(.025, (1.6 + k * .2, FY - .22, 1.55), brass))
    pn.append(plane_img(label_png('DANGER', 'VOLTS', bg=(180, 150, 90), fg=(90, 10, 10), w=260, h=110), .3, .12, (1.9, FY - .205, .8), (math.pi / 2, 0, 0)))
    hot('panel', *pn)
    rings = []
    def floor_ring(cx, cy, ang, n, seed):
        before = set(bpy.data.objects)
        cyl(.14, .03, (cx, cy, .015), iron, verts=6)
        bpy.ops.mesh.primitive_torus_add(major_radius=.045, minor_radius=.016, location=(cx, cy, .05), rotation=(math.pi / 2, 0, ang)); bpy.context.active_object.data.materials.append(iron)
        PB.ring(iron, (cx + .15 * math.cos(ang), cy + .15 * math.sin(ang), .022), R=.14, r=.022, rot=(0, math.radians(6), ang))
        rr = random.Random(seed); pts = [(cx + .3 * math.cos(ang), cy + .3 * math.sin(ang), .02)]; a = ang
        for k in range(n): a += rr.uniform(-.45, .45); pts.append((pts[-1][0] + .14 * math.cos(a), pts[-1][1] + .14 * math.sin(a), .02))
        PB.chain(iron, pts, R=.055, r=.014)
        PB.shackle_open(iron, (pts[-1][0] + .12 * math.cos(a), pts[-1][1] + .12 * math.sin(a), .02), (math.radians(90), 0, a), R=.09, band=.045, open_ang=55)
        return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    hot('ring1', *floor_ring(-.85, FY - 1.0, math.radians(200), 4, 1))
    hot('ring2', *floor_ring(.85, FY - 1.0, math.radians(-20), 4, 2))
    hot('ring3', *floor_ring(-.6, FY - 2.1, math.radians(250), 4, 3))
    # ---------------------------------------------------------------- right: the coil, the shelves of jars, the alembic
    RX = W / 2
    coil = [cyl(.25, .5, (RX - .5, -1.8, .25), wood), cyl(.13, 1.1, (RX - .5, -1.8, 1.05), copper), lathe([(.0, 0), (.32, .02), (.32, .1), (.0, .12)], (RX - .5, -1.8, 1.62), mat('torus', (.7, .7, .72), metal=1, rough=.2))]
    for k in range(30): coil.append(cyl(.135, .012, (RX - .5, -1.8, .55 + k * .036), copper))
    hot('coil', *coil)
    sh = []
    for k, z in enumerate((2.15, 1.6, 1.05)):
        o = box((.32, 2.2, .04), (RX - .17, .9, z), wood, .006); sh.append(o)
        g = box((.05, 2.1, .3), (RX - .3, .9, z + .17), glass, 0); g.hide_render = True; hot('shelf%d' % (k + 1), g)
        for sy in (-.15, 1.95): sh.append(box((.3, .03, .1), (RX - .17, sy, z - .07), iron, .004, rot=(math.pi / 4, 0, 0)))
    sh.append(plane_img(label_png('THE WORKS', 'keep cool', w=360, h=90), .5, .12, (RX - .02, .9, 2.48), (math.pi / 2, 0, -math.pi / 2)))
    hot('workslabel', sh[-1]); hot('shelves', *sh)
    al = [box((.6, .6, .5), (RX - .55, -.7, .25), img_floor_mat(brick_png('brick2', wash=False, seed=9), 1.4, rough=.9, coat=0), .02)]
    al.append(box((.3, .02, .2), (RX - .55, -1.01, .22), mat('fire', (1, .45, .1), emit=((1, .45, .1), 8)), .01)); point((RX - .55, -1.1, .3), 6, (1, .5, .15), .1)
    al.append(sph(.22, (RX - .55, -.7, .72), copper)); al.append(cyl(.06, .2, (RX - .55, -.7, .98), copper)); al.append(sph(.16, (RX - .55, -.7, 1.15), copper, (1, 1, .8)))
    al.append(cyl(.02, .7, (RX - .75, -.95, .95), copper, rot=(.9, 0, .7)))
    hot('alembic', *al)
    # ---------------------------------------------------------------- behind: the stairs up, the tunnel door, the lab kit
    BY = -D / 2
    # the stairs climb along the back wall to the hatch into the hall (16 Dec: moved aside, so they don't fill the view)
    st = []; n = 11; rise = Hh / n
    for k in range(n):
        x = -.9 + k * .26; z = (k + 1) * rise
        st.append(box((.27, .8, .05), (x, BY + .5, z), wood, .006)); st.append(box((.02, .8, rise), (x - .13, BY + .5, z - rise / 2), wood, .002))
    st.append(box((3.2, .06, .22), (.4, BY + .92, Hh / 2), wood, .01, rot=(0, -math.atan2(Hh, 2.86), 0)))
    for k in range(0, n, 2): st.append(cyl(.015, .9, (-.9 + k * .26, BY + .9, (k + 1) * rise + .45), wood))
    st.append(box((3.2, .05, .05), (.4, BY + .9, Hh / 2 + .9), wood, .01, rot=(0, -math.atan2(Hh, 2.86), 0)))
    st.append(box((.9, .9, .05), (1.75, BY + .5, Hh - .02), mat('hatchlight', (1, .85, .6), emit=((1, .8, .55), 3)), 0)); point((1.75, BY + .5, Hh - .3), 20, (1, .8, .55), .3)
    hot('stairs', *st)
    td = [box((1.0, .1, 1.9), (-2.1, BY + .05, .95), mat('arch', (.1, .07, .05), rough=.6, tex=T['woodv'], scale=1, amt=.5), .01)]
    td.append(cyl(.5, .1, (-2.1, BY + .05, 1.9), td[0].data.materials[0], rot=(math.pi / 2, 0, 0)))
    for z in (.5, 1.4): td.append(box((1.0, .03, .06), (-2.1, BY + .12, z), iron, .004))
    before = set(bpy.data.objects); PB.chain(iron, [(-2.55, BY + .15, 1.5), (-2.1, BY + .18, .95), (-1.65, BY + .15, 1.5)], R=.04, r=.01)
    td += [o for o in bpy.data.objects if o not in before]; td.append(box((.1, .04, .13), (-2.1, BY + .2, .86), brass, .01))
    hot('tunneldoor', *td)
    kit = [box((1.5, .04, .1), (2.05, BY + .02, 1.95), wood, .01)]
    for k in range(5): kit.append(sph(.025, (1.45 + k * .3, BY + .07, 1.97), brass))
    kit += hung_coat((1.45, BY + .2, 1.95), (.7, .64, .5), length=1.25, sheen=.2, lining=(.6, .55, .45))     # the holland lab coat
    ap = box((.5, .02, 1.0), (1.75, BY + .08, 1.42), leather, .02); kit.append(ap)                             # the leather apron
    kit.append(box((.5, .015, .02), (1.75, BY + .08, 1.94), leather, 0))
    for k, x in enumerate((2.05, 2.25)):                                                                       # two face shields
        kit.append(box((.26, .01, .3), (x, BY + .12 + k * .02, 1.72), mat('shield%d' % k, (.85, .9, .8), rough=.05, transmission=.85), .01))
        kit.append(cyl(.14, .03, (x, BY + .12 + k * .02, 1.88), leather, rot=(math.pi / 2, 0, 0)))
    kit.append(cyl(.035, .03, (2.5, BY + .1, 1.85), brass, rot=(math.pi / 2, 0, 0))); kit.append(cyl(.035, .03, (2.58, BY + .1, 1.85), brass, rot=(math.pi / 2, 0, 0)))
    kit.append(box((.4, .01, .015), (2.54, BY + .09, 1.92), leather, 0))                                      # goggles
    for sx in (-.06, .06): kit.append(cyl(.05, .45, (2.54 + sx, BY + .13, 1.5), leather, r2=.04))             # gauntlets
    for sx in (2.25, 2.45):                                                                                    # the waders, standing
        kit.append(cyl(.09, 1.15, (sx, BY + .35, .62), rubber, r2=.075)); kit.append(box((.16, .28, .1), (sx, BY + .43, .05), rubber, .03))
    hot('labkit', *kit)
    # ---------------------------------------------------------------- left: the workbench
    LX = -W / 2
    wb = [box((.75, 3.2, .06), (LX + .4, .5, .92), wood, .01)] + [box((.06, .06, .9), (LX + .4 + sx, .5 + sy, .45), wood, .006) for sx in (-.3, .3) for sy in (-1.5, 1.5)]
    hot('bench', *wb)
    rack = [box((.04, 2.2, .5), (LX + .03, .5, 1.75), mat('board', (.25, .15, .08), rough=.7), .01)]
    rack.append(plane_img(os.path.join(TEX, 'instruments.png') if os.path.exists(os.path.join(TEX, 'instruments.png')) else label_png('SURGERY'), 2.1, .48, (LX + .055, .5, 1.75), (math.pi / 2, 0, math.pi / 2)))
    hot('rack', *rack)
    bks = bookcase(-.6, 1.6, LX + .02, 'y', 2.15, 2.7, 1, wood, 51, depth=.25); hot('books', *bks)
    rt = [lathe([(.02, 0), (.025, .05), (.02, .08)], (LX + .45, -.6, .95), iron), sph(.09, (LX + .45, -.6, 1.15), glass), cyl(.015, .35, (LX + .45, -.45, 1.22), glass, rot=(-1.1, 0, 0))]
    rt.append(sph(.08, (LX + .45, -.6, 1.13), mat('purple', (.5, .1, .6), rough=.05, transmission=.7, emit=((.5, .1, .6), .5)), (1, 1, .6)))
    rt.append(sph(.01, (LX + .45, -.6, 1.0), mat('blue', (.3, .5, 1), emit=((.3, .5, 1), 15)), (1, 1, 2)))
    hot('retort', *rt)
    sc = [box((.25, .15, .03), (LX + .45, -.1, .96), brass, .004), cyl(.008, .3, (LX + .45, -.1, 1.1), brass), box((.4, .01, .01), (LX + .45, -.1, 1.25), brass, 0)]
    for sy in (-.2, .2): sc.append(cyl(.07, .015, (LX + .45, -.1 + sy, 1.08), brass))
    hot('scales', *sc)
    et = bottle((LX + .45, .35, .95), [(.05, 0), (.05, .15), (.02, .2), (.02, .24), (0, .24)], mat('brownglass', (.45, .22, .08), rough=.05, transmission=.9), mat('ether', (.9, .9, .8), rough=.02, transmission=.95), .6,
                label_png('ETHER', bg=(232, 220, 190), fg=(90, 10, 10)), (.07, .06))
    hot('ether', *et)
    mk = [cyl(.08, .06, (LX + .45, .7, .99), mat('gauze', (.92, .9, .85), rough=.9), r2=.04)]
    for k in range(6): mk.append(cyl(.003, .12, (LX + .45 + .06 * math.cos(k), .7 + .06 * math.sin(k), 1.0), iron, rot=(.4 * math.sin(k), .4 * math.cos(k), 0)))
    hot('mask', *mk)
    mo = [lathe([(.06, 0), (.08, .02), (.09, .08), (.07, .1), (0, .1)], (LX + .45, 1.2, .95), mat('stoneware', (.75, .72, .65), rough=.6)), cyl(.015, .18, (LX + .48, 1.2, 1.1), mat('pestle', (.8, .78, .7), rough=.6), rot=(.4, 0, 0))]
    hot('mortar', *mo)
    rl = [box((.6, .3, .1), (LX + .45, 1.8, .99), mat('roll', (.25, .12, .07), rough=.6), .02)]
    for k in range(6): rl.append(cyl(.006, .2, (LX + .45 - .25 + k * .1, 1.8, 1.05), mat('steel', (.75, .76, .78), metal=1, rough=.2), rot=(math.pi / 2, 0, 0)))
    hot('roll', *rl)
    bw = [cyl(.12, .05, (LX + .08, -1.6, 1.6), mat('pewter', (.45, .45, .44), metal=.9, rough=.35), rot=(0, math.pi / 2, 0)), cyl(.006, .2, (LX + .05, -1.6, 1.78), iron)]
    hot('bowl', *bw)
    dj = [sph(.22, (LX + .45, -1.3, .25), mat('demijohn', (.6, .55, .45), rough=.55, coat=.3), (1, 1, 1.1)), cyl(.07, .15, (LX + .45, -1.3, .5), mat('dj2', (.55, .5, .4), rough=.55))]
    dj.append(plane_img(label_png('AQUA VITAE'), .2, .14, (LX + .45 + .23, -1.3, .26), (math.pi / 2, 0, math.pi / 2)))
    hot('demijohn', *dj)
    cr = [box((.6, .8, .55), (LX + .45, 1.3, .28), mat('crate', (.45, .34, .2), rough=.8, tex=T['woodv'], scale=1, amt=.4), .01)]
    for sy in (-1, 1): cr.append(box((.02, .9, .06), (LX + .76, 1.3, .28), mat('slat', (.35, .25, .15), rough=.8), .004, rot=(sy * .6, 0, 0)))
    cr.append(plane_img(label_png('THE SUBJECT', 'parts to follow'), .34, .17, (LX + .77, 1.3, .3), (math.pi / 2, 0, math.pi / 2)))
    hot('crate', *cr)
    # ---------------------------------------------------------------- light: the operating lamp is the key light; a little fill
    area((0, 0, Hh - .1), 120, 4.5, (1, .85, .7)); area((0, -2.4, 2.0), 30, 3, (1, .8, .6), rot=(math.pi / 2, 0, 0))
    point((LX + .6, .5, 1.8), 14, (1, .75, .5), .2)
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
