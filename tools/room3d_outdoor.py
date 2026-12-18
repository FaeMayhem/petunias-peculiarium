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
from PIL import Image, ImageDraw

EYE = (0, 0, 1.6)

def cobble_png(name='cobbles', px=1024, seed=9):
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (34, 32, 30)); d = ImageDraw.Draw(im); n = 14; t = px / n
    for j in range(n):
        off = (j % 2) * t / 2
        for i in range(-1, n + 1):
            g = rnd.randint(70, 118); c = (g, g - 2, g - 6)
            x, y = i * t + off, j * t; r = rnd.randint(4, 8)
            d.rounded_rectangle((x + 3, y + 3, x + t - 3, y + t - 3), radius=r * 2, fill=c)
    p = os.path.join(TEX, name + '.png'); im.save(p); return p

def gravel_png(name='gravel', px=1024, seed=10):
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (70, 64, 56)); d = ImageDraw.Draw(im)
    for _ in range(9000):
        x, y, r = rnd.randrange(px), rnd.randrange(px), rnd.randint(2, 6); g = rnd.randint(60, 140); d.ellipse((x, y, x + r, y + r), fill=(g, g - 4, g - 12))
    p = os.path.join(TEX, name + '.png'); im.save(p); return p

class Kit:
    def __init__(s):
        T = gen_textures(); s.T = T
        s.brick = img_wall_mat(brick_png('obrick', wash=False, seed=21), .9, rough=.85)
        s.brick2 = img_wall_mat(brick_png('obrick2', wash=False, seed=33), .9, rough=.85)
        s.stone = mat('brownstone', (.32, .22, .16), rough=.8, tex=T['stone'], scale=1.5, amt=.45, bump=.3)
        s.granite = mat('granite', (.5, .48, .45), rough=.75, tex=T['stone'], scale=2, amt=.4, bump=.3)
        s.iron = mat('iron', (.03, .03, .035), metal=.6, rough=.45)
        s.trim = mat('trim', (.75, .72, .65), rough=.6)
        s.door = mat('door', (.08, .03, .03), rough=.3, coat=.6, tex=T['woodv'], scale=1, amt=.3)
        s.glassdark = mat('glassdark', (.02, .025, .035), metal=.3, rough=.05, coat=1)
        s.lit = mat('glasslit', (1, .75, .45), emit=((1, .7, .4), 4))
        s.curtain = mat('curtainlit', (.8, .35, .2), emit=((.9, .4, .2), 2.5))
        s.cob = img_floor_mat(cobble_png(), .25, rough=.6, coat=.3)
        s.flag = img_floor_mat(flag_png('oflags', seed=12), .5, rough=.7, coat=.2)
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
    """a North End brick row house front facing direction ang (0 = facing -y, toward a viewer at smaller y), centred at (x, y)"""
    rnd = random.Random(seed); c, s_ = math.cos(ang), math.sin(ang); parts = []
    def P(u, v, z): return (x + u * c - v * s_, y + u * s_ + v * c, z)
    H = floors * height_floor + .6
    parts.append(box((width, .4, H), P(0, .2, H / 2), mat_b or (K.brick if seed % 2 else K.brick2), 0, rot=(0, 0, ang)))
    parts.append(box((width + .1, .55, .35), P(0, -.05, H + .1), K.trim, .02, rot=(0, 0, ang)))           # cornice
    parts.append(box((width, .5, .55), P(0, -.05, .27), K.stone, .01, rot=(0, 0, ang)))                  # stone base
    nwin = max(2, int(width / 1.6)); dx = width / nwin; door_i = (min(door_i, nwin - 1) if door_i >= 0 else nwin // 2) if door else -1; DOOR.clear()
    for f in range(floors):
        z0 = .9 + f * height_floor
        for i in range(nwin):
            u = -width / 2 + dx * (i + .5)
            if f == 0 and i == door_i:
                n0 = len(parts)
                parts.append(box((1.0, .1, 2.3), P(u, -.02, 1.35 + .2), K.door, .01, rot=(0, 0, ang)))
                parts.append(box((1.3, .14, .2), P(u, -.04, 2.75 + .2), K.trim, .01, rot=(0, 0, ang)))
                parts.append(box((1.0, .08, .35), P(u, -.03, 2.5 + .2), K.lit if rnd.random() < .6 else K.glassdark, 0, rot=(0, 0, ang)))
                if stoop:
                    for k in range(3): parts.append(box((1.4, .35, .2), P(u, -.2 - .35 * k, .6 - .2 * k - .1), K.granite, .01, rot=(0, 0, ang)))
                DOOR.extend(parts[n0:]); DOOR.append(P(u, 0, 0))
                if number: parts.append(text(number, P(u, -.08, 2.95 + .2), (math.pi / 2, 0, ang), .14, mat('brassnum', (.8, .6, .25), metal=1, rough=.3)))
                continue
            lit = rnd.random() < lit_p; gm = (K.curtain if rnd.random() < .5 else K.lit) if lit else K.glassdark
            parts.append(box((.85, .08, 1.6), P(u, -.01, z0 + .8 + .2), gm, 0, rot=(0, 0, ang)))
            parts.append(box((1.0, .16, .12), P(u, -.04, z0 + .14), K.granite, .01, rot=(0, 0, ang)))            # sill
            parts.append(box((1.0, .14, .14), P(u, -.04, z0 + 1.86), K.granite, .01, rot=(0, 0, ang)))           # lintel
            parts.append(box((.04, .1, 1.6), P(u, -.04, z0 + 1.0), K.trim, 0, rot=(0, 0, ang)))
            parts.append(box((.85, .1, .04), P(u, -.04, z0 + 1.0), K.trim, 0, rot=(0, 0, ang)))
            if lit and rnd.random() < .4: point(P(u, -.6, z0 + 1.0), 30, (1, .7, .4), .2)
    return parts

def tube_line(p0, p1, m, r=.015):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(r, d.length, tuple((p0 + p1) / 2), m, verts=6); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o

def gas_lamp(K, x, y, name=None):
    parts = [cyl(.06, .3, (x, y, .15), K.iron), cyl(.04, 3.0, (x, y, 1.6), K.iron), cyl(.06, .1, (x, y, 3.1), K.iron)]
    parts.append(cyl(.2, .45, (x, y, 3.38), mat('lampglass', (1, .8, .5), emit=((1, .72, .4), 8)), verts=4, r2=.13))
    parts.append(cyl(.24, .18, (x, y, 3.68), K.iron, verts=4, r2=.02))
    parts.append(box((.6, .03, .03), (x, y, 2.9), K.iron, 0))
    point((x, y, 3.35), 220, (1, .72, .4), .1); lamp_at('gas', (x, y, 3.35), 1.2)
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
    rnd = random.Random(seed); parts = [cyl(.16, h * .55, (x, y, h * .27), K.bark, r2=.11)]; tips = []
    def branch(p, d, L, w, depth):
        if depth == 0 or L < .25: tips.append(Vector(p)); return
        q = Vector(p) + d * L; o = cyl(w, L, tuple((Vector(p) + q) / 2), K.bark, verts=8)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); parts.append(o)
        for k in range(2 + (depth > 2)):
            nd = (d + Vector((rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), rnd.uniform(.1, .6)))).normalized()
            branch(tuple(q), nd, L * .7, w * .65, depth - 1)
    for k in range(4):
        a = k * 1.6 + rnd.random(); branch((x, y, h * .5), Vector((math.cos(a), math.sin(a), 1.2)).normalized(), h * .25, .09, 4)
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

