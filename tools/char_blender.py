"""Petunia and Atticus as people in Pickman House, built in Blender from Python (16 Dec 2026).

Marie: stylised, not photoreal; built fully in code, so no artwork is copied. Her reference sheets (made with an image generator)
were read for facts only (see the project doc "Pickman House – character brief for 3D Petunia and Atticus (16 Dec)"); nothing
from them is traced, sampled or mapped here.

Every garment is its own piece (gown, corset, apron, coat, hats, hair pieces), so outfits can be swapped without rebuilding.
A figure is rendered *inside* the room it stands in (the room's own lights, bounce and shadows), with every room object set to
holdout, so only the figure comes out, on a transparent ground, cut to its box: assets/rooms/chars/<who>-<room>.png
Run:  python3 tools/char_blender.py petunia library [--quick]
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import room3d
from room3d import *                       # noqa

CH = os.path.join(HERE, '..', 'assets', 'rooms', 'chars')

# ------------------------------------------------------------------------------------------------ shape helpers
def shell(rings, m, segs=48, name='shell', wave=None, cap_bottom=False, cap_top=False, subsurf=1):
    """a body of revolution with oval rings: rings = [(rx, ry, z, cx, cy), ...] bottom up; wave(theta, z) -> radius factor"""
    bm = bmesh.new(); R = []
    for (rx, ry, z, cx, cy) in rings:
        ring = []
        for i in range(segs):
            t = 2 * math.pi * i / segs; f = wave(t, z) if wave else 1
            ring.append(bm.verts.new((cx + rx * f * math.cos(t), cy + ry * f * math.sin(t), z)))
        R.append(ring)
    for a, b in zip(R, R[1:]):
        for i in range(segs): bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    if cap_bottom: bm.faces.new(list(reversed(R[0])))
    if cap_top: bm.faces.new(R[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if subsurf: sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = subsurf
    return o

def tube(pts, r, m, name='tube', r_end=None, bevel_res=4):
    """a smooth tube along points (arms, fingers, ringlets, brows): a bezier curve with a round bevel"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = bevel_res; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1)
        if r_end is not None: sp.points[i].radius = 1 + (r_end / r - 1) * i / (len(pts) - 1)
    sp.use_endpoint_u = True; sp.order_u = min(4, len(pts))
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o

def helix(top, length, r, turns, wire, m, name='ringlet', taper=.6):
    pts = []
    n = int(turns * 12)
    for i in range(n + 1):
        t = i / n; a = 2 * math.pi * turns * t; rr = r * (1 - .3 * t)
        pts.append((top[0] + rr * math.cos(a), top[1] + rr * math.sin(a), top[2] - length * t))
    return tube(pts, wire, m, name, r_end=wire * taper)

def blob(loc, size, m, name='blob'):
    return sph(1, loc, m, size, name=name)

class Fig:
    """a figure under one empty, so it can be placed and turned as a whole"""
    def __init__(s, name):
        s.root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(s.root); s.parts = []
    def add(s, *objs):
        for o in objs:
            if o is None: continue
            if isinstance(o, (list, tuple)): s.add(*o); continue
            o.parent = s.root; s.parts.append(o)
        return objs[0] if objs else None
    def place(s, loc, turn):
        s.root.location = loc; s.root.rotation_euler = (0, 0, turn)

