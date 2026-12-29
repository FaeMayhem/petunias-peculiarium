"""The attic in the realistic style (29 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_attic.py) through roombake.adopt().

5 m square (16 ft 5) under the rafters, 3.1 m (10 ft 2) at the ridge, 1.9 m (6 ft 3) at the side walls. +y is north: the round window, over the Season One case. Behind (-y):
the hatch down to the landing, the phonograph, the boxes.

Put right, because you can walk round it now: the hatch down stands where the landing's ladder comes up (it was in the middle of the wall), so the phonograph took its place and
the rocking horse moved up a little; through it you look down the ladder into the landing. The sloping roof is the room's real ceiling. SEASON ONE and the boxes' labels were
back to front. The two things the picture room had laid on as pictures are in the room: the strip of yellow wallpaper behind the boxes, and the four bolt holes in the floor.

Light, one bake each: `gas` (the bare bulb on its cord), `lamp` (a barn lantern on a trunk, new), `below` (the landing's light, up through the hatch), `sky` (the round window: north, so no sun).

    python3 tools/attic_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import roombake as RB
import room3d_attic as M
import props_china as CH

W, D, Hh, LOW = 5.0, 5.0, 3.1, 1.9                                       # LOW: the height where the roof meets the side walls
SOURCES = ('gas', 'lamp', 'below', 'sky')
HOLE = (-1.9, -1.0, -2.4, -1.55)                                         # the hatch down: where the landing's ladder comes up
LAMP = (W / 2 - .36, -.0)                                                  # the lantern, on the nearer trunk
STANDS = {'hatch': ((-.55, -1.15, 1.55), (.12, 2.5, 1.3), 62),           # up out of the hatch, looking at the case and the round window (the first stand)
          'left': ((.3, -.75, 1.5), (-2.4, .55, 1.05), 62),              # at Mr. Bones, the mannequin and the horse
          'right': ((-.55, .1, 1.5), (2.5, -.25, .9), 62),               # at the trunks, the tray and the dress form
          'roofhatch': ((.2, .75, 1.55), (-.55, -2.5, .75), 62)}         # down from the roof, looking back at the hatch, the phonograph and the boxes
TAPS = {'hatchdown': [HOLE[0] - .05, HOLE[1] + .05, HOLE[2], HOLE[3] + .15, -3.5, .95], 'bulb': [-.45, -.15, -.15, .15, 2.2, 3.0], 'bolts': [-.56, .56, -.98, .98, -.02, .03]}
SOLID = {'round': [[-2.0, 1.55, .3], [-1.8, .3, .5], [2.15, -.5, .36], [1.95, -1.6, .5], [0, -2.05, .4], [1.55, .95, .26]],      # Mr. Bones, the mannequin, the tray, the dress form, the phonograph, the hatboxes
         'box': [[-1.15, 1.15, 1.75, 2.5], [1.75, 2.5, -.15, 1.95], [-1.98, -.92, -2.5, -1.4], [-2.35, -1.25, -1.5, -.35], [.5, 2.05, -2.5, -1.85], [.85, 1.55, .15, .65]]}      # the case, the trunks, the hatch, the horse, the boxes, the ladder to the roof
FINER = (('lamb', 2.4), ('season', 1.6), ('pic', 2.5), ('label', 2.5), ('yellowpaper', 1.6), ('bonefig', 1.8), ('dapplegrey', 1.4), ('hbpaper', 1.3), ('far', .4))
EYES = [(x, y, z) for x in (-1.75, -1.45, -1.15) for y in (-1.3, -1.1) for z in (1.35, 1.6)] + [(x, -1.7, 1.55) for x in (-.75, 1.0)]
setup('attic', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='hatch', extra={'name': 'The attic', 'strict': True, 'eyes': EYES})


def named(o): return o.data.materials[0].name if o.type in ('MESH', 'CURVE') and o.data.materials and o.data.materials[0] else ''

def move(key, dx=0., dy=0.):
    bpy.context.view_layer.update()
    for o in M.HOT[key]:
        if o and not o.parent: o.matrix_world = Matrix.Translation((dx, dy, 0)) @ o.matrix_world

def quad(P, m, name):
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], [tuple(range(len(P)))]); me.update(); c = Vector((0, 0, 1.2))
    if (c - me.polygons[0].center).dot(me.polygons[0].normal) < 0: me.flip_normals()
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def lamb(x, y, z, turn=.55):
    """the two-headed lamb, sculpted: a day-old lamb, long in the leg and tight in the curl, one neck forking into two heads that look a little away from each other, under a dome it fits in
    (it was made of balls, and both heads came out through the glass)"""
    import sdf3d as D, attic_props as AP
    wool = mat('lambwool', (.62, .56, .45), rough=1., sheen=.5, tex=gen_textures()['plaster'], scale=14, amt=.5); face = mat('lambface', (.55, .47, .37), rough=.85, sheen=.3); hoof = mat('lambhoof', (.05, .04, .035), rough=.4); eye = mat('lambeye', (.012, .01, .008), rough=.05, coat=1); nose = mat('lambnose', (.36, .17, .15), rough=.6); wd = mat('lambbase', (.09, .045, .025), rough=.35, coat=.5)
    def curl(P): X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; return .0022 * (np.sin(X * 420 + 2 * np.sin(Y * 150)) * np.sin(Y * 400 + 2 * np.sin(Z * 170)) + np.sin(Z * 430 + 2 * np.sin(X * 160)) * .8)
    def fleece(P):
        d = D.ell(P, (0, .025, .165), (.044, .083, .05)); d = D.U(d, D.ell(P, (0, -.04, .172), (.038, .04, .044)), .02); d = D.U(d, D.cap(P, (0, -.055, .185), (0, -.075, .213), .031, .027), .02)
        for s in (-1, 1): d = D.U(d, D.cap(P, (0, -.072, .208), (s * .04, -.086, .247), .024, .019), .012); d = D.U(d, D.ell(P, (s * .045, -.083, .262), (.019, .02, .015)), .008); d = D.U(d, D.ell(P, (s * .028, .07, .135), (.02, .026, .034)), .014); d = D.U(d, D.ell(P, (s * .026, -.045, .14), (.017, .02, .03)), .012)
        return D.U(d, D.cap(P, (0, .1, .185), (0, .122, .135), .011, .007), .01) + curl(P)
    def skin(P):
        d = None; u = lambda d, e, k=.004: e if d is None else D.U(d, e, k)
        for s in (-1, 1):
            for (yy, kn) in ((-.05, -.006), (.075, .012)): d = u(d, D.cap(P, (s * .026, yy, .13), (s * .027, yy + kn, .07), .0125, .0082)); d = u(d, D.cap(P, (s * .027, yy + kn, .07), (s * .028, yy - .002, .016), .0085, .0062), .006); d = u(d, D.ell(P, (s * .027, yy + kn, .07), (.0098, .0105, .011)), .004)
            c = Vector((s * .047, -.094, .25)); f = Vector((s * .36, -.86, -.36)).normalized(); q = lambda t: tuple(c + f * t); d = u(d, D.ell(P, tuple(c), (.0195, .022, .0205))); d = u(d, D.cap(P, q(.012), q(.044), .0148, .0098), .008); d = u(d, D.ell(P, q(.047), (.0108, .0088, .0092)), .005)
            for e in (-1, 1): b = c + Vector((e * .017, .008, .006)); d = u(d, D.cap(P, tuple(b), tuple(b + Vector((e * .022, .012, -.004))), .0052, .0066), .005); d = u(d, D.cap(P, tuple(b + Vector((e * .022, .012, -.004))), tuple(b + Vector((e * .036, .012, -.015))), .0064, .003), .005)
        return d
    o = [AP._sculpt(fleece, (-.09, -.13, .08), (.09, .14, .3), wool, 'lambwool', .0024), AP._sculpt(skin, (-.12, -.17, .0), (.12, .12, .3), face, 'lambskin', .0022)]
    for s in (-1, 1):
        for yy in (-.052, .073): o.append(lathe([(.0072, 0), (.0082, .003), (.0066, .014), (0, .015)], (s * .028, yy, .0), hoof, segs=12))
        c = Vector((s * .047, -.094, .25)); f = Vector((s * .36, -.86, -.36)).normalized(); r = f.cross(Vector((0, 0, 1))).normalized()
        for e in (-1, 1): o.append(sph(.0036, tuple(c + f * .0135 + r * e * .0165 + Vector((0, 0, .0045))), eye))
        o.append(sph(.0056, tuple(c + f * .0525 + Vector((0, 0, .002))), nose, (1.1, .7, .7)))
    bpy.context.view_layer.update(); T = Matrix.Translation((x, y, z + .034)) @ Matrix.Rotation(turn, 4, 'Z')
    for k in o: k.matrix_world = T @ k.matrix_world
    o += [lathe([(.185, 0), (.19, .006), (.182, .02), (.176, .024), (.172, .034), (0, .034)], (x, y, z), wd, segs=56), lathe([(.158, .034), (.162, .037), (.162, .23), (.15, .3), (.115, .35), (.06, .376), (0, .383)], (x, y, z), bpy.data.materials['clearglass'], segs=56), lathe([(.012, .381), (.009, .389), (.017, .402), (.012, .417), (0, .42)], (x, y, z), bpy.data.materials['clearglass'], segs=20)]
    return o

def outward(skip):
    """the sculpted and turned things here were made for pictures: half of them face inward (Blender's camera doesn't mind; the page, and hide_unseen(), do), and a few are far too fine"""
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in skip and len(o.data.polygons) > 5 and not o.name.startswith(('yellowpaper', 'slope'))]:
        if o.data.users > 1: o.data = o.data.copy()
        n = len(o.data.polygons); most = 4500 if named(o) == 'bonefig' else 2200 if named(o).startswith('plume') else 5000 if named(o).startswith('lamb') else 9000
        if n > most: only(o); d = o.modifiers.new('fewer', 'DECIMATE'); d.ratio = most / n; bpy.ops.object.modifier_apply(modifier='fewer'); print('fewer faces:', o.name, named(o), n, '->', len(o.data.polygons))
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

def lantern(x, y, z, iron):
    """a barn lantern: a tin font, a glass globe in a wire cage, a chimney cap and a bail"""
    g = mat('lanternglass', (.7, .74, .72), rough=.03, transmission=1., coat=1.); f = glow('glow_lamp_flame', (1, .75, .4), (1, .58, .2), 9.)
    o = [lathe([(.075, 0), (.078, .008), (.078, .045), (.05, .058), (.034, .064), (.034, .085), (.046, .088), (.046, .096)], (x, y, z), iron, segs=28), lathe([(.044, .095), (.06, .125), (.063, .155), (.055, .19), (.042, .215)], (x, y, z), g, segs=28),
         lathe([(.05, .214), (.054, .22), (.034, .245), (.036, .27), (.05, .276), (.046, .286), (.012, .3), (0, .301)], (x, y, z), iron, segs=28), lathe([(.004, .1), (.011, .118), (.009, .138), (.002, .162)], (x, y, z), f, segs=12)]
    o[1].visible_shadow = False; o[3].visible_shadow = False
    for s in (-1, 1): o.append(CH.tube(CH.smooth([(x + s * .074, y, z + .03), (x + s * .09, y, z + .08), (x + s * .088, y, z + .2), (x + s * .05, y, z + .25)], 4), [.0045] * 4, iron, 8, 'lframe'))
    o.append(CH.tube(CH.smooth([(x - .088, y, z + .2), (x - .085, y - .05, z + .29), (x, y - .085, z + .345), (x + .085, y - .05, z + .29), (x + .088, y, z + .2)], 5), [.0025] * 5, iron, 6, 'lbail'))
    for k in (.135, .175):
        bpy.ops.mesh.primitive_torus_add(major_radius=.0665, minor_radius=.0016, major_segments=28, minor_segments=6, location=(x, y, z + k)); t = bpy.context.active_object; t.data.materials.append(iron); o.append(t)
    return o

def web(c, u, v, r, m, seed):
    """a cobweb across a corner: a few threads from the corner out, and sagging ones between them"""
    rnd = random.Random(seed); c, u, v = Vector(c), Vector(u), Vector(v); n = 7; ends = [c + (u * math.cos(a) + v * math.sin(a)) * r * rnd.uniform(.8, 1.1) for a in [k / (n - 1) * math.pi / 2 for k in range(n)]]; o = []
    def thread(a, b, q=.0011):
        d = b - a; t = cyl(q, d.length, tuple((a + b) / 2), m, verts=3, bevel=0); t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); o.append(t)
    for e in ends: thread(c, e)
    for k in range(1, 7):
        t = k / 7
        for a, b in zip(ends, ends[1:]):
            if rnd.random() < .1: continue
            p, q = c.lerp(a, t), c.lerp(b, t); mid = (p + q) / 2 + (c - (p + q) / 2) * .1; thread(p, mid, .0008); thread(mid, q, .0008)
    return o


def build():
    shell0 = RB.room_shell_gaps
    RB.room_shell_gaps = lambda *a, **k: shell0(*a, **{**k, 'floor_hole': HOLE}); M.QUICK = True      # the coarser sculpts: the finer ones are for close-up pictures
    def place(loc, e):
        if loc[2] < 0: return None
        return ('L_gas0', 150) if loc[2] > 2.2 else None
    look = {'beam': {'col': (.15, .092, .055)}, 'boards': {'col': (.2, .135, .09)}, 'dustsheet': {'col': (.42, .39, .33)}, 'silk': {'col': (.062, .016, .075), 'sheen': .25, 'rough': .5}, 'plum': {'col': (.085, .018, .055), 'sheen': .25, 'rough': .55}, 'hat': {'col': (.03, .017, .035), 'sheen': .3}, 'plumeplum': {'col': (.12, .035, .1), 'sheen': .4}, 'plumeivory': {'col': (.6, .55, .45), 'sheen': .4}, 'crape': {'sheen': .3}}
    shell, brass = adopt(M, {}, dado=.12, rail=2.0, look=look, place=place, rose=False, glows={'bulb': ('glow_gas_bulb', (.95, .88, .7), (1, .76, .46), 7.)})
    B = bpy.data.materials; beam, boards, plaster, floor = (B[k] for k in ('beam', 'boards', 'plaster', 'floor')); FY, RX, BY, LX = D / 2, W / 2, -D / 2, -W / 2; names = {o.name for o in shell}; T = gen_textures()
    iron = mat('lampiron', (.05, .047, .045), metal=.7, rough=.45, tex=T['scratch'], scale=3, amt=.2)
    bpy.context.view_layer.update()

    # ---------------------------------------------------------------- the roof is the ceiling: the flat one, and the trim nobody can see above the slopes, come out
    def span(o): c = [o.matrix_world @ Vector(q) for q in o.bound_box]; return [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]
    for o in list(shell):
        lo, hi = span(o)
        if lo[2] > Hh - .01 or (lo[2] > LOW - .02 and hi[1] - lo[1] > 4) or (lo[2] > Hh - .3): shell.remove(o); bpy.data.objects.remove(o)
    drop(M, lambda o, lo, hi: o.name not in names and named(o) == 'boards' and hi[1] - lo[1] > 4.9 and hi[2] > 3)
    for s in (-1, 1): shell.append(quad([(s * RX, BY, LOW), (s * RX, FY, LOW), (0, FY, Hh), (0, BY, Hh)], boards, 'slope'))
    drop(M, lambda o, lo, hi: named(o).split('.')[0] in ('web', 'veil'))
    wm = mat('cobweb', (.42, .41, .39), rough=1.); web((LX + .02, FY - .02, 1.86), (.75, -.1, .32), (0, -.35, -1), .5, wm, 2); web((RX - .02, BY + .02, 1.86), (-.75, .1, .32), (0, .35, -1), .46, wm, 5)

    # ---------------------------------------------------------------- the round window: a pane that glows with the sky, the light of it, its frame
    drop(M, keys=('window',)); pane = glow('glow_sky_pane', (.8, .85, .9), (.86, .92, 1.), 1.1, rough=.2); wz = 2.2; ws = [cyl(.42, .02, (0, FY - .012, wz), pane, rot=(math.pi / 2, 0, 0), verts=56, bevel=0)]; ws[0].visible_shadow = False
    bpy.ops.mesh.primitive_torus_add(major_radius=.445, minor_radius=.052, major_segments=56, minor_segments=14, location=(0, FY - .03, wz), rotation=(math.pi / 2, 0, 0)); t = bpy.context.active_object; t.data.materials.append(beam); bpy.ops.object.shade_smooth(); ws.append(t)
    ws += [box((.84, .035, .034), (0, FY - .042, wz), beam, .004), box((.032, .03, .84), (0, FY - .042, wz), beam, .004)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.014, major_segments=36, minor_segments=8, location=(0, FY - .042, wz), rotation=(math.pi / 2, 0, 0)); t = bpy.context.active_object; t.data.materials.append(beam); ws.append(t)
    M.hot('window', *ws); sky_light((0, FY - .16, wz), (-math.pi / 2, 0, 0), .72, .72, 70)

    # ---------------------------------------------------------------- the case: its name the right way round
    for o in [o for o in bpy.data.objects if getattr(o.data, 'materials', None) and o.data.materials[0] and o.data.materials[0].name == 'giltpaint']: M.HOT['case'] = [q for q in M.HOT['case'] if q is not None and q.name != o.name]; bpy.data.objects.remove(o)
    M.hot('case', box((.52, .012, .13), (0, FY - .704, .3), brass, .003), plane_img(label_png('SEASON ONE', bg=(176, 136, 64), fg=(50, 30, 10), w=460, h=100), .5, .109, (0, FY - .7108, .3), (math.pi / 2, 0, 0), name='label'))      # a brass plate: loose letters were too thin to bake

    # ---------------------------------------------------------------- the hatch down, the ladder in it, the landing below
    drop(M, keys=('hatchdown',)); a0, a1, b0, b1 = HOLE; mx, my = (a0 + a1) / 2, (b0 + b1) / 2; F = -3.4
    for (sz, at) in (((a1 - a0 + .16, .08, .035), (mx, b1 + .04, .012)), ((.08, b1 - b0, .035), (a0 - .04, my, .012)), ((.08, b1 - b0, .035), (a1 + .04, my, .012))): box(sz, at, beam, .006)
    for (sz, at) in (((.03, b1 - b0, .4), (a0 + .012, my, -.2)), ((.03, b1 - b0, .4), (a1 - .012, my, -.2)), ((a1 - a0, .03, .4), (mx, b0 + .012, -.2)), ((a1 - a0, .03, .4), (mx, b1 - .012, -.2))): box(sz, at, beam, 0)
    M.hot('hatchlid', box((a1 - a0 - .02, .035, b1 - b0), (mx, b1 + .1, (b1 - b0) / 2 - .01), boards, .005, rot=(-.14, 0, 0)), *[box((a1 - a0 - .14, .03, .07), (mx, b1 + .135 + (z - .4) * .14, z), beam, .004, rot=(-.14, 0, 0)) for z in (.16, .66)])
    for z in (.12,): [cyl(.012, .07, (mx + s * .3, b1 + .05, .035), iron, rot=(0, math.pi / 2, 0), verts=10, bevel=0) for s in (-1, 1)]
    y0, y1 = b1 + .25, b0 + .14; n = 11                                      # the landing's ladder: its foot is nearer you, its head hooked on the hatch's far edge
    lean = math.atan2(y0 - y1, -F); L = math.hypot(y0 - y1, F) + .1
    for x in (mx - .23, mx + .23): box((.04, .075, L), (x, (y0 + y1) / 2, F / 2 + .03), beam, .008, rot=(lean, 0, 0))
    for k in range(n): z = F + .28 + k * .3; cyl(.017, .46, (mx, y0 + (y1 - y0) * (z - F) / -F, z), beam, rot=(0, math.pi / 2, 0), verts=12, bevel=0)
    pf = mat('farfloor', (.17, .085, .04), rough=.5, tex=T['planks'], scale=.32, amt=.5, coat=.2); pw = mat('farwall', (.15, .105, .27), rough=.8, tex=T['damask'], scale=.75, amt=.5); cw = mat('farceil', (.55, .5, .42), rough=.9)
    box((3.4, 3.4, .05), (mx + .5, my + .9, F - .025), pf, 0); box((3.4, .05, 3.0), (mx + .5, BY - .02, F + 1.5), pw, 0); box((.05, 3.4, 3.0), (mx - 1.2, my + .9, F + 1.5), pw, 0); box((.05, 3.4, 3.0), (mx + 2.2, my + .9, F + 1.5), pw, 0); box((3.4, .05, 3.0), (mx + .5, my + 2.6, F + 1.5), pw, 0)
    for (x0, x1, q0, q1) in ((mx - 1.2, a0, my - .8, my + 2.6), (a1, mx + 2.2, my - .8, my + 2.6), (a0, a1, b1, my + 2.6)): box((x1 - x0, q1 - q0, .04), ((x0 + x1) / 2, (q0 + q1) / 2, -.42), cw, 0)
    l = light('L_below0', (mx + 1.1, my + 1.2, -1.2), 70, (1, .75, .47), .1); l.data['quiet'] = 1

    # ---------------------------------------------------------------- the ladder to the roof stands on the floor (it hung in the air, 4 ft up)
    drop(M, lambda o, lo, hi: named(o) == 'beam' and .4 < lo[0] and hi[0] < 1.05 and lo[1] > .1 and hi[1] < .7 and lo[2] > 1.2 and hi[2] < 2.75)
    fx, tx, tz = 1.48, .98, 2.6; ln = math.atan2(tx - fx, tz); L = math.hypot(tx - fx, tz); rl = [box((.055, .036, L), ((fx + tx) / 2, .4 + s * .2, tz / 2), beam, .006, rot=(0, ln, 0)) for s in (-1, 1)]
    for k in range(9): z = .27 + k * .28; rl.append(cyl(.016, .4, (fx + (tx - fx) * z / tz, .4, z), beam, rot=(math.pi / 2, 0, 0), verts=12, bevel=0))
    M.hot('roofhatch', *rl)

    # ---------------------------------------------------------------- behind: the phonograph where the hatch was, the boxes' labels, the yellow paper
    move('phono', dx=1.5); move('horse', dy=.42)
    drop(M, lambda o, lo, hi: named(o).startswith('pic') and hi[1] < BY + .7 and lo[0] > 1.)
    for lab, x, z in (('GUEST ROOM', 1.3, .2), ('TEA SET', 1.75, .2), ('A.N. – COATS', 1.5, .6)): M.hot('boxes', plane_img(label_png(lab, bg=(225, 215, 190), w=300, h=160), .3, .16, (x, BY + .604, z + .04), (math.pi / 2, 0, math.pi), name='label'))
    rnd = random.Random(8); px, w0, z0, z1 = .98, .2, .13, 1.62; N = 48; E = []; J = 0.
    for s in (-1, 1):
        row = []
        for k in range(N + 1): J = J * .3 + rnd.uniform(-.022, .022) * (1 if rnd.random() < .6 else .2); row.append((px + s * (w0 + J - .05 * (k / N) ** 3), BY + .003 + (.02 * (k / N) ** 6 if s > 0 else 0), z0 + (z1 - z0) * k / N))
        E.append(row)
    V = E[0] + E[1]; Fc = [(k + N + 1, k, k + 1, k + N + 2) for k in range(N)]; me = bpy.data.meshes.new('yellowpaper'); me.from_pydata(V, [], Fc); me.update()
    if me.polygons[0].normal.y < 0: me.flip_normals()
    uv = me.uv_layers.new(name='UVMap')
    for lp in me.loops: v = me.vertices[lp.vertex_index].co; uv.data[lp.index].uv = ((px + .27 - v.x) / .54, (v.z - z0) / .9)
    me.materials.append(imgmat('yellowpaper', yellow_png(), .95, 0.)); o = bpy.data.objects.new('yellowpaper', me); bpy.context.collection.objects.link(o); M.hot('yellow', o)

    # ---------------------------------------------------------------- the half-mourning dress: its black bands follow its own folds (they were rings that the folds broke through)
    dx_, dy_ = RX - .55, -1.6; drop(M, lambda o, lo, hi: named(o) == 'crape' and lo[0] > 1.3 and hi[1] < -1.0); q = next(o for o in M.HOT['dressform'] if o and o.name.startswith('mourning')); crape = mat('crapeband', (.014, .012, .015), rough=.95, sheen=.3)
    bm = bmesh.new(); bm.from_mesh(q.data); zs = (.2, .26, .54, .64, .98, 1.12, 1.62)
    for z in zs: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    q.data.materials.append(crape); bm.faces.ensure_lookup_table()
    for f in bm.faces: z = f.calc_center_median().z; f.material_index = int(z < .2 or .54 < z < .64 or .98 < z < 1.12 or z > 1.62); f.smooth = True
    bm.to_mesh(q.data); bm.free()

    # ---------------------------------------------------------------- the horse's mane and tail: locks of hair that fall from the crest and the dock (they were a few loose sticks)
    drop(M, lambda o, lo, hi: named(o) == 'horsehair'); hair = mat('manehair', (.035, .026, .02), rough=.75, sheen=.3); H = Matrix.Translation((LX + .75, -1.35 + .42, 0)) @ Matrix.Rotation(.35, 4, 'Z'); bpy.context.view_layer.update(); body = next(o for o in M.HOT['horse'] if o and o.name.startswith('horse') and named(o) == 'dapplegrey'); Bi = body.matrix_world.inverted(); r_ = random.Random(7); ma = []
    def top(y, x=0.):
        a = Bi @ (H @ Vector((x, y, 1.4))); d = (Bi.to_3x3() @ Vector((0, 0, -1))).normalized(); h = body.ray_cast(a, d); return (H.inverted() @ (body.matrix_world @ h[1])).z if h[0] else None
    for k in range(46):
        y = -.44 + .27 * k / 45; z = top(y)
        if z is None or z < .78: continue
        s_ = 1 if k % 3 else -1; l = .15 + r_.uniform(-.03, .05); P = [(0, y, z - .004), (s_ * .03, y + .004, z + .004)]
        for j in range(1, 5): t = j / 4; P.append((s_ * (.045 + .035 * t + .012 * math.sin(t * 5 + k)), y + .012 + .05 * t + .01 * math.sin(k * 2.1), z - l * t))
        ma.append(CH.tube([tuple(H @ Vector(p)) for p in P], [.008, .0095, .0095, .008, .006, .002], hair, 5, 'mane'))
    dock = None
    for y in np.arange(.56, .2, -.01):
        z = top(float(y))
        if z and z > .66: dock = (float(y), z); break
    print('the horse\'s dock', dock); y, z = dock
    for k in range(26):
        a = k * 2.4; q_ = .012 * math.sqrt(k / 26) + .003; w = r_.uniform(.7, 1.2); P = [(q_ * math.cos(a), y - .03, z - .02), (q_ * 1.6 * math.cos(a), y + .035, z - .012 + q_ * math.sin(a))]
        for j in range(1, 6): t = j / 5; P.append(((.012 + .04 * math.sin(math.pi * min(1, t * .8))) * math.cos(a) * w, y + .055 + .05 * math.sin(math.pi * t * .7) + .02 * math.sin(a) * w, z - .02 - (.4 + .05 * math.sin(k * 3)) * t))
        ma.append(CH.tube([tuple(H @ Vector(p)) for p in P], [.007, .009, .01, .01, .009, .006, .002], hair, 5, 'tail'))
    M.hot('horse', *ma)
    for a, c in (('ravenfeather', (.6, .15)), ('glass', None)):              # the raven less like a beetle; the dome and the case in clear glass
        m = B.get(a)
        if c: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value, b.inputs['Coat Weight'].default_value = c; b.inputs['Sheen Weight'].default_value = .15
        else: m.name = 'clearglass'

    drop(M, keys=('lamb',)); M.hot('lamb', *lamb(.7, FY - .4, 1.576))

    # ---------------------------------------------------------------- the floor: where the bed was bolted down
    hole = mat('bolthole', (.008, .006, .005), rough=1.); rust = mat('boltrust', (.1, .04, .016), rough=.9)
    for x in (-.46, .46):
        for y in (-.9, .9): cyl(.03, .0012, (x, y, .0012), rust, verts=20, bevel=0); cyl(.0125, .0012, (x, y, .0026), hole, verts=16, bevel=0)

    # ---------------------------------------------------------------- the lantern on the trunk
    dg = bpy.context.evaluated_depsgraph_get(); hit = bpy.context.scene.ray_cast(dg, Vector((LAMP[0], LAMP[1], 1.6)), Vector((0, 0, -1))); z = hit[1].z if hit[0] else .7; print('the trunk\'s top at', round(z, 3))
    M.hot('lantern', *lantern(LAMP[0], LAMP[1], z - .002, iron)); light('L_lamp0', (LAMP[0], LAMP[1], z + .14), 20, (1, .66, .34), .03)
    outward(names)
    boxes_from_hot(M, skip=('hatchlid',)); finish(shell, None)


def yellow_png(w=540, h=900):
    """the old sickroom paper: a sour yellow, sprawling curves that don't quite repeat, stained and faded; drawn in code"""
    im = np.zeros((h, w, 3), np.uint8); im[:] = (62, 152, 186); A = cv2.LINE_AA; rnd = random.Random(3)
    for r_ in range(-1, 5):
        for c in range(-1, 3):
            x0, y0 = c * 270 + (r_ % 2) * 135, r_ * 225
            for (dx, sg) in ((70, 1), (200, -1)):
                p = [(x0 + dx + sg * 62 * math.sin(t / 9.) * math.exp(-t / 60.), y0 + t * 4.4) for t in range(52)]; cv2.polylines(im, [np.array(p, np.int32)], False, (34, 98, 132), 9, A); cv2.polylines(im, [np.array(p, np.int32)], False, (54, 124, 158), 3, A)
                for k in range(6, 50, 8):
                    q = p[k]; a = rnd.uniform(0, 360); cv2.ellipse(im, (int(q[0] + sg * 20), int(q[1])), (24, 9), a, 0, 360, (30, 88, 112), -1, A); cv2.ellipse(im, (int(q[0] + sg * 20), int(q[1])), (24, 9), a, 0, 360, (44, 116, 146), 2, A)
            c0 = (x0 + 135, y0 + 112)
            for k in range(7): a = k * 51.4; cv2.ellipse(im, (int(c0[0] + 24 * math.cos(math.radians(a))), int(c0[1] + 24 * math.sin(math.radians(a)))), (23, 11), a, 0, 360, (38, 104, 150), -1, A)
            cv2.circle(im, (int(c0[0]), int(c0[1])), 11, (24, 70, 96), -1, A)
    g = np.random.default_rng(6); n = cv2.GaussianBlur(g.normal(size=(h, w)), (0, 0), 45); n = n / np.abs(n).max(); f = im.astype(np.float32) * (1 + .3 * n[..., None]) * (1 + g.normal(0, .035, (h, w, 1))); f = f * .5 + f.mean(2, keepdims=True) * .16
    p = os.path.join(TEX, 'attic-yellow.png'); cv2.imwrite(p, np.clip(f, 0, 255).astype(np.uint8)); return p


if __name__ == '__main__':
    main(build, __doc__)
