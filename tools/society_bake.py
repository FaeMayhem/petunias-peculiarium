"""The Lantern & Lancet Society room in the realistic style (29 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_society.py)
through roombake.adopt().

6 by 8 m (19 ft 8 by 26 ft 3), 3.5 m high (11 ft 6). In the house -y here is NORTH: the cupboard door back to the hall is behind you as you come in. +y is south, the
crest and the head of the table. The left wall (-x) is EAST: Petunia's door (P. P. PRIVATE), 0.9 m north of the wall's middle, where the house plan has her rooms'
west door. No window. Members only.

Light, one bake each: `gas` (the six-armed gasolier over the table, wired for bulbs), `sconce` (the five gas brackets), `candle` (the two candelabra on the table).

Made better than the pictures had it: the carpet under the table (it was two flat slabs), and the decanter of Corpse Reviver (cut glass and a drink you can see through).

    python3 tools/society_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_society as M
import props_glass as GL
import props_china as CH

W, D, Hh = 6.0, 8.0, 3.5
SOURCES = ('gas', 'sconce', 'candle')
PY = -.9                                                                  # Petunia's door, along the east wall
STANDS = {'door': ((0, -3.25, 1.55), (0, 3.6, 1.25), 60),                # just inside the cupboard door, looking down the table to the crest (the first stand)
          'pp': ((-1.95, -.75, 1.5), (3.0, -.9, 1.15), 62),              # out of Petunia's door, looking across at the slab and the instruments
          'head': ((1.25, 3.3, 1.5), (-1.2, -3.6, 1.1), 62),             # by the head of the table, looking back up the room
          'robes': ((1.2, -2.3, 1.5), (3.0, -2.9, 1.35), 60),            # at the robes
          'minutes': ((-1.6, 1.1, 1.5), (-3.0, -.2, 1.05), 60)}          # at the minute book
TAPS = {'door': [-.6, .6, -D / 2 - .1, -D / 2 + .15, 0, 2.3], 'ppdoor': [-W / 2 - .1, -W / 2 + .15, PY - .6, PY + .6, 0, 2.3], 'gasolier': [-.6, .6, 1.05, 2.25, 2.15, 3.3]}
SOLID = {'round': [[-2.45, .25, .32], [2.6, 2.7, .28]],                   # the lectern, the ballot box
         'box': [[-1.15, 1.15, -.3, 4.2], [1.3, 2.2, -1.5, .6], [-3.0, -2.75, -2.5, -1.5], [2.7, 3.0, -1.4, .4]]}      # the table and its chairs, the slab, the radiator, the instrument case
FINER = (('pic', 2.5), ('label', 2.5), ('plate', 2.5), ('carpet', 1.2), ('china', 1.6), ('crest', 2.), ('roll', 2.), ('minutes', 2.5), ('instruments', 2.), ('banner', 2.))
setup('society', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', extra={'name': 'The Society room'})
WOOD = {'col': (.11, .055, .035), 'rough': .35, 'amt': .45, 'coat': .5}; TRIM = {'col': (.09, .045, .03), 'rough': .35, 'amt': .4, 'coat': .5}      # the hall's woodwork


def reviver(loc, brass):
    """the decanter of Corpse Reviver: a ship's decanter in cut glass with a ball stopper and a silver ticket, two thirds full, pale and a little green"""
    clear = GL.glass_m('clearglass', (.62, .68, .66)); silver = bpy.data.materials.get('silver') or mat('silver', (.8, .8, .78), metal=1, rough=.2); x, y, z = loc
    L = [(.052, 0, 1), (.066, .006), (.0785, .045), (.082, .085), (.079, .12), (.055, .15), (.026, .17), (.0195, .19), (.0195, .2, 1)]
    neck = [(.0195, .2, 1), (.0265, .204), (.0195, .209, 1), (.0265, .213), (.0195, .218, 1), (.0185, .232), (.031, .246, 1), (.0305, .2485, 1), (.015, .246, 1)]
    o = [GL.turn(L, loc, clear, 26, 3), GL.turn(neck, loc, clear, 24, 2), GL.flutes(.004, .0675, .05, .0812, loc, clear, 18, .05), GL.diamonds([(.0832, .056), (.0852, .069), (.086, .082), (.0858, .095)], loc, clear, 24),
         GL.drink(L, .1, loc, GL.liquid_m('liq-reviver', (.55, .5, .16), (.8, .76, .3)))]
    o += GL.stopper('ball', .024, (x, y, z + .262), clear); o += GL.ticket('reviver', 'REVIVER', .0655, .142, -math.pi / 2, loc, silver)
    return o