# ------------------------------------------------------------------------------------------------ materials
def mats():
    T = gen_textures()
    M = {}
    M['skin'] = mat('skin', (.5, .37, .33), rough=.5, sheen=.1)
    sk = M['skin'].node_tree.nodes['Principled BSDF']; sk.inputs['Subsurface Weight'].default_value = .25; sk.inputs['Subsurface Radius'].default_value = (.9, .4, .25); sk.inputs['Subsurface Scale'].default_value = .02
    M['blush'] = mat('blush', (.62, .33, .32), rough=.6, alpha=.45)
    M['lip'] = mat('lip', (.42, .06, .09), rough=.35, coat=.3)
    M['iris'] = mat('iris', (.25, .42, .2), rough=.2, coat=.8)
    M['white'] = mat('eyewhite', (.92, .9, .86), rough=.2, coat=.6)
    M['pupil'] = mat('pupil', (.01, .01, .01), rough=.1, coat=1)
    M['lash'] = mat('lash', (.03, .02, .02), rough=.5)
    M['copper'] = mat('copper', (.24, .05, .018), rough=.45, sheen=.35, coat=.25, tex=T['woodv'], scale=8, amt=.25)
    M['copper2'] = mat('copper2', (.32, .075, .025), rough=.45, sheen=.35, coat=.25)
    M['brow'] = mat('brow', (.32, .09, .04), rough=.6)
    M['gown'] = mat('gown', (.075, .006, .014), rough=.55, sheen=.25, coat=.15, tex=T['damask'], scale=2.2, amt=.25)
    M['gown2'] = mat('gown2', (.1, .008, .018), rough=.5, sheen=.3, coat=.15)
    M['black'] = mat('blacksilk', (.012, .01, .012), rough=.35, sheen=.6, coat=.2)
    M['lace'] = mat('lace', (.015, .012, .015), rough=.7, sheen=.9, tex=T['damask'], scale=9, amt=.5, alpha=.85)
    M['jet'] = mat('jet', (.01, .01, .012), metal=.3, rough=.05, coat=1)
    M['brass'] = mat('cbrass', (.75, .52, .2), metal=1, rough=.25)
    M['amber'] = mat('amberglass', (1, .7, .3), rough=.05, transmission=.9, alpha=.3)
    M['stitch'] = mat('stitch', (.2, .08, .1), rough=.7)
    M['felt'] = mat('felt', (.015, .012, .014), rough=.8, sheen=.6)
    M['feather'] = mat('feather', (.01, .01, .015), rough=.4, sheen=1, coat=.4)
    M['bone'] = mat('cbone', (.68, .62, .5), rough=.55)
    M['pearl'] = mat('pearl', (.9, .86, .8), rough=.15, coat=1, sheen=.5)
    M['port'] = mat('cport', (.35, .02, .05), rough=.05, transmission=.9)
    M['crystal'] = mat('ccrystal', (.95, .97, 1), rough=.02, transmission=1)
    return M

# ------------------------------------------------------------------------------------------------ Petunia
H = 1.0   # scale: built for a 1.66 m woman; the head is a touch large, as the brief says

def petunia_body(F, M, pose='port'):
    """head, neck, hands and the face; the body under the clothes is only what shows"""
    hz = 1.53                                                             # head centre
    F.add(shell([(.0, .0, hz - .125, 0, .01), (.06, .055, hz - .12, 0, .005), (.085, .08, hz - .085, 0, 0), (.1, .1, hz - .03, 0, .005),
                 (.103, .105, hz + .02, 0, .01), (.1, .105, hz + .07, 0, .015), (.075, .085, hz + .11, 0, .02), (.0, .0, hz + .128, 0, .025)], M['skin'], name='head'))
    F.add(cyl(.043, .14, (0, .015, hz - .17), M['skin'], name='neck'))
    # ears, just showing under the hair
    for sx in (-1, 1): F.add(sph(1, (sx * .1, .02, hz - .005), M['skin'], (.014, .028, .036)))
    # the face, on the -y side
    fy = -.098
    F.add(sph(1, (0, fy - .004, hz - .028), M['skin'], (.012, .014, .022), name='nose'))
    for sx in (-1, 1):
        F.add(sph(1, (sx * .05, fy + .02, hz - .06), M['blush'], (.026, .006, .016)))           # cheeks
        ex = sx * .038; ez = hz + .005
        F.add(sph(1, (ex, fy + .012, ez), M['white'], (.024, .012, .019)))
        F.add(sph(1, (ex + sx * .002, fy + .002, ez - .002), M['iris'], (.013, .007, .014)))
        F.add(sph(1, (ex + sx * .002, fy - .003, ez - .002), M['pupil'], (.006, .003, .007)))
        F.add(tube([(ex - sx * .022, fy + .006, ez + .008), (ex, fy - .001, ez + .017), (ex + sx * .024, fy + .008, ez + .01)], .0035, M['lash'], 'lid'))   # the upper lid, heavy: amused
        F.add(tube([(ex - sx * .022, fy + .004, ez + .036), (ex + sx * .002, fy - .004, ez + .05), (ex + sx * .028, fy + .006, ez + .044)], .0045, M['brow'], 'brow'))  # one brow higher: knowing
        # round spectacles with amber lenses
        bpy.ops.mesh.primitive_torus_add(major_radius=.03, minor_radius=.0022, major_segments=40, location=(ex, fy - .024, ez)); t = bpy.context.active_object
        t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(M['brass']); F.add(t)
        F.add(cyl(.029, .002, (ex, fy - .024, ez), M['amber'], rot=(math.pi / 2, 0, 0)))
        F.add(tube([(sx * .066, fy - .018, ez + .004), (sx * .098, fy + .01, ez + .006), (sx * .102, fy + .09, ez - .01)], .0016, M['brass'], 'arm'))
    F.add(tube([(-.011, fy - .021, hz + .006), (0, fy - .026, hz + .01), (.011, fy - .021, hz + .006)], .0018, M['brass'], 'bridge'))
    # the sly closed smile, higher at one corner
    F.add(tube([(-.022, fy + .012, hz - .074), (-.008, fy + .004, hz - .079), (.01, fy + .003, hz - .077), (.026, fy + .01, hz - .066)], .003, M['lip'], 'smile'))  # (thin)
    F.add(sph(1, (0, fy + .008, hz - .086), M['lip'], (.011, .005, .005)))
    # the very fine stitching at the throat: reanimated, and maintained
    for k in range(9):
        a = -2.2 + k * .2; F.add(box((.0025, .002, .009), (.045 * math.sin(a), .015 - .045 * math.cos(a) + .0, hz - .2), M['stitch'], 0, rot=(0, 0, a)))
    return hz

