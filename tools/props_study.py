"""The study's furniture and the shelf objects in 3D (17 Dec 2026). See props3d.py.
   python3 tools/props_study.py [armchair clock ...] [--quick]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P

H = 'assets/house/'; SC = 'assets/scene/'

def wrap_label(loc, r, h, m, arc=2.2):
    """a paper label wrapped round the front of a bottle (an arc of a cylinder facing -y), UV'd to the whole picture"""
    bm = bmesh.new(); N = 16; rows = []
    for k in range(N + 1):
        a = -math.pi / 2 - arc / 2 + arc * k / N
        rows.append((bm.verts.new((r * math.cos(a), r * math.sin(a), 0)), bm.verts.new((r * math.cos(a), r * math.sin(a), h))))
    uv = bm.loops.layers.uv.new()
    for k in range(N):
        f = bm.faces.new((rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]))
        for l, (u, v) in zip(f.loops, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1))): l[uv].uv = (u / N, v)
    me = bpy.data.meshes.new('label'); bm.to_mesh(me); o = bpy.data.objects.new('label', me); bpy.context.collection.objects.link(o)
    o.location = loc; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def curve(pts, depth, m, name='c', closed=False, res=12, radii=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = sp.bezier_points[k]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        if radii: bp.radius = radii[k]
    sp.use_cyclic_u = closed; cu.bevel_depth = depth; cu.bevel_resolution = 4; cu.resolution_u = res
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o

# ------------------------------------------------------------------------------------------------ the study
def armchair():
    """a button-tufted wing armchair in oxblood velvet, a green knitted throw over one arm, on turned legs"""
    s = reset(); vel = cloth((.24, .02, .04), 'velvet', sheen=1., tex='nap', scale=4); w = woodm((.1, .05, .025), 'cw'); br = brass()
    def soft(size, loc, rot=(0, 0, 0), bev=.06):
        o = box(size, loc, vel, bevel=bev, rot=rot); return o
    soft((.62, .55, .16), (0, 0, .42))                      # seat cushion
    soft((.7, .6, .14), (0, 0, .3), bev=.03)                # seat base
    soft((.64, .16, .62), (0, .25, .8), rot=(math.radians(-8), 0, 0))   # back
    for sx in (-1, 1):
        soft((.13, .6, .26), (sx * .35, -.02, .52), bev=.05)                # arms
        sph(.08, (sx * .35, -.3, .6), vel, scale=(.85, .5, .95))           # scroll fronts
        soft((.1, .3, .62), (sx * .34, .17, .92), rot=(0, sx * math.radians(6), sx * math.radians(18)))  # wings
    for x in (-.18, 0, .18):                                # tufting buttons on the back
        for z in (.72, .92): sph(.012, (x, .165, z), vel, scale=(1, .5, 1))
    for x in (-.3, .3):
        for y in (-.24, .22): turned_leg(x, y, 0, .23, w, r=.028)
    cuff = [(-.32, -.31, .23 + k * .0) for k in range(1)]
    for x in range(-6, 7): sph(.008, (x * .05, -.305, .25), br)                     # brass nailhead trim
    # a knitted throw over the right arm: a ribbed strip draping down the side
    kn = mat('knit', (.12, .28, .12), rough=.9, sheen=.5, tex=TX['nap'], scale=12, amt=.45, bump=.4)
    bm = bmesh.new(); rows = []
    path = [(.24, -.25, .66), (.36, -.25, .68), (.45, -.24, .58), (.45, -.24, .4), (.44, -.25, .15)]
    N = 30
    for k in range(N + 1):
        t = k / N * (len(path) - 1); i = min(int(t), len(path) - 2); f = t - i
        p = Vector(path[i]).lerp(Vector(path[i + 1]), f)
        rows.append((bm.verts.new(p + Vector((0, -.17, 0))), bm.verts.new(p + Vector((0, .2, 0)))))
    for k in range(N): bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
    me = bpy.data.meshes.new('throw'); bm.to_mesh(me); o = bpy.data.objects.new('throw', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(kn); o.modifiers.new('s', 'SOLIDIFY').thickness = .02; smooth_mod(o, 2)
    for k in range(8): cyl(.004, .06, (.44, -.15 + k * .045, .1), kn, verts=6)    # fringe
    cyl(.004, .3, (.3, -.1, .72), mat('needle', (.7, .7, .7), rough=.2, metal=1.), rot=(math.radians(70), 0, .4), verts=8)
    floor_shadow(); shoot(s, H + 'armchair.png', elev=8, yaw=-22)

def sidetable():
    """a round tripod tea table with a lace doily, a knitting basket and a little oil lamp"""
    s = reset(); w = woodm((.12, .06, .03), 'tw')
    cyl(.26, .03, (0, 0, .62), w, verts=64)
    lathe([(.03, 0), (.04, .05), (.025, .15), (.045, .3), (.03, .45), (.04, .6)], (0, 0, .0), w, segs=24)
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.pi / 2
        curve([(0, 0, .12), (math.cos(a) * .14, math.sin(a) * .14, .05), (math.cos(a) * .26, math.sin(a) * .26, .0)], .018, w, 'foot', radii=[1, .8, .6])
    lace = mat('lace', (.94, .92, .86), rough=.8)
    px = 512; img = np.full((px, px, 3), 255, np.uint8)
    for r in range(40, 256, 26): cv2.circle(img, (256, 256), r, (0, 0, 0), 5)
    for k in range(48): a = k * math.pi / 24; cv2.line(img, (256, 256), (int(256 + 250 * math.cos(a)), int(256 + 250 * math.sin(a))), (0, 0, 0), 4)
    lp = teximg('lace-a', img)
    lace.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 1.
    nt = lace.node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(lp)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], im.inputs['Vector'])
    nt.links.new(im.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Alpha'])
    bpy.ops.mesh.primitive_circle_add(radius=.2, vertices=64, fill_type='NGON', location=(0, 0, .637))
    d = bpy.context.active_object; d.data.materials.append(lace)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.project_from_view(scale_to_bounds=True) if False else bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
    # wicker basket with balls of wool
    wick = mat('wicker', (.5, .34, .15), rough=.85, tex=TX['planks'], scale=8, amt=.4, bump=.3)
    b = lathe([(.0, 0), (.1, 0), (.12, .08), (.12, .09), (.0, .09)], (-.08, -.02, .635), wick, segs=40)
    for k, (x, y, c) in enumerate(((-.12, -.04, (.5, .05, .06)), (-.05, .0, (.08, .25, .1)), (-.09, .04, (.8, .6, .2)))):
        sph(.045, (x, y, .73), mat('wool%d' % k, c, rough=.95, sheen=.7, tex=TX['nap'], scale=14, amt=.4, bump=.3))
    for a in (-1, 1): cyl(.003, .3, (-.06 + a * .02, -.0, .8), mat('needle', (.75, .7, .6), rough=.3), rot=(0, math.radians(a * 22), 0), verts=8)
    br = brass(); red = glass((.6, .1, .08), rough=.05)
    lathe([(.0, 0), (.05, 0), (.03, .02), (.02, .06), (.04, .07), (.0, .07)], (.12, .02, .635), br, segs=32)
    lathe([(.0, 0), (.035, 0), (.06, .03), (.05, .07), (.015, .08), (.0, .08)], (.12, .02, .705), red, segs=40)
    ch = lathe([(.018, 0), (.026, .03), (.026, .05), (.016, .09), (.015, .14)], (.12, .02, .79), glass(), segs=32)
    ch.modifiers.new('s', 'SOLIDIFY').thickness = .002
    sph(.007, (.12, .02, .83), flame(), scale=(.7, .7, 1.8)); lamp_glow((.12, .0, .83), .5)
    floor_shadow(); shoot(s, H + 'sidetable.png', elev=10)

def hearthrug():
    """an oval braided rag rug, seen from above: rows of three-strand braid coiled round"""
    s = reset(); cols = [(.35, .06, .05), (.5, .4, .22), (.08, .14, .1), (.35, .06, .05), (.24, .16, .08), (.45, .32, .15), (.08, .14, .1), (.3, .08, .05)]
    mats = [mat('rag%d' % i, c, rough=.95, sheen=.5, tex=TX['nap'], scale=20, amt=.35, bump=.3) for i, c in enumerate(cols)]
    # the centre: a straight braid down the middle, as a coiled rug starts, then the first tight turns round it (19 Dec: it had a hole)
    for k in range(-2, 0):
        a, b = .3 + k * .052, .12 + k * .052
        m = mats[(k + 8) % len(mats)]
        for strand in range(3):
            N = 120; pts = []
            for i in range(N):
                t = i / N * 2 * math.pi; ph = t * 30 + strand * 2.09; r_off = .012 * math.sin(ph)
                pts.append(((a + r_off) * math.cos(t), (max(b, .012) + r_off) * math.sin(t), .006 + .004 * math.cos(ph)))
            cu = bpy.data.curves.new('brc', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(N - 1)
            for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
            sp.use_cyclic_u = True; cu.bevel_depth = .011; cu.bevel_resolution = 3
            o = bpy.data.objects.new('brc', cu); bpy.context.collection.objects.link(o); o.data.materials.append(m if strand != 1 else mats[(k + 11) % len(mats)])
    for k in range(12):
        a, b = .3 + k * .052, .12 + k * .052
        m = mats[k % len(mats)]
        for strand in range(3):
            pts = []
            N = 120
            for i in range(N):
                t = i / N * 2 * math.pi; ph = t * 34 + strand * 2.09
                r_off = .012 * math.sin(ph)
                pts.append(((a + r_off) * math.cos(t), (b + r_off) * math.sin(t), .006 + .004 * math.cos(ph)))
            cu = bpy.data.curves.new('br', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(N - 1)
            for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
            sp.use_cyclic_u = True; cu.bevel_depth = .011; cu.bevel_resolution = 3
            o = bpy.data.objects.new('br', cu); bpy.context.collection.objects.link(o); o.data.materials.append(m if strand != 1 else mats[(k + 3) % len(mats)])
    floor_shadow(); shoot(s, H + 'hearthrug.png', elev=70, anchor='center')

def footstool():
    """a little footstool to go with the armchair: buttoned oxblood velvet on four turned legs (19 Dec, Marie)"""
    s = reset(); vel = cloth((.24, .02, .04), 'velvet', sheen=1., tex='nap', scale=4); w = woodm((.1, .05, .025), 'fw')
    box((.4, .28, .05), (0, 0, .15), w, bevel=.012)                                    # the apron
    c = box((.42, .3, .09), (0, 0, .215), vel, bevel=.04); smooth_mod(c, 2)            # the cushion, plump
    for (x, y) in ((-.1, -.06), (.1, -.06), (0, 0), (-.1, .06), (.1, .06)):
        sph(.009, (x, y, .262), mat('button', (.14, .01, .02), rough=.5, sheen=.6), scale=(1, 1, .5))
    for x in (-.17, .17):
        for y in (-.11, .11): turned_leg(x, y, 0., .13, w, r=.018)
    floor_shadow(); shoot(s, H + 'footstool.png', elev=16, yaw=-25, target=((300, 220), (10, 10, 290, 210)))

# ------------------------------------------------------------------------------------------------ shelf objects
def clock():
    s = reset(); br = brass(); w = woodm((.1, .05, .025), 'ck')
    box((.2, .1, .24), (0, 0, .14), br, bevel=.012)
    box((.22, .12, .02), (0, 0, .01), br, bevel=.006); box((.22, .12, .02), (0, 0, .27), br, bevel=.006)
    for x in (-.1, .1):
        for y in (-.05, .05): cyl(.008, .24, (x, y, .14), br, verts=12)
    curve([(-.05, 0, .28), (0, 0, .34), (.05, 0, .28)], .007, br, 'handle')
    face = np.full((512, 512, 3), 245, np.uint8); cv2.circle(face, (256, 256), 240, (40, 40, 40), 6, cv2.LINE_AA)
    for k in range(60):
        a = k * math.pi / 30; r0 = 210 if k % 5 else 190
        cv2.line(face, (int(256 + r0 * math.cos(a)), int(256 + r0 * math.sin(a))), (int(256 + 228 * math.cos(a)), int(256 + 228 * math.sin(a))), (30, 30, 30), 3 if k % 5 == 0 else 1, cv2.LINE_AA)
    bpy.ops.mesh.primitive_circle_add(radius=.07, vertices=64, fill_type='NGON', location=(0, -.051, .16), rotation=(math.pi / 2, 0, 0))
    f = bpy.context.active_object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cylinder_project() if False else bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
    f.data.materials.append(imgmatc('clockface', face, rough=.3))
    bpy.ops.mesh.primitive_torus_add(major_radius=.073, minor_radius=.006, location=(0, -.052, .16), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(br)
    bk = mat('hand', (.02, .02, .02), rough=.4)
    box((.004, .002, .05), (.0, -.055, .18), bk, bevel=0, rot=(0, math.radians(-30), 0)); box((.003, .002, .06), (.0, -.056, .16), bk, bevel=0, rot=(0, math.radians(100), 0))
    for side in (-1, 1): P.plane(.08, .2, (side * .101, 0, .14), (math.pi / 2, 0, math.pi / 2), glass(rough=.04))
    floor_shadow(); shoot(s, SC + 'clock.png', elev=6, yaw=-14)

def radio():
    """a cathedral radio: arched walnut case, fretwork over the cloth speaker, three knobs and a dial"""
    s = reset(); w = woodm((.16, .08, .035), 'rw'); W = .3
    bm = bmesh.new(); prof = [(W / 2, 0)]
    for k in range(25):
        a = math.pi * k / 24; prof.append((W / 2 * math.cos(a), .2 + W / 2 * math.sin(a) * 1.1))
    prof.append((-W / 2, 0))
    vs = [bm.verts.new((x, 0, z)) for (x, z) in prof]; bm.faces.new(vs)
    me = bpy.data.meshes.new('case'); bm.to_mesh(me); c = bpy.data.objects.new('case', me); bpy.context.collection.objects.link(c)
    c.data.materials.append(w); so = c.modifiers.new('s', 'SOLIDIFY'); so.thickness = .16; bv = c.modifiers.new('b', 'BEVEL'); bv.width = .012; bv.segments = 3
    c.location.y = .08
    cl = cloth((.45, .36, .2), 'grillecloth', sheen=.3, tex='nap', scale=10)
    bm = bmesh.new(); prof2 = [((x * .7), z * .78 + .09) for (x, z) in prof]
    vs = [bm.verts.new((x, 0, z)) for (x, z) in prof2]; bm.faces.new(vs)
    me = bpy.data.meshes.new('cl'); bm.to_mesh(me); g = bpy.data.objects.new('cloth', me); bpy.context.collection.objects.link(g); g.location.y = -.081; g.data.materials.append(cl)
    for k in range(-4, 5):                                   # fretwork bars, each stopping inside the cloth's arch (19 Dec: they stuck up above the case)
        x = k * .022; ca = max(-1., min(1., x / (.7 * W / 2)))
        top = .78 * (.2 + W / 2 * 1.1 * math.sqrt(1 - ca * ca)) + .09 - .02; h = top - .14
        box((.012, .01, h), (x, -.086, .14 + h / 2), w, bevel=.003)
    for x in (-.09, 0, .09): knob((x, -.085, .06), mat('bak', (.06, .03, .02), rough=.35), r=.02)
    cyl(.025, .004, (0, -.087, .1), mat('dial', (.9, .8, .5), rough=.3, emit=((1, .7, .3), .6)), rot=(math.pi / 2, 0, 0), verts=24)
    floor_shadow(); shoot(s, SC + 'radio.png', elev=6, yaw=-12)

def tv_small():
    s = reset(); w = woodm((.16, .08, .035), 'tw2'); br = brass()
    box((.24, .2, .36), (0, 0, .18), w, bevel=.02)
    sc = np.zeros((300, 240, 3), np.uint8); sc[:] = (60, 64, 58); sc = cv2.GaussianBlur((np.random.default_rng(1).normal(70, 20, sc.shape)).clip(0, 255).astype(np.uint8), (3, 3), 0)
    P.plane(.17, .2, (0, -.102, .22), (math.pi / 2, 0, 0), imgmatc('tvs2', sc, rough=.1, emit=.3))
    for (sx, sz, x, z) in ((.2, .02, 0, .33), (.2, .02, 0, .11), (.02, .24, -.095, .22), (.02, .24, .095, .22)):
        box((sx, .02, sz), (x, -.105, z), br, bevel=.008)
    for x in (-.06, .06): knob((x, -.11, .055), mat('tk', (.05, .04, .03), rough=.4), r=.015)
    box((.06, .01, .012), (0, -.105, .055), br)
    floor_shadow(); shoot(s, SC + 'tv.png', elev=4)

def candle():
    s = reset(); br = brass(); wax = mat('wax', (.93, .9, .82), rough=.5); wax.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .4
    lathe([(.0, 0), (.08, 0), (.085, .008), (.07, .016), (.0, .016)], (0, 0, 0), br, segs=40)
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.006, location=(.09, 0, .02), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(br)
    c = cyl(.035, .2, (0, 0, .116), wax, verts=32)
    for k in range(4):    # drips
        a = k * 1.7; sph(.008, (math.cos(a) * .035, math.sin(a) * .035, .19 - k * .02), wax, scale=(1, 1, 3))
    cyl(.002, .02, (0, 0, .225), mat('wick', (.05, .04, .03)), verts=6)
    sph(.012, (0, 0, .25), flame(), scale=(.6, .6, 1.8)); lamp_glow((0, -.03, .25), .5)
    floor_shadow(); shoot(s, SC + 'candle.png', elev=8)

def globe():
    """a glass witch ball with a brass cap"""
    s = reset(); br = brass()
    g = sph(.12, (0, 0, .12), glass((.85, .92, .95), rough=.02)); g.modifiers.new('s', 'SOLIDIFY').thickness = .003
    cyl(.025, .03, (0, 0, .255), br, verts=24)
    floor_shadow(); shoot(s, SC + 'globe.png', elev=4)

def belljar():
    """a glass dome on a walnut base, a pinned specimen card of moths inside"""
    s = reset(); w = woodm((.14, .07, .03), 'bb')
    box((.28, .2, .04), (0, 0, .02), w, bevel=.01)
    d = lathe([(.1, 0), (.1, .2), (.095, .24), (.07, .28), (.03, .3), (.0, .305)], (0, 0, .04), glass((.92, .95, .93), rough=.02), segs=48)
    d.modifiers.new('s', 'SOLIDIFY').thickness = .003
    sph(.012, (0, 0, .35), glass((.92, .95, .93)))
    card = np.full((400, 300, 3), (200, 214, 226), np.uint8)
    rng = np.random.default_rng(2)
    for (cx, cy) in ((100, 110), (200, 160), (110, 250), (200, 300)):
        for sx in (-1, 1):
            cv2.ellipse(card, (cx + sx * 30, cy - 10), (32, 22), sx * 30, 0, 360, (90, 120, 150), -1, cv2.LINE_AA)
            cv2.ellipse(card, (cx + sx * 22, cy + 18), (20, 14), -sx * 30, 0, 360, (70, 100, 130), -1, cv2.LINE_AA)
        cv2.ellipse(card, (cx, cy), (6, 28), 0, 0, 360, (40, 50, 60), -1, cv2.LINE_AA)
    P.plane(.12, .16, (0, .0, .14), (math.radians(80), 0, 0), imgmatc('mothcard', card, rough=.8))
    box((.02, .02, .1), (0, .02, .08), w)
    floor_shadow(); shoot(s, SC + 'belljar.png', elev=6)

def bottles():
    s = reset()
    for (x, col, lab, prof) in ((-.12, (.35, .15, .05), 'LAUDANUM', [(.0, 0), (.05, 0), (.05, .18), (.02, .22), (.015, .26), (.0, .26)]),
                                (0, (.05, .12, .35), 'ARSENIC', [(.0, 0), (.045, 0), (.045, .14), (.02, .17), (.014, .2), (.0, .2)]),
                                (.12, (.08, .3, .1), 'TONIC', [(.0, 0), (.042, 0), (.044, .16), (.02, .2), (.014, .24), (.0, .24)])):
        lathe(prof, (x, 0, 0), glass(col, rough=.05), segs=32)
        lathe([(p[0] * .88, p[1] * .7 + .005) for p in prof[:3]] + [(.0, prof[2][1] * .7)], (x, 0, 0), mat('liq%d' % int(x * 99), col, rough=.1), segs=24)
        cyl(.012, .03, (x, 0, prof[-1][1] + .012), mat('cork', (.55, .38, .2), rough=.9), verts=16)
        lp = R.label_png(lab, bg=(232, 220, 190), fg=(60, 30, 20), w=300, h=160)
        wrap_label((x, 0, .055), prof[1][0] + .0015, .06, imgmat('lb%d' % int(x * 99), lp, rough=.8))
    floor_shadow(); shoot(s, SC + 'bottles.png', elev=6)

def notebook():
    """an open ledger with handwriting lines and a quill pen lying across it"""
    s = reset(); paper = mat('pg', (.9, .86, .74), rough=.85, tex=TX['plaster'], scale=6, amt=.1)
    cover = mat('cov', (.2, .07, .05), rough=.5)
    lines = np.full((400, 600, 3), (190, 214, 230), np.uint8)
    rng = np.random.default_rng(5)
    for y in range(40, 380, 24):
        x = 30
        while x < 560:
            w = int(rng.integers(20, 70)); cv2.line(lines, (x, y), (min(x + w, 570), y + int(rng.integers(-2, 2))), (60, 50, 40), 2, cv2.LINE_AA); x += w + 14
    for side in (-1, 1):
        bm = bmesh.new(); N = 16; rows = []
        for k in range(N + 1):
            t = k / N; x = side * t * .2; z = .02 * math.sin(math.pi * t * .5) + (.004 if t < .1 else 0)
            rows.append((bm.verts.new((x, -.13, z)), bm.verts.new((x, .13, z))))
        for k in range(N): bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]) if side > 0 else (rows[k][1], rows[k][0], rows[k + 1][0], rows[k + 1][1]))
        uv = bm.loops.layers.uv.new()
        for f in bm.faces:
            for l in f.loops: l[uv].uv = ((l.vert.co.x * side) / .2 * .5 + (.5 if side > 0 else 0) if side > 0 else .5 - (l.vert.co.x * side) / .2 * .5, (l.vert.co.y + .13) / .26)
        me = bpy.data.meshes.new('pg'); bm.to_mesh(me); o = bpy.data.objects.new('page', me); bpy.context.collection.objects.link(o)
        o.data.materials.append(imgmatc('lines', lines, rough=.85)); o.location.z = .012; o.modifiers.new('s', 'SOLIDIFY').thickness = .01
        for p in o.data.polygons: p.use_smooth = True
    box((.42, .28, .008), (0, 0, .002), cover, bevel=.004)
    q = curve([(.02, -.08, .04), (.12, .0, .05), (.24, .1, .1)], .002, mat('shaft', (.9, .88, .8), rough=.5), 'quill')
    feather = mat('feather', (.93, .9, .84), rough=.7, sheen=.6)
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((.1, -.02, .05), (.26, .1, .11), (.25, .13, .1), (.12, .01, .05))]; bm.faces.new(vs)
    me = bpy.data.meshes.new('f'); bm.to_mesh(me); o = bpy.data.objects.new('fe', me); bpy.context.collection.objects.link(o); o.data.materials.append(feather)
    floor_shadow(); shoot(s, SC + 'notebook.png', elev=30)

