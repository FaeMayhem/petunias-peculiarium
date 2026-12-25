"""The attic, rebuilt in 3D (16 Dec 2026). Up the ladder from the landing; under the rafters.

Ahead: the round window (live sky) over the locked glass case for Season One, with the stuffed raven on it and the two-headed lamb
under its dome. Right: three trunks and a stack of hatboxes, a tray of mourning jewellery, the dress form in full mourning.
Left: Mr. Bones on his stand, Aunt Celandine's mannequin in an enormous dress and an enormous hat, the rocking horse.
Behind: the hatch down to the landing, the phonograph and its crate of 78s, the boxes for when the neighbours move in.
Overhead: the rafters, and a hatch with a short ladder up to the roof.

Run:  python3 tools/room3d_attic.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py attic
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import attic_props as AP                   # 23 Dec 2026: the attic's things remade with real shapes (Marie)
QUICK = '--quick' in sys.argv

ROOM = 'attic'
W, D, Hh = 5.0, 5.0, 3.1
EYE = (0, 0, 1.55)

def holdout():
    m = bpy.data.materials.new('holdout'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m

def limb(a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    o = cyl(r, L, tuple((a + b) / 2), m, verts=12)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o

def skeleton(x, y, face, bone, brass):
    """Mr. Bones on his stand: an articulated classroom skeleton, face toward +face angle"""
    c, s = math.cos(face), math.sin(face)
    def P(u, v, z): return (x + u * c - v * s, y + u * s + v * c, z)
    parts = [lathe([(.22, 0), (.04, .05), (.02, .1)], (x, y, 0), brass), cyl(.012, 1.75, (x, y, .9), brass)]
    parts.append(sph(.1, P(0, .02, 1.68), bone, (.85, 1, 1.05)))                               # cranium
    parts.append(sph(.065, P(0, .07, 1.58), bone, (.9, .9, .7)))                              # face and jaw
    for sx in (-.035, .035): parts.append(sph(.02, P(sx, .13, 1.63), mat('socket', (.02, .015, .01), rough=.9)))
    for k in range(24):                                                                       # the spine
        z = 1.5 - k * .033; parts.append(cyl(.022 - .003 * math.sin(k / 8), .022, P(0, -.04 + .02 * math.sin(k / 5), z), bone, verts=10))
    for k in range(10):                                                                       # ribs
        z = 1.42 - k * .045; r = .1 + .04 * math.sin(k / 9 * math.pi)
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.007, major_segments=28, location=P(0, .02, z)); t = bpy.context.active_object
        t.scale = (1, .75, 1); t.rotation_euler = (0, 0, face); t.data.materials.append(bone); parts.append(t)
    parts.append(box((.26, .03, .02), P(0, .03, 1.47), bone, .008, rot=(0, 0, face)))         # collarbones
    parts.append(sph(.1, P(0, -.01, .96), bone, (1.3, .7, .6)))                               # pelvis
    for sx in (-1, 1):
        sh, el, wr = P(sx * .16, 0, 1.45), P(sx * .2, .04, 1.17), P(sx * .2, .1, .92)
        parts += [limb(sh, el, .014, bone), limb(el, wr, .011, bone), sph(.025, el, bone)]
        for f in range(4): parts.append(limb(wr, P(sx * (.18 + .015 * f), .14, .82), .004, bone))
        hp, kn, an = P(sx * .09, 0, .92), P(sx * .1, .02, .5), P(sx * .1, 0, .08)
        parts += [limb(hp, kn, .018, bone), limb(kn, an, .014, bone), sph(.028, kn, bone), box((.06, .14, .02), P(sx * .1, .05, .03), bone, .01, rot=(0, 0, face))]
    return parts

def build():
    s = reset(); T = gen_textures()
    beam = mat('beam', (.2, .13, .08), rough=.8, tex=T['woodv'], scale=.6, amt=.6, bump=.4)
    boards = mat('boards', (.22, .15, .1), rough=.8, tex=T['planks'], scale=.35, amt=.6, bump=.3)
    plaster = mat('plaster', (.42, .38, .32), rough=.95, tex=T['plaster'], scale=1.2, amt=.5, bump=.3)
    floor = mat('floor', (.2, .14, .09), rough=.7, tex=T['planks'], scale=.32, amt=.6, bump=.25)
    brass = mat('brass', (.7, .5, .2), metal=1, rough=.35, tex=T['scratch'], scale=3, amt=.2)
    bone = mat('bone', (.78, .72, .58), rough=.55, tex=T['stone'], scale=4, amt=.25)
    black = mat('crape', (.015, .012, .015), rough=.95, sheen=.9)
    glass = mat('glass', (.9, .95, 1), rough=.02, transmission=1)
    dust = mat('dustsheet', (.42, .4, .35), rough=1, sheen=.5, tex=T['nap'], scale=3, amt=.25)
    room_shell(W, D, Hh, plaster, boards, floor, boards, beam, dado=.12, rail=2.0, wains_panels=False, floor_hole=(-.45, .45, -2.45, -1.6))
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2
    # the roof slopes: from the ridge (along y) down to the side walls, with rafters
    ang = math.atan2(Hh - 1.9, W / 2)
    for sx in (-1, 1):
        L = math.hypot(W / 2, Hh - 1.9)
        box((L, D, .06), (sx * W / 4, 0, (Hh + 1.9) / 2), boards, 0, rot=(0, sx * ang, 0))
        for k in range(7):
            y = -D / 2 + .3 + k * (D - .6) / 6
            box((L, .12, .16), (sx * W / 4, y, (Hh + 1.9) / 2 - .1), beam, .01, rot=(0, sx * ang, 0))
    box((.2, D, .22), (0, 0, Hh - .08), beam, .01)                                           # the ridge beam
    for sy in (-1, 1): box((W, .18, .2), (0, sy * 1.2, 2.25), beam, .01)                     # collar ties
    # cobwebs in the corners
    for (cx, cy) in ((LX + .3, FY - .2), (RX - .3, FY - .2), (LX + .3, BY + .2), (RX - .3, BY + .2)):
        box((.6, .005, .45), (cx, cy, 2.0), mat('web', (.85, .85, .85), rough=1, alpha=.25), 0, rot=(.3, 0, .8 if cx < 0 else -.8))
    # ---------------------------------------------------------------- ahead: the round window and the Season One case
    hold = holdout()
    win = [cyl(.42, .2, (0, FY - .02, 2.2), hold, rot=(math.pi / 2, 0, 0), verts=48)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.44, minor_radius=.05, major_segments=48, location=(0, FY - .08, 2.2)); t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(beam); win.append(t)
    for a in (0, math.pi / 2): win.append(box((.86, .04, .04), (0, FY - .08, 2.2), beam, .005, rot=(0, a, 0)))
    hot('window', *win)
    area((0, FY - .4, 2.2), 25, .8, (.6, .7, 1), rot=(-math.pi / 2, 0, 0))
    case = [box((2.2, .6, .5), (0, FY - .4, .25), beam, .01), box((2.2, .6, .05), (0, FY - .4, 1.55), beam, .01)]
    for sx in (-1.08, 1.08):
        for sy in (-.28, .28): case.append(box((.04, .04, 1.05), (sx, FY - .4 + sy, 1.02), beam, .004))
    case.append(box((2.14, .54, 1.0), (0, FY - .4, 1.02), glass, 0))
    case.append(text('SEASON ONE', (0, FY - .705, .3), (math.pi / 2, 0, math.pi), .07, mat('giltpaint', (.7, .52, .22), metal=.8, rough=.35)))
    case.append(box((.12, .02, .1), (0, FY - .71, .95), brass, .005))                         # the lock
    case.append(box((1.9, .5, .02), (0, FY - .4, .9), mat('velvet', (.25, .03, .05), rough=.9, sheen=.8), 0))
    hot('case', *case)
    walnut = mat('walnutbase', (.16, .08, .04), rough=.35, coat=.6, tex=T['wood'], scale=2, amt=.4)
    hot('raven', *AP.raven_mount(-.75, FY - .4, 1.58, -.7, walnut, QUICK))
    point((-.55, FY - 1.0, 2.0), 4, (1, .85, .65), .02)
    lb = mat('fleece', (.82, .78, .7), rough=1, sheen=1)
    # the two-headed lamb (21 Dec 2026, Marie: it didn't look like one): a newborn lamb on four thin legs on a turned base, turned three-
    # quarters toward you so both heads show, one neck forking into two heads splayed left and right, each with a long face, ears out
    # sideways, dark eyes and a pink muzzle, under a tall glass dome. P(fwd, side, up): fwd is toward the viewer, side is across the view
    lx, ly, lz, S = .7, FY - .4, 1.61, 1.25; face = mat('lface', (.86, .82, .74), rough=.8, sheen=.6); dk = mat('lhoof', (.12, .1, .09), rough=.5)
    ca, sa = math.cos(.5), math.sin(.5)
    def P(f, sd, u): x, y = sd * S, -f * S; return (lx + x * ca - y * sa, ly + x * sa + y * ca, lz + u * S)
    lm = [lathe([(.19, 0), (.18, .03)], (lx, ly, 1.58), beam)]
    body = sph(.085 * S, P(0, 0, .17), lb, (.85, .8, 1.5)); body.rotation_euler = (math.pi / 2, 0, .5); lm.append(body)
    for f in (-1, 1):
        for sd in (-1, 1):
            lm.append(cyl(.011 * S, .14 * S, P(f * .08, sd * .035, .07), face)); lm.append(cyl(.012 * S, .015 * S, P(f * .08, sd * .035, .006), dk))
    lm.append(sph(.042 * S, P(.11, 0, .22), lb, (1.1, 1, 1.1)))
    for sd in (-1, 1):
        lm.append(sph(.034 * S, P(.15, sd * .045, .27), lb))
        lm.append(sph(.024 * S, P(.19, sd * .062, .25), face, (1.2, 1.2, 1.25)))
        lm.append(sph(.01 * S, P(.225, sd * .07, .236), mat('lnose', (.75, .5, .5), rough=.6)))
        for e in (-1, 1):
            lm.append(sph(.006 * S, P(.2, sd * .062 + e * .017, .262), mat('leye', (.02, .02, .02), rough=.1, coat=1)))
            lm.append(sph(.014 * S, P(.15, sd * .045 + e * .038, .285), face, (1.5, .5, .3)))
    lm.append(sph(.014 * S, P(-.13, 0, .19), lb))
    lm.append(sph(.2, (lx, ly, lz + .17), glass, (1, 1, 1.45)))
    point((lx - .1, ly - .6, lz + .5), 6, (1, .85, .65), .02)      # a little light on it, so it reads in the gloom
    hot('lamb', *lm)
    # ---------------------------------------------------------------- right: trunks, hatboxes, jewellery, the dress form
    tr = []
    slat = mat('trunkslat', (.3, .19, .1), rough=.6, tex=T['woodv'], scale=2, amt=.5)
    leather = mat('trunkleather', (.14, .07, .035), rough=.5, coat=.2)
    for k, (y, L, c) in enumerate(((1.42, .9, (.2, .16, .1)), (.38, .95, (.09, .1, .12)))):
        canvas = mat('trunkcanvas%d' % k, c, rough=.85, tex=T['nap'], scale=3, amt=.35, bump=.3)
        tr += AP.trunk(RX - .38, y, 0, L, .55, .42, canvas, slat, brass, leather)
        tr.append(plane_img(label_png(['LIVERPOOL', 'CALCUTTA'][k], 'via Boston', bg=(210, 195, 160)), .16, .12, (RX - .38 - .284, y + .2, .26), (math.pi / 2, 0, -math.pi / 2)))
    # a stack of hatboxes on the floor in front of them, papered, the top one smallest
    cord = mat('hatcord', (.2, .14, .08), rough=.9)
    papers = [AP.paper_mat('hbpaper0', (150, 120, 96), (118, 76, 70), 'stripe', 1), AP.paper_mat('hbpaper1', (120, 128, 112), (70, 82, 64), 'sprig', 2),
              AP.paper_mat('hbpaper2', (170, 150, 120), (110, 90, 70), 'stripe', 3)]
    lids = [AP.paper_mat('hblid0', (100, 70, 60), (80, 50, 44), 'stripe', 4), AP.paper_mat('hblid1', (80, 90, 74), (60, 70, 56), 'stripe', 5), AP.paper_mat('hblid2', (120, 100, 80), (96, 76, 60), 'stripe', 6)]
    zz = 0.
    for k, (r, h) in enumerate(((.24, .2), (.2, .18), (.16, .15))):
        tr += AP.hatbox(RX - .95, .95 + .01 * k, zz, r, h, papers[k], lids[k], cord); zz += h + .008
    hot('trunks', *tr)
    jt = [box((.45, .3, .04), (RX - .35, -.5, .9), mat('jettray', (.08, .04, .03), rough=.4), .01), box((.43, .28, .01), (RX - .35, -.5, .92), mat('tray', (.3, .02, .05), rough=.9, sheen=.8), 0),
          AP.pleated_lathe([(0, .885), (.27, .88), (.29, .84), (.3, .6), (.33, .2), (.36, .0)], (RX - .35, -.5, 0), dust, folds=7, amp=.025, name='dustsheet1', seed=11)]
    for k in range(14): jt.append(sph(.012, (RX - .5 + .022 * k, -.5 + .06 * math.sin(k), .935), mat('jet', (.01, .01, .01), metal=.2, rough=.05, coat=1)))
    jt.append(cyl(.035, .01, (RX - .25, -.45, .93), mat('brooch', (.3, .2, .1), metal=.7, rough=.3)))
    hot('jewel', *jt)
    # half-mourning (20 Dec, Marie: plum with black trim, so it shows in the dark of the attic): a plum silk dress, black bands
    # at the hem and cuffs of the skirt, a black sash at the waist, a black collar, a column of jet buttons down the bodice
    plum = mat('plum', (.26, .055, .17), rough=.45, sheen=.6, tex=T['nap'], scale=4, amt=.2)
    DX, DY = RX - .55, -1.6
    trim_ = [lathe([(.465, .06), (.485, .06), (.475, .2), (.455, .2)], (DX, DY, 0), black, segs=56),
             lathe([(.375, .55), (.395, .55), (.38, .63), (.36, .63)], (DX, DY, 0), black, segs=56),
             lathe([(.205, 1.0), (.225, 1.0), (.18, 1.1), (.13, 1.2), (.115, 1.2), (.16, 1.1)], (DX, DY, 0), black, segs=56),
             lathe([(.085, 1.63), (.105, 1.62), (.1, 1.74), (.08, 1.75)], (DX, DY, 0), black, segs=40)]
    for k in range(7): trim_.append(sph(.011, (DX - .02, DY - (.15 - .005 * k) + .0, 1.24 + .055 * k), mat('jetbtn', (.01, .01, .01), metal=.2, rough=.05, coat=1)))
    df = [AP.pleated_lathe([(.0, 1.75), (.08, 1.74), (.09, 1.65), (.16, 1.55), (.14, 1.35), (.12, 1.2), (.2, 1.0), (.36, .6), (.46, .2), (.48, .05), (0, .04)], (RX - .55, -1.6, 0), plum, folds=16, amp=.022, name='mourning', seed=3),
          cyl(.012, .25, (RX - .55, -1.6, 1.85), beam), sph(.05, (RX - .55, -1.6, 1.98), beam),
          lathe([(.0, 1.58), (.15, 1.5), (.13, 1.36), (.0, 1.34)], (RX - .52, -1.62, 0), mat('veil', (.02, .02, .02), rough=1, alpha=.5), segs=40)]
    df += trim_
    hot('dressform', *df)
    # ---------------------------------------------------------------- left: Mr. Bones, Celandine's dress, the rocking horse
    figiron = mat('figiron', (.04, .038, .036), metal=.7, rough=.45, tex=T['scratch'], scale=3, amt=.2)
    hot('bones', *AP.bones_figure(LX + .5, 1.55, math.pi / 2, figiron, QUICK))
    silk = mat('silk', (.13, .035, .15), rough=.4, sheen=.9, tex=T['damask'], scale=1.2, amt=.35)
    # Celandine's dress, on a dressmaker's form with a carved head: an enormous aubergine silk skirt gathered into deep folds, a
    # draped bustle, a fitted bodice; and the hat, a wide brim turned up at one side, heaped with curled ostrich plumes
    form = mat('form', (.66, .6, .5), rough=.55, coat=.3)
    lady = [AP.pleated_lathe([(0, 1.5), (.13, 1.45), (.15, 1.3), (.12, 1.1), (.2, .95), (.34, .6), (.46, .2), (.5, .02), (0, .02)], (LX + .7, .3, 0), silk, folds=22, amp=.028, name='celdress', seed=7),
            AP.pleated_lathe([(0, .98), (.2, .96), (.3, .85), (.32, .7), (.28, .56), (0, .52)], (LX + .5, .3, 0), silk, folds=9, amp=.03, name='bustle', seed=8),
            sph(.085, (LX + .7, .3, 1.62), form, (.9, 1, 1.15)), cyl(.035, .1, (LX + .7, .3, 1.52), form)]
    hatm = mat('hat', (.05, .03, .06), rough=.6, sheen=.7, tex=T['nap'], scale=4, amt=.3)
    brim = lathe([(.0, 0), (.44, 0), (.47, .03), (.45, .045), (0, .02)], (LX + .7, .3, 1.7), hatm, segs=64); brim.rotation_euler = (.18, -.1, 0); lady.append(brim)
    lady.append(lathe([(.16, 0), (.16, .1), (.14, .14), (0, .15)], (LX + .7, .3, 1.72), hatm, segs=48))
    lady.append(lathe([(.165, 0), (.165, .035), (.162, .035)], (LX + .7, .3, 1.725), mat('hatband', (.35, .08, .12), rough=.5, sheen=.6), segs=48))
    pl = [mat('plumeivory', (.86, .82, .74), rough=1, sheen=1), mat('plumeplum', (.22, .08, .2), rough=1, sheen=1)]
    for k, (dx, dy, ang) in enumerate(((.05, -.08, -2.2), (-.02, .06, 2.3), (.08, .05, 1.2), (-.06, -.05, -1.3), (.0, .0, -.3))):
        lady.append(AP.plume((LX + .7 + dx, .3 + dy, 1.83), (math.cos(ang), math.sin(ang), .9), .34 - .03 * (k % 2), pl[k % 2], curl=.9, seed=k, quick=QUICK))
    hot('lady', *lady)
    hot('horse', *AP.rocking_horse(LX + .75, -1.35, .35, QUICK))
    # rockers clipped below the floor: hide the lower part with the floor itself (the torus centre is high enough that only the arc bottom shows)
    # ---------------------------------------------------------------- behind: the hatch down, the phonograph, the boxes
    hd = [box((.9, .85, 1.6), (0, -2.02, -.85), mat('shaft', (.04, .03, .02), rough=.9), 0)]
    for sx in (-.3, .3): hd.append(box((.05, .05, 1.6), (sx, -2.2, .1), beam, .005, rot=(.35, 0, 0)))
    for k in range(5): hd.append(box((.6, .04, .04), (0, -2.2 + .1 * k - .2, -.4 + .33 * k), beam, .004, rot=(.35, 0, 0)))
    hd.append(box((.95, .06, .8), (0, -1.55, .42), boards, .01, rot=(-.15, 0, 0)))            # the lid, propped
    hot('hatchdown', *hd)
    point((0, -2.0, -.6), 12, (1, .7, .4), .1)
    ph = [box((.42, .42, .22), (-1.5, BY + .45, .82), mat('phcase', (.25, .1, .05), rough=.3, coat=.7), .015), AP.pleated_lathe([(0, .71), (.3, .7), (.33, .65), (.34, .4), (.38, .0)], (-1.5, BY + .45, 0), dust, folds=8, amp=.025, name='dustsheet2', seed=12),
          cyl(.15, .015, (-1.5, BY + .45, .94), mat('record', (.01, .01, .01), rough=.15, coat=1)),
          lathe([(.02, 0), (.03, .2), (.07, .4), (.16, .58), (.3, .7)], (-1.55, BY + .55, .95), horn_brass(), rot=(-.9, .3, 0))]
    for k in range(10): ph.append(box((.3, .01, .3), (-.9 + .02 * k, BY + .4, .17), mat('sleeve%d' % (k % 3), [(.6, .5, .35), (.4, .2, .1), (.2, .25, .3)][k % 3], rough=.8), 0, rot=(0, .05 * (k - 5), 0)))
    ph.append(box((.36, .34, .34), (-.78, BY + .4, .17), mat('crate', (.35, .24, .14), rough=.8, tex=T['planks'], scale=1, amt=.4), .01))
    hot('phono', *ph)
    bx = []
    for k, (lab, x, z) in enumerate((('GUEST ROOM', 1.3, .2), ('TEA SET', 1.75, .2), ('A.N. – COATS', 1.5, .6))):
        bx.append(box((.45, .4, .4), (x, BY + .4, z), mat('cardboard%d' % k, (.55, .42, .28), rough=.9, tex=T['nap'], scale=2, amt=.3), .01))
        bx.append(plane_img(label_png(lab, bg=(225, 215, 190), w=300, h=160), .3, .16, (x, BY + .61, z + .05), (math.pi / 2, 0, 0)))
    hot('boxes', *bx)
    # ---------------------------------------------------------------- overhead: the roof hatch
    rh = [box((.7, .7, .04), (.9, .4, 2.55), mat('hatchup', (.12, .08, .05), rough=.7), .01, rot=(0, -ang, 0))]
    # the ladder up (23 Dec: its rungs ran the wrong way to its rails): two rails side by side across y, leaning up to the hatch,
    # and the rungs between them, set along the rails' own slope
    lean = -.35; dx, dz = math.sin(lean), math.cos(lean)
    for sy in (-.2, .2): rh.append(box((.05, .04, 1.2), (.75, .4 + sy, 1.95), beam, .004, rot=(0, lean, 0)))
    for t in (-.42, -.16, .1, .36): rh.append(box((.035, .42, .035), (.75 + dx * t * 1.2, .4, 1.95 + dz * t * 1.2), beam, .004))
    hot('roofhatch', *rh)
    # light: one bare bulb on a cord, and the moon at the window
    hot('bulb', cyl(.004, .6, (-.3, 0, Hh - .35), mat('cord', (.05, .05, .05))), sph(.05, (-.3, 0, Hh - .68), mat('bulb', (1, .85, .6), emit=((1, .75, .45), 12)), (1, 1, 1.3)))
    point((-.3, 0, Hh - .72), 110, (1, .72, .42), .05); lamp_at('bulb', (-.3, 0, Hh - .68), 1)
    area((0, 0, Hh - .3), 30, 3, (.8, .75, .7))
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