def petunia_hair(F, M, hz, hat):
    """a mass of copper curls, piled up, with loose ringlets at the temples and the nape"""
    rnd = random.Random(5)
    F.add(shell([(.1, .085, hz - .03, 0, .045), (.11, .1, hz + .03, 0, .03), (.112, .112, hz + .075, 0, .018), (.098, .104, hz + .11, 0, .02), (.06, .07, hz + .135, 0, .03), (0, 0, hz + .145, 0, .035)], M['copper'], name='scalp',
                wave=lambda t, z: 1 + .03 * math.sin(9 * t)))
    # the front sweeps, parted and rolled back over the brow
    for sx in (-1, 1):
        F.add(tube([(sx * .01, -.098, hz + .095), (sx * .06, -.092, hz + .088), (sx * .1, -.055, hz + .06), (sx * .112, -.0, hz + .02)], .02, M['copper2'], 'roll'))
    # the piled curls on top and behind
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.02, .08); z = hz + .11 + rnd.uniform(-.02, .07) - r * .3
        bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.011, major_segments=16, minor_segments=8, location=(r * math.cos(a), .04 + r * math.sin(a) * .8, z))
        t = bpy.context.active_object; t.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0); t.data.materials.append(M['copper' if k % 3 else 'copper2'])
        sd = t.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = 1; F.add(t)
    # ringlets: two at each temple, three at the nape
    for (x, y, z, L) in ((-.1, -.045, hz + .0, .16), (-.112, -.01, hz - .01, .19), (.1, -.045, hz + .0, .15), (.112, -.01, hz - .01, .18), (-.05, .09, hz - .03, .2), (0, .1, hz - .03, .22), (.05, .09, hz - .03, .19)):
        F.add(helix((x, y, z), L, .014, 3.2, .0065, M['copper' if x < 0 else 'copper2']))
    return hz + .14

def ribbon_png(text='Noli me tangere', bg=(40, 4, 10), fg=(205, 165, 90), reps=2, name='ribbon'):
    """Petunia's hat ribbon (Marie, 16 Dec): NOLI ME TANGERE in a Gothic hand, round the band. UnifrakturMaguntia (OFL)."""
    from PIL import Image, ImageDraw, ImageFont
    W, Hh = 2048, 110; im = Image.new('RGB', (W, Hh), bg); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(HERE, 'room3d-art', 'UnifrakturMaguntia.ttf'), 78)
    for k in range(reps):
        cx = W * (k + .5) / reps; tw = d.textlength(text, font=f)
        d.text((cx - tw / 2, 10), text, font=f, fill=fg)
        d.text((cx + W / reps / 2 - 18, 14), '✦', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 50), fill=fg)
    d.line((0, 4, W, 4), fill=fg, width=3); d.line((0, Hh - 5, W, Hh - 5), fill=fg, width=3)
    p = os.path.join(TEX, name + '.png'); im.save(p); return p

