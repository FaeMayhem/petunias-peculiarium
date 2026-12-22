"""Behind the linen cupboard (22 Dec 2026, Marie: the snowy clearing with the family stones, the time travel to 1871, "liminal space,
back rooms", and Westworld's discovery that more than one world was built: "I like all these influences").

Step through the back of the linen cupboard and you stand in snow, at night, under the real sky, in a clearing ringed with black pines.
Ahead: the Pickman family stones in a row. Celandine's has been dug and is empty; a cord runs from it to a safety bell on a post,
and the bell rings now and then though nothing pulls it. Things lost from the house lie half-buried in the snow.
Right: a door standing on its own in the snow, frame and all, with light under it: it opens on the landing in 1871.
Left: a line of footprints, not yours, goes in between the pines and stops where the trees close (the unnamed way; it doesn't open yet).
Behind: the back of the linen cupboard, open, the warm landing beyond it, the way home.

Run:  python3 tools/room3d_beyond.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py beyond
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d_outdoor import *              # noqa
import bmesh
from mathutils import Vector

ROOM = 'beyond'
EYE = (0, 0, 1.55)

def snow_ground(K):
    """a wide field of snow, softly drifted, rising a little toward the trees"""
    bm = bmesh.new(); N = 120; R = 60.; rnd = random.Random(3)
    bumps = [(rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(.08, .3), rnd.uniform(1.5, 4)) for _ in range(40)]
    vs = []
    for j in range(N + 1):
        row = []
        for i in range(N + 1):
            x = -R + 2 * R * i / N; y = -R + 2 * R * j / N; r = math.hypot(x, y)
            z = .02 * r + sum(h * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / (2 * w * w)) for bx, by, h, w in bumps)
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(N):
        for i in range(N): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new('snowfield'); bm.to_mesh(me); o = bpy.data.objects.new('snowfield', me); bpy.context.collection.objects.link(o)
    sn = mat('snowfield', (.8, .84, .92), rough=.6, tex=K.T['stone'], scale=.6, amt=.08, bump=.15)
    try: sn.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .2
    except Exception: pass
    o.data.materials.append(sn)
    for p in me.polygons: p.use_smooth = True
    return o

def ground_z(x, y): return .02 * math.hypot(x, y)

def pine(K, x, y, h, seed, needle):
    """a black pine: a straight trunk and tiers of drooping needle fans, snow lying on each tier"""
    rnd = random.Random(seed); z0 = ground_z(x, y)
    parts = [cyl(.12 * h / 9, h, (x, y, z0 + h / 2), K.bark, r2=.02)]
    tiers = int(h * 1.6)
    bm = bmesh.new()
    for t in range(tiers):
        u = t / tiers; zt = z0 + h * (.18 + .8 * u); rr = (1 - u) ** 1.05 * h * .3 + .15
        for k in range(int(10 + 16 * (1 - u))):
            a = rnd.uniform(0, 2 * math.pi); L = rr * rnd.uniform(.75, 1.05)
            base = Vector((x, y, zt)); tip = base + Vector((math.cos(a) * L, math.sin(a) * L, -L * .35))
            side = Vector((-math.sin(a), math.cos(a), 0)) * L * .22
            mid = base.lerp(tip, .55) + Vector((0, 0, .06))
            bm.faces.new([bm.verts.new(base), bm.verts.new(mid + side), bm.verts.new(tip), bm.verts.new(mid - side)])
    me = bpy.data.meshes.new('pine'); bm.to_mesh(me); o = bpy.data.objects.new('pine', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(needle); sol = o.modifiers.new('th', 'SOLIDIFY'); sol.thickness = .04
    parts.append(o)
    return parts

def stone(K, x, y, w, h, m, words, tilt=0., name=None, top='round'):
    z0 = ground_z(x, y)
    o = box((w, .1, h), (x, y, z0 + h / 2 - .08), m, .025, rot=(tilt, 0, 0), name=name)
    if top == 'round': cyl(w / 2, .1, (x, y, z0 + h - .08), m, rot=(math.pi / 2, 0, 0), verts=32, bevel=.02)
    ink = mat('carve', (.05, .05, .06), rough=.9)
    for k, (t, sz) in enumerate(words):
        text(t, (x, y - .056, z0 + h * .72 - k * sz * 1.5), (math.pi / 2 + tilt, 0, 0), sz, ink, extrude=.001)
    # snow on the top
    sph(w * .52, (x, y, z0 + h - .08 + (w / 2 if top == 'round' else 0) + .005), mat('snowcap', (.86, .9, .96), rough=.55), scale=(1, .22, .14))
    return o

def build():
    s = reset(); world(s, .5); K = Kit()
    # the night: a cold moon from high on the left, a warm spill from the cupboard behind
    sun = bpy.data.lights.new('moon', 'SUN'); sun.energy = .9; sun.color = (.7, .78, 1.); sun.angle = .02
    so = bpy.data.objects.new('moon', sun); so.rotation_euler = (math.radians(55), 0, math.radians(-35)); bpy.context.collection.objects.link(so)
    snow_ground(K)
    needle = mat('pineneedle', (.015, .035, .025), rough=.8, sheen=.2)
    rnd = random.Random(1871)
    # the ring of pines, with a gap to the left where the footprints go in
    for k in range(46):
        a = k / 46 * 2 * math.pi + rnd.uniform(-.05, .05)
        if abs(((a - math.pi) + math.pi) % (2 * math.pi) - math.pi) < .16: continue          # the gap, due left (-x)
        r = rnd.uniform(9, 13) + (k % 3) * 2.5
        pine(K, r * math.cos(a), r * math.sin(a), rnd.uniform(8, 13), 100 + k, needle)
    for k in range(60):                                               # a darker wood behind
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(17, 30); x, y = r * math.cos(a), r * math.sin(a)
        if x < -10 and abs(y) < 2.5: continue
        pine(K, x, y, rnd.uniform(10, 16), 300 + k, needle)
    for k in range(6):                                                # the gap itself: two pines framing it, darker beyond
        pine(K, -10.5 - k * 1.8, (-1.6 if k % 2 else 1.6) * (1 + k * .15), 11 + k, 500 + k, needle)
    # ---------------------------------------------------------------- ahead: the family stones
    slate = mat('slate', (.1, .1, .12), rough=.65, tex=K.T['stone'], scale=3, amt=.4, bump=.2)
    marble = mat('marble', (.62, .62, .6), rough=.45, tex=K.T['stone'], scale=2, amt=.25, bump=.1)
    names = [((-2.4, 5.2), .7, 1.0, slate, [('ABEL PICKMAN', .07), ('1779 - 1840', .05)], .04),
             ((-1.2, 5.4), .75, 1.15, marble, [('HANNAH', .07), ('his wife', .05), ('1784 - 1851', .05)], -.03),
             ((1.3, 5.3), .65, .95, slate, [('THOMAS PICKMAN', .06), ('lost at sea', .045), ('1832', .05)], .06),
             ((2.5, 5.1), .5, .8, slate, [('INFANT', .06), ('1846', .05)], .1)]
    st = []
    for (x, y), w, h, m, words, tilt in names: st.append(stone(K, x, y, w, h, m, words, tilt))
    hot('stones', *st)
    # Celandine's: the tallest stone, and in front of it the grave opened, the coffin lid aside, empty
    cel = stone(K, 0.05, 5.6, .85, 1.45, marble, [('CELANDINE', .09), ('PICKMAN', .07), ('1806 - 1871', .055), ('NOT HERE', .05)], 0)
    pit = box((1.0, 2.1, .02), (.05, 4.3, ground_z(.05, 4.3) + .005), mat('pit', (.01, .008, .008), rough=1), 0)
    for sx in (-1, 1): box((.25, 2.2, .35), (.05 + sx * .7, 4.3, ground_z(.05, 4.3) + .1), mat('spoil', (.16, .1, .07), rough=1, tex=K.T['stone'], scale=4, amt=.5, bump=.6), .08)
    lid = box((.6, 1.9, .05), (1.0, 3.6, ground_z(1, 3.6) + .2), mat('coffinwood', (.18, .1, .06), rough=.6), .01, rot=(0, .25, .3))
    hot('celandine', cel, pit, lid)
    # the safety bell: a post with an iron bracket and a brass bell; its cord runs down into the empty grave
    post = [cyl(.06, 1.9, (-.9, 4.6, ground_z(-.9, 4.6) + .95), mat('post', (.12, .09, .07), rough=.85, tex=K.T['woodv'], scale=2, amt=.5)),
            box((.4, .04, .04), (-.75, 4.6, ground_z(-.9, 4.6) + 1.85), K.iron, .01)]
    bellm = mat('bellbrass', (.7, .5, .2), metal=1, rough=.3)
    post.append(lathe([(0, 0), (.09, 0), (.08, .02), (.055, .1), (.045, .14), (0, .15)], (-.6, 4.6, ground_z(-.9, 4.6) + 1.66), bellm))
    post.append(tube_line((-.6, 4.6, ground_z(-.9, 4.6) + 1.66), (-.2, 4.4, ground_z(0, 4.3) + .02), mat('cord', (.4, .33, .22), rough=.9), .006))
    hot('bell', *post)
    # things lost from the house, half sunk in the snow
    lost = []
    def sunk(o): lost.append(o); return o
    cup = sunk(lathe([(0, 0), (.035, 0), (.045, .06), (.04, .065), (0, .065)], (1.6, 3.2, ground_z(1.6, 3.2) - .03), mat('willow', (.25, .35, .6), rough=.2, coat=.5)))
    cup.rotation_euler = (.9, 0, .4)
    sunk(box((.012, .15, .004), (-1.8, 3.4, ground_z(-1.8, 3.4) + .005), mat('silver', (.75, .75, .76), metal=1, rough=.25), .002, rot=(.2, 0, .7)))       # a spoon
    sunk(box((.02, .09, .006), (.9, 2.6, ground_z(.9, 2.6) + .005), mat('keyiron', (.08, .07, .06), metal=.8, rough=.5), .002, rot=(.15, 0, -1.)))       # a key
    sunk(lathe([(0, 0), (.04, 0), (.045, .1), (.03, .12), (0, .12)], (-1.3, 2.4, ground_z(-1.3, 2.4) - .05), mat('jarglass', (.6, .7, .6), rough=.05, transmission=.9)))
    sunk(sph(.01, (2.0, 2.2, ground_z(2, 2.2) + .004), mat('pearlx', (.95, .92, .88), rough=.2, coat=.8)))     # an earring
    sunk(box((.25, .008, .03), (-.4, 2.0, ground_z(-.4, 2) + .01), mat('feather', (.85, .82, .78), rough=.8), .003, rot=(0, .2, .5)))   # a goose feather
    hot('lost', *lost)
    # ---------------------------------------------------------------- right: the door standing on its own, light under it
    dx, dy = 4.6, .6
    fr_m = mat('door1871frame', (.85, .82, .76), rough=.5); dr_m = mat('door1871', (.2, .08, .06), rough=.35, coat=.5, tex=K.T['woodv'], scale=1, amt=.3)
    d = [box((.12, .14, 2.3), (dx, dy + sy * .55, ground_z(dx, dy) + 1.15), fr_m, .01) for sy in (-1, 1)]
    d.append(box((.14, 1.3, .14), (dx, dy, ground_z(dx, dy) + 2.35), fr_m, .01))
    d.append(box((.06, .98, 2.15), (dx, dy, ground_z(dx, dy) + 1.075), dr_m, .01))
    for zz in (.5, 1.55):
        for sy in (-1, 1): d.append(box((.02, .36, .75 if zz < 1 else .5), (dx - .04, dy + sy * .22, ground_z(dx, dy) + zz), dr_m, .01))
    d.append(sph(.03, (dx - .07, dy - .38, ground_z(dx, dy) + 1.0), K.iron if False else mat('knob', (.7, .5, .2), metal=1, rough=.3)))
    d.append(text('1871', (dx - .04, dy, ground_z(dx, dy) + 2.0), (math.pi / 2, 0, -math.pi / 2), .09, mat('brassnum', (.7, .5, .2), metal=1, rough=.3)))
    d.append(box((.4, 1.0, .01), (dx - .25, dy, ground_z(dx, dy) + .015), mat('doorlight', (1, .78, .45), emit=((1, .72, .4), 6.)), 0))   # the light under it, on the snow
    point((dx - .2, dy, ground_z(dx, dy) + .1), 12, (1, .7, .4), .2)
    hot('door1871', *d)
    # ---------------------------------------------------------------- left: footprints going into the pines, not yours
    pr = []
    pm = mat('print', (.45, .5, .62), rough=.8)
    for k in range(18):
        x = -1.5 - k * .55; y = (.12 if k % 2 else -.12) + .05 * math.sin(k * .7)
        pr.append(box((.11, .26, .006), (x, y, ground_z(x, y) + .002), pm, .03, rot=(0, 0, math.pi / 2)))
    hot('prints', *pr)
    # ---------------------------------------------------------------- behind: the back of the linen cupboard, open, the landing's light
    cb = mat('cupboardpine', (.72, .66, .52), rough=.6, tex=K.T['woodv'], scale=1, amt=.35)
    c = [box((1.3, .5, 2.3), (0, -3.2, ground_z(0, -3.2) + 1.15), cb, .02)]
    c.append(box((1.0, .05, 1.9), (0, -2.93, ground_z(0, -3) + 1.1), mat('landinglight', (1, .82, .55), emit=((1, .78, .5), 1.2)), 0))
    for z in (.7, 1.3, 1.8): c.append(box((1.1, .45, .025), (0, -3.15, ground_z(0, -3.2) + z), cb, .005))
    for k in range(5): c.append(box((.3, .3, .05), (-.3 + .3 * (k % 3), -3.15, ground_z(0, -3.2) + .74 + .6 * (k // 3)), mat('sheetb%d' % k, (.92, .9, .85), rough=.85, sheen=.4), .015))
    point((0, -2.6, 1.3), 14, (1, .75, .45), .3)
    hot('cupboard', *c)
    snowify()                                         # snow on everything that faces up
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
