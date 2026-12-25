"""Outdoors, rebuilt in 3D (16 Dec 2026): the front yard of Pickman House, the street outside the gate, and both ends of the street
(up the hill: the gates of Copp's Hill burying ground; down the hill: the gates of the Medical College).
Everything above the roofs is left see-through, so the site's live Boston sky shows. The yard has the storm drain where the
Lodger Below looks up through the grate (16 Dec, Marie: "implication of monsters in the sewers").

Run one of:  python3 tools/room3d_out.py | room3d_street.py | room3d_gatel.py | room3d_gater.py  [face ...] [--quick] [--hot-only]
then        python3 tools/rooms_finish.py <out|street|gatel|gater>
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
from PIL import Image, ImageDraw, ImageFilter

EYE = (0, 0, 1.6)

def cobble_png(name='cobbles2', px=1024, seed=9):
    """granite setts with real stone in them (19 Dec, Marie: the street looked flooded): irregular worn blocks, each its own grey,
    speckled with grain, darker at the edges, set in gritty joints with dirt and a little moss"""
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (26, 24, 21)); d = ImageDraw.Draw(im); n = 14; t = px / n
    for _ in range(26000):                                                      # grit in the joints
        x, y = rnd.randrange(px), rnd.randrange(px); g = rnd.randint(18, 52); d.point((x, y), (g, g - 2, g - 6))
    for j in range(n):
        off = (j % 2) * t / 2 + rnd.uniform(-4, 4)
        for i in range(-1, n + 1):
            base = rnd.randint(62, 112); tint = rnd.choice(((0, 0, 0), (6, 2, -4), (-4, -2, 2), (8, 4, 0)))
            x0 = i * t + off + rnd.uniform(2, 6); y0 = j * t + rnd.uniform(2, 6); x1 = (i + 1) * t + off - rnd.uniform(2, 6); y1 = (j + 1) * t - rnd.uniform(2, 6)
            for k in range(6, 0, -1):                                          # darker edges, a lighter worn top
                g = base - k * 5; c = (g + tint[0], g + tint[1], g + tint[2])
                ins = (6 - k) * 1.6
                d.rounded_rectangle((x0 + ins, y0 + ins, x1 - ins, y1 - ins), radius=max(2, 9 - ins / 2), fill=c)
            for _ in range(int(t * t / 9)):                                    # the grain of the stone
                x, y = rnd.uniform(x0 + 3, x1 - 3), rnd.uniform(y0 + 3, y1 - 3); g = base + rnd.randint(-28, 30)
                d.point((x, y), (g + tint[0], g + tint[1], g + tint[2]))
            if rnd.random() < .25:                                             # a chip or a crack
                cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1); d.line((cx, cy, cx + rnd.uniform(-14, 14), cy + rnd.uniform(-14, 14)), fill=(30, 28, 25), width=2)
            if rnd.random() < .12:                                             # moss in the corner of the joint
                d.ellipse((x0 - 4, y1 - 6, x0 + 6, y1 + 4), fill=(38, 46, 26))
    im = im.filter(ImageFilter.GaussianBlur(.6))
    p = os.path.join(TEX, name + '.png'); im.save(p); return p

def gravel_png(name='gravel', px=1024, seed=10):
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (70, 64, 56)); d = ImageDraw.Draw(im)
    for _ in range(9000):
        x, y, r = rnd.randrange(px), rnd.randrange(px), rnd.randint(2, 6); g = rnd.randint(60, 140); d.ellipse((x, y, x + r, y + r), fill=(g, g - 4, g - 12))
    p = os.path.join(TEX, name + '.png'); im.save(p); return p

class Kit:
    def __init__(s):
        T = gen_textures(); s.T = T
        # rough stone and brick outdoors (yard merge, 20 Dec; Marie: the street looked flooded, the bricks too): rock_mat in room3d.py, no clear coat
        s.brick = rock_mat(brick_h_png('obrick', seed=21), .9, rough=(.8, .97), bump=.5, grain=.3, wall=True, name='obrick')
        s.brick2 = rock_mat(brick_h_png('obrick2', seed=33), .9, rough=(.8, .97), bump=.5, grain=.3, wall=True, name='obrick2')
        s.stone = mat('brownstone', (.32, .22, .16), rough=.8, tex=T['stone'], scale=1.5, amt=.45, bump=.3)
        s.granite = mat('granite', (.5, .48, .45), rough=.75, tex=T['stone'], scale=2, amt=.4, bump=.3)
        s.iron = mat('iron', (.03, .03, .035), metal=.6, rough=.45)
        s.peanut = mat('peanutshell', (.72, .55, .32), rough=.75)
        s.trim = mat('trim', (.75, .72, .65), rough=.6)
        s.door = mat('door', (.08, .03, .03), rough=.3, coat=.6, tex=T['woodv'], scale=1, amt=.3)
        s.glassdark = mat('glassdark', (.02, .025, .035), metal=.3, rough=.05, coat=1)
        # 25 Dec 2026: lit windows glow, they don't blaze (they had burnt out to white): a warm room behind, with curtains, lace or a blind in front
        s.lit = mat('glasslit', (.02, .012, .006), emit=((1, .55, .22), .11))
        s.curtain = mat('curtainlit', (.03, .01, .006), emit=((.8, .2, .09), .11))
        s.lace = mat('lacelit', (.05, .045, .035), emit=((1, .75, .45), .11))
        s.blind = mat('blindlit', (.05, .04, .025), emit=((.9, .6, .3), .1))
        s.paints = [mat('paint%d' % k, c, rough=.45, coat=.3) for k, c in enumerate([(.03, .09, .06), (.02, .02, .025), (.16, .03, .03), (.05, .07, .14), (.2, .16, .1)])]
        s.brassk = mat('doorbrass', (.8, .6, .25), metal=1, rough=.3)
        s.cob = rock_mat(setts_png('osetts', seed=9, irregular=.12), .8, rough=(.68, .95), bump=.7, grain=.35, name='setts')
        s.flag = rock_mat(setts_png('oflags', seed=12, n=4, ratio=(1., 1.25), palette=[(98, 96, 92), (88, 86, 84), (108, 104, 98), (80, 80, 82)],
                                    grout=(44, 40, 36), dome=False, irregular=.04), .5, rough=(.75, .95), bump=.35, grain=.4, name='flags')
        s.gravel = img_floor_mat(gravel_png(), .6, rough=.9, coat=0)
        s.leaf = mat('leaf', (.06, .1, .05), rough=.8, sheen=.3)
        s.bark = mat('bark', (.12, .09, .07), rough=.9, tex=T['woodv'], scale=2, amt=.6, bump=.5)
        s.burlap = mat('burlap', (.45, .35, .22), rough=1, tex=T['nap'], scale=3, amt=.4, sheen=.3)
        s.terracotta = mat('terracotta', (.55, .26, .15), rough=.8)
        s.soil = mat('soil', (.06, .04, .03), rough=1)

def world(s, strength=.9):
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.32, .36, .46, 1); w.inputs[1].default_value = strength
    s.render.film_transparent = True

DOOR = []
def facade(K, x, y, ang, width, floors, seed, door=True, number=None, lit_p=.35, height_floor=3.1, stoop=True, mat_b=None, door_i=0):
    """a North End brick row house front facing direction ang (0 = facing -y, toward a viewer at smaller y), centred at (x, y).
    25 Dec 2026: no two alike. Each seed picks its own storey height, lintels, shutters, door colour and hood, cornice and chimneys,
    and every window has a frame and sashes, with curtains, lace or a blind where it is lit."""
    rnd = random.Random(seed); c, s_ = math.cos(ang), math.sin(ang); parts = []; R = (0, 0, ang)
    def P(u, v, z): return (x + u * c - v * s_, y + u * s_ + v * c, z)
    # every plain block of the front goes into one mesh per material: thousands of separate objects made the scene take ten minutes to build
    batch = {}; indoor = [False]
    def B(size, u, v, z, m, bev=0):
        if indoor[0]: o = box(size, P(u, v, z), m, bev, rot=R); parts.append(o); return o       # the door's own pieces stay objects (they are tapped)
        bm = batch.setdefault(m.name, (bmesh.new(), m))[0]; hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        vs = [bm.verts.new((q[0] - x, q[1] - y, q[2])) for q in (P(u + a * hx, v + b_ * hy, z + c_ * hz) for a in (-1, 1) for b_ in (-1, 1) for c_ in (-1, 1))]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([vs[k] for k in f])
    hf = height_floor + rnd.choice((-.2, -.1, 0, 0, .12, .25)); H = floors * hf + .6
    lintel = rnd.choice(('flat', 'flat', 'hood', 'brown')); shut = rnd.random() < .4; paint = rnd.choice(K.paints); dpaint = rnd.choice(K.paints)
    B((width, .4, H), 0, .2, H / 2, mat_b or (K.brick if seed % 2 else K.brick2))
    B((width + .1, .55, .3), 0, -.05, H + .1, K.trim, .02)                                     # cornice
    if rnd.random() < .6:
        for k in range(int(width / .3)): B((.12, .12, .14), -width / 2 + .15 + k * .3, -.3, H - .1, K.trim)        # dentils under it
    else: B((width, .08, .5), 0, -.02, H - .35, K.stone)                                                             # or a plain frieze
    B((width, .5, .55), 0, -.05, .27, K.stone, .01)                                            # stone base
    B((.06, .3, H), -width / 2 + .0, -.05, H / 2, K.stone)                                     # the party line between houses
    for cx_ in ((-width * .3,), (width * .3,)) if rnd.random() < .7 else ((0,),):              # chimney stacks with pots
        B((.9, .5, 1.1), cx_[0], .5, H + .7, mat_b or K.brick2)
        for q in (-.2, .2): parts.append(cyl(.1, .35, P(cx_[0] + q, .5, H + 1.4), K.terracotta, verts=10))
    if rnd.random() < .5: parts.append(tube_line(P(width / 2 - .25, -.06, .5), P(width / 2 - .25, -.06, H), K.iron, .045))    # a downpipe
    nwin = max(2, int(width / 1.6)); dx = width / nwin; door_i = (min(door_i, nwin - 1) if door_i >= 0 else nwin // 2) if door else -1; DOOR.clear()
    for f in range(floors):
        z0 = .9 + f * hf; wh = 1.6 if f < floors - 1 else 1.3
        for i in range(nwin):
            u = -width / 2 + dx * (i + .5)
            if f == 0 and i == door_i:
                n0 = len(parts); indoor[0] = True
                B((1.0, .1, 2.3), u, -.02, 1.55, dpaint, .01)
                for pu in (-.24, .24):                                                          # four raised panels
                    for pz, ph in ((1.0, .8), (2.05, 1.0)): B((.34, .03, ph), u + pu, -.08, pz, dpaint, .012)
                parts.append(sph(.035, P(u + .38, -.12, 1.5), K.brassk))
                B((1.3, .14, .2), u, -.04, 2.95, K.trim, .01)
                B((1.0, .08, .35), u, -.03, 2.7, K.lit if rnd.random() < .6 else K.glassdark)
                for q in (-.25, 0, .25): B((.03, .1, .35), u + q, -.04, 2.7, K.trim)             # fanlight bars
                for q in (-.6, .6): B((.14, .12, 2.75), u + q, -.04, 1.8, K.trim, .01)           # pilasters
                if rnd.random() < .5:                                                            # a hood on brackets
                    B((1.7, .5, .1), u, -.27, 3.12, K.trim, .02)
                    for q in (-.7, .7): B((.1, .35, .3), u + q, -.2, 2.95, K.trim, .02)
                if stoop:
                    for k in range(3): B((1.4, .35, .2), u, -.2 - .35 * k, .6 - .2 * k - .1, K.granite, .01)
                    if rnd.random() < .6:
                        for q in (-.72, .72):
                            parts.append(tube_line(P(u + q, -.15, 1.45), P(u + q, -1.15, .95), K.iron, .02))
                            for k in range(3): parts.append(tube_line(P(u + q, -.2 - .4 * k, .55 - .2 * k), P(u + q, -.2 - .4 * k, 1.42 - .2 * k), K.iron, .014))
                indoor[0] = False; DOOR.extend(parts[n0:]); DOOR.append(P(u, 0, 0))
                if number: parts.append(text(number, P(u, -.08, 3.15), (math.pi / 2, 0, ang), .14, K.brassk))
                continue
            lit = rnd.random() < lit_p; zc = z0 + .2 + wh / 2
            B((.85, .06, wh), u, -.0, zc, K.lit if lit else K.glassdark)
            if lit:
                kind = rnd.choice(('curtains', 'curtains', 'lace', 'blind', 'bare'))
                if kind == 'curtains':
                    for q in (-.28, .28): B((.26, .03, wh), u + q, -.035, zc, K.curtain)
                elif kind == 'lace': B((.85, .03, wh * .55), u, -.035, zc - wh * .22, K.lace)
                elif kind == 'blind': B((.85, .03, wh * rnd.uniform(.3, .6)), u, -.035, zc + wh * .25, K.blind)
            for q in (-.44, .44): B((.05, .1, wh + .06), u + q, -.05, zc, K.trim)               # the frame
            B((.93, .1, .05), u, -.05, zc + wh / 2, K.trim); B((.93, .1, .05), u, -.05, zc - wh / 2, K.trim)
            B((.88, .11, .045), u, -.055, zc, K.trim)                                             # the meeting rail
            B((.03, .09, wh), u, -.05, zc, K.trim)                                                # one glazing bar: two-over-two sashes
            B((1.05, .2, .1), u, -.06, z0 + .13, K.granite, .01)                                  # sill
            if lintel == 'flat': B((1.05, .14, .16), u, -.04, zc + wh / 2 + .1, K.granite, .01)
            elif lintel == 'brown': B((1.15, .16, .24), u, -.05, zc + wh / 2 + .14, K.stone, .02)
            else:
                B((1.15, .22, .09), u, -.08, zc + wh / 2 + .2, K.stone, .02); B((1.0, .14, .14), u, -.04, zc + wh / 2 + .09, K.stone, .01)
            if shut:
                for q in (-.68, .68): B((.4, .04, wh), u + q, -.03, zc, paint, .005)
            if f == 0 and rnd.random() < .25:                                                    # a window box
                B((.9, .2, .16), u, -.2, z0 + .1, paint, .01)
            if lit and rnd.random() < .4: point(P(u, -.6, z0 + 1.0), 22, (1, .7, .4), .2)
    for name, (bm, m) in batch.items():
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('front_' + name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('front_' + name, me)
        bpy.context.collection.objects.link(o); o.location = (x, y, 0); me.materials.append(m); parts.append(o)
    return parts

def tube_line(p0, p1, m, r=.015):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(r, d.length, tuple((p0 + p1) / 2), m, verts=6); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o

def gas_lamp(K, x, y, name=None):
    """a cast-iron street lamp: fluted post on a swelling base, ladder bar, a four-paned lantern with a flame inside and a vented cap"""
    from room3d import _globe_mat
    parts = [lathe([(.11, 0), (.12, .1), (.075, .22), (.06, .7), (.07, .78), (.045, .9), (.04, 2.95), (.07, 3.02), (.05, 3.1)], (x, y, 0), K.iron, segs=16)]
    parts.append(box((.6, .03, .03), (x, y, 2.85), K.iron, 0))
    pane = bpy.data.materials.get('lamppane')
    if not pane:
        pane = _globe_mat().copy(); pane.name = 'lamppane'
        for n in pane.node_tree.nodes:
            if n.type == 'MAP_RANGE': n.inputs['From Min'].default_value = -.25; n.inputs['From Max'].default_value = .3; n.inputs['To Max'].default_value = .45
    g = cyl(.2, .45, (x, y, 3.36), pane, verts=4, r2=.13); parts.append(g)
    for k in range(4):                                                                  # the four corner bars
        a_ = math.pi / 4 + k * math.pi / 2
        parts.append(tube_line((x + .135 * math.cos(a_), y + .135 * math.sin(a_), 3.13), (x + .205 * math.cos(a_), y + .205 * math.sin(a_), 3.59), K.iron, .012))
    parts.append(cyl(.215, .03, (x, y, 3.59), K.iron, verts=4)); parts.append(cyl(.14, .03, (x, y, 3.13), K.iron, verts=4))
    parts.append(cyl(.24, .16, (x, y, 3.68), K.iron, verts=4, r2=.05)); parts.append(cyl(.05, .1, (x, y, 3.8), K.iron, verts=8))
    parts.append(sph(.03, (x, y, 3.86), K.iron))
    point((x, y, 4.05), 220, (1, .72, .4), .1); lamp_at('gas', (x, y, 3.35), 1.2)
    if name: hot(name, *parts)
    return parts

def railing(K, x0, x1, y, h=1.1, spacing=.14, gap=None):
    parts = [box((x1 - x0, .05, .05), ((x0 + x1) / 2, y, h), K.iron, .005), box((x1 - x0, .04, .04), ((x0 + x1) / 2, y, .15), K.iron, .005)]
    n = int((x1 - x0) / spacing)
    for k in range(n + 1):
        x = x0 + k * spacing
        if gap and gap[0] < x < gap[1]: continue
        parts += [cyl(.012, h, (x, y, h / 2), K.iron, verts=8), cyl(.025, .1, (x, y, h + .06), K.iron, verts=4, r2=.001)]
    return parts

def tree(K, x, y, h=6, r=2.2, bare=True, seed=1):
    """a street tree. Its leaves follow the season (room3d.SEASON): bare in winter and snow, small bright green in spring,
    full dark green in summer, orange, red and yellow in autumn"""
    import room3d as _R
    season = _R.SEASON if _R.SEASON in ('spring', 'summer', 'autumn') else ''
    # 23 Dec 2026 (Marie: the bare branches were straight pipes stepping down in width at every joint): every limb now tapers
    # into its children, bends a little along its length, and has a rounded knuckle where it forks; the trunk flares at the root;
    # and with no leaves on, each tip carries a spray of fine twigs, so a winter tree reads as a tree against the sky
    rnd = random.Random(seed); tips = []
    parts = [cyl(.16, h * .55, (x, y, h * .27), K.bark, r2=.105, verts=16), cyl(.26, .35, (x, y, .17), K.bark, r2=.16, verts=16)]
    # 25 Dec 2026: every limb and knuckle of a tree goes into one mesh. As separate objects (about 350 a tree) four winter trees
    # took over eight minutes to build before a single face rendered; the shapes and the random sequence are unchanged
    from mathutils import Matrix
    wood_bm = bmesh.new()
    def limb(a, b, w0, w1):
        M = Matrix.Translation((a + b) / 2) @ Vector((0, 0, 1)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
        bmesh.ops.create_cone(wood_bm, cap_ends=True, segments=10, radius1=w0, radius2=w1, depth=(b - a).length, matrix=M)
    def knuckle(r_, at): bmesh.ops.create_uvsphere(wood_bm, u_segments=12, v_segments=8, radius=r_, matrix=Matrix.Translation(at))
    def branch(p, d, L, w, depth):
        p = Vector(p)
        if depth == 0 or L < .25: tips.append(p); return
        bend = Vector((rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), rnd.uniform(-.05, .15)))
        m_ = p + d * (L * .5) + bend * L * .2; q = m_ + (d + bend * .5).normalized() * (L * .5)
        wm = w * .83; wq = w * .66
        limb(p, m_, w, wm); limb(m_, q, wm, wq); knuckle(wm * 1.02, m_); knuckle(wq * 1.08, q)
        d2 = (q - m_).normalized()
        for k in range(2 + (depth > 2)):
            nd = (d2 + Vector((rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), rnd.uniform(.1, .6)))).normalized()
            branch(tuple(q), nd, L * .7, wq, depth - 1)
    for k in range(4):
        a = k * 1.6 + rnd.random(); branch((x, y, h * .5), Vector((math.cos(a), math.sin(a), 1.2)).normalized(), h * .25, .095, 4)
    wme = bpy.data.meshes.new('limbs'); wood_bm.to_mesh(wme); wood_bm.free(); wo = bpy.data.objects.new('limbs', wme); bpy.context.collection.objects.link(wo)
    for pl in wme.polygons: pl.use_smooth = True
    wme.materials.append(K.bark); parts.append(wo)
    if not season:                                                   # winter: fine twigs off every tip, in one mesh
        bm = bmesh.new()
        for t in tips:
            for k in range(5):
                d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(.2, 1.2))).normalized(); L = rnd.uniform(.25, .55)
                a0 = t; a1 = t + d * L * .55; a2 = a1 + (d + Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), .3))).normalized() * L * .45
                for (u, v, r0) in ((a0, a1, .012), (a1, a2, .007)):
                    ax = (v - u).normalized(); sd = ax.orthogonal().normalized() * r0; sd2 = ax.cross(sd).normalized() * r0
                    ring0 = [bm.verts.new(u + sd * math.cos(i * 2.094) + sd2 * math.sin(i * 2.094)) for i in range(3)]
                    tip = bm.verts.new(v)
                    for i in range(3): bm.faces.new((ring0[i], ring0[(i + 1) % 3], tip))
        me = bpy.data.meshes.new('twigs'); bm.to_mesh(me); tw = bpy.data.objects.new('twigs', me); bpy.context.collection.objects.link(tw)
        tw.data.materials.append(K.bark); parts.append(tw)
    if season:
        cols = {'spring': [(.22, .42, .06), (.3, .5, .08), (.18, .36, .05)], 'summer': [(.04, .12, .03), (.05, .15, .04), (.07, .14, .04)],
                'autumn': [(.6, .22, .03), (.55, .08, .03), (.7, .45, .05), (.35, .2, .04)]}[season]
        ms = [mat('leaf_%s%d' % (season, i), c, rough=.75, sheen=.35, tex=K.T['nap'], scale=6, amt=.35, bump=.4) for i, c in enumerate(cols)]
        # foliage as thousands of small leaves round the twig ends (one mesh), not balls
        n_per, lsz, spread = {'spring': (50, .065, .34), 'summer': (170, .11, .55), 'autumn': (120, .1, .5)}[season]
        parts.append(leaf_cloud(tips, n_per, lsz, spread, ms, rnd))
        if season == 'autumn':   # fallen leaves round the foot of it
            for j in range(60):
                a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(.2, r * .9)
                box((.06, .04, .004), (x + d * math.cos(a), y + d * math.sin(a), .01), rnd.choice(ms), 0, rot=(0, 0, rnd.uniform(0, 3)))
    return parts

def leaf_cloud(centres, n_per, lsz, spread, mats, rnd, up=.05):
    """many small leaf cards scattered round each centre, in one mesh, each with one of the given materials"""
    import bmesh
    bm = bmesh.new()
    for t in centres:
        t = Vector(t)
        for j in range(n_per):
            c = t + Vector((rnd.gauss(0, spread * .5), rnd.gauss(0, spread * .5), rnd.gauss(up, spread * .4)))
            ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, 1))).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u)
            L_ = lsz * rnd.uniform(.7, 1.3)
            f = bm.faces.new([bm.verts.new(c + u * L_ * .5), bm.verts.new(c + v * L_ * .32), bm.verts.new(c - u * L_ * .5), bm.verts.new(c - v * L_ * .32)])
            f.material_index = rnd.randrange(len(mats))
    me = bpy.data.meshes.new('foliage'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('foliage', me); bpy.context.collection.objects.link(o)
    for m_ in mats: o.data.materials.append(m_)
    return o

def wrapped_fig(K, x, y, h=1.6):
    """the North End fig tree: wrapped in burlap with a bucket on top for the winter, as the old families do; unwrapped and in
    leaf from spring to autumn"""
    import room3d as _R
    if _R.SEASON in ('spring', 'summer', 'autumn'):
        rnd = random.Random(int(x * 10)); p = []
        for k in range(5):   # stems from the ground, leaning out
            a = k * 1.3; top = (x + .35 * math.cos(a), y + .35 * math.sin(a), h * rnd.uniform(.8, 1.05))
            d = Vector(top) - Vector((x, y, 0)); o = cyl(.035, d.length, tuple(Vector((x, y, 0)) + d / 2), K.bark, verts=8)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); p.append(o)
        col = {'spring': (.25, .45, .08), 'summer': (.06, .17, .04), 'autumn': (.5, .45, .08)}[_R.SEASON]
        lm = mat('figleaf_' + _R.SEASON, col, rough=.7, sheen=.3, tex=K.T['nap'], scale=6, amt=.3, bump=.3)
        lm2 = mat('figleaf2_' + _R.SEASON, tuple(c * .8 for c in col), rough=.7, sheen=.3)
        ctr = [(x + rnd.uniform(-.4, .4), y + rnd.uniform(-.4, .4), h * rnd.uniform(.5, 1.0)) for k in range(12)]
        p.append(leaf_cloud(ctr, 26 if _R.SEASON != 'spring' else 12, .16, .3, [lm, lm2], rnd))
        if _R.SEASON != 'spring':
            for k in range(8): p.append(sph(.03, (x + rnd.uniform(-.4, .4), y + rnd.uniform(-.4, .4), h * rnd.uniform(.5, .95)), mat('fig', (.25, .12, .2), rough=.5)))
        return p
    p = [lathe([(.0, 0), (.3, .1), (.42, .6), (.38, 1.1), (.2, h - .2), (.0, h - .1)], (x, y, 0), K.burlap, segs=24)]
    for k in range(5):
        bpy.ops.mesh.primitive_torus_add(major_radius=.4 - .03 * k if k < 3 else .3, minor_radius=.008, location=(x, y, .3 + k * .25)); t = bpy.context.active_object; t.data.materials.append(mat('twine', (.6, .5, .3), rough=1)); p.append(t)
    p.append(cyl(.22, .28, (x, y, h), mat('bucket', (.35, .35, .38), metal=.7, rough=.5), r2=.17))
    return p

def pot(K, x, y, r=.18, plant='geranium', seed=0):
    rnd = random.Random(seed); p = [lathe([(.0, 0), (r * .7, 0), (r, r * 1.6), (r * 1.1, r * 1.7), (r * .9, r * 1.7)], (x, y, 0), K.terracotta)]
    p.append(cyl(r * .9, .02, (x, y, r * 1.6), K.soil))
    for k in range(9):
        a = k * 2.4; px, py = x + r * .6 * math.cos(a) * rnd.random(), y + r * .6 * math.sin(a) * rnd.random()
        if plant == 'geranium':
            import room3d as _R
            if _R.SEASON in ('bare', 'snow'):    # winter: cut back to a few dry stalks
                p.append(cyl(.006, .14, (px, py, r * 1.7 + .07), mat('drystalk', (.25, .18, .1), rough=.9), rot=(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0), verts=6))
                continue
            p.append(sph(.06, (px, py, r * 1.7 + .12 + .1 * rnd.random()), K.leaf, (1, 1, .5)))
            if k % 2: p.append(sph(.04, (px, py, r * 1.7 + .26 + .06 * rnd.random()), mat('geranium', (.8, .05, .05), rough=.6)))
        elif plant == 'herb':
            p.append(cyl(.006, .3, (px, py, r * 1.7 + .15), mat('herb%d' % (seed % 2), (.15, .25, .12) if seed % 2 else (.1, .3, .1), rough=.8)))
            p.append(sph(.03, (px, py, r * 1.7 + .3), mat('herbtop%d' % (seed % 2), (.12, .25, .1), rough=.8), (1, 1, 1.6)))
    return p

# ------------------------------------------------------------------------------------------------ the crow playground (19 Dec)
def _tube(pts, r, m, name='tube'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for k, pt in enumerate(pts):
        bp = sp.bezier_points[k]; bp.co = pt; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = r; cu.bevel_resolution = 3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o

def _limb(a, b, r, m, r2=None):
    a, b = Vector(a), Vector(b); d = b - a; mid = (a + b) / 2
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return cyl(r, d.length, tuple(mid), m, rot=tuple(rot), verts=10, r2=r2)

def watering_can(K, x, y):
    zinc = mat('galv', (.52, .54, .53), metal=.85, rough=.5, tex=K.T['stone'], scale=6, amt=.3, bump=.05)
    p = [lathe([(.0, 0), (.14, 0), (.15, .02), (.15, .26), (.13, .3), (.0, .31)], (x, y, 0), zinc, segs=40)]
    p.append(lathe([(.06, 0), (.07, .02), (.065, .035)], (x, y + .04, .3), zinc, segs=24))                   # the filler
    p.append(_limb((x, y - .12, .05), (x, y - .52, .42), .022, zinc, r2=.012))                               # the long spout
    p.append(sph(.045, (x, y - .54, .44), zinc, (1, .35, 1)))                                                 # the rose
    p.append(cyl(.04, .006, (x, y - .565, .445), mat('rosebrass', (.62, .46, .22), metal=1, rough=.35), rot=(math.pi / 2, 0, 0)))
    p.append(_tube([(x, y + .13, .3), (x, y + .02, .47), (x, y - .1, .3)], .012, zinc, 'canhandle'))        # top handle
    p.append(_tube([(x, y + .15, .27), (x, y + .23, .17), (x, y + .15, .07)], .012, zinc, 'canhandle2'))    # back handle
    return p

def crow_table(K, x, y):
    wood = mat('tablewood', (.3, .21, .13), rough=.8, tex=K.T['wood'], scale=2, amt=.4)
    p = [cyl(.05, 1.4, (x, y, .7), wood, verts=12), box((.6, .6, .04), (x, y, 1.42), wood, .01)]
    for sx in (-1, 1):
        for sy in (-1, 1): p.append(cyl(.018, .42, (x + sx * .27, y + sy * .27, 1.65), wood, verts=8))
        p.append(box((.04, .64, .05), (x + sx * .29, y, 1.45), wood, .005))                                 # a lip to keep nuts on
    for sy in (-1, 1): p.append(box((.72, .42, .025), (x, y + sy * .18, 1.97), mat('shingle', (.18, .14, .1), rough=.85, tex=K.T['wood'], scale=4, amt=.5), .005, rot=(-sy * .55, 0, 0)))
    for k in range(30):
        rnd = random.Random(k); p.append(sph(.022, (x + rnd.uniform(-.22, .22), y + rnd.uniform(-.22, .22), 1.455), K.peanut, (1.6, 1, .8)))
    p.append(cyl(.09, .04, (x + .12, y - .14, 1.46), mat('waterdish', (.7, .72, .7), rough=.25, coat=.6)))
    return p

def gift_saucer(K, x, y):
    stump = mat('stump', (.28, .2, .13), rough=.9, tex=K.T['wood'], scale=3, amt=.5, bump=.4)
    p = [cyl(.16, .4, (x, y, .2), stump, verts=16), cyl(.17, .025, (x, y, .41), mat('saucer', (.82, .8, .72), rough=.3, coat=.5))]
    shin = [mat('shiny', (.9, .75, .3), metal=1, rough=.15), mat('redglass', (.8, .05, .05), rough=.05, transmission=.6),
            mat('silver', (.85, .85, .85), metal=1, rough=.15), mat('blueglass', (.1, .3, .8), rough=.05, transmission=.6)]
    for k in range(8):
        rnd = random.Random(30 + k); a = rnd.uniform(0, 6.3); r = rnd.uniform(0, .1)
        p.append(sph(.016 + .006 * (k % 3), (x + r * math.cos(a), y + r * math.sin(a), .435), shin[k % 4], (1, 1, .5 if k % 2 else 1)))
    p.append(box((.07, .015, .004), (x - .03, y + .05, .43), shin[0], .001, rot=(0, 0, .6)))                 # a little key
    return p

def crow_bath(K, x, y):
    stone = K.granite
    p = [lathe([(.12, 0), (.1, .06), (.07, .1), (.06, .55), (.09, .62), (.3, .68), (.32, .74), (.29, .75), (.08, .7), (.0, .7)], (x, y, 0), stone, segs=40)]
    p.append(cyl(.27, .01, (x, y, .73), mat('bathwater', (.2, .25, .28), rough=.02, coat=1., transmission=.3)))
    return p

def crow_slate(K, x, y):
    sl = label_png('PEANUTS', 'paid in shinies', bg=(28, 30, 32), fg=(220, 218, 205), w=300, h=200)
    stake = mat('stake2', (.35, .26, .16), rough=.85)
    return [cyl(.015, .6, (x, y, .3), stake, verts=8), plane_img(sl, .3, .2, (x - .03, y, .62), (math.pi / 2, 0, -math.pi / 2), name='crowslate'),
            box((.02, .33, .23), (x - .01, y, .62), mat('slateframe', (.3, .2, .12), rough=.7), .003)]


# ------------------------------------------------------------------------------------------------ the yard


def crow3d(loc, facing=1, sc=1., turn=0.):
    """a crow, the same sculpt as props_creatures.crow, set into the scene: glossy black, stout beak, bead eyes, thin legs"""
    import sdf3d as D
    f = 1
    def body(P):
        d = D.cap(P, (-f * .045, 0, .19), (f * .04, 0, .235), .08, .088)
        d = D.U(d, D.ell(P, (f * .1, 0, .31), (.058, .052, .056)), .05)
        d = D.U(d, D.cap(P, (f * .14, 0, .31), (f * .22, 0, .292), .024, .003), .01)
        d = D.U(d, D.cap(P, (-f * .08, 0, .17), (-f * .19, 0, .12), .032, .026), .02)
        for sy in (-1, 1): d = D.U(d, D.cap(P, (f * .04, sy * .062, .235), (-f * .14, sy * .04, .15), .035, .014), .015)
        return d
    v, fc = D.mesh(body, (-.26, -.12, .05), (.26, .12, .38), .004)
    o = D.to_blender(v, fc, 'crow'); o.data.materials.append(mat('crowfeather', (.02, .02, .03), rough=.35, coat=.5, sheen=.3))
    bk = mat('crowbeak', (.03, .03, .03), rough=.3); parts = [o]
    for sy in (-.04, .04): parts.append(sph(.009, (.128, sy, .322), mat('crowbead', (.01, .01, .01), rough=.05, coat=1.)))
    for (lx, sy) in ((-.012, -.018), (.018, .018)): parts.append(cyl(.0045, .11, (lx, sy, .1), bk, verts=8))
    e = bpy.data.objects.new('crowgroup', None); bpy.context.collection.objects.link(e)
    for q in parts: q.parent = e
    e.scale = (sc, sc, sc); e.location = (loc[0], loc[1], loc[2] - .045 * sc); e.rotation_euler = (0, 0, turn + (0 if facing > 0 else math.pi))
    return parts

def tube(pts, r, m, r_end=None):
    """a round tube through points (a poly curve with a bevel), tapering to r_end"""
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1); sp.points[k].radius = 1 + ((r_end / r - 1) * k / max(1, len(pts) - 1) if r_end else 0)
    cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = bpy.data.objects.new('tube', cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o


def build_out():
    s = reset(); world(s); K = Kit()
    # ground: the yard is gravel with a flagstone path from the stoop to the gate
    box((10, 8, .1), (0, -.5, -.05), K.gravel, 0)
    box((1.3, 8, .1), (0, -.5, -.04), K.flag, 0)
    box((60, 12, .1), (0, 10, -.15), K.cob, 0)                        # the street
    for sy in (4.6, 15.4): box((60, 1.8, .2), (0, sy + (.0 if sy < 10 else 0), -.05), K.flag, .01)
    # behind: the house, number 13
    hf = facade(K, 0, -4.5, math.pi, 8, 3, 7, door=True, number='13', lit_p=.35, door_i=-1)
    hot('door', *[o for o in DOOR if not isinstance(o, tuple)])
    hot('knocker', cyl(.07, .02, (0, -4.36, 1.9), mat('brassk', (.8, .6, .25), metal=1, rough=.25), rot=(math.pi / 2, 0, 0)))
    bpy.ops.mesh.primitive_torus_add(major_radius=.08, minor_radius=.012, location=(0, -4.34, 1.82)); t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(mat('brassk2', (.8, .6, .25), metal=1, rough=.25)); hot('knocker', t)
    sg = label_png('PICKMAN HOUSE', 'Rooms to Let. Respectable lodgers only.', bg=(30, 25, 22), fg=(210, 180, 120), w=420, h=200)
    hot('sign', plane_img(sg, 1.2, .55, (2.0, -4.12, 1.5), (math.pi / 2, 0, math.pi)), box((1.3, .04, .65), (2.0, -4.15, 1.5), K.iron, .01))
    hot('litwindow', box((1.0, .1, 1.7), (2.7, -4.45, 4.95), K.curtain, 0))
    point((2.7, -3.6, 4.9), 40, (1, .6, .35), .2)
    # the yard's sides: neighbours' walls
    for sx in (-1, 1):
        box((.4, 9, 2.2), (sx * 5, -.5, 1.1), K.brick2, 0)
        facade(K, sx * 9, -4.5, math.pi, 7.5, 3, 11 + sx, door=True, lit_p=.3)
    # ahead: the iron fence and the gate, the street, the houses across
    hot('gate', *railing(K, -.65, .65, 4.0, 1.3, .12), cyl(.06, 1.6, (-.75, 4.0, .8), K.iron), cyl(.06, 1.6, (.75, 4.0, .8), K.iron))
    railing(K, -5, -.8, 4.0); railing(K, .8, 5, 4.0)
    for k, x in enumerate((-10, -2.5, 5)): hot('across', *facade(K, x, 17, 0, 7.4, 3, 40 + k, door=True, lit_p=.4))
    hot('lamp', *gas_lamp(K, 2.2, 15.2))
    gas_lamp(K, -9, 4.8)
    # ahead, inside the fence: geraniums by the path, the wrapped fig
    gr = []
    for k in range(5): gr += pot(K, -1.2 - .4 * k, 3.0 - .5 * k, .16, 'geranium', k)
    hot('geraniums', *gr)
    hot('fig', *wrapped_fig(K, 2.4, 3.0))
    # left: the iron table and chairs under the striped umbrella, a potted fig, rosemary and basil
    tb = [cyl(.45, .03, (-3.2, 1.0, .74), K.iron), cyl(.03, .72, (-3.2, 1.0, .37), K.iron), cyl(.3, .03, (-3.2, 1.0, .02), K.iron)]
    for (cx, cy) in ((-3.9, 1.2), (-2.6, 1.6), (-3.3, .2)):
        tb += [box((.42, .42, .03), (cx, cy, .45), K.iron, .01), box((.42, .03, .5), (cx, cy + .2, .72), K.iron, .01)]
        for (a, b) in ((-.18, -.18), (.18, -.18), (-.18, .18), (.18, .18)): tb.append(cyl(.012, .45, (cx + a, cy + b, .22), K.iron, verts=8))
    tb.append(cyl(.02, 2.3, (-3.2, 1.0, 1.15), K.iron))
    for k in range(8):
        a0 = k * math.pi / 4; v = [(-3.2, 1.0, 2.35)]
        for a in (a0, a0 + math.pi / 4): v.append((-3.2 + 1.3 * math.cos(a), 1.0 + 1.3 * math.sin(a), 1.95))
        me = bpy.data.meshes.new('umb%d' % k); me.from_pydata(v, [], [(0, 1, 2)]); o = bpy.data.objects.new('umb%d' % k, me); bpy.context.collection.objects.link(o)
        o.data.materials.append(mat('stripe%d' % (k % 2), (.6, .06, .08) if k % 2 else (.85, .82, .72), rough=.8, sheen=.4)); tb.append(o)
    hot('table', *tb)
    hot('potfig', *wrapped_fig(K, -4.4, -1.6, 1.3), cyl(.3, .4, (-4.4, -1.6, .2), K.terracotta))
    hb = []
    for k in range(3): hb += pot(K, -4.4, -.2 + .45 * k, .17, 'herb', k)
    hot('herbs', *hb)
    # right: the tomato stakes, the watering can, the crow post with its saucer, a bare tree with the crow on the branch, the storm drain
    tm = []
    for k in range(4):
        tm.append(cyl(.015, 1.6, (3.6 + .35 * k, -1.6, .8), mat('stake', (.4, .3, .18), rough=.9), verts=6))
        tm.append(cyl(.012, 1.2, (3.6 + .35 * k, -1.6, .6), mat('vine', (.25, .22, .1), rough=1), rot=(.1, .1 * k, 0), verts=6))
    tm.append(sph(.05, (3.95, -1.55, .9), mat('greentom', (.3, .5, .15), rough=.4, coat=.5)))
    box((2.0, .9, .15), (4.1, -1.6, .07), K.soil, .02)
    hot('tomatoes', *tm)
    # ---- THE CROW PLAYGROUND, merged (20 Dec): both chats' versions, agreed in the hand-off doc. Centrepiece: the roofed bird table,
    # the stone bath, the gift saucer on its stump, Petunia's slate and the storm lantern (kettle chat). Around them: the perch tree
    # with its swing and hanging shinies, the ladder, the puzzle box, the wire peanut feeder and BARTHOLOMEW'S board (audit chat).
    # Moved about 0.9 m nearer the viewer than the first versions, so it reads. Three sculpted crows: table, perch, the bath's rim.
    wd = mat('post', (.3, .22, .14), rough=.8); wd2 = mat('post2', (.36, .27, .17), rough=.75)
    shiny = mat('shinyhang', (.85, .82, .75), metal=1, rough=.15); brassm = mat('brasshang', (.85, .62, .25), metal=1, rough=.2)
    # the watering can: the audit chat's, chosen from the side-by-side test (it reads better side-on at this distance)
    if True:
        zinc = mat('zinc', (.58, .59, .57), metal=.7, rough=.55, tex=K.T['stone'], amt=.2)
        cx, cy = 3.45, -.1
        cn = [cyl(.15, .32, (cx, cy, .16), zinc, verts=40, r2=.13), cyl(.155, .015, (cx, cy, .005), zinc, verts=40),
              cyl(.14, .012, (cx, cy, .325), zinc, verts=40), cyl(.06, .03, (cx, cy - .05, .335), mat('canhole', (.02, .02, .02), rough=1), verts=24)]
        sp0 = (cx, cy + .13, .07); sp1 = (cx, cy + .5, .42)
        cn.append(tube([sp0, (cx, (sp0[1] + sp1[1]) / 2, (sp0[2] + sp1[2]) / 2), sp1], .022, zinc, r_end=.014))
        cn.append(cyl(.045, .025, (cx, sp1[1] + .012, sp1[2] + .012), mat('rose', (.7, .52, .25), metal=.9, rough=.35), rot=(-.85, 0, 0), verts=28))
        cn.append(tube([(cx, cy + .1, .33), (cx, cy + .02, .48), (cx, cy - .1, .33)], .012, zinc))
        cn.append(tube([(cx, cy - .14, .3), (cx, cy - .2, .22), (cx, cy - .14, .1)], .012, zinc))
        hot('can', *cn)
    # the bird table (centrepiece) with the puzzle box on it, the peanut feeder under its eave, the ladder up, Bartholomew's board on its post
    px, py = 3.3, 1.45
    cp = crow_table(K, px, py)
    cp.append(box((.16, .12, .1), (px + .12, py + .14, 1.49), mat('puzzlebox', (.5, .3, .15), rough=.6), .008))
    for k in range(2): cp.append(box((.06, .005, .03), (px + .08 + .08 * k, py + .078, 1.49), mat('drawerfront', (.42, .24, .12), rough=.6), .002))
    cp.append(cyl(.003, .14, (px - .2, py - .32, 1.78), mat('string', (.8, .78, .7), rough=1), verts=4))
    cp.append(cyl(.035, .26, (px - .2, py - .32, 1.58), mat('feedermesh', (.45, .47, .45), metal=.8, rough=.5), verts=12))
    cp.append(cyl(.03, .23, (px - .2, py - .32, 1.58), mat('peanutfill', (.7, .5, .28), rough=.8), verts=12))
    for k in range(5): cp.append(box((.025, .22, .02), (px - .5 + .065 * k, py + .05, .2 + .24 * k), wd2, .004))
    cp.append(tube([(px - .55, py - .07, 0), (px - .2, py - .07, 1.4)], .015, wd)); cp.append(tube([(px - .55, py + .17, 0), (px - .2, py + .17, 1.4)], .015, wd))
    cp.append(box((.03, .5, .16), (px - .07, py, .62), mat('signboard', (.18, .25, .2), rough=.6), .01))
    cp.append(text("BARTHOLOMEW'S", (px - .09, py, .61), (math.pi / 2, 0, -math.pi / 2), .06, mat('signpaint', (.9, .84, .62), rough=.5)))
    cp += crow3d((px + .05, py - .1, 1.44), turn=math.pi / 2 + .5, sc=1.15)          # at the peanuts
    # the storm lantern on a hook on the post, with a soft warm light (radius .15, so no white spot on the setts or the roof)
    cp += [lathe([(.05, 0), (.06, .02), (.06, .03), (.04, .05), (.045, .14), (.05, .16), (.0, .18)], (px - .09, py - .12, 1.02), mat('lanterntin', (.15, .17, .14), metal=.6, rough=.5), segs=20),
           sph(.028, (px - .09, py - .12, 1.09), mat('lanternglow', (1, .7, .35), emit=((1, .62, .25), 3.), rough=1.))]
    point((px - .25, py - .12, 1.12), 22, (1, .66, .35), .15)
    hot('post', *cp)
    # the perch tree with its swing; on strings: spoons, the bell, a bit of mirror (audit chat) and the wooden ring and key (kettle chat)
    qx, qy = 3.7, .7
    toys = [cyl(.05, 2.1, (qx, qy, 1.05), wd, verts=10)]
    for (z, ln, ang) in ((1.0, .7, 0), (1.45, .9, .5), (1.9, .6, -.3)):
        toys.append(cyl(.025, ln, (qx, qy, z), wd2, rot=(math.pi / 2, 0, ang), verts=8))
    hang = [(-.4, .25, 'spoon'), (-.24, .34, 'bell'), (-.08, .22, 'ring'), (.1, .28, 'key'), (.24, .2, 'mirror'), (.4, .3, 'spoon')]
    for (dy, drop, kind) in hang:
        top = (qx - dy * math.sin(.5), qy + dy * math.cos(.5), 1.45); zz = top[2] - drop
        toys.append(cyl(.002, drop, (top[0], top[1], top[2] - drop / 2), mat('string', (.8, .78, .7), rough=1), verts=4))
        if kind == 'bell': toys.append(lathe([(0, .05), (.02, .045), (.035, .01), (.04, 0), (0, .002)], (top[0], top[1], zz - .045), brassm, segs=24))
        elif kind == 'mirror': toys.append(box((.05, .004, .07), (top[0], top[1], zz - .035), shiny, .002))
        elif kind == 'ring':
            bpy.ops.mesh.primitive_torus_add(major_radius=.045, minor_radius=.008, location=(top[0], top[1], zz - .045), rotation=(0, math.pi / 2, 0))
            t = bpy.context.active_object; t.data.materials.append(mat('woodring', (.5, .35, .2), rough=.6)); toys.append(t)
        elif kind == 'key': toys.append(box((.012, .015, .09), (top[0], top[1], zz - .045), mat('keybrass', (.75, .55, .22), metal=1, rough=.25), .002))
        else: toys.append(box((.012, .003, .1), (top[0], top[1], zz - .05), shiny, .002)); toys.append(sph(.022, (top[0], top[1], zz - .1), shiny, (1, .35, 1.4)))
    sw = (qx, qy - .2, 1.0)
    for dy in (-.1, .1): toys.append(cyl(.003, .32, (sw[0], sw[1] + dy, sw[2] - .16), mat('chain', (.4, .4, .4), metal=1, rough=.4), verts=4))
    toys.append(cyl(.012, .26, (sw[0], sw[1], sw[2] - .32), wd2, rot=(math.pi / 2, 0, 0), verts=8))
    toys += crow3d((qx, qy, 1.92), turn=-math.pi / 2 - .3, sc=1.05)                    # up on the top bar
    hot('toys', *toys)
    # the stone bath with a crow drinking at the rim, the gift saucer on its stump, Petunia's slate, peanut shells
    hot('bath', *crow_bath(K, 2.9, 2.4), *crow3d((2.9, 2.4 - .27, .75), turn=math.pi * .5, sc=1.1))
    hot('saucer', *gift_saucer(K, 3.45, 2.2))
    hot('slate', *crow_slate(K, 2.75, .95))
    for k in range(18):
        rnd = random.Random(70 + k); sph(.018, (rnd.uniform(2.6, 3.8), rnd.uniform(.5, 2.5), .012), K.peanut, (1.7, 1, .8))
    hot('tree', *tree(K, 4.3, 3.0, 5.5, seed=3))
    hot('a-crow', ghost(box((.4, .4, .4), (3.9, 3.0, 3.1), K.iron, 0)))
    # the storm drain, set in the flagstones near the gate, where something looks up
    dg = [box((.7, .45, .04), (1.6, 3.2, .0), K.iron, .005), box((.66, .41, .3), (1.6, 3.2, -.18), mat('drainpit', (0, 0, 0), rough=1), 0)]
    for k in range(7): dg.append(box((.04, .45, .05), (1.33 + .09 * k, 3.2, .02), K.iron, .003))
    hot('drain', *dg)
    hot('a-drain', ghost(box((.6, .38, .02), (1.6, 3.2, .03), K.iron, 0)))
    s.render.use_freestyle = False
    area((0, 0, 30), 1200, 40, (.7, .75, .9))
    return s

# ------------------------------------------------------------------------------------------------ the street
def build_street():
    s = reset(); world(s); K = Kit()
    box((120, 9, .1), (0, 0, -.12), K.cob, 0)
    cyl(2500, .05, (0, 0, -.2), mat('farstreets', (.035, .034, .036), rough=.85, tex=gen_textures()['stone'], scale=.03, amt=.35), verts=96, bevel=0)   # the ground runs on to the horizon (17 Dec)
    for sy in (-5.5, 5.5): box((120, 2.0, .22), (0, sy, -.05), K.flag, .01)
    # behind: number 13, its fence and gate, set back behind the yard; the houses on either side
    hot('house', *facade(K, 0, -16, math.pi, 8, 3, 7, door=True, number='13', lit_p=.45, door_i=-1))
    hot('gate', *railing(K, -.65, .65, -6.6, 1.3, .12), cyl(.06, 1.6, (-.75, -6.6, .8), K.iron), cyl(.06, 1.6, (.75, -6.6, .8), K.iron))
    railing(K, -4.6, -.8, -6.6); railing(K, .8, 4.6, -6.6)
    for sx in (-1, 1): box((.4, 9, 2.2), (sx * 4.6, -11, 1.1), K.brick2, 0)
    for k in range(-5, 6):
        if k == 0: continue
        x = k * 8.2
        if abs(k) == 1: facade(K, x, -7.2, math.pi, 8, 3, 60 + k, door=True, lit_p=.35)
        else: facade(K, x, -7.2, math.pi, 8, 3 + (k % 2), 60 + k, door=True, lit_p=.35)
    # across: a terrace of row houses
    acr = []
    for k in range(-6, 7): acr += facade(K, k * 7.6, 7.2, 0, 7.6, 3 + (abs(k) % 2), 80 + k, door=True, lit_p=.4)
    hot('across', *[o for o in acr if abs(o.location.x) < 12])
    for k in range(-5, 6): gas_lamp(K, k * 11 + 3, 4.8 if k % 2 else -4.8)
    # the ends of the street: left rises up the hill, right falls away
    hot('uphill', ghost(box((4, 9, 3), (-40, 0, 1.5), K.iron, 0)))
    hot('downhill', ghost(box((4, 9, 3), (40, 0, 1.5), K.iron, 0)))
    hot('a-cart', ghost(box((1, 1, 1), (-14, -2.5, .8), K.iron, 0)))
    s.render.use_freestyle = False
    area((0, 0, 30), 1200, 40, (.7, .75, .9))
    return s

# ------------------------------------------------------------------------------------------------ the two ends
def build_gate(kind):
    s = reset(); world(s); K = Kit()
    box((12, 72, .1), (0, -29, -.12), K.cob, 0)        # the street runs along y here, from the gate wall to 65 m back (both chats' fix, 20 Dec)
    cyl(2500, .05, (0, 0, -.2), mat('farstreets', (.035, .034, .036), rough=.85, tex=gen_textures()['stone'], scale=.03, amt=.35), verts=96, bevel=0)   # the ground runs on to the horizon (17 Dec)
    for sx in (-5.5, 5.5): box((2.0, 60, .22), (sx, 0, -.05), K.flag, .01)
    # left and right: row houses along the street; behind: the street running back toward number 13
    for sx in (-1, 1):
        for k in range(-4, 1): facade(K, sx * 7.2, k * 7.6 - 2, sx * math.pi / 2 * -1, 7.6, 3 + (k % 2), (100 if kind == 'grave' else 200) + k * 3 + sx, door=True, lit_p=.35)
    gas_lamp(K, 4.8, -2); gas_lamp(K, -4.8, -14)
    hot('back', ghost(box((8, 4, 3), (0, -30, 1.5), K.iron, 0)))
    before = set(bpy.data.objects)
    if kind == 'grave':
        # Copp's Hill: a stone wall, iron gates chained shut, the hill of slate stones behind under old trees
        wall = [box((7, .6, 2.0), (sx * 5.2, 7, 1.0), K.granite, .02) for sx in (-1, 1)]
        g = [cyl(.25, 2.8, (sx * 1.6, 7, 1.4), K.granite, verts=4) for sx in (-1, 1)] + [box((.6, .6, .2), (sx * 1.6, 7, 2.9), K.granite, .02) for sx in (-1, 1)]
        g += railing(K, -1.35, -.02, 7, 2.2, .13) + railing(K, .02, 1.35, 7, 2.2, .13)
        for k in range(8): g.append(box((.12, .05, .07), (-.25 + .07 * k, 6.95, 1.2 - .04 * (k % 2)), K.iron, .02, rot=(0, (k % 2) * 1.57, 0)))
        g.append(box((.18, .1, .24), (0, 6.9, 1.05), mat('padlock', (.3, .25, .2), metal=.9, rough=.4), .02))
        g.append(text("COPP'S HILL BURYING GROUND 1659", (0, 6.65, 3.3), (math.pi / 2, 0, 0), .2, K.iron))
        g.append(box((3.6, .05, .05), (0, 6.95, 3.2), K.iron, .01))
        hot('gates', *g)
        rnd = random.Random(4); slate = [mat('slate%d' % k, (.12 + .03 * k, .12 + .03 * k, .14 + .03 * k), rough=.7, tex=K.T['stone'], scale=3, amt=.4) for k in range(3)]
        for k in range(70):
            x, y = rnd.uniform(-9, 9), rnd.uniform(9, 26); z = (y - 8.6) * .25
            st = box((rnd.uniform(.5, .8), .08, rnd.uniform(.6, 1.1)), (x, y, z + .4), rnd.choice(slate), .04, rot=(rnd.uniform(-.15, .15), rnd.uniform(-.1, .1), rnd.uniform(-.2, .2)))
        box((24, 21, .2), (0, 18, 2.15), mat('hill', (.08, .1, .06), rough=1, sheen=.4), 0, rot=(math.atan(.25), 0, 0))   # the hill, rising away behind the wall
        for k, (x, y) in enumerate(((-6, 14), (5, 12), (-2, 22), (8, 20))): tree(K, x, y, 7 + k, seed=10 + k)
    else:
        # the waterfront (17 Dec, Marie: "wharfs, masts and the harbor. Gets a bit seedy down there"): the street runs out onto
        # Commercial Wharf. Granite bollards and the wharf's edge, the black water, a schooner tied up with her masts against the
        # sky, a lit tavern on the left, crates and coiled rope, and the culvert's outfall under the wharf (the Lodger Below's door).
        water = mat('harbour', (.01, .02, .03), metal=.4, rough=.06, coat=1)
        box((60, 60, .1), (0, 40, -1.4), water, 0)
        box((24, 9, 1.4), (0, 10, -.7), K.granite, .02)                                       # the wharf, granite blocks
        box((24, 9, .1), (0, 10, -.02), img_floor_mat(flag_png('wharf', seed=31), .4, rough=.6, coat=.2), 0)
        bl = []
        for x in (-3, -1, 1, 3): bl.append(cyl(.18, .6, (x, 14.2, .3), K.iron, r2=.14)); bl.append(sph(.17, (x, 14.2, .62), K.iron, (1, 1, .6)))
        hot('bollards', *bl)
        # the schooner alongside
        hull = mat('hull', (.06, .045, .035), rough=.6, tex=K.T['planks'], scale=1, amt=.5)
        sh = [box((16, 3.4, 2.8), (1, 16.4, .2), hull, .4), box((15.4, 3.0, .1), (1, 16.4, 1.6), mat('deck', (.35, .25, .15), rough=.7, tex=K.T['planks'], scale=.6, amt=.5), 0)]
        for (mx, mh) in ((-3, 15), (4, 13)):
            sh.append(cyl(.16, mh, (mx, 16.4, 1.6 + mh / 2), mat('mast', (.3, .2, .12), rough=.7), r2=.1))
            for f in (.45, .75): sh.append(cyl(.07, 5.5, (mx, 16.4, 1.6 + mh * f), mat('yard', (.3, .2, .12), rough=.7), rot=(0, math.pi / 2, 0)))
            sh.append(tube_line((mx, 16.4, 1.6 + mh), (mx - 7, 16.4, 1.7), K.iron)); sh.append(tube_line((mx, 16.4, 1.6 + mh), (mx + 6, 16.4, 1.7), K.iron))
        sh.append(sph(.25, (4, 16.4, 14.8), mat('masthead', (1, .85, .6), emit=((1, .8, .5), 15))))
        for k in range(5): sh.append(box((.3, .05, .22), (-4 + k * 2.2, 14.68, 1.0), mat('porthole', (1, .75, .4), emit=((1, .7, .35), 3)), .02))   # lamps lit in her cabins
        sh.append(tube_line((9, 16.4, 1.7), (13, 16.4, 3.2), mat('bowsprit', (.3, .2, .12), rough=.7), .08))
        hot('ship', *sh)
        # the tavern on the left, under a hanging sign
        tv = facade(K, -8.5, 8.5, math.pi / 2, 7, 3, 412, door=True, lit_p=.8, door_i=1)
        sg = label_png('THE BLACK DOG', 'rooms upstairs, no questions', bg=(30, 22, 16), fg=(214, 170, 90), w=420, h=200)
        tv.append(plane_img(sg, 1.3, .62, (-4.4, 7.4, 3.6), (math.pi / 2, 0, -math.pi / 2)))
        tv.append(cyl(.03, 1.4, (-4.6, 7.4, 4.05), K.iron, rot=(0, math.pi / 2, 0)))
        point((-3.8, 7.4, 2.0), 120, (1, .65, .35), .3)
        hot('tavern', *tv)
        # crates and rope, and a warehouse on the right
        cr = []
        for k, (x, y, z) in enumerate(((3.2, 9.2, .35), (3.9, 9.4, .35), (3.5, 9.3, 1.05), (2.6, 10.6, .35))):
            cr.append(box((.7, .7, .7), (x, y, z), mat('crate%d' % k, (.42, .3, .18), rough=.8, tex=K.T['planks'], scale=1.3, amt=.5), .02, rot=(0, 0, .2 * k)))
        bpy.ops.mesh.primitive_torus_add(major_radius=.4, minor_radius=.08, location=(1.4, 11.2, .08)); t = bpy.context.active_object; t.data.materials.append(mat('rope', (.55, .45, .3), rough=1, tex=K.T['nap'], scale=6, amt=.5)); cr.append(t)
        for k in range(3): cr.append(cyl(.32, .9, (4.6, 11 + .7 * k, .45), mat('barrel%d' % k, (.3, .2, .1), rough=.6, tex=K.T['woodv'], scale=2, amt=.4), r2=.28))
        hot('crates', *cr)
        facade(K, 8.5, 8.5, -math.pi / 2, 7, 4, 413, door=True, lit_p=.1, mat_b=K.granite)
        # the outfall under the wharf edge: a black brick arch with something moving in it
        of = [box((1.6, .4, 1.0), (-6.5, 14.3, -.9), img_wall_mat(brick_png('outfall', wash=False, seed=40), .8, rough=.8), .02),
              box((1.1, .1, .8), (-6.5, 14.52, -.95), mat('void', (0, 0, 0), rough=1), 0)]
        for sx in (-.12, .12): of.append(sph(.04, (-6.5 + sx, 14.58, -.85), mat('eyes', (1, .7, .2), emit=((1, .6, .15), 6))))
        hot('outfall', *of)
        gas_lamp(K, -2.5, 13.6); gas_lamp(K, 3.5, 13.6)
        area((0, 20, 6), 300, 20, (.6, .7, .9))                                                # harbour light off the water
        hot('gates', ghost(box((6, 1, 4), (0, 14, 2), K.iron, 0)))
    for o in set(bpy.data.objects) - before:                                                   # bring the gates closer: they end the street
        if o.parent is None: o.location.y -= 1.6
    if kind == 'grave':
        for sx in (-1, 1): box((3.4, .5, 2.4), (sx * 4.2, 5.4, 1.2), K.brick2, .01)          # the last walls, closing the street in
    s.render.use_freestyle = False
    area((0, 0, 30), 1200, 40, (.7, .75, .9))
    return s

def main(room, builder):
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = builder()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(room, EYE)
    else: render_room(room, EYE, faces, samples=16 if quick else 40)