def band(r, h, loc, m, segs=96, name='band'):
    """an open ring of ribbon with its picture wrapped once round it (u round, v up)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    lo = [bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), -h / 2)) for i in range(segs)]
    hi = [bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), h / 2)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs; f = bm.faces.new((lo[i], lo[j], hi[j], hi[i])); u0, u1 = i / segs, (i + 1) / segs
        for lp, (u, v) in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))): lp[uv].uv = (u, v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.data.materials.append(m)
    for pl in o.data.polygons: pl.use_smooth = True
    return o

def hatpins(cx, cy, cz, r, M, n=2, seed=3):
    """her hat pins, always: 9 inches or longer, skewered right through the crown, heads out one side, points out the other"""
    rnd = random.Random(seed); out = []; L = .25
    heads = [('jet', .006), ('skull', .011), ('pearl', .005)]
    for k in range(n):
        a = -.6 + k * 1.2 + rnd.uniform(-.15, .15); tilt = rnd.uniform(-.25, .15)
        d = Vector((math.cos(a), math.sin(a), tilt)).normalized(); c = Vector((cx, cy, cz + .01 * k))
        p0, p1 = c - d * (L * .45), c + d * (L * .55)
        out.append(tube([tuple(p0), tuple(p1)], .0016, M['brass'], 'hatpin', r_end=.0005))
        kind, hr = heads[k % 3]
        if kind == 'skull':                                        # a little carved skull: cranium, jaw, deep sockets, a nose hole
            out.append(sph(1, tuple(p0), M['bone'], (hr * .85, hr * .9, hr)))
            out.append(sph(1, tuple(p0 + Vector((0, -.003, -.007))), M['bone'], (hr * .5, hr * .45, hr * .4)))
            for sx in (-1, 1): out.append(sph(1, tuple(p0 + Vector((sx * .0032, -.0072, -.0005))), M['pupil'], (.0026, .0012, .0028)))
            out.append(sph(1, tuple(p0 + Vector((0, -.0078, -.0042))), M['pupil'], (.0011, .0008, .0016)))
        else: out.append(sph(hr, tuple(p0), M['jet'] if kind == 'jet' else M['pearl']))
    return out

def petunia_tophat(F, M, top, tilt=.25):
    """the small black top hat she wears at home, tilted, with its ribbon (Noli me tangere), black feathers, a little skull,
    and her hat pins through it"""
    cx, cz = .03, top - .02
    rib = imgmat('ribbonm', ribbon_png(), rough=.45)
    hat = [cyl(.075, .012, (cx, .02, cz), M['felt']), cyl(.048, .11, (cx, .02, cz + .06), M['felt'], r2=.052), band(.0505, .026, (cx, .02, cz + .022), rib)]
    for k in range(5):
        o = sph(1, (cx + .04 + .01 * k, .03 + .008 * k, cz + .09 + .02 * k), M['feather'], (.012, .012, .07)); o.rotation_euler = (.3, .5 + .15 * k, 0); hat.append(o)
    sk0 = Vector((cx - .043, -.028, cz + .032))                                         # a little skull pinned to the band
    hat += [sph(1, tuple(sk0), M['bone'], (.0085, .008, .0095)), sph(1, tuple(sk0 + Vector((0, -.003, -.0075))), M['bone'], (.005, .0045, .004))]
    for sx in (-1, 1): hat.append(sph(1, tuple(sk0 + Vector((sx * .0033, -.0068, -.0005))), M['pupil'], (.0026, .0012, .0028)))
    hat.append(sph(1, tuple(sk0 + Vector((0, -.0074, -.0043))), M['pupil'], (.0011, .0008, .0016)))
    hat += hatpins(cx, .02, cz + .05, .05, M)
    e = bpy.data.objects.new('hat', None); bpy.context.collection.objects.link(e); e.location = (cx, .02, cz); bpy.context.view_layer.update()
    for o in hat: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    e.rotation_euler = (0, tilt, 0); F.add(e); F.parts += hat

def petunia_gown(F, M):
    """the burgundy tour gown: a fitted bodice, a black underbust corset laced at the front, a high frilled neckline with jet and a
    choker, long flared sleeves with black lace cuffs, and a skirt in ruffled tiers swept back into a train"""
    # the skirt: a bell from the waist, pushed back for the bustle and train, with three ruffled tiers that sit on it
    Z0, Z1, R0, R1, BACK = 0., .98, .4, .15, .14
    def sk(z):
        t = (Z1 - z) / (Z1 - Z0); return R1 + (R0 - R1) * (t ** .8), BACK * t
    rings = []
    for i in range(10):
        z = Z1 - (Z1 - Z0) * i / 9; r, bk = sk(z); rings.append((r, r * 1.2, z, 0, bk))
    F.add(shell(list(reversed(rings)), M['gown'], segs=64, name='skirt'))
    for (zh, hgt) in ((.01, .2), (.33, .18), (.62, .16)):                                     # each tier: a frill that flares at its hem
        rr = []
        for i in range(5):
            z = zh + hgt * i / 4; r, bk = sk(z); fl = (1 - i / 4) ** 2 * .045
            rr.append((r + .008 + fl, (r + .008 + fl) * 1.2, z, 0, bk))
        F.add(shell(rr, M['gown2'], segs=72, name='tier', wave=lambda th, z, zh=zh: 1 + .045 * math.sin(30 * th) * max(0, 1 - (z - zh) / .08)))
    F.add(sph(1, (0, .17, .86), M['gown'], (.18, .17, .14), name='bustle'))
    F.add(shell([(.0, .0, .005, 0, .55), (.22, .3, .01, 0, .45), (.2, .3, .07, 0, .38), (.12, .2, .2, 0, .3)], M['gown'], name='train'))
    # the bodice and the corset
    body = [(.145, .11, .96, 0, .01), (.14, .105, 1.02, 0, .01), (.15, .11, 1.12, 0, 0), (.175, .125, 1.2, 0, -.005), (.185, .13, 1.25, 0, -.005), (.18, .12, 1.3, 0, 0), (.17, .1, 1.34, 0, .005), (.06, .05, 1.37, 0, .01)]
    F.add(shell(body, M['gown2'], name='bodice'))
    F.add(shell([(r + .006, ry + .006, z, cx, cy) for (r, ry, z, cx, cy) in body[:4]], M['black'], name='corset'))
    for k in range(6):                                                                         # the front lacing
        z = .99 + k * .035
        for sx in (-1, 1): F.add(box((.002, .002, .05), (0, -.118, z), M['brass'], 0, rot=(0, sx * .9, 0)))
    # the high frilled neckline, with jet beads and the choker
    F.add(shell([(.05, .045, 1.33, 0, .012), (.056, .05, 1.38, 0, .012), (.068, .064, 1.415, 0, .014)], M['lace'], name='ruff', wave=lambda t, z: 1 + .06 * math.sin(22 * t) * (z > 1.4)))
    F.add(cyl(.046, .016, (0, .015, 1.395), M['black'], name='choker'))
    F.add(sph(.008, (0, -.034, 1.39), M['jet']))
    for k in range(9): F.add(sph(.005, (.04 * math.sin(-1.2 + k * .3), .015 - .055 * math.cos(-1.2 + k * .3), 1.33 - .02 * math.cos(-1.2 + k * .3)), M['jet']))

def petunia_arms(F, M, pose='port'):
    """long flared sleeves with lace cuffs; one hand on her hip, the other raising a small glass of port"""
    sh = .19
    for sx in (-1, 1): F.add(sph(1, (sx * .185, .0, 1.3), M['gown2'], (.06, .06, .07)))
    # left arm (her left = +x when she faces -y): hand on hip
    la = [(sh - .01, .0, 1.31), (.25, .02, 1.17), (.27, .03, 1.06), (.21, -.01, 1.0), (.155, -.03, .99)]
    F.add(tube(la[:3], .036, M['gown2'], 'lsleeve', r_end=.04))
    F.add(tube(la[2:], .038, M['gown2'], 'lforearm', r_end=.07))
    F.add(shell([(.075, .075, 0, 0, 0), (.1, .1, .07, 0, 0)], M['lace'], name='lcuff', wave=lambda t, z: 1 + .15 * math.sin(14 * t), subsurf=0)).location = (.165, -.03, .96)
    F.add(sph(1, (.15, -.05, .98), M['lace'], (.04, .028, .05)))                                   # the gloved hand, on the hip
    # right arm: forearm raised, a little glass of port in the hand
    ra = [(-sh + .01, .0, 1.31), (-.25, -.02, 1.15), (-.24, -.08, 1.06), (-.2, -.17, 1.15), (-.17, -.2, 1.24)]
    F.add(tube(ra[:3], .036, M['gown2'], 'rsleeve', r_end=.04))
    F.add(tube(ra[2:], .038, M['gown2'], 'rforearm', r_end=.068))
    c = shell([(.07, .07, 0, 0, 0), (.095, .095, .07, 0, 0)], M['lace'], name='rcuff', wave=lambda t, z: 1 + .15 * math.sin(14 * t), subsurf=0)
    c.location = (-.19, -.18, 1.2); c.rotation_euler = (-1.0, 0, -.4); F.add(c)
    F.add(sph(1, (-.165, -.215, 1.27), M['lace'], (.03, .028, .045)))
    for k in range(3): F.add(tube([(-.15 + .008 * k, -.235, 1.3 - .012 * k), (-.143 + .008 * k, -.245, 1.33 - .012 * k)], .0075, M['skin'], 'finger'))     # bare fingertips: the gloves are fingerless
    # the glass: a small stemmed port glass with port in it, and her stitches at the wrist
    F.add(lathe([(.018, 0), (.004, .006), (.003, .04), (.02, .055), (.024, .09)], (-.14, -.25, 1.24), M['crystal']))
    F.add(lathe([(.0, .056), (.019, .058), (.021, .078), (0, .078)], (-.14, -.25, 1.24), M['port']))
    for k in range(6): F.add(box((.002, .002, .008), (-.185 + .006 * k, -.2, 1.235 + .003 * k), M['stitch'], 0, rot=(.8, 0, 0)))

def petunia(look='home'):
    M = mats(); F = Fig('petunia')
    hz = petunia_body(F, M)
    top = petunia_hair(F, M, hz, look)
    if look == 'home': petunia_tophat(F, M, top)
    petunia_gown(F, M); petunia_arms(F, M)
    return F

# ------------------------------------------------------------------------------------------------ render into a room
def render_in(room_mod, F, loc, turn, face, out, quick=False):
    """build the room, add the figure, make every room object a holdout, render the face cropped to the figure"""
    s = bpy.context.scene
    F.place(loc, turn)
    bpy.context.view_layer.update()
    fig = set(F.parts) | {F.root}
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'FONT') and o not in fig:
            top = max((o.matrix_world @ Vector(c)).z for c in o.bound_box)
            if top < .03: o.is_shadow_catcher = True            # the floor and the rug catch her shadow, so she stands on them
            else: o.is_holdout = True
    s.render.film_transparent = True
    cam = face_cam(room_mod.EYE, face); s.camera = cam
    # the figure's box on the face
    from bpy_extras.object_utils import world_to_camera_view
    xs, ys = [], []
    for o in F.parts:
        if o.type != 'MESH' and o.type != 'CURVE': continue
        for c in o.bound_box:
            v = world_to_camera_view(s, cam, o.matrix_world @ Vector(c))
            if v.z > 0: xs.append(v.x); ys.append(v.y)
    x0, x1, y0, y1 = max(0, min(xs) - .01), min(1, max(xs) + .01), max(0, min(ys) - .01), min(1, max(ys) + .01)
    s.render.use_border = True; s.render.use_crop_to_border = True
    s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, y0, y1
    s.cycles.samples = 16 if quick else 96
    # PEC_CHAR_SCALE=2.5 renders the figure at 2.5x the room's pixels, so her face stays sharp on phones and when zoomed (22 Dec 2026,
    # Marie: "My face is not very crisp"); the site still places her in the same box
    s.render.resolution_percentage = int(100 * float(os.environ.get('PEC_CHAR_SCALE', '1')))
    s.render.filepath = out; bpy.ops.render.render(write_still=True)
    # the shadow catcher leaves a faint veil over the whole crop: keep the real shadow, drop the veil
    import numpy as np, cv2 as _cv
    im = _cv.imread(out, _cv.IMREAD_UNCHANGED).astype(np.float32); a = im[..., 3] / 255
    a = np.where(a < .995, np.clip((a - .22) / .78, 0, 1), a); im[..., 3] = a * 255; _cv.imwrite(out, im.astype(np.uint8))
    # the box in the site's face pixels (824 x 820 walls; y measured from the top)
    box_px = [round(x0 * 824), round((1 - y1) * 820), round(x1 * 824), round((1 - y0) * 820)]
    return box_px

if __name__ == '__main__':
    who, room = sys.argv[1], sys.argv[2]; quick = '--quick' in sys.argv
    import importlib; RM = importlib.import_module('room3d_' + room)
    RM.build()
    if who == 'petunia':
        F = petunia('home')
        spot = {'library': ((2.3, .45, 0), -1.05, 'right')}[room]
    os.makedirs(CH, exist_ok=True)
    out = os.path.join(CH if not quick else '/home/claude/scratch/q', f'{who}-{room}.png')
    bx = render_in(RM, F, spot[0], spot[1], spot[2], out, quick)
    jp = os.path.join(CH, 'chars.json'); J = json.load(open(jp)) if os.path.exists(jp) else {}
    if not quick: J.setdefault(room, {})[who] = {'face': spot[2], 'box': bx}; json.dump(J, open(jp, 'w'), indent=1)
    print('figure', who, room, spot[2], bx)