def robes(rail_z=1.98):
    """the five members' robes on their pegs, cut as robes: heavy cloth falling in deep folds from a gathered shoulder, open down the front on a gold edge, wide sleeves hanging at the
    sides, the hood lying forward over the peg and falling to a point. Marie, December: "can't tell the robes hanging on the wall are robes"."""
    RX = W / 2; B = bpy.data.materials; oak, brass = B['oak'], B['brass']; o = [box((.03, 2.1, .1), (RX - .016, -2.85, rail_z), oak, .008)]; gold = mat('cordgold', (.55, .36, .1), rough=.6, sheen=.3)
    ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def grid(fn, nu, nv, m, y, name):
        u, v = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1)); a, d, z = fn(u, v); P = np.stack([RX - .006 - d, y + a, rail_z + .03 - z], -1).reshape(-1, 3); F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F); me.update()
        if sum(p.normal.x * p.area for p in me.polygons) > 0: me.flip_normals()
        me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; q = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(q); o.append(q)
    nap = gen_textures()['nap']; L = 1.5
    for k in range(5):
        y = -3.69 + k * .42; red = k % 2 == 0; ph = k * 1.7; c = (.2, .014, .03) if red else (.022, .019, .026); lin = (.022, .019, .026) if red else (.2, .014, .03)
        cloth = mat('robe%d' % k, c, rough=.88, sheen=.5, tex=nap, scale=2.2, amt=.3); inner = mat('robelin%d' % k, lin, rough=.8, sheen=.4)
        half = lambda z: .03 + .125 * ss(0, .26, z) + .045 * ss(.2, L, z)
        def fold(s, z): f = np.sin(s * 9.2 + ph + .5 * np.sin(z * 2.3 + ph)) + .5 * np.sin(s * 16.4 + ph * 2 + z) ; return f
        def body(u, v):
            z = v * L; D = .06 + .07 * ss(0, .3, z) + .025 * ss(.5, L, z); d = D * np.sqrt(np.clip(1 - np.abs(u) ** 2.8, 0, 1)) + .024 * ss(.12, 1.1, z) * fold(u, z) * (1 - np.abs(u) ** 5) + .006 * np.sin(u * 14 + z * 9 + ph) * ss(.05, .2, z) * (1 - ss(.35, .7, z))
            gap = (.012 + .085 * ss(.45, L, z)) ; d = d - .05 * np.exp(-(u / (gap + .02)) ** 2) * ss(.3, .6, z)                 # the opening down the front, drawn in
            return u * half(z), np.maximum(d, .004), z + .018 * np.cos(u * 6 + ph) * v
        grid(body, 56, 60, cloth, y, 'robe')
        for s in (-1, 1):                                                     # the gold edge of the opening, and the sleeves
            z = np.linspace(.42, L - .02, 22); u = s * (.03 + .1 * ss(.45, L, z)); a, d, zz = body(u, z / L); CH_pts = [(RX - .006 - d_ - .004, y + a_, rail_z + .03 - z_) for a_, d_, z_ in zip(a, d, zz)]; o.append(CH.tube(CH_pts, [.0042] * len(CH_pts), gold, 6, 'edge'))
            def sleeve(u, v, s=s):
                z = .2 + .72 * v; cx = s * (.1 + .062 * ss(0, .35, v)); w = .028 + .052 * v ** 1.6; r = np.sqrt(np.clip(1 - u ** 2, 0, 1)); d0 = body(np.clip(cx / half(z), -.95, .95), z / L)[1]
                return cx + u * w, d0 * .9 + (.02 + .034 * v) * r + .006 * np.sin(v * 22 + u * 2 * s + ph) * r, z + .05 * v * (1 - u * s) * .5 + .012 * r * v
            grid(sleeve, 14, 26, cloth, y, 'sleeve')
            a = np.linspace(-1, 1, 15); q = sleeve(a, np.ones(15)); pts = [(RX - .006 - d_ - .002, y + a_, rail_z + .03 - z_) for a_, d_, z_ in zip(*q)]; o.append(CH.tube(pts, [.006] * 15, inner, 6, 'cuff'))
        def hood(u, v):
            z = -.035 + .46 * v; w = .012 + .118 * ss(0, .3, v) * (1 - .86 * ss(.42, 1, v)); r = np.sqrt(np.clip(1 - np.abs(u) ** 2.4, 0, 1)); base = body(np.clip(u * w / half(np.maximum(z, 0)), -.95, .95), np.maximum(z, 0) / L)[1]
            return u * w, base * .85 + (.02 + .055 * np.sin(np.pi * np.clip(v, 0, 1) ** .8)) * r + .007 * np.sin(v * 17 + np.abs(u) * 5 + ph) * r, z
        grid(hood, 22, 24, cloth, y, 'hood')
        a = np.linspace(-.92, .92, 19); q = hood(a, .3 + .34 * (1 - a ** 2)); pts = [(RX - .006 - d_ - .003, y + a_, rail_z + .03 - z_) for a_, d_, z_ in zip(*q)]; o.append(CH.tube(pts, [.0055] * 19, inner, 6, 'hoodedge'))      # the face of the hood, folded: its lining shows
        for s in (-1, 1):                                                     # the cord, tied and hanging
            z = np.linspace(.4, .78 + .05 * s, 8); a, d, zz = body(np.full(8, s * .12), z / L); pts = [(RX - .006 - d_ - .012, y + a_ * (1 + .1 * k), rail_z + .03 - z_) for a_, d_, z_ in zip(a, d, zz)]; o.append(CH.tube(pts, [.0045] * 8, gold, 6, 'cord')); e = pts[-1]
            o.append(lathe([(.004, -.075), (.0125, -.07), (.0085, -.012), (.011, -.004), (.006, .006), (.002, .01)], e, gold, segs=12))
        o.append(cyl(.012, .09, (RX - .05, y, rail_z + .02), brass, rot=(0, math.pi / 2, 0), verts=12)); o.append(sph(.02, (RX - .098, y, rail_z + .02), brass))
    return o


