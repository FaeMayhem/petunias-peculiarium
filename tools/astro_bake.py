"""Great-Aunt Celandine's astrology room in the realistic style (30 Dec 2026, segment 5 of the rebuild), from its picture room's script (tools/room3d_astro.py) through roombake.adopt().

4.4 m square (14 ft 5), 3.3 m high (10 ft 10), in the tower, up a stair from the séance parlor's blue door. In the house +y is NORTH here: her tall window, with the telescope at it.
+x is EAST: the window Marie asked for on 27 December, "where things rise", the only one in the house that gets the morning sun (heading 90; step 17 of the recipe, after the bakes).
The door back down is behind you, in the south wall. Closed to visitors until Marie chooses a day.

Light, one bake each: `gas` (an opal globe in a slanting brass ring, like Saturn, under the ceiling; new, because the pictures were lit by a soft light that wasn't there), `sconce`
(the two gas brackets by the door), `candle` (the one on her desk, which lights itself), `sky` (both windows). Three and the sky, so the sun's bounce has the fourth place.

Made again, because the pictures had stand-ins (tools/props_medium.py): the telescope, the desk and what is on it, the star charts (real skies, but for the third), her chair and shawl,
the armillary sphere, the plan chest, the horoscope wheel (its picture was cut in half), the meteorites, the brass circle in the floor. The ceiling was a scatter of dots; it is now
the twelve signs, star for star, in a ring over the ring in the floor.

    python3 tools/astro_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d_astro as M
import props_medium as PM
import props_glass as GL
import props_furniture as PF
from PIL import ImageDraw

W, D, Hh = 4.4, 4.4, 3.3
SOURCES = ('gas', 'sconce', 'candle', 'sky')
WIN = (1.15, 1.0, .95, 1.7)                                              # the east window, in the right-hand wall: middle, width, sill, height
NORTH = (0., 1.3, .85, 1.9)                                              # the north window, in the far wall
DX, DY = W / 2 - .42, -.45                                               # her desk
STANDS = {'door': ((.1, -1.6, 1.5), (-.05, 2.2, 1.35), 64),             # just inside the door, facing the north window (the first stand)
          'desk': ((.35, -.55, 1.5), (2.2, -.35, 1.15), 62),             # behind her chair, looking at the desk and the charts
          'wheel': ((.35, .1, 1.5), (-2.2, .15, 1.2), 64),               # looking at the wheel, the plan chest and the sphere
          'window': ((-.75, 1.0, 1.5), (2.2, .75, 1.35), 62),            # by the north window, looking at the telescope and the east window
          'back': ((-.35, 1.35, 1.5), (.2, -2.2, 1.35), 66)}             # from the north window, looking back at the door
TAPS = {'door': [-.62, .62, -D / 2 - .1, -D / 2 + .15, 0, 2.5], 'window': [-.65, .65, D / 2 - .06, D / 2 + .05, .85, 2.75], 'window_e': [W / 2 - .06, W / 2 + .05, .65, 1.65, .95, 2.65],
        'curtain0': [-1.15, -.72, D / 2 - .26, D / 2 - .02, .05, 3.0], 'curtain1': [.72, 1.15, D / 2 - .26, D / 2 - .02, .05, 3.0], 'curtain2': [W / 2 - .26, W / 2 - .02, .25, .58, .05, 2.9], 'curtain3': [W / 2 - .26, W / 2 - .02, 1.72, 2.05, .05, 2.9],
        'globe': [-.3, .3, -.3, .3, 2.2, 3.2], 'zodfloor': [-.27, .27, -.27, .27, -.02, .05], 'ceiling': [-1.95, 1.95, -1.95, 1.95, Hh - .05, Hh + .02]}
SOLID = {'round': [[.85, 1.1, .5], [-1.5, -.6, .36], [DX - .72, DY, .31]],                                             # the telescope, the armillary sphere, her chair
         'box': [[DX - .4, W / 2, DY - .7, DY + .7], [-2.2, -1.42, .1, 1.4]]}                                           # the desk, the plan chest
FINER = (('pic', 2.2), ('label', 2.5), ('chart', 2.6), ('wheelpic', 2.4), ('zodiacsky', 1.6), ('page', 3.), ('astrolabe', 3.), ('zodband', 2.), ('sunfloor', 2.), ('sign', 2.4), ('earthglobe', 2.), ('drawerlabel', 2.))
setup('astro', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'Celandine’s astrology room', 'heading': 90, 'winwall': 'right', 'thrift': True})


def first(o): return o.data.materials[0].name if getattr(o.data, 'materials', None) and o.data.materials[0] else ''

def turned(fn, a=-math.pi / 2):
    """make something for the left-hand wall, then turn it about the room's middle to the far wall (the room is square)"""
    before = set(bpy.data.objects); r = fn(); bpy.context.view_layer.update(); T = Matrix.Rotation(a, 4, 'Z')
    for o in [o for o in bpy.data.objects if o not in before]: o.matrix_world = T @ o.matrix_world
    return r

