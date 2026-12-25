"""Petunia's own rooms, rebuilt in 3D (16 Dec 2026). Through the P. P. PRIVATE door in the Society room; Marie's devices only.

Ahead: the four-poster with black velvet hangings, a plum quilt and a bolster; the skull lamp on the night table; and at the foot
of the bed, an iron ring let into the floor with a short chain and an open cuff lined in red velvet (Marie: "suggestive, not
explicit"). Right: the dressing table with its oval mirror and the hatpins, the wardrobe with one door open on her gowns.
Behind: the door back to the Society room, the brass EXPERIMENTS plate, the strongbox of parcels, the writing desk.
Left: the window onto the live sky with its curtains, Pip's birdcage on its stand, the chaise longue with Poe face down.
Potions on every surface.

Run:  python3 tools/room3d_private.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py private
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_blender as PB

ROOM = 'private'
W, D, Hh = 5.2, 7.2, 3.4
EYE = (0, -1.3, 1.55)

def potion_set(cx, cy, z, seed, key):
    rnd = random.Random(seed); out = []
    cols = [(.55, .1, .8), (.2, .8, .3), (.9, .4, .6), (.2, .45, 1), (1, .65, .1)]
    for k in range(3):
        c = rnd.choice(cols); x = cx + (k - 1) * .08
        g = mat('pg%d%d' % (seed, k), (.9, .95, 1), rough=.02, transmission=1)
        lq = mat('pl%d%d' % (seed, k), c, rough=.05, transmission=.6, emit=(c, .6))
        out += bottle((x, cy, z), [(.03, 0), (.035, .05), (.03, .09), (.01, .11), (.01, .14), (0, .14)] if k != 1 else [(.025, 0), (.025, .12), (.008, .15), (.008, .18), (0, .18)], g, lq, .55)
        out.append(cyl(.012, .02, (x, cy, z + (.15 if k != 1 else .19)), mat('cork', (.5, .35, .2), rough=.8)))
    hot(key, *out); return out


# ---------------------------------------------------------------- Petunia's toilette (24 Dec 2026, Marie: "a big carved wood Victorian
# toilette dresser, preferably of art nouveau style"; carvings: poppies and moths, and petunias). After Louis Majorelle's dressing tables
# (Nancy, about 1900-1910): carved mahogany, a frieze of flowers along the edges, a tall pivoting oval mirror between curving uprights,
# a small cabinet with a drawer on each side. Faces into the room from the right wall.
def _tube(pts, r, m, r_end=None):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, pt in enumerate(pts):
        sp.points[k].co = (*pt, 1); sp.points[k].radius = 1 + ((r_end / r - 1) * k / max(1, len(pts) - 1) if r_end else 0)
    cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    o = bpy.data.objects.new('tube', cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def _whip(p0, p1, bow, r, m, r_end=None, n=16):
    """a whiplash curve from p0 to p1, bowed sideways by bow (a vector) with an S-turn near the end"""
    p0, p1, bow = Vector(p0), Vector(p1), Vector(bow); pts = []
    for k in range(n + 1):
        t = k / n; q = p0.lerp(p1, t) + bow * (math.sin(math.pi * t) - .35 * math.sin(2 * math.pi * t) * t)
        pts.append(tuple(q))
    return _tube(pts, r, m, r_end)
def toilette(RX, cy, mats):
    wood, carve, brass, mirror, petal, seedm = mats; P = []; X = RX - .32          # the table's centre line, a little off the wall
    # the top: a serpentine front, three gentle bulges, made from an outline
    bm = bmesh.new(); outline = []
    for k in range(41):
        t = k / 40; y = -.68 + 1.36 * t
        outline.append((X - .27 - .035 * math.sin(3 * math.pi * t) ** 2 - .02 * math.sin(math.pi * t), cy + y))
    outline += [(X + .27, cy + .68), (X + .27, cy - .68)]
    vs = [bm.verts.new((x, y, .74)) for x, y in outline]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, .05))
    me = bpy.data.meshes.new('toiletop'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('toiletop', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(wood); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_add(type='BEVEL'); o.modifiers[-1].width = .012; o.modifiers[-1].segments = 3
    P.append(o)
    # the apron under the top, with its carved frieze: poppies, petunia trumpets and leaves along the front
    P.append(box((.04, 1.25, .14), (X - .25, cy, .67), wood, .01))
    for k in range(9):
        y = cy - .56 + k * .14
        if k % 2 == 0:                                                                     # a poppy: four petals round a seed boss
            for a in range(4):
                ang = a * math.pi / 2 + .4
                P.append(sph(.028, (X - .275, y + .022 * math.cos(ang), .67 + .022 * math.sin(ang)), petal, (.35, 1.0, .75)))
            P.append(sph(.012, (X - .29, y, .67), seedm))
        else:                                                                              # a petunia: a flared trumpet, face out
            tr = lathe([(0, 0), (.008, 0), (.012, .02), (.03, .04), (.034, .045), (0, .045)], (X - .27, y, .67), petal)
            tr.rotation_euler = (0, -math.pi / 2, 0); P.append(tr)
        P.append(_whip((X - .27, y + .03, .62), (X - .27, y + .11, .71), (0, 0, .02), .006, carve))     # the stems between them
    # four legs: whiplash curves swept out and down, ending in carved seed-head feet
    for sy in (-1, 1):
        for sx in (-1, 1):
            top = (X + sx * .22, cy + sy * .6, .7); foot = (X + sx * .26 + (-.06 if sx < 0 else 0), cy + sy * .66, .03)
            P.append(_whip(top, foot, (sx * -.05 if sx < 0 else 0, sy * .06, 0), .03, wood, r_end=.018))
            P.append(sph(.04, foot, wood, (1, 1, .8)))
    P.append(_whip((X - .2, cy - .6, .25), (X - .2, cy + .6, .25), (0, 0, -.06), .014, wood))     # a low stretcher, sagging like a vine
    # the side cabinets on the top: each a drawer under a curved lid, with a poppy-seed-head pull
    for sy in (-1, 1):
        c = cy + sy * .5
        P.append(box((.3, .26, .2), (X + .02, c, .89), wood, .02))
        lid = cyl(.15, .26, (X + .02, c, .99), wood, rot=(math.pi / 2, 0, 0), verts=32); lid.scale = (1, .3, 1); P.append(lid)
        P.append(box((.01, .2, .1), (X - .135, c, .88), carve, .008))
        P.append(sph(.016, (X - .15, c, .88), brass)); P.append(cyl(.012, .01, (X - .165, c, .88), brass, rot=(0, math.pi / 2, 0), verts=10))
    # the mirror: two uprights that rise in long curves and end in poppy capsules; a tall oval glass that pivots between them
    for sy in (-1, 1):
        P.append(_whip((X + .12, cy + sy * .33, .79), (X + .12, cy + sy * .31, 1.85), (0, sy * .07, 0), .022, wood, r_end=.015))
        cap = sph(.035, (X + .12, cy + sy * .31, 1.9), wood, (1, 1, 1.25)); P.append(cap)
        for a in range(6): P.append(box((.008, .008, .012), (X + .12 + .03 * math.cos(a), cy + sy * .31 + .03 * math.sin(a), 1.94), wood, 0))
        P.append(sph(.018, (X + .12, cy + sy * .28, 1.35), brass))                                   # the pivots
    glass_ = cyl(.25, .012, (X + .12, cy, 1.35), mirror, rot=(0, math.pi / 2, 0), verts=64); glass_.scale = (1.55, 1, 1); glass_.rotation_euler = (0, math.pi / 2 + .06, 0)
    P.append(glass_)
    bpy.ops.mesh.primitive_torus_add(major_radius=.255, minor_radius=.022, major_segments=72, location=(X + .11, cy, 1.35), rotation=(0, math.pi / 2 + .06, 0))
    fr = bpy.context.active_object; fr.data.materials.append(wood); fr.scale = (1.55, 1, 1); P.append(fr)
    # the crest over the mirror: a moth with spread wings, carved, between two poppies on whiplash stems
    cz = 1.35 + .41
    for sy in (-1, 1):
        w1 = sph(.06, (X + .1, cy + sy * .06, cz + .02), carve, (.18, 1.0, .55)); w1.rotation_euler = (sy * .35, 0, 0); P.append(w1)
        w2 = sph(.04, (X + .1, cy + sy * .05, cz - .045), carve, (.18, .8, .5)); w2.rotation_euler = (-sy * .5, 0, 0); P.append(w2)
        P.append(_whip((X + .1, cy + sy * .02, cz + .045), (X + .1, cy + sy * .07, cz + .1), (0, sy * .02, 0), .003, carve))   # antennae
        P.append(_whip((X + .1, cy + sy * .12, cz - .02), (X + .1, cy + sy * .26, cz - .1), (0, 0, .05), .008, carve))
        for a in range(4):
            ang = a * math.pi / 2
            P.append(sph(.022, (X + .09, cy + sy * .27 + .018 * math.cos(ang), cz - .1 + .018 * math.sin(ang)), petal, (.35, 1, .75)))
        P.append(sph(.01, (X + .08, cy + sy * .27, cz - .1), seedm))
    P.append(sph(.02, (X + .1, cy, cz), carve, (.6, .6, 1.8)))                                         # the moth's body
    # Marie asked for a big one: scale it up from its feet at the wall, wider and deeper more than taller
    piv = Vector((RX - .05, cy, 0)); k = Vector((1.35, 1.35, 1.08))
    for o in P:
        d = o.location - piv; o.location = piv + Vector((d.x * k.x, d.y * k.y, d.z * k.z))
        o.scale = (o.scale[0] * k.x, o.scale[1] * k.y, o.scale[2] * k.z)
    return P

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.16, .06, .14), rough=.8, tex=T['damask'], scale=.75, amt=.5, sheen=.45, bump=.12)
    wood = mat('wood', (.09, .045, .03), rough=.3, tex=T['woodv'], scale=.9, amt=.45, coat=.6, bump=.06)
    trim = mat('trim', (.07, .035, .025), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.14, .07, .04), rough=.3, tex=T['planks'], scale=.32, amt=.55, coat=.6, bump=.15)
    ceil = mat('ceil', (.4, .33, .35), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    velvet = mat('velvet', (.03, .02, .03), rough=.9, sheen=1, tex=T['nap'], scale=2, amt=.25)
    plum = mat('plum', (.28, .05, .2), rough=.85, sheen=.9, tex=T['nap'], scale=2, amt=.25)
    red = mat('redvel', (.36, .02, .05), rough=.9, sheen=1, tex=T['nap'], scale=3, amt=.2)
    linen = mat('linen', (.85, .82, .76), rough=.85, sheen=.3)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15, bump=.02)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    bone = mat('bone', (.82, .76, .62), rough=.5, sheen=.1)
    rug = mat('rug', (.22, .05, .12), rough=.95, sheen=.6, tex=T['nap'], scale=1.2, amt=.35)
    rugb = mat('rugb', (.06, .03, .04), rough=.9, sheen=.4, tex=T['nap'], scale=1.2, amt=.3)
    mirror = mat('mirror', (.8, .82, .84), metal=1, rough=.04)
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=.9, rail=2.4)
    coffered(W, D, Hh, mat('ctrim', (.2, .12, .14), rough=.6, tex=T['plaster'], scale=.8, amt=.2), step=1.3, rose_at=(0, 0), rose_m=mat('rose', (.45, .38, .4), rough=.8))
    box((3.2, 3.4, .012), (0, .2, .006), rugb, 0); box((2.95, 3.15, .016), (0, .2, .009), rug, 0)
    # ---------------------------------------------------------------- ahead: the four-poster
    FY = D / 2; bx0, bx1, by0, by1 = -.95, .95, FY - 2.3, FY - .05
    bed = [box((1.9, 2.15, .4), (0, (by0 + by1) / 2 - .05, .45), wood, .02)]
    bed.append(box((1.85, 2.05, .25), (0, (by0 + by1) / 2 - .05, .72), linen, .08))
    bed.append(box((1.95, 1.6, .14), (0, by0 + .75, .86), plum, .06))                                 # the quilt
    bed.append(cyl(.16, 1.7, (0, by1 - .35, .95), linen, rot=(0, math.pi / 2, 0)))                    # the bolster
    for sx in (-.45, .45): bed.append(box((.7, .35, .18), (sx, by1 - .55, 1.0), linen, .08, rot=(-.4, 0, 0)))
    bed.append(box((2.0, .1, 1.5), (0, by1 - .02, 1.2), wood, .02))                                   # headboard
    bed.append(box((2.0, .08, .7), (0, by0 - .1, .55), wood, .02))                                    # footboard
    for (px, py) in ((bx0, by0 - .1), (bx1, by0 - .1), (bx0, by1), (bx1, by1)):
        bed.append(lathe([(.06, 0), (.05, .1), (.04, .5), (.06, .7), (.035, .9), (.035, 2.6), (.05, 2.62)], (px, py, 0), wood))
    bed.append(box((2.1, 2.45, .2), (0, (by0 + by1) / 2 - .05, 2.72), wood, .02))                      # the tester
    import props_sink as PS                                                                           # 25 Dec 2026: a moulded tester with a gathered valance, not a plain slab
    ymid = (by0 + by1) / 2 - .05
    bed.append(box((2.2, 2.55, .06), (0, ymid, 2.84), wood, .02)); bed.append(box((2.14, 2.49, .05), (0, ymid, 2.6), wood, .015))
    velv = mat('valance', (.03, .02, .035), rough=.9, sheen=.9)
    bed.append(PS.curtain(0, ymid - 1.24, 2.6, 2.1, .32, velv, folds=14)); bed.append(PS.curtain(0, ymid + 1.24, 2.6, 2.1, .32, velv, folds=14))
    for sx in (-1.06, 1.06):
        v = PS.curtain(0, 0, 2.6, 2.45, .32, velv, folds=16); v.rotation_euler = (0, 0, math.pi / 2); v.location = (sx, ymid, 0); bed.append(v)
    for (px, py) in ((bx0, by0 - .1), (bx1, by0 - .1), (bx0, by1), (bx1, by1)): bed.append(lathe([(.05, 0), (.03, .04), (.045, .1), (.0, .16)], (px, py, 2.87), wood, segs=14))   # finials
    # black velvet hangings, gathered at the posts, a swag across the foot
    for (px, py) in ((bx0, by0 - .1), (bx1, by0 - .1)):
        for k in range(5):
            a = k * 2 * math.pi / 5
            bed.append(cyl(.09 + .02 * math.sin(a * 3), 2.4, (px + .07 * math.cos(a) * (1 if px > 0 else -1), py + .07 * math.sin(a), 1.4), velvet, verts=16, r2=.05))
    for k in range(9):
        t = (k + .5) / 9; x = bx0 + (bx1 - bx0) * t
        bed.append(cyl(.07, .5, (x, by0 - .14, 2.45 - .12 * math.sin(math.pi * t)), velvet, verts=12, r2=.11))
    bed.append(box((2.0, .05, 2.4), (0, by1 + .02, 1.5), velvet, .04))                                 # behind the headboard
    hot('bed', *bed)
    # the night table and the skull lamp
    nt = [box((.5, .45, .65), (1.45, FY - .4, .33), wood, .015)]
    nt.append(sph(.11, (1.45, FY - .4, .78), bone, (1, 1.15, 1.1))); nt.append(box((.12, .1, .07), (1.45, FY - .47, .7), bone, .02))
    for sx in (-.04, .04): nt.append(sph(.025, (1.45 + sx, FY - .5, .8), mat('socket', (.02, .01, .01), rough=.9)))
    nt.append(cyl(.015, .1, (1.45, FY - .4, .93), mat('wax', (.9, .86, .74), rough=.5)))
    nt.append(sph(.012, (1.45, FY - .4, 1.0), mat('flame', (1, .7, .3), emit=((1, .6, .2), 30)), (1, 1, 2.2)))
    point((1.45, FY - .4, 1.02), 3, (1, .6, .28), .01); lamp_at('candle', (1.45, FY - .4, 1.0), .9)
    hot('skull', *nt)
    potion_set(1.45, FY - .25, .66, 1, 'potion1')
    # the ring in the floor at the foot of the bed, the chain, the cuff lined in red velvet
    before = set(bpy.data.objects)
    cx, cy = .95, by0 - .55
    cyl(.12, .03, (cx, cy, .015), iron, verts=6)
    bpy.ops.mesh.primitive_torus_add(major_radius=.04, minor_radius=.014, location=(cx, cy, .045), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(iron)
    PB.ring(iron, (cx - .12, cy, .02), R=.12, r=.02, rot=(0, math.radians(6), 0))
    pts = [(cx - .25, cy, .02), (cx - .38, cy + .05, .02), (cx - .5, cy + .02, .02), (cx - .62, cy - .04, .02)]
    PB.chain(iron, pts, R=.05, r=.012)
    PB.shackle_open(iron, (cx - .76, cy - .06, .022), (math.radians(90), 0, math.radians(190)), R=.08, band=.06, lining=red, open_ang=60)
    hot('cuff', *[o for o in bpy.data.objects if o not in before and o.type == 'MESH'])
    # ---------------------------------------------------------------- right: the dressing table, the wardrobe
    RX = W / 2
    mahog = mat('mahogany', (.2, .075, .04), rough=.35, tex=T['woodv'], scale=1.1, amt=.45, coat=.5, bump=.1)
    carved = mat('carved', (.16, .06, .035), rough=.45, tex=T['woodv'], scale=3, amt=.35, coat=.3, bump=.2)
    petal = mat('petal', (.19, .07, .04), rough=.5, coat=.3); seedm = mat('seedhead', (.12, .05, .03), rough=.5)
    dt = toilette(RX, -1.2, (mahog, carved, brass, mirror, petal, seedm))
    dt.append(sph(.08, (RX - .55, -1.65, .89), red, (1, 1, .6)))                                   # the pin cushion
    for k in range(7):
        a = k * .5 - 1.5; dt.append(cyl(.003, .23, (RX - .55 + .06 * math.cos(a), -1.65 + .06 * math.sin(a), 1.0), mat('pin', (.8, .8, .8), metal=1, rough=.2), rot=(.25 * math.sin(a), .25 * math.cos(a), 0)))
        dt.append(sph(.012, (RX - .55 + .09 * math.cos(a), -1.65 + .09 * math.sin(a), 1.11), mat('jet', (.02, .02, .03), rough=.1, coat=1)))
    dt.append(cyl(.05, .1, (RX - .55, -.95, .9), mat('greenjar', (.2, .5, .25), rough=.05, transmission=.7)))
    dt.append(cyl(.035, .06, (RX - .6, -1.1, .88), mat('rouge', (.6, .1, .15), rough=.4)))
    hot('dressing', *dt)
    stool = [box((.4, .35, .1), (RX - 1.25, -1.2, .48), red, .04)] + [lathe([(.02, 0), (.025, .2), (.02, .43)], (RX - 1.25 + sx, -1.2 + sy, 0), wood) for sx in (-.15, .15) for sy in (-.12, .12)]
    potion_set(RX - .55, -.6, .85, 2, 'potion2')
    wr = [box((.65, .06, 2.3), (RX - .35, .55, 1.15), wood, .015), box((.65, .06, 2.3), (RX - .35, 1.85, 1.15), wood, .015),
          box((.65, 1.36, .12), (RX - .35, 1.2, 2.36), trim, .02), box((.04, 1.3, 2.3), (RX - .02, 1.2, 1.15), wood, 0), box((.65, 1.3, .1), (RX - .35, 1.2, .05), wood, .01)]
    wr.append(box((.04, .65, 2.2), (RX - .68, 1.53, 1.15), wood, .015))                                # the closed door
    # 25 Dec 2026: the wardrobe as cabinetwork: a stepped cornice with a carved crest, raised panels on the closed door, a keyhole, bun feet
    wr += [box((.72, 1.44, .05), (RX - .36, 1.2, 2.44), wood, .015), box((.69, 1.4, .05), (RX - .355, 1.2, 2.3), wood, .012)]
    wr.append(lathe([(.0, 0), (.16, 0), (.12, .05), (.05, .09), (.07, .13), (.0, .17)], (RX - .6, 1.2, 2.46), wood, segs=24)); wr[-1].scale = (.35, 1, 1)
    for (pz, ph) in ((1.55, 1.2), (.5, .6)):
        wr.append(box((.012, .5, ph), (RX - .705, 1.53, pz), wood, .006)); wr.append(box((.012, .4, ph - .1), (RX - .715, 1.53, pz), wood, .01))
    wr.append(sph(.018, (RX - .72, 1.24, 1.15), brass)); wr.append(cyl(.014, .005, (RX - .705, 1.24, 1.05), brass, rot=(0, math.pi / 2, 0), verts=12))
    for (fx, fy) in ((RX - .62, .58), (RX - .62, 1.82), (RX - .08, .58), (RX - .08, 1.82)): wr.append(sph(.05, (fx, fy, .0), wood, (1, 1, .8)))
    wr.append(box((.65, .04, 2.2), (RX - .98, .5, 1.15), wood, .015, rot=(0, 0, -.6)))                # the open door, swung out
    wr.append(cyl(.012, 1.2, (RX - .35, 1.2, 1.95), brass, rot=(math.pi / 2, 0, 0)))
    for k, (col, ln) in enumerate((((.02, .02, .025), 1.5), ((.25, .02, .2), 1.35), ((.3, .03, .06), 1.45), ((.6, .55, .5), 1.4))):
        g = cyl(.14 + .05 * (k % 2), ln, (RX - .36, .75 + k * .28, 1.95 - ln / 2), mat('gown%d' % k, col, rough=.85, sheen=.8), verts=24, r2=.05)
        g.scale = (1, .55, 1); wr.append(g)
    hot('wardrobe', *wr)
    # ---------------------------------------------------------------- behind: the door to the Society room, the plate, the strongbox, the desk
    BY = -D / 2
    door(BY, 'x', 0, 1.0, 2.2, mat('door', (.12, .04, .06), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.6), trim, brass, 'door')
    xp = [box((.55, .02, .12), (-1.5, BY + .02, 1.55), brass, .004), plane_img(label_png('EXPERIMENTS', bg=(176, 136, 64), fg=(50, 30, 10), w=360, h=70), .5, .1, (-1.5, BY + .035, 1.55), (math.pi / 2, 0, math.pi))]
    hot('experiments', *xp)
    sb = [box((.6, .45, .45), (-1.6, BY + .35, .23), iron, .02), box((.62, .47, .06), (-1.6, BY + .35, .48), mat('ironlid', (.08, .07, .07), metal=.7, rough=.4), .02),
          box((.12, .02, .1), (-1.6, BY + .57, .33), brass, .004)]
    sb.append(plane_img(label_png('PARCELS', bg=(232, 220, 190), fg=(70, 30, 20), w=240, h=80), .22, .07, (-1.6, BY + .582, .2), (math.pi / 2, 0, math.pi)))
    hot('strongbox', *sb)
    dk = [box((1.1, .55, .05), (1.5, BY + .4, .78), wood, .01)] + [lathe([(.025, 0), (.03, .2), (.02, .55), (.03, .75)], (1.5 + sx, BY + .4 + sy, 0), wood) for sx in (-.5, .5) for sy in (-.22, .22)]
    dk.append(box((1.1, .25, .5), (1.5, BY + .15, 1.06), wood, .01))                                   # the pigeonholes
    for k in range(5): dk.append(box((.004, .2, .4), (1.03 + k * .23, BY + .2, 1.06), trim, 0))
    for k in range(3): dk.append(box((.22, .3, .004), (1.3 + k * .15, BY + .45, .81 + k * .003), mat('script%d' % k, (.88, .84, .72), rough=.9), 0, rot=(0, 0, .1 * k)))
    dk.append(cyl(.004, .2, (1.75, BY + .5, .83), mat('quill', (.9, .88, .84), rough=.7), rot=(1.2, 0, .5)))
    hot('desk', *dk)
    dk += chair((1.5, BY + 1.05, 0), math.pi, wood, red)
    potion_set(1.85, BY + .55, .805, 3, 'potion3')
    # ---------------------------------------------------------------- left: the window, Pip's cage, the chaise
    LX = -W / 2
    window(LX, 'y', 0, 1.2, 2.0, .75, trim, mat('curt', (.3, .02, .08), rough=.9, sheen=.9, tex=T['nap'], scale=2, amt=.3), name='window')
    cage = [lathe([(.25, 0), (.2, .04), (.03, .1), (.025, 1.4), (.06, 1.45)], (LX + .5, -1.6, 0), brass)]
    for k in range(16):
        a = k * math.pi / 8; cage.append(cyl(.004, .55, (LX + .5 + .2 * math.cos(a), -1.6 + .2 * math.sin(a), 1.75), brass))
    cage.append(lathe([(.21, 0), (.2, .02), (.15, .15), (.05, .25), (.0, .27)], (LX + .5, -1.6, 2.02), brass)); cage.append(cyl(.21, .03, (LX + .5, -1.6, 1.48), brass))
    cage.append(cyl(.006, .3, (LX + .5, -1.6, 1.7), brass, rot=(0, math.pi / 2, 0)))
    cage.append(sph(.04, (LX + .5, -1.6, 1.78), bone, (.7, 1, .8))); cage.append(sph(.025, (LX + .5, -1.65, 1.84), bone))     # Pip
    cage.append(cyl(.004, .06, (LX + .5, -1.67, 1.84), bone, rot=(math.pi / 2, 0, 0), r2=.001))
    hot('cage', *cage)
    ch = [box((.7, 1.7, .3), (LX + .5, 1.4, .32), red, .1), box((.7, .4, .55), (LX + .5, 2.15, .62), red, .15, rot=(.35, 0, 0)), box((.18, 1.2, .3), (LX + .2, 1.5, .62), red, .08)]
    for sy in (.65, 2.15): ch.append(lathe([(.03, 0), (.04, .1), (.03, .18)], (LX + .7, sy, 0), wood))
    ch.append(box((.18, .25, .04), (LX + .55, 1.1, .5), mat('poe', (.08, .06, .05), rough=.5), .01, rot=(0, 0, .3)))
    hot('chaise', *ch)
    potion_set(LX + .2, 0, .82, 4, 'potion4')
    # ---------------------------------------------------------------- light
    area((0, 0, Hh - .1), 230, 4.5, (1, .82, .66)); area((0, -3.0, 2.2), 70, 3, (1, .8, .6), rot=(math.pi / 2, 0, 0))
    lamp = [lathe([(.1, 0), (.02, .04), (.015, .4)], (1.85, BY + .45, .805), brass), lathe([(.13, 0), (.06, .16)], (1.85, BY + .45, 1.2), mat('lshade', (.7, .3, .4), rough=.8, transmission=.3, emit=((1, .6, .6), 3)))]
    point((1.85, BY + .45, 1.27), 18, (1, .7, .5), .05); lamp_at('lamp', (1.85, BY + .45, 1.27), 1.1); hot('desk', *lamp)
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
