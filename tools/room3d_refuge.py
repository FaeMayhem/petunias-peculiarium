"""Petunia's refuge office under Archway Street (24 Dec 2026, Marie). Two rooms from one script:

  refuge1871  the winter of 1871: her refuge when she left her family. A coal vault under the pavement, lit from above through vault
              lights; a cot, crates of salvaged work, a cold stove, a lamp; the lease pinned up, signed only "C." (Marie: the owner is
              Celandine; Petunia knows the initial and won't say so); a bricked arch in the back wall with one brick loose. Steps up to
              the coal hole and the street.
  refuge      today: the same vault after 150 years of her. Wiring on porcelain knobs, grimed glass, tall filing cabinets, a chaise
              where the cot was, the old work table under the newer one, the lease still pinned up. The arch is open onto the tunnel.

Real anchor: the glass bricks at the end of Archway Street are vault lights, set in pavements over coal vaults like this one
(Marie's tunnel directory: most North End "smuggler tunnels" turn up on the Sanborn maps as coal vaults and ash passages).

Run:  python3 tools/room3d_refuge.py refuge1871|refuge [face ...] [--quick] [--hot-only]  then  python3 tools/rooms_finish.py <room>
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'refuge' if 'refuge' in sys.argv[1:2] else 'refuge1871'
NOW = ROOM == 'refuge'
W, D, Hh = 3.8, 4.4, 2.35
EYE = (0, -.3, 1.5)

def build():
    s = reset(); T = gen_textures(); rnd = random.Random(1871 if not NOW else 2026)
    brick = img_wall_mat(brick_png('refbrick', wash=False, seed=1871), .9, rough=.92)
    sooty = mat('soot', (.06, .05, .045), rough=1, tex=T['stone'], scale=3, amt=.4)
    floor = mat('flags', (.3, .28, .25), rough=.9, tex=T['plaster'], scale=1.5, amt=.55, bump=.4)
    oak = mat('oak', (.22, .13, .07), rough=.6, tex=T['woodv'], scale=1, amt=.5, bump=.2)
    pine = mat('pine', (.45, .33, .2), rough=.8, tex=T['wood'], scale=1.2, amt=.5, bump=.25)
    iron = mat('iron', (.05, .05, .05), rough=.55, metal=.7, tex=T['scratch'], scale=3, amt=.3)
    brass = mat('brass', (.7, .52, .24), rough=.3, metal=1)
    paper = mat('paper', (.82, .76, .6), rough=.9); paper2 = mat('paper2', (.7, .64, .5), rough=.9)
    glass = mat('glass', (.85, .88, .85), rough=.05, transmission=.9)
    linen = mat('linen', (.62, .58, .5), rough=.95, sheen=.5); wool = mat('wool', (.25, .12, .1), rough=1, sheen=.5)
    FY, BY, RX, LX = D / 2, -D / 2, W / 2, -W / 2
    # ------------------------------------------------ the vault: brick walls, a shallow brick barrel overhead, flags underfoot
    box((W, D, .1), (0, 0, -.05), floor, 0)
    if NOW:
        bw = box((W, .3, Hh + .6), (0, BY - .15, Hh / 2), brick, 0)
        cut = box((1.0, 1.0, 1.25), (0, BY - .15, .625), brick, 0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.5, depth=1.0, location=(0, BY - .15, 1.25), rotation=(math.pi / 2, 0, 0)); cut2 = bpy.context.active_object
        for c in (cut, cut2):
            md = bw.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; c.hide_render = True; c.hide_viewport = True
        box((1.1, 3.2, .05), (0, BY - 1.9, -.02), floor, 0)
        for sx in (-1, 1): box((.1, 3.2, 1.3), (sx * .55, BY - 1.9, .65), sooty, 0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.55, depth=3.2, end_fill_type='NOTHING', location=(0, BY - 1.9, 1.25), rotation=(math.pi / 2, 0, 0))
        bpy.context.active_object.data.materials.append(sooty)
        box((1.1, .1, 1.9), (0, BY - 3.5, .95), sooty, 0)
    for (sz, loc) in (((W, .3, Hh + .6), (0, FY + .15, Hh / 2)), ((W, .3, Hh + .6), (0, BY - .15, Hh / 2)) if not NOW else ((.01, .01, .01), (0, 0, -5)),
                      ((.3, D, Hh + .6), (RX + .15, 0, Hh / 2)), ((.3, D, Hh + .6), (LX - .15, 0, Hh / 2))):
        box(sz, loc, brick, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=3.2, depth=D + .2, end_fill_type='NOTHING', location=(0, 0, Hh - 3.2 + .45), rotation=(math.pi / 2, 0, 0))
    v = bpy.context.active_object; v.data.materials.append(brick)
    bpy.ops.object.modifier_add(type='SOLIDIFY'); v.modifiers[-1].thickness = .15; v.modifiers[-1].offset = 1
    # vault lights: a grid of glass lenses in an iron plate, in the barrel near the street end, daylight above
    vl = []
    zt = Hh + .38
    vl.append(box((1.6, 1.1, .05), (0, FY - .75, zt), iron, .005))
    lens = mat('lens', (.7, .78, .8), rough=.15, emit=((.7, .76, .82), .9 if not NOW else .6))
    if NOW: lens = mat('lensgrime', (.45, .48, .44), rough=.4, emit=((.5, .55, .52), .45))
    for i in range(7):
        for j in range(5):
            vl.append(cyl(.055, .06, (-.66 + i * .22, FY - 1.2 + j * .22, zt - .01), lens, verts=12))
    hot('vaultlights', *vl)
    area((0, FY - .75, zt + .3), 220 if not NOW else 120, 1.4, (.8, .87, 1.0), rot=(math.pi, 0, 0))
    # ------------------------------------------------ ahead (front, the street side): the steps up to the coal hole
    st = [box((1.0, .3, .19 * (k + 1)), (1.0, FY - 2.0 + k * .28, .095 * (k + 1)), floor, .01) for k in range(7)]
    st.append(box((1.1, .9, .05), (1.0, FY - .05, Hh + .1), iron, .005))                        # the coal-hole hatch, overhead
    area((1.0, FY - .1, Hh + .5), 40, .6, (.8, .87, 1), rot=(math.pi, 0, 0))
    hot('steps', *st)
    sign_m = mat('enamelblk', (.03, .03, .03), rough=.4, coat=.3); white = mat('white', (.88, .85, .78), rough=.4)
    hot('steps-sign', box((.95, .02, .16), (1.0, FY - .02, 1.95), sign_m, .004),
        text('UP TO THE STREET' if not NOW else 'ARCHWAY ST.', (1.0, FY - .035, 1.92), (math.pi / 2, 0, 0), .085, white))
    # a heap of coal against the front wall, left of the steps: a mound of broken, angular lumps (26 Dec 2026, Marie: the old
    # scattered round balls "look like horse turds"). Real house coal is fist-sized and smaller, split along flat glassy faces,
    # dull black with glints; it lies in a cone below the chute with a few strays rolled out onto the flags.
    coal = mat('coal', (.012, .012, .012), rough=.42, coat=.3); cx_, cy_ = -.95, FY - .42
    hw, hd, hh = (.72, .5, .42) if not NOW else (.42, .3, .2)             # the heap's half-width, half-depth and height
    def lump(r, loc):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=loc, rotation=(rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        o = bpy.context.active_object
        for v in o.data.vertices: v.co = v.co * rnd.uniform(.6, 1.25)   # knock the facets in and out: broken, not polished
        o.scale = (rnd.uniform(.7, 1.3), rnd.uniform(.7, 1.3), rnd.uniform(.5, .9))
        o.data.materials.append(coal); return o
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(cx_, cy_, -.04)); mound = bpy.context.active_object
    for v in mound.data.vertices: v.co = v.co * rnd.uniform(.9, 1.08)     # the body of the heap under the lumps, itself lumpy
    mound.scale = (hw, hd, hh); mound.data.materials.append(coal); cl = [mound]
    for _ in range(260 if not NOW else 110):                                # lumps lying on the slope of the mound and round its skirt
        a = rnd.uniform(0, 6.28); t = math.sqrt(rnd.random()) * 1.08
        x, y = cx_ + hw * t * math.cos(a), cy_ + hd * t * math.sin(a)
        z = -.03 + hh * math.sqrt(max(0, 1 - t * t)) + .02
        cl.append(lump(rnd.uniform(.028, .075), (x, min(y, FY - .05), z)))
    for _ in range(14 if not NOW else 9):                                   # strays rolled out onto the flags
        a = rnd.uniform(0, 6.28); t = 1 + rnd.uniform(.1, .7)
        cl.append(lump(rnd.uniform(.02, .05), (cx_ + hw * t * math.cos(a), min(cy_ + hd * t * math.sin(a), FY - .06), .03)))
    if not NOW:                                                             # the coal shovel, stuck in the heap
        shv = mat('shovelwood', (.4, .3, .18), rough=.8, tex=T['wood'], scale=1.5, amt=.5)
        cl.append(box((.2, .02, .28), (cx_ - .25, cy_ + .05, hh + .1), iron, .003, rot=(-.5, 0, .4)))
        cl.append(cyl(.015, .9, (cx_ - .34, cy_ + .27, hh + .54), shv, rot=(-.5, 0, .4), verts=12))
    hot('coal', *cl)
    # ------------------------------------------------ behind (back): the arch, bricked up with one brick loose, or open
    ar = []
    bpy.ops.mesh.primitive_torus_add(major_radius=.55, minor_radius=.08, location=(0, BY + .02, 1.25), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(mat('archstone', (.42, .38, .33), rough=.85, tex=T['stone'], scale=2, amt=.5)); ar.append(o)
    for sx in (-1, 1): ar.append(box((.16, .16, 1.25), (sx * .55, BY + .02, .625), mat('archstone2', (.42, .38, .33), rough=.85), .01))
    if not NOW:
        fill = img_wall_mat(brick_png('refbrick2', wash=False, seed=1906), .9, rough=.95)
        ar.append(box((1.02, .06, 1.25), (0, BY + .06, .625), fill, 0))
        fillm = mat('fillbrick', (.36, .2, .14), rough=.95, tex=T['stone'], scale=4, amt=.6, bump=.5)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.51, depth=.06, location=(0, BY + .04, 1.25), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.active_object; o.data.materials.append(fillm); ar.append(o)
        ar.append(box((.22, .1, .07), (.12, BY + .13, .93), fill, .005, rot=(0, 0, .12)))             # the loose brick, pulled out a little
        ar.append(box((.2, .02, .06), (.12, BY + .095, .93), sooty, 0))
    else:
        for k in range(4): ar.append(box((.22, .1, .07), (-.3 + k * .16, BY + .3, .035), brick, .005, rot=(0, 0, rnd.uniform(-.6, .6))))
        point((0, BY - 3.0, .9), 10, (1, .6, .3), .1)                                                    # far off, a lamp in the tunnel
    hot('arch', *ar)
    # ------------------------------------------------ left: the cot (1871) or the chaise (today)
    if not NOW:
        ct = [box((.75, 1.85, .05), (LX + .5, -.3, .42), linen, .02)]
        for (ox, oy) in ((-.33, -.88), (.33, -.88), (-.33, .88), (.33, .88)):
            ct.append(cyl(.015, .42, (LX + .5 + ox, -.3 + oy, .21), iron, rot=(0, (1 if ox > 0 else -1) * .25, 0)))
        ct.append(box((.78, 1.2, .06), (LX + .5, -.05, .47), wool, .03))
        ct.append(box((.5, .32, .12), (LX + .5, -1.0, .5), linen, .04))
        ct.append(box((.4, .3, .06), (LX + .5, .55, .48), mat('folded', (.18, .16, .14), rough=1), .02))   # her black dress, folded
        hot('cot', *ct)
    else:
        ch = [box((.7, 1.7, .32), (LX + .45, -.3, .3), mat('velvet', (.28, .06, .08), rough=.8, sheen=.8), .06)]
        ch.append(box((.18, .7, .7), (LX + .2, -.95, .55), mat('velvet2', (.28, .06, .08), rough=.8, sheen=.8), .08, rot=(0, -.2, 0)))
        for (ox, oy) in ((-.28, -.75), (.28, -.75), (-.28, .5), (.28, .5)): ch.append(cyl(.025, .14, (LX + .45 + ox, -.3 + oy, .07), oak))
        ch.append(box((.5, .4, .04), (LX + .5, .1, .48), wool, .02))
        hot('chaise', *ch)
        # the cot, folded against the wall behind it
        hot('cot', box((.08, 1.7, .7), (LX + .06, .9, .38), linen, .01), cyl(.012, .7, (LX + .1, .1, .38), iron), cyl(.012, .7, (LX + .1, 1.7, .38), iron))
    # crates of salvaged work along the left wall by the arch
    cr = []
    for k, (x, y, z) in enumerate(((LX + .35, BY + .45, .2), (LX + .35, BY + .45, .6), (LX + .9, BY + .4, .2))):
        cr.append(box((.5, .4, .4), (x, y, z), pine, .01))
        for j in range(3): cr.append(box((.51, .41, .02), (x, y, z - .15 + j * .15), mat('slat', (.36, .26, .15), rough=.8), 0))
    for k in range(9): cr.append(box((.22, .3, .015), (LX + .35 + rnd.uniform(-.1, .1), BY + .45, .82 + k * .012), paper if k % 2 else paper2, .002, rot=(0, 0, rnd.uniform(-.3, .3))))
    hot('crates', *cr)
    # ------------------------------------------------ right: the work table(s), instruments, the stove, the lease
    # the table runs along the right wall from the back toward the street, stopping short of the steps (26 Dec 2026, Marie: it
    # was clipping through the stairwell). TY is its centre; the lease, lamp and instruments go with it.
    tx = RX - .5; TY = -.75
    tb = [box((.8, 1.6, .06), (tx, TY, .78), oak, .01)]
    for (ox, oy) in ((-.33, -.72), (.33, -.72), (-.33, .72), (.33, .72)): tb.append(box((.06, .06, .75), (tx + ox, TY + oy, .375), oak, .005))
    if NOW: tb.append(box((.85, 1.7, .05), (tx, TY, .84), mat('newtop', (.12, .08, .05), rough=.4, coat=.3), .01))   # the newer top laid over the old
    hot('table', *tb)
    T0 = .87 if NOW else .81
    ins = []
    for k in range(6):                                                         # bottles, a retort, a microscope
        x, y = tx + rnd.uniform(-.3, .25), TY + rnd.uniform(-.65, .1)
        h = rnd.uniform(.12, .26)
        ins.append(lathe([(0, 0), (.035, 0), (.04, h * .6), (.015, h * .8), (.013, h), (0, h)], (x, y, T0), glass))
        ins.append(cyl(.03, h * .4, (x, y, T0 + h * .2), mat('liq%d' % k, [(.3, .05, .03), (.15, .25, .08), (.2, .15, .05)][k % 3], rough=.1)))
    mic = [cyl(.05, .02, (tx + .1, TY + .45, T0 + .01), brass), cyl(.012, .22, (tx + .1, TY + .48, T0 + .13), brass, rot=(.25, 0, 0)), cyl(.018, .12, (tx + .1, TY + .43, T0 + .26), brass, rot=(.3, 0, 0))]
    ins += mic
    for k in range(5): ins.append(box((.21, .28, .004), (tx - .1 + rnd.uniform(-.1, .1), TY + .2 + rnd.uniform(-.1, .2), T0 + .002 + k * .002), paper, .001, rot=(0, 0, rnd.uniform(-.4, .4))))
    hot('instruments', *ins)
    # the lamp: an oil lamp in 1871, an electric one today, its flex looped along porcelain knobs
    if not NOW:
        lp = [lathe([(.06, 0), (.03, .02), (.02, .12), (.06, .16), (.065, .2), (.04, .23), (0, .23)], (tx - .2, TY + .65, T0), glass),
              lathe([(.035, 0), (.04, .05), (.03, .2), (.025, .22), (0, .22)], (tx - .2, TY + .65, T0 + .23), glass),
              sph(.012, (tx - .2, TY + .65, T0 + .29), mat('flame', (1, .75, .35), emit=((1, .62, .25), 9)), (1, 1, 2))]
        point((tx - .2, TY + .65, T0 + .32), 22, (1, .66, .3), .03)
    else:
        lp = [cyl(.07, .02, (tx - .2, TY + .65, T0 + .01), brass), cyl(.01, .35, (tx - .2, TY + .65, T0 + .18), brass),
              lathe([(0, 0), (.14, -.02), (.16, -.1), (0, -.1)], (tx - .2, TY + .65, T0 + .45), mat('greenshade', (.05, .25, .12), rough=.2, coat=.6)),
              sph(.03, (tx - .2, TY + .65, T0 + .38), mat('bulb', (1, .85, .55), emit=((1, .8, .5), 10)))]
        point((tx - .2, TY + .65, T0 + .36), 30, (1, .8, .55), .04)
        for k in range(6): lp.append(cyl(.015, .03, (RX - .02, -1.6 + k * .55, 2.0), white, rot=(0, math.pi / 2, 0)))         # porcelain knobs
        lp.append(cyl(.004, 2.8, (RX - .04, -.2, 2.0), mat('flex', (.12, .08, .05), rough=.8), rot=(math.pi / 2, 0, 0)))
        lp.append(sph(.04, (0, -.3, Hh + .2), mat('bulb2', (1, .85, .55), emit=((1, .8, .5), 6)))); point((0, -.3, Hh + .1), 25, (1, .82, .6), .05)
    hot('lamp', *lp)
    # the stove: a small iron box stove, cold in 1871 (she couldn't risk the smoke), lit today
    sx_ = RX - .21; sy_ = (1.25 if NOW else BY + .45)        # clear of the steps today, clear of the table's end in 1871
    sv = [box((.38, .38, .55), (sx_, sy_, .3), iron, .02), cyl(.06, Hh - .6, (sx_ + .08, sy_, .6 + (Hh - .6) / 2), iron)]
    sv.append(box((.2, .02, .16), (sx_ - .2, sy_, .32), iron, .004, rot=(0, 0, math.pi / 2)))
    if NOW: sv.append(box((.02, .16, .1), (sx_ - .2, sy_, .3), mat('glowst', (1, .4, .1), emit=((1, .35, .08), 5)), 0)); point((sx_ - .4, sy_, .3), 6, (1, .45, .15), .05)
    hot('stove', *sv)
    # the lease, pinned to the wall over the table: a single sheet, signed "C."
    le = [box((.002, .22, .3), (RX - .005, TY + .1, 1.55), paper, 0)]
    le.append(sph(.008, (RX - .01, TY + .1, 1.68), brass))
    le.append(text('C.', (RX - .008, TY + .17, 1.45), (math.pi / 2, 0, -math.pi / 2), .045, mat('ink', (.05, .04, .1), rough=.6)))
    hot('lease', *le)
    if NOW:                                                                     # filing cabinets along the right wall toward the street
        fc = []
        for k in range(2):
            x = RX - .3 - k * .52
            fc.append(box((.5, .5, 1.3), (x, BY + .27, .65), oak, .01))
            for j in range(4):
                fc.append(box((.44, .01, .26), (x, BY + .525, .2 + j * .3), oak, .004))
                fc.append(box((.08, .015, .03), (x, BY + .535, .25 + j * .3), brass, .003))
        hot('cabinets', *fc)
    # the door you came in by, in the left wall toward the street end: plain boards; on the other side, in the snow, it reads 1871
    door(LX, 'y', 1.45, .8, 1.95, mat('doorboards', (.2, .14, .09), rough=.7, tex=T['woodv'], scale=1, amt=.5), oak, iron, 'wayback')
    area((0, 0, Hh), 45, 3.0, (1, .85, .7))
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[2:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 28)