# ------------------------------------------------------------------------------------------------ the yard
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
    hot('can', lathe([(.0, 0), (.15, 0), (.16, .3), (.0, .31)], (3.6, .2, 0), mat('zinc', (.55, .56, .55), metal=.8, rough=.45)),
        cyl(.02, .4, (3.75, .2, .3), mat('zinc2', (.55, .56, .55), metal=.8, rough=.45), rot=(0, .9, 0), r2=.035))
    cp = [cyl(.05, 1.5, (4.2, 1.6, .75), mat('post', (.3, .22, .14), rough=.8)), box((.5, .5, .04), (4.2, 1.6, 1.5), mat('post2', (.3, .22, .14), rough=.8), .01),
          cyl(.12, .05, (4.0, 1.5, 1.54), mat('dish', (.75, .75, .72), rough=.3, coat=.5))]
    for k in range(8): cp.append(sph(.025, (4.3 + .03 * math.cos(k), 1.7 + .03 * math.sin(k), 1.54), mat('peanut', (.75, .55, .3), rough=.7), (1.6, 1, 1)))
    hot('post', *cp)
    hot('saucer', cyl(.14, .03, (4.4, 2.3, .03), mat('saucer', (.8, .78, .7), rough=.3, coat=.5)),
        sph(.02, (4.38, 2.28, .06), mat('shiny', (.9, .75, .3), metal=1, rough=.15)), sph(.018, (4.45, 2.33, .06), mat('redglass', (.8, .05, .05), rough=.05, transmission=.6)))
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
    box((60, 12, .1), (0, 0, -.12), K.cob, 0)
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