def build():
    n = {'g': 0, 'c': 0}
    def place(loc, e):                                                      # the gasolier's six bulbs are one source, the candles another
        if loc[2] > 2.2: n['g'] += 1; return ('L_gas%d' % (n['g'] - 1), 40)
        n['c'] += 1; return ('L_candle%d' % (n['c'] - 1), e * 3.)
    G = {'back': [(-.6, .6, 2.27)], 'left': [(PY - .575, PY + .575, 2.27)]}
    look = {'wains': WOOD, 'trim': TRIM, 'floor': {'col': (.17, .085, .04)}, 'ctrim': {'col': (.34, .3, .24)}}
    shell, brass = adopt(M, G, dado=1.05, rail=2.5, look=look, place=place, rose=False, glows={'bulb': ('glow_gas_bulb', (.95, .9, .78), (1, .78, .5), 2.6)})
    B = bpy.data.materials
    # the carpet under the table, woven (it was two flat slabs)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('rug', 'rugb')]: bpy.data.objects.remove(o)
    M.hot('carpet', plane_img(carpet('society', 3.2, 4.9, (74, 14, 22), (112, 30, 36), (22, 28, 46)), 3.2, 4.9, (0, 1.55, .008), (0, 0, 0), name='carpet', rough=.95))
    # the ceiling's rose over the table (the old one was inside out, and baked as a black hole)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'rose']: bpy.data.objects.remove(o)
    lathe([(.36, 0), (.34, -.015), (.26, -.03), (.2, -.02), (.12, -.045), (.05, -.06), (.0, -.06)][::-1], (0, 1.65, Hh - .123), B['rose'], segs=48)
    # the decanter, in cut glass
    drop(M, keys=('reviver',)); M.hot('reviver', *reviver((.15, 3.1, .76), brass))
    # the robes, made as robes; the plates over the doors, on their frames; the bucket set down on the floor (it hung in the air); a gas bracket between the robes and the instruments
    drop(M, keys=('robes',)); M.hot('robes', *robes())
    drop(M, lambda o, lo, hi: abs((lo[2] + hi[2]) / 2 - 2.42) < .01 and hi[2] - lo[2] < .11 and max(hi[0] - lo[0], hi[1] - lo[1]) < .51); door_plate('P. P.  PRIVATE', 'left', PY, w=.5); door_plate('TO THE HALL', 'back', 0, w=.5)
    drop(M, lambda o, lo, hi: o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'pewter' and hi[2] < .3)
    pw = B['pewter']; M.hot('slab', lathe([(.085, 0), (.09, .004), (.112, .2), (.116, .204), (.112, .206), (.104, .2), (.082, .012), (.0, .01)], (1.75, -1.3, 0), pw, segs=28))
    M.hot('sconce5', *sconce((W / 2 - .006, -1.62, 2.12), (-1, 0), brass, B['glow_sconce_shade'], 'L_sconce5'))
    if 'caseglass' in B: B['caseglass'].name = 'clearglass-pane'
    bpy.context.scene.render.use_freestyle = False
    for k, o in enumerate(o for o in bpy.data.objects if o.type == 'LIGHT' and not o.name.startswith('L_')): o.name = 'L_candle%d' % k; o.data.energy = 6; o.data.color = (1, .68, .38); o.data.shadow_soft_size = .015      # room3d's own candelabrum() makes its lights by itself
    boxes_from_hot(M, skip=('backdoor', 'ppdoor', 'carpet')); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