def skull_prop():
    s = reset(); skull((0, 0, .112), s=1., rot=(0, 0, math.radians(-25)))
    bpy.context.view_layer.update(); floor_shadow(-.0); shoot(s, SC + 'skull.png', elev=8, anchor='center')

def phreno():
    """a phrenology head: glazed white porcelain, the faculties ruled and numbered on the crown, on a black plinth"""
    s = reset(); box((.12, .12, .05), (0, 0, .025), mat('plinth', (.05, .04, .04), rough=.3), bevel=.006)
    cyl(.035, .06, (0, 0, .08), mat('neck', (.92, .9, .85), rough=.2, coat=.6), verts=32)
    px = 1024; img = np.full((px, px, 3), 236, np.uint8)
    for x in range(0, px, 90): cv2.line(img, (x, 0), (x + 120, px), (30, 30, 30), 7, cv2.LINE_AA)
    for y in range(80, px // 2, 90): cv2.line(img, (0, y), (px, y + 40), (30, 30, 30), 7, cv2.LINE_AA)
    for k in range(30): cv2.putText(img, str(k + 1), (int(40 + (k % 10) * 95), int(60 + (k // 10) * 90)), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (30, 30, 30), 5, cv2.LINE_AA)
    img[px // 2:] = 236
    m = imgmatc('phren', img, rough=.2); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .6
    h = sph(.08, (0, 0, .19), m, scale=(.85, 1.0, 1.05))
    bpy.context.view_layer.objects.active = h; h.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.sphere_project(); bpy.ops.object.mode_set(mode='OBJECT')
    face = mat('face', (.92, .9, .85), rough=.2, coat=.6)
    sph(.04, (0, -.065, .15), face, scale=(.9, .7, 1.1)); sph(.012, (0, -.098, .165), face, scale=(.8, 1, 1.3))
    for sx in (-1, 1): sph(.016, (sx * .075, .0, .17), face, scale=(.4, .7, 1))
    floor_shadow(); shoot(s, SC + 'phreno.png', elev=10, yaw=-62)

def planchette():
    """a little talking board: brass-edged, the alphabet, YES and NO, a heart-shaped planchette with a glass eye"""
    s = reset(); w = woodm((.45, .3, .15), 'ob', coat=.5)
    bd = np.full((300, 700, 3), (150, 196, 222), np.uint8)
    for i, ch in enumerate('ABCDEFG'): cv2.putText(bd, ch, (60 + i * 85, 150), cv2.FONT_HERSHEY_TRIPLEX, 1.6, (40, 60, 90), 2, cv2.LINE_AA)
    cv2.putText(bd, 'YES', (240, 240), cv2.FONT_HERSHEY_TRIPLEX, 1.1, (40, 60, 90), 2, cv2.LINE_AA); cv2.putText(bd, 'NO', (400, 240), cv2.FONT_HERSHEY_TRIPLEX, 1.1, (40, 60, 90), 2, cv2.LINE_AA)
    b = box((.4, .17, .012), (0, 0, .006), w, bevel=.006)
    P.plane(.38, .16, (0, 0, .0125), (0, 0, 0), imgmatc('ouija', bd, rough=.4))
    pl = mat('plan', (.12, .07, .04), rough=.35, coat=.5)
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((0, .06, 0), (.045, -.01, 0), (.02, -.04, 0), (-.02, -.04, 0), (-.045, -.01, 0))]; bm.faces.new(vs)
    me = bpy.data.meshes.new('pl'); bm.to_mesh(me); o = bpy.data.objects.new('plan', me); bpy.context.collection.objects.link(o); o.location = (0, -.01, .03)
    o.data.materials.append(pl); o.modifiers.new('s', 'SOLIDIFY').thickness = .01; o.modifiers.new('b', 'BEVEL').width = .003
    cyl(.012, .012, (0, -.0, .042), glass(), verts=24)
    for (x, y) in ((0, .04), (.025, -.03), (-.025, -.03)): cyl(.004, .018, (x, y - .01, .018), pl, verts=8)
    floor_shadow(); shoot(s, SC + 'planchette.png', elev=62)

def plate():
    s = reset(); br = brass()
    box((.2, .02, .07), (0, 0, 0), br, bevel=.006)
    t = text('No. 1', (0, -.012, 0), (math.pi / 2, 0, 0), .045, mat('engr', (.08, .05, .02), rough=.5), extrude=.001)
    shoot(s, SC + 'plate.png', elev=0, anchor='center', drop=(2, 3, 3, .4))

def present(name, col, ribbon):
    def fn():
        s = reset(); p = mat('wrap' + name, col, rough=.45, coat=.2); r = mat('rib' + name, ribbon, rough=.3, sheen=.6)
        box((.2, .18, .16), (0, 0, .08), p, bevel=.006); box((.21, .19, .03), (0, 0, .16), p, bevel=.006)
        box((.03, .192, .17), (0, 0, .085), r, bevel=.002); box((.212, .03, .17), (0, 0, .085), r, bevel=.002)
        for a in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.035, minor_radius=.01, location=(a * .03, 0, .19), rotation=(math.pi / 2, math.radians(a * 30), 0))
            t = bpy.context.active_object; t.scale = (1, .6, 1); t.data.materials.append(r)
        floor_shadow(); shoot(s, SC + name + '.png', elev=14, yaw=-15)
    return fn

def pumpkin():
    s = reset(); o = mat('pumpkin', (.75, .25, .03), rough=.5, coat=.2)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=.12)
    for v in bm.verts:
        a = math.atan2(v.co.y, v.co.x); k = 1 + .07 * abs(math.sin(a * 5))
        v.co.x *= k; v.co.y *= k; v.co.z *= .78
    me = bpy.data.meshes.new('pk'); bm.to_mesh(me); pk = bpy.data.objects.new('pk', me); bpy.context.collection.objects.link(pk)
    pk.location.z = .095; pk.data.materials.append(o)
    for p in pk.data.polygons: p.use_smooth = True
    curve([(0, 0, .18), (.01, 0, .22), (.03, .0, .235)], .012, mat('stalk', (.2, .25, .08), rough=.7), 'stalk', radii=[1.2, .9, .7])
    gl = glow((1, .6, .15), 5.)
    for sx in (-1, 1):   # a carved face, glowing from within
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((sx * .02, 0, .02), (sx * .06, 0, .02), (sx * .045, 0, .05))]; bm.faces.new(vs)
        me = bpy.data.meshes.new('e'); bm.to_mesh(me); e = bpy.data.objects.new('eye', me); bpy.context.collection.objects.link(e); e.location = (0, -.13, .1); e.data.materials.append(gl)
    bm = bmesh.new(); pts = [(-.06, 0, 0), (-.03, 0, -.02), (0, 0, -.01), (.03, 0, -.02), (.06, 0, 0), (.03, 0, -.035), (-.03, 0, -.035)]
    vs = [bm.verts.new(v) for v in pts]; bm.faces.new(vs); me = bpy.data.meshes.new('mo'); bm.to_mesh(me)
    mo = bpy.data.objects.new('mouth', me); bpy.context.collection.objects.link(mo); mo.location = (0, -.132, .075); mo.data.materials.append(gl)
    floor_shadow(); shoot(s, SC + 'pumpkin.png', elev=6)

def shell():
    """a nautilus shell: a logarithmic spiral, banded"""
    s = reset(); px = 512; img = np.full((px, px, 3), (200, 226, 240), np.uint8)
    for x in range(0, px, 22): cv2.line(img, (x, 0), (x, px), (60, 110, 170), 9, cv2.LINE_AA)
    img[:, px // 2:] = (200, 226, 240)
    m = imgmatc('nautilus', img, rough=.25); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .8
    bm = bmesh.new(); N, M = 160, 24; rows = []; uv_rows = []
    for i in range(N):
        t = i / N * 2.4 * math.pi; r = .012 * math.exp(.2 * t); tube = r * .62
        c = Vector((r * math.cos(t), 0, r * math.sin(t)))
        row = []
        for j in range(M):
            a = j / M * 2 * math.pi
            n = Vector((math.cos(t), 0, math.sin(t)))
            row.append(bm.verts.new(c + n * tube * math.cos(a) + Vector((0, tube * .8 * math.sin(a), 0))))
        rows.append(row)
    uvl = bm.loops.layers.uv.new()
    for i in range(N - 1):
        for j in range(M):
            f = bm.faces.new((rows[i][j], rows[i][(j + 1) % M], rows[i + 1][(j + 1) % M], rows[i + 1][j]))
            for l, (u, v) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uvl].uv = (u / N * 4 % 1 * .5, v / M)
    me = bpy.data.meshes.new('sh'); bm.to_mesh(me); o = bpy.data.objects.new('shell', me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.rotation_euler = (0, math.radians(-10), 0); o.location.z = .07
    floor_shadow(); shoot(s, SC + 'shell.png', elev=8, yaw=-10)

def stereoscope():
    s = reset(); w = woodm((.2, .1, .045), 'sw'); br = brass()
    box((.16, .06, .06), (0, 0, .25), w, bevel=.008)                                  # hood
    for x in (-.035, .035):
        cyl(.022, .02, (x, -.035, .25), br, rot=(math.pi / 2, 0, 0), verts=24); cyl(.016, .004, (x, -.046, .25), glass((.7, .85, .95), rough=.02), rot=(math.pi / 2, 0, 0), verts=24)
    box((.02, .3, .012), (0, .15, .23), w, bevel=.004)                                # the rail
    box((.18, .008, .09), (0, .26, .26), mat('card', (.92, .88, .76), rough=.8), bevel=.002)
    for x in (-.04, .04): box((.065, .002, .06), (x, .255, .265), mat('photo', (.35, .3, .24), rough=.7))
    cyl(.012, .22, (0, .02, .11), w, verts=16); cyl(.06, .02, (0, .02, .01), w, verts=32)
    floor_shadow(); shoot(s, SC + 'stereoscope.png', elev=8, yaw=-70)

def stool():
    s = reset(); w = woodm((.14, .07, .03), 'stw'); top = mat('stt', (.22, .06, .04), rough=.4, coat=.5, tex=TX['wood'], scale=2, amt=.3)
    cyl(.32, .04, (0, 0, .55), top, verts=64)
    br = brass()
    for k in range(24): a = k * 2 * math.pi / 24; sph(.008, (math.cos(a) * .32, math.sin(a) * .32, .55), br)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        cyl(.022, .56, (math.cos(a) * .22, math.sin(a) * .22, .27), w, rot=(math.sin(a) * math.radians(-10), math.cos(a) * math.radians(10), 0), verts=16)
    bpy.ops.mesh.primitive_torus_add(major_radius=.24, minor_radius=.012, location=(0, 0, .18)); bpy.context.active_object.data.materials.append(w)
    floor_shadow(); shoot(s, SC + 'stool.png', elev=12)

def wardian():
    """a Wardian case: a little glass house of ferns on a wooden tray"""
    s = reset(); br = brass(); w = woodm((.14, .07, .03), 'wd'); gl = glass((.9, .95, .92), rough=.03)
    box((.5, .26, .05), (0, 0, .025), w, bevel=.006)
    W, D, Hh = .46, .22, .16
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2): cyl(.004, Hh, (x, y, .05 + Hh / 2), br, verts=8)
    for (sx, sy, x, y) in ((W, .003, 0, -D / 2), (W, .003, 0, D / 2), (.003, D, -W / 2, 0), (.003, D, W / 2, 0)):
        box((sx, sy, Hh), (x, y, .05 + Hh / 2), gl, bevel=0)
    for side in (-1, 1):     # the pitched roof, glass in brass
        r = box((W, .003, math.hypot(D / 2, .1)), (0, side * D / 4, .05 + Hh + .05), gl, bevel=0, rot=(side * math.atan2(D / 2, .1), 0, 0))
    ridge = .05 + Hh + .1
    cyl(.004, W, (0, 0, ridge), br, rot=(0, math.pi / 2, 0), verts=8); sph(.012, (0, 0, ridge + .012), br)
    for y in (-D / 2, D / 2): cyl(.004, W, (0, y, .05 + Hh), br, rot=(0, math.pi / 2, 0), verts=8)
    for x in (-W / 2, 0, W / 2):
        for y in (-D / 2, D / 2): cyl(.003, math.hypot(D / 2, .1), (x, y / 2, .05 + Hh + .05), br, rot=(math.atan2(D / 2, .1) * (1 if y > 0 else -1), 0, 0), verts=6)
    lm = leafmat((.08, .3, .08), 'fern'); stm = mat('fs', (.1, .2, .05), rough=.7)
    rng = random.Random(3)
    for k in range(14):
        x = rng.uniform(-.2, .2); y = rng.uniform(-.08, .08); h = rng.uniform(.08, .16); lean = rng.uniform(-.5, .5)
        tip = (x + math.sin(lean) * h * .6, y, .05 + h)
        curve([(x, y, .05), ((x + tip[0]) / 2, y, .05 + h * .7), tip], .0018, stm, 'frond')
        for j in range(8):
            t = (j + 1) / 9; p = Vector((x, y, .05)).lerp(Vector(tip), t)
            for sd in (-1, 1):
                o = bpy.data.objects.new('pinna', leaf_mesh('blade')); bpy.context.collection.objects.link(o); o.data.materials.append(lm)
                sz = .03 * (1 - t * .6); o.scale = (sz, sz, sz); o.location = p; o.rotation_euler = (0, sd * math.radians(70), rng.uniform(-.3, .3))
    cyl(.2, .01, (0, 0, .055), mat('moss', (.1, .16, .05), rough=1, tex=TX['nap'], scale=10, amt=.5, bump=.4), verts=32).scale = (1.1, .5, 1)
    floor_shadow(); shoot(s, SC + 'wardian.png', elev=12)

def hangpot(name, seed):
    def fn():
        s = reset(); pot = mat('terracotta', (.52, .2, .1), rough=.8, tex=TX['plaster'], scale=5, amt=.25)
        lathe([(.0, 0), (.07, 0), (.1, .11), (.11, .12), (.112, .14), (.1, .145), (.0, .13)], (0, 0, 0), pot, segs=40)
        rope = mat('jute', (.55, .45, .3), rough=.95)
        for k in range(3):
            a = k * 2 * math.pi / 3; curve([(math.cos(a) * .1, math.sin(a) * .1, .13), (0, 0, .42)], .0025, rope, 'rope')
        bpy.ops.mesh.primitive_torus_add(major_radius=.012, minor_radius=.003, location=(0, 0, .43), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(brass())
        lm = leafmat((.06, .24, .08), 'sp'); rng = random.Random(seed)
        for k in range(16):   # a spider plant: arching blades, a few runners
            a = rng.uniform(0, 2 * math.pi); L = rng.uniform(.12, .22)
            o = bpy.data.objects.new('blade', leaf_mesh('blade')); bpy.context.collection.objects.link(o); o.data.materials.append(lm)
            o.scale = (L * .5, L * .5, L); o.location = (math.cos(a) * .02, math.sin(a) * .02, .14)
            o.rotation_euler = (rng.uniform(.3, 1.2), 0, a + math.pi / 2)
        floor_shadow(-5); shoot(s, SC + name + '.png', elev=4, anchor='top')
    return fn

def airplant(name):
    def fn():
        s = reset(); lm = leafmat((.04, .2, .08), 'aloe'); rng = random.Random(len(name))
        for k in range(16):
            a = rng.uniform(0, 2 * math.pi); L = rng.uniform(.1, .17)
            o = bpy.data.objects.new('blade', leaf_mesh('blade')); bpy.context.collection.objects.link(o); o.data.materials.append(lm)
            o.scale = (L * .9, L * .9, L); o.location = (0, 0, .01); o.rotation_euler = (rng.uniform(.5, 1.5), 0, a)
            o.modifiers.new('s', 'SOLIDIFY').thickness = .02
        floor_shadow(); shoot(s, SC + name + '.png', elev=10)
    return fn

def letter():
    """a sealed envelope addressed to Dr. P., red wax seal"""
    s = reset(); paper = mat('env', (.9, .86, .74), rough=.85, tex=TX['plaster'], scale=6, amt=.1)
    box((.24, .14, .004), (0, 0, .002), paper, bevel=.001)
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((-.12, .07, .005), (.12, .07, .005), (0, -.01, .006))]; bm.faces.new(vs)
    me = bpy.data.meshes.new('flap'); bm.to_mesh(me); f = bpy.data.objects.new('flap', me); bpy.context.collection.objects.link(f); f.data.materials.append(paper)
    wax = mat('wax', (.45, .02, .03), rough=.3, coat=.3)
    cyl(.022, .006, (0, -.005, .008), wax, verts=32)
    for k in range(8): a = k * math.pi / 4; sph(.006, (math.cos(a) * .022, -.005 + math.sin(a) * .022, .008), wax, scale=(1, 1, .5))
    t = text('Dr. P.', (-.06, .042, .0068), (0, 0, 0), .028, mat('ink', (.1, .08, .06), rough=.6), extrude=.0)
    floor_shadow(); s_ = shoot(s, SC + 'letter.png', elev=60, yaw=-8, anchor='center')

def branch():
    s = reset(); bk = mat('bark', (.08, .06, .05), rough=.9, tex=TX['wood'], scale=10, amt=.4, bump=.4)
    rng = random.Random(4)
    def grow(p, d, L, r, depth):
        if depth == 0 or r < .002: return
        q = p + d * L; curve([tuple(p), tuple(p.lerp(q, .5) + Vector((0, 0, rng.uniform(-.01, .01)))), tuple(q)], r, bk, 'tw', radii=[1, .85, .7])
        n = 2 if depth > 1 else 1
        for k in range(n):
            nd = (d + Vector((rng.uniform(-.2, .3), 0, rng.uniform(-.25, .5)))).normalized()
            grow(q, nd, L * rng.uniform(.6, .8), r * .7, depth - 1)
    # thick end on the right, where it comes in from behind the curtain and the window frame; twigs reach left (Marie, 21 Dec)
    grow(Vector((.3, 0, 0)), Vector((-1, 0, .15)).normalized(), .2, .012, 5)
    shoot(s, SC + 'branch.png', elev=0, anchor='center', drop=(3, 5, 4, .35))

def snowledge():
    s = reset(); sn = mat('snow', (.95, .96, 1.), rough=.6); sn.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .3
    bm = bmesh.new(); N = 60; rows = []
    for i in range(N + 1):
        x = -.5 + i / N; h = .07 + .012 * math.sin(i * .7) + .008 * math.sin(i * 2.3)
        rows.append([bm.verts.new((x, y, (h if 0 < y < .1 else h * .6) if True else 0)) for y in (-.02, 0, .1)])
    for i in range(N):
        for j in range(2): bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    me = bpy.data.meshes.new('sn'); bm.to_mesh(me); o = bpy.data.objects.new('snow', me); bpy.context.collection.objects.link(o); o.data.materials.append(sn)
    o.modifiers.new('s', 'SOLIDIFY').thickness = .05; smooth_mod(o, 2)
    shoot(s, SC + 'snowledge.png', elev=22, anchor='bottom')

def garland():
    s = reset(); lm = leafmat((.05, .2, .08), 'pine'); rd = mat('berry', (.6, .02, .04), rough=.2, coat=.6)
    rng = random.Random(6); pts = []
    for k in range(9):
        x = -1 + k / 4; pts.append((x, 0, -.08 * math.sin(math.pi * (k % 4) / 4 + .0) if k % 4 else 0))
    path = [Vector((-1 + t / 80 * 2, 0, -.09 * abs(math.sin(t / 80 * 2 * math.pi)))) for t in range(81)]
    for p in path:
        for j in range(14):
            o = bpy.data.objects.new('needle', leaf_mesh('blade')); bpy.context.collection.objects.link(o); o.data.materials.append(lm)
            L = rng.uniform(.06, .11); o.scale = (L * .3, L * .3, L); o.location = p; o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        if rng.random() < .22: sph(.02, p + Vector((0, -.05, rng.uniform(-.03, .03))), rd)
    shoot(s, SC + 'garland.png', elev=0, anchor='top', drop=(2, 4, 4, .35))

def xmas_tree():
    s = reset(); lm = leafmat((.04, .18, .08), 'pine'); rng = random.Random(8)
    pot = mat('pot', (.4, .12, .06), rough=.5, coat=.3)
    lathe([(.0, 0), (.07, 0), (.09, .1), (.0, .1)], (0, 0, 0), pot, segs=32)
    cyl(.012, .1, (0, 0, .12), woodm(), verts=12)
    body = lathe([(.2, .14), (.06, .24), (.15, .25), (.04, .38), (.1, .39), (.02, .52), (.0, .6)], (0, 0, 0), lm, segs=32)
    for k in range(1300):
        z = rng.uniform(.14, .6); rmax = (.6 - z) * .46; r = rng.uniform(rmax * .55, rmax); a = rng.uniform(0, 6.3)
        o = bpy.data.objects.new('needle', leaf_mesh('blade')); bpy.context.collection.objects.link(o); o.data.materials.append(lm)
        L = rng.uniform(.06, .1); o.scale = (L * .3, L * .3, L); o.location = (math.cos(a) * r, math.sin(a) * r, z)
        o.rotation_euler = (rng.uniform(1.6, 2.4), 0, a + math.pi / 2)
    cols = [(.6, .02, .04), (.8, .6, .15), (.15, .2, .5)]
    for k in range(18):
        z = rng.uniform(.18, .55); r = (.6 - z) * .4; a = rng.uniform(-2.8, -.3)
        sph(.014, (math.cos(a) * r, math.sin(a) * r, z), mat('bauble%d' % k, cols[k % 3], rough=.15, metal=.6))
    star = mat('star', (1, .8, .3), rough=.3, metal=1., emit=((1, .8, .35), 1.))
    bm = bmesh.new(); pts = []
    for k in range(10): a = math.pi / 2 + k * math.pi / 5; rr = .04 if k % 2 == 0 else .017; pts.append((math.cos(a) * rr, 0, math.sin(a) * rr))
    vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs); me = bpy.data.meshes.new('st'); bm.to_mesh(me)
    st = bpy.data.objects.new('star', me); bpy.context.collection.objects.link(st); st.location = (0, 0, .63); st.data.materials.append(star); st.modifiers.new('s', 'SOLIDIFY').thickness = .01
    floor_shadow(); shoot(s, SC + 'xmas-tree.png', elev=6)

def wreath():
    """a hair-work mourning wreath under a black frame: brown hair flowers on a black ground, the IN MEMORIAM card below"""
    s = reset(); fr = mat('gilt', (.65, .45, .16), rough=.3, metal=1.)
    box((.3, .03, .42), (0, .02, 0), fr, bevel=.012)
    box((.25, .02, .37), (0, .008, 0), mat('ground', (.03, .025, .025), rough=.8), bevel=.0)
    hair = mat('hair', (.35, .2, .1), rough=.45, sheen=.5)
    for k in range(12):
        a = k * 2 * math.pi / 12; c = Vector((math.cos(a) * .075, -.005, .05 + math.sin(a) * .075))
        for j in range(6):
            b = j * math.pi / 3
            bpy.ops.mesh.primitive_torus_add(major_radius=.012, minor_radius=.0016, location=c + Vector((math.cos(b) * .014, 0, math.sin(b) * .014)), rotation=(math.pi / 2, 0, 0))
            bpy.context.active_object.data.materials.append(hair)
    card = R.label_png('IN MEMORIAM', sub='wrought in their hair', bg=(40, 30, 25), fg=(220, 190, 130), w=360, h=110)
    P.plane(.2, .06, (0, -.006, -.13), (math.pi / 2, 0, 0), imgmat('wcard', card, rough=.6))
    P.plane(.25, .37, (0, -.012, 0), (math.pi / 2, 0, 0), glass(rough=.02))
    shoot(s, SC + 'wreath.png', elev=0, anchor='center', drop=(3, 5, 5, .45))

def musicbox(open_):
    def fn():
        s = reset(); w = woodm((.16, .08, .035), 'mb', coat=.6); br = brass(); W, D = .3, .2
        box((W, D, .12), (0, 0, .06), w, bevel=.006)
        vel = cloth((.45, .03, .08), 'mbvel', sheen=1.)
        box((W - .03, D - .03, .005), (0, 0, .115), vel)
        e = bpy.data.objects.new('hinge', None); bpy.context.collection.objects.link(e); e.location = (0, D / 2, .12); bpy.context.view_layer.update()
        parts = [box((W, D, .03), (0, 0, .135), w, bevel=.006)]
        if open_:
            parts.append(box((W - .04, D - .04, .003), (0, 0, .1185), mat('mirror', (.85, .85, .85), rough=.03, metal=1.), bevel=0))
            cyl(.008, .07, (0, -.02, .155), mat('pin', (.8, .8, .8), rough=.2, metal=1.), verts=8)
        for o in parts: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
        if open_: e.rotation_euler = (math.radians(-100), 0, 0)
        box((.1, .005, .05), (0, -D / 2 - .002, .06), br, bevel=.003); cyl(.015, .004, (0, -D / 2 - .005, .06), br, rot=(math.pi / 2, 0, 0), verts=24)
        cyl(.004, .03, (W / 2 + .015, 0, .06), br, rot=(0, math.pi / 2, 0), verts=8); box((.008, .03, .008), (W / 2 + .03, 0, .06), br)
        floor_shadow(); shoot(s, SC + ('musicbox-open.png' if open_ else 'musicbox.png'), elev=12, yaw=-8)
    return fn

T = dict(footstool=footstool, armchair=armchair, sidetable=sidetable, hearthrug=hearthrug, clock=clock, radio=radio, tv=tv_small, candle=candle, globe=globe,
         belljar=belljar, bottles=bottles, notebook=notebook, skull=skull_prop, phreno=phreno, planchette=planchette, plate=plate,
         pumpkin=pumpkin, shell=shell, stereoscope=stereoscope, stool=stool, wardian=wardian, letter=letter, branch=branch,
         snowledge=snowledge, garland=garland, wreath=wreath)

T['present'] = present('present', (.5, .04, .06), (.85, .65, .2)); T['present-green'] = present('present-green', (.06, .3, .14), (.75, .1, .1))
T['hangpot-a'] = hangpot('hangpot-a', 1); T['hangpot-b'] = hangpot('hangpot-b', 2)
T['airplant'] = airplant('airplant'); T['airplant-s'] = airplant('airplant-s'); T['xmas-tree'] = xmas_tree
T['musicbox'] = musicbox(False); T['musicbox-open'] = musicbox(True)

def salts():
    """the green smelling-salts bottle, Episode 10's find (21 Dec 2026): ribbed green glass, a silver collar, a round ground-glass
    stopper, a small paper label. It stands on the study desk from 10 January (assets/weekly.js)"""
    s = reset(); g = (.16, .62, .32)
    gm = glass(g, rough=.04)
    body = lathe([(.0, 0), (.030, 0), (.034, .004), (.034, .085), (.030, .096), (.016, .106), (.014, .112), (.014, .124), (.0, .124)], (0, 0, 0), gm, segs=96)
    for v in body.data.vertices:                                      # flutes up the sides, plain where the label sits
        r = math.hypot(v.co.x, v.co.y)
        if r > .025 and .006 < v.co.z < .09:
            a = math.atan2(v.co.y, v.co.x); k = 1 + .035 * math.cos(a * 18); v.co.x *= k; v.co.y *= k
    lathe([(.0, .006), (.028, .006), (.028, .084), (.0, .088)], (0, 0, 0), mat('salt', (.62, .8, .62), rough=.9), segs=32)
    lathe([(.0145, .108), (.0175, .109), (.0175, .123), (.0145, .124)], (0, 0, 0), mat('silver', (.8, .8, .78), rough=.25, metal=1.), segs=48)
    lathe([(.0, .124), (.009, .124), (.008, .130), (.015, .136), (.019, .146), (.015, .157), (.0, .162)], (0, 0, 0), gm, segs=48)
    lp = R.label_png('SALTS', bg=(234, 224, 196), fg=(50, 34, 22), w=300, h=170)
    wrap_label((0, 0, .030), .0358, .034, imgmat('saltlb', lp, rough=.85), arc=1.7)
    floor_shadow(); shoot(s, SC + 'salts.png', elev=6, target=((210, 300), (54, 14, 156, 286)))
    pth = os.path.join(ROOT, SC + 'salts.png'); im = cv2.imread(pth, cv2.IMREAD_UNCHANGED)   # let the shadow fade out before the edge
    im[..., 3] = (im[..., 3] * np.clip((206 - np.arange(210)) / 44., 0, 1)[None]).astype(np.uint8); cv2.imwrite(pth, im)

def half(o, keep_back):
    """cut a turned object in two along y = 0: keep the half behind (+y) or the half in front (-y)"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 1, 0),
                           clear_inner=keep_back, clear_outer=not keep_back)
    bm.to_mesh(o.data); return o

def specimen_jar(size):
    """a specimen jar in two layers, so the site can put the organ between them: the back (the far wall of glass and the spirit
    seen through it) and the front (the near glass, the cork, the paper label)"""
    def fn():
        dims = {'s': (.05, .13), 'm': (.05, .15), 'l': (.06, .19)}[size]; r, h = dims
        prof = [(.0, 0), (r, 0), (r + .002, .006), (r + .002, h - .012), (r * .86, h - .002), (r * .78, h + .004), (r * .78, h + .01)]
        res = {}
        for layer in ('back', 'front'):
            s = reset()
            gl = lathe(prof, (0, 0, 0), glass((.9, .95, .92), rough=.02), segs=64); gl.modifiers.new('s', 'SOLIDIFY').thickness = .0025
            liq = lathe([(.0, .004), (r - .001, .004), (r - .001, h * .76), (.0, h * .76)], (0, 0, 0), mat('spirit', (.42, .58, .45), rough=.1), segs=64)
            cork = cyl(r * .78, .022, (0, 0, h + .016), mat('cork', (.55, .38, .2), rough=.9, tex=TX['nap'], scale=8, amt=.3), verts=32)
            lp = R.label_png('', bg=(236, 228, 206), fg=(90, 70, 50), w=200, h=100)
            from props_study import wrap_label
            lb = wrap_label((0, 0, h * .8), r + .003, h * .12, imgmat('jl', lp, rough=.8), arc=.9); lb.rotation_euler = (0, 0, .55)
            fitpts = P._verts([gl, cork])
            if layer == 'back':
                half(gl, True); half(liq, True); cork.hide_render = True; lb.hide_render = True
                bk = mat('jarback', (.5, .42, .2) if size == 'l' else (.36, .5, .4), rough=.5); liq.data.materials[0] = bk
            else:
                half(gl, False); liq.hide_render = True
            floor_shadow() if layer == 'back' else None
            shoot(s, SC + 'jar-%s-%s.png' % (size, layer), elev=4, fit=fitpts, target=target_box(os.path.join(ROOT, SC + 'jar-%s-front.png' % size)))
    return fn

for _k in 'sml': T['jar-' + _k] = specimen_jar(_k)
T['salts'] = salts

def backdrop(weekend):
    """the study wall behind the desk, in exact register with the old drawing (1 px = 1 mm, ortho, head on), so every object the
    site sets on the shelf, the sill and the desk still lands: striped paper, picture rail, the shelf on brass brackets, the sash
    window (its panes left open for the site's sky), velvet curtains on tie-backs under a fringed pelmet, the sill, the desk's
    edge with its drawer and the dark knee-hole"""
    def fn():
        s = reset(); s.cycles.samples = 16 if QUICK else 64
        X = lambda px: (px - 412) / 1000.; Z = lambda py: (820 - py) / 1000.
        if weekend: base, stripe, curt = (40, 44, 40), (34, 40, 35), (.012, .07, .04)
        else: base, stripe, curt = (46, 40, 44), (40, 34, 39), (.16, .005, .025)
        px = 1024; img = np.zeros((px, px, 3), np.uint8)
        for k in range(16):
            img[:, k * 64:(k + 1) * 64] = (base if k % 2 == 0 else stripe)[::-1]
        for k in range(16):
            for j in range(11):
                cx = k * 64 + 32 + (0 if j % 2 == 0 else 0); cy = j * 92 + 46
                if k % 2 == 0:
                    cv2.ellipse(img, (cx, cy), (7, 12), 0, 0, 360, tuple(int(v * 1.6) for v in base[::-1]), 2, cv2.LINE_AA)
                    cv2.line(img, (cx, cy - 18), (cx, cy + 18), tuple(int(v * 1.4) for v in base[::-1]), 1, cv2.LINE_AA)
        n = np.random.default_rng(1).normal(0, 4, (px, px, 1)); img = np.clip(img + n, 0, 255).astype(np.uint8)
        wp = imgmatc('paper', img, rough=.85); wp.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .2
        wall = P.plane(.824, .82, (0, .05, .41), (math.pi / 2, 0, 0), wp)
        w = woodm((.16, .08, .035), 'wd'); br = brass(); dk = woodm((.09, .045, .02), 'dk')
        box((.824, .012, .012), (0, .04, Z(60)), w, bevel=.003)                                              # picture rail
        box((X(394) - X(8), .07, .014), ((X(8) + X(394)) / 2, .015, Z(477)), w, bevel=.003)                 # the shelf
        for bx in (40, 360):
            bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((0, .05, 0), (0, -.01, 0), (0, .05, -.04))]; bm.faces.new(vs)
            me = bpy.data.meshes.new('bk'); bm.to_mesh(me); o = bpy.data.objects.new('bk', me); bpy.context.collection.objects.link(o)
            o.location = (X(bx), 0, Z(484)); o.data.materials.append(br); o.modifiers.new('s', 'SOLIDIFY').thickness = .008
        # the window: opening, frame, sash bars; panes are holes (holdout) so the site's sky shows
        hold = bpy.data.materials.new('hold'); hold.use_nodes = True; nt = hold.node_tree; nt.nodes.clear()
        ho = nt.nodes.new('ShaderNodeHoldout'); outn = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ho.outputs[0], outn.inputs[0])
        P.plane(X(800) - X(430), Z(90) - Z(545), ((X(430) + X(800)) / 2, .045, (Z(90) + Z(545)) / 2), (math.pi / 2, 0, 0), hold)
        wall_ = bpy.data.objects['plane']
        cut = box((X(800) - X(430), .2, Z(90) - Z(545)), ((X(430) + X(800)) / 2, .05, (Z(90) + Z(545)) / 2), None, bevel=0); cut.hide_render = True
        bo = wall_.modifiers.new('b', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut
        for (x0, x1, z0, z1) in ((428, 438, 90, 545), (792, 802, 90, 545), (428, 802, 82, 94), (610, 622, 90, 545), (438, 792, 308, 320)):
            box((X(x1) - X(x0), .03, Z(z0) - Z(z1)), ((X(x0) + X(x1)) / 2, .035, (Z(z0) + Z(z1)) / 2), w, bevel=.002)
        box((X(820) - X(400), .09, Z(548) - Z(578)), ((X(400) + X(820)) / 2, .01, (Z(548) + Z(578)) / 2), w, bevel=.004)   # the sill
        box((X(822) - X(398), .06, .012), ((X(398) + X(822)) / 2, .02, Z(586)), w, bevel=.003)
        # curtains: gathered velvet, narrowing to the tie-backs, flaring to the floor below the sill
        vel = cloth(curt, 'velvet', sheen=.45)
        for side in (-1, 1):
            xo = X(404) if side < 0 else X(822); xi = X(470) if side < 0 else X(756)
            bm = bmesh.new(); NX, NZ = 28, 40; rows = []
            for j in range(NZ + 1):
                t = j / NZ; zz = Z(80) - t * (Z(80) - Z(615))
                tie = max(0, 1 - abs(t - .48) / .32) ** .8                                         # gathered at the tie-back
                width = (abs(xi - xo)) * (1 - .62 * tie) * (1 + .15 * max(0, t - .7))
                row = []
                for i in range(NX + 1):
                    u = i / NX; xx = xo + side * -1 * u * width
                    yy = -.012 - .012 * math.sin(u * 9 * math.pi) * (1 - .4 * tie) - .01 * tie
                    row.append(bm.verts.new((xx, yy, zz)))
                rows.append(row)
            for j in range(NZ):
                for i in range(NX): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            me = bpy.data.meshes.new('cur'); bm.to_mesh(me); o = bpy.data.objects.new('curtain', me); bpy.context.collection.objects.link(o)
            o.data.materials.append(vel); o.modifiers.new('s', 'SOLIDIFY').thickness = .006; smooth_mod(o, 1)
            tx = X(450) if side < 0 else X(774)
            lathe([(.0, 0), (.012, 0), (.02, .03), (.008, .045), (.012, .055), (.0, .06)], (tx, -.04, Z(352)), br, segs=20)   # tassels
            cyl(.004, .05, (tx, -.04, Z(300)), br, verts=8)
        # pelmet with a dagged fringe
        box((X(824) - X(396), .05, .02), ((X(396) + X(824)) / 2, -.005, Z(72)), br if False else mat('pelmet', (.55, .4, .15), rough=.5, metal=.3), bevel=.003)
        fr = mat('fringe', (.45, .3, .1), rough=.55, metal=.2)
        for k in range(28):
            x = X(400) + k * (X(822) - X(400)) / 28
            bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((x, -.03, Z(84)), (x + .015, -.03, Z(84)), (x + .0075, -.03, Z(97)))]; bm.faces.new(vs)
            me = bpy.data.meshes.new('fr'); bm.to_mesh(me); o = bpy.data.objects.new('fr', me); bpy.context.collection.objects.link(o); o.data.materials.append(fr)
        # the desk below: its top edge, front, drawer and the dark knee hole
        box((.86, .2, Z(640) - Z(690)), (0, -.05, (Z(640) + Z(690)) / 2), w, bevel=.006)
        box((.86, .02, Z(690)), (0, -.03, Z(690) / 2), dk, bevel=.002)
        box((X(650) - X(420), .012, Z(702) - Z(768)), ((X(420) + X(650)) / 2, -.042, (Z(702) + Z(768)) / 2), w, bevel=.004)
        box((X(590) - X(480), .006, .016), ((X(480) + X(590)) / 2, -.05, (Z(726) + Z(744)) / 2), br, bevel=.002)
        knee = box((X(330) - X(120), .03, Z(700)), ((X(120) + X(330)) / 2, -.04, Z(700) / 2), mat('knee', (.012, .01, .009), rough=.9), bevel=0)
        # light: a warm lamp from the left, the window's cool daylight, a little fill
        for (loc, e, col, sz) in (((-.5, -1., .9), 18, (1, .8, .58), .8), ((.6, -.3, .55), 6, (.7, .8, 1.), .5), ((0, -1.5, .4), 6, (1, .9, .8), 2.)):
            ld = bpy.data.lights.new('l', 'AREA'); ld.energy = e; ld.size = sz; ld.color = col
            l = bpy.data.objects.new('l', ld); bpy.context.collection.objects.link(l); l.location = loc
            l.rotation_euler = (Vector((0, 0, .4)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = .824
        c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); s.camera = c
        c.rotation_euler = (math.pi / 2, 0, 0); c.location = (0, -3, .41); cd.shift_y = (.41 - .41) / .824
        s.render.resolution_x, s.render.resolution_y = 824, 820
        out = os.path.join(ROOT, SC + ('backdrop-weekend.png' if weekend else 'backdrop.png')); s.render.filepath = out
        bpy.ops.render.render(write_still=True); print('wrote', out, flush=True)
    return fn

T['backdrop'] = backdrop(False); T['backdrop-weekend'] = backdrop(True)

if __name__ == '__main__': run(T)