def engraved(name, draw, r, loc, rough=.34):
    """a disc of brass with something cut into it, let into the floor"""
    im = Image.new('RGB', (420, 420), (196, 146, 66)); draw(ImageDraw.Draw(im)); o = PM.disc_img(PM.put(PM.old(im, 9, False), name), r, loc, (0, 0, 0), name, rough, 48); b = o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = .55; return o

def rolled(loc, ang, L, r, m, tape=None):
    """a chart rolled up and tied"""
    o = [GL.turn([(r * .55, 0, 1), (r, 0, 1), (r, L, 1), (r * .55, L, 1), (r * .5, L * .97, 1), (r * .5, L * .03, 1), (r * .55, 0, 1)], (0, 0, 0), m, 22, 1, 'roll')] + ([GL.turn([(r + .0012, L * .48, 1), (r + .0018, L * .5), (r + .0012, L * .52, 1)], (0, 0, 0), tape, 22, 1, 'tape')] if tape else [])
    a = Vector((loc[0], loc[1], loc[2] + r)); b = a + Vector((math.cos(ang), math.sin(ang), 0)); return [PM.aim_z(q, a, b) for q in o]

def build():
    keep = {}
    M.window = lambda LX, axis, wt, ww, wh, sill, trim_, curt=None, name=None: keep.update(curt=curt, trim=trim_)
    G = {'back': [(-.6, .6, 2.27)], 'front': [(NORTH[0] - NORTH[1] / 2, NORTH[0] + NORTH[1] / 2, NORTH[2] + NORTH[3])], 'right': [(WIN[0] - WIN[1] / 2, WIN[0] + WIN[1] / 2, WIN[2] + WIN[3])]}
    look = {'wood': {'col': (.11, .055, .035), 'amt': .45}, 'wall': {'col': (.045, .066, .16)}, 'floor': {'col': (.15, .085, .045)}, 'curtain': {'col': (.13, .028, .05), 'rough': .85, 'sheen': .5}, 'star': {'emit': None}, 'cline': {'emit': None}}
    shell, brass = adopt(M, G, dado=.9, rail=2.5, look=look, place=lambda loc, e: None, rose=False)
    B = bpy.data.materials; wall, wood, gilt = (B[k] for k in ('wall', 'wood', 'gilt')); wains = wood; RX, LX, FY, BY = W / 2, -W / 2, D / 2, -D / 2; T = gen_textures(); wax = mat('wax2', (.85, .8, .7), rough=.5); names = {o.name for o in shell}
    drop(M, keys=('telescope', 'desk', 'chart0', 'chart1', 'chart2', 'chair', 'armillary', 'chest', 'wheel', 'meteorites'))
    drop(M, lambda o, lo, hi: o.name not in names and (first(o) in ('star', 'cline', 'uph', 'shawl') or (hi[2] < .03 and first(o) in ('brass', 'gilt')) or (lo[0] > .75 and hi[0] < 1.65 and lo[1] > .1 and hi[1] < 1. and hi[2] < 1.35)))
    # ---- the two windows
    shell += under_window(RX, WIN, wall, wains, wood, .9); M.hot('sash', *open_window(M, RX, WIN, wood, brass, keep['curt'], cw=.3, floor=.03, energy=190))
    turned(lambda: shell.extend(under_window(LX, NORTH, wall, wains, wood, .9))); turned(lambda: M.hot('sash', *open_window(M, LX, NORTH, wood, brass, keep['curt'], cw=.4, floor=.03, energy=260)))
    # ---- overhead: the signs; underfoot: the same twelve in brass
    q = W / 2 - .17; me = bpy.data.meshes.new('zodiacsky'); me.from_pydata([(-q, -q, Hh - .006), (-q, q, Hh - .006), (q, q, Hh - .006), (q, -q, Hh - .006)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate(((1, 0), (1, 1), (0, 1), (0, 0))): uv.data[i].uv = c                    # read from below, so the picture is laid on the other way round
    so = bpy.data.objects.new('zodiacsky', me); bpy.context.collection.objects.link(so); me.materials.append(imgmat('zodiacsky', PM.zodiac_ceiling(2 * q), rough=.8))
    for r in (1.05, 1.3): GL.turn([(r + .011, .0005, 1), (r + .009, .0032, 1), (r - .009, .0032, 1), (r - .011, .0005, 1)], (0, 0, 0), brass, 120, 1, 'ring')
    for k in range(12):
        a = k * math.pi / 6; box((.228, .014, .0026), (1.175 * math.cos(a), 1.175 * math.sin(a), .0016), brass, 0, rot=(0, 0, a)); b = a + math.pi / 12
        engraved('sign%d' % k, lambda d, k=k: (d.ellipse((10, 10, 409, 409), outline=(70, 42, 18), width=8), d.text((210, 214), PM.SIGNS[k], font=PM.SYM(250), fill=(60, 34, 14), anchor='mm')), .083, (1.175 * math.cos(b), 1.175 * math.sin(b), .003)).rotation_euler = (0, 0, b - math.pi / 2)
    def sun(d):
        for k in range(32): a = k * math.pi / 16; r1 = 205 if k % 2 == 0 else 160; d.polygon([(210 + 100 * math.cos(a - .09), 210 + 100 * math.sin(a - .09)), (210 + r1 * math.cos(a), 210 + r1 * math.sin(a)), (210 + 100 * math.cos(a + .09), 210 + 100 * math.sin(a + .09))], fill=(88, 48, 16))
        d.ellipse((112, 112, 308, 308), fill=(212, 160, 76), outline=(70, 42, 18), width=6); [d.ellipse((210 + s * 36 - 15, 176, 210 + s * 36 + 15, 194), fill=(70, 42, 18)) for s in (-1, 1)]; d.line((210, 188, 200, 232, 214, 234), fill=(70, 42, 18), width=6); d.arc((172, 216, 248, 268), 20, 160, fill=(70, 42, 18), width=7)
    engraved('sunfloor', sun, .27, (0, 0, .003))
    # ---- the telescope at the north window
    M.hot('telescope', *PM.telescope((.85, 1.1, 1.2), (-.6, .71, .4), wood, brass))
    # ---- her desk: two pedestals of drawers, a leather top; the ephemeris, the astrolabe, the quill, the candle nobody lights; the charts over it
    red = mat('deskleather', (.05, .012, .016), rough=.55, tex=T['nap'], scale=6, amt=.3); dk = [box((.76, 1.36, .036), (DX, DY, .762), wood, .008), box((.6, 1.18, .004), (DX - .015, DY, .7815), red, .001)]
    for s in (-1, 1): dk += PF.panel_case((.4, .62, .744), (DX + .02, DY + s * .45, 0), -math.pi / 2, wood, cols=1, rows=4, kind='drawers', pull_m=brass, cornice=.03, plinth=.07)
    dk += [box((.03, .5, .09), (DX - .27, DY, .7), wood, .004), box((.02, .5, .5), (DX + .3, DY, .49), wood, 0)]
    dk += PM.open_book((DX - .06, DY + .02, .7836), -math.pi / 2, PM.ephemeris_pages()) + PM.astrolabe((DX + .1, DY - .46, .7836), .9, brass) + PM.quill((DX + .12, DY + .27, .7836), .9)
    c, f = PM.candlestick((DX + .14, DY + .5, .7836), brass, wax, glow('glow_candle_flame', (1, .7, .3), (1, .6, .2), 3.), h=.17, c=.13); dk += c; light('L_candle0', f, 14, (1, .62, .3), .018); M.hot('desk', *dk)
    for k, (cy, cz, a) in enumerate(((-1.58, 1.74, .012), (-.98, 1.83, -.018), (-.38, 1.72, .01))):
        p = PM.sky_chart(*(('winter', 6, 'The Winter Sky'), ('summer', 18, 'The Summer Sky'), ('none', 0, ''))[k]); M.hot('chart%d' % k, plane_img(p, .52, .416, (RX - .008, cy, cz), (math.pi / 2 , a, -math.pi / 2), name='chart%d' % k, rough=.92), *[PM.ico(.0075, (RX - .012, cy + qy, cz + qz), brass, 1) for qy in (-.235, .235) for qz in (-.183, .183)])
    plum = mat('shawlwool', (.13, .085, .19), rough=.95, sheen=.4, tex=T['nap'], scale=7, amt=.45); chm = mat('uph2', (.09, .022, .05), rough=.85, sheen=.5, tex=T['nap'], scale=3, amt=.3); ca = -math.pi / 2 - .16; M.hot('chair', *PM.balloon_chair((DX - .72, DY, 0), ca, wood, chm, gilt), *PM.shawl((DX - .72, DY, 0), ca, plum, plum, w=.52, top=1.05, depth=.08))
    # ---- the left-hand wall: the sphere, the plan chest, the wheel, the stones
    M.hot('armillary', *PM.armillary((LX + .7, -.6, 1.24), wood, brass)); py = .75; paper = mat('rollpaper', (.62, .54, .38), rough=.9); lab = mat('drawerlabel', (.66, .58, .42), rough=.8); blk = mat('tape', (.15, .02, .03), rough=.6)
    M.hot('chest', *PF.panel_case((1.24, .72, .9), (LX + .372, py, 0), math.pi / 2, wood, cols=1, rows=5, kind='drawers', pull_m=brass, cornice=.05, plinth=.09, label_m=lab), *rolled((LX + .22, py - .5, .9), 1.62, .78, .034, paper, blk), *rolled((LX + .31, py - .46, .9), 1.5, .7, .03, paper, blk), *rolled((LX + .262, py - .4, .962), 1.57, .66, .028, paper))
    d0, d1 = (LX + .5, py + .3, .905), (LX + .6, py + .42, .905); M.hot('chest', PM.rod((LX + .42, py + .4, .904), d0, .003, brass, 8, .0007), PM.rod((LX + .47, py + .47, .904), (LX + .5, py + .3, .904), .003, brass, 8, .0007), PM.ico(.0065, d0, brass, 1), box((.2, .27, .03), (LX + .36, py + .5, .915), mat('chartbook', (.03, .05, .1), rough=.5, coat=.2), .004, rot=(0, 0, .12)))
    M.hot('wheel', GL.turn([(0, .0, 1), (.425, 0, 1), (.448, .006), (.452, .02), (.44, .034), (.424, .03), (.418, .022, 1), (0, .022, 1)], (LX, py, 1.8), gilt, 80, 2, 'wheelframe'), PM.disc_img(PM.wheel_png(), .419, (LX + .0225, py, 1.8), (math.pi / 2, 0, math.pi / 2), 'wheelpic', .75)); M.HOT['wheel'][-2].rotation_euler = (0, math.pi / 2, 0)
    M.hot('meteorites', box((.23, 1.04, .026), (LX + .117, -1.5, 1.35), wood, .005), box((.02, 1.0, .06), (LX + .01, -1.5, 1.31), wood, .003), *[PM.CH.tube(PM.CH.smooth([(LX + .015, -1.5 + s * .38, 1.17), (LX + .05, -1.5 + s * .38, 1.21), (LX + .09, -1.5 + s * .38, 1.29), (LX + .19, -1.5 + s * .38, 1.335)], 4), [.011, .015, .014, .01], wood, 8, 'bracket') for s in (-1, 1)], *PM.meteorites(LX + .125, -1.96, -1.04, 1.363))
    # ---- the plate over the door, on its frame; the globe in its ring
    drop(M, lambda o, lo, hi: hi[2] - lo[2] < .12 and lo[2] > 2.25 and hi[2] < 2.45 and hi[1] < BY + .12 and hi[0] - lo[0] < .52 and first(o) in ('brass', 'txt')); door_plate('PARLOR', 'back', 0, z=2.38, w=.4)
    globe = glow('glow_gas_globe', (.95, .93, .86), (1, .8, .54), 2.4); gz = 2.42
    cyl(.011, Hh - gz - .16, (0, 0, (Hh + gz + .16) / 2), brass, verts=14, bevel=0); GL.turn([(.012, 0, 1), (.05, .004), (.07, .02), (.045, .05), (.016, .062), (.012, .09, 1)], (0, 0, gz + .115), brass, 28, 3, 'gallery'); GL.turn([(.011, 0, 1), (.03, .012), (.065, .036), (.075, .05, 1), (0, .05, 1)], (0, 0, Hh - .056), brass, 32, 2, 'rose')
    g = sph(.135, (0, 0, gz), globe); g.visible_shadow = False; light('L_gas0', (0, 0, gz), 165, (1, .8, .56), .125)
    for a, b, t in ((.2, .222, .004), (.23, .275, .004)): r = GL.turn([(a, -t, 1), (b, -t, 1), (b, t, 1), (a, t, 1), (a, -t, 1)], (0, 0, 0), brass, 80, 1, 'saturn'); r.location = (0, 0, gz); r.rotation_euler = (.42, .16, 0)
    for s in (-1, 1): PM.rod((s * .133, 0, gz - s * .02), (s * .234, 0, gz - s * .037), .004, brass, 8)
    import astro_brass; astro_brass.soften()      # the floor's brass is dull and trodden, or it reads as black spots
    boxes_from_hot(M, skip=('door', 'window', 'sash', 'window_e')); bpy.context.scene['info'] = json.dumps({'winwall': 'right', 'front': list(NORTH)}); finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
