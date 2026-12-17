"""The map room, rebuilt in 3D (16 Dec 2026). Navy paper, the painted star ceiling kept from the old room.

Ahead: the great chart of New England (the room's own chart, from the earlier art: tools/room3d-art/map-chart.png) in a frame.
Right: the souvenir shelves, the globe on its stand. Behind: the door to the hall, the plan chest of story maps, the tide tables.
Left: framed sea charts, two gas lamps, the barrel of rolled charts, the sea chest with a ship in a bottle, the brass telescope.

Run:  python3 tools/room3d_map.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py map
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa

ROOM = 'map'
W, D, Hh = 5.0, 5.0, 3.4
EYE = (0, 0, 1.55)
ART = os.path.join(HERE, 'room3d-art')

def compass_png():
    from PIL import Image, ImageDraw, ImageFont
    W_, H_ = 1160, 1000; im = Image.new('RGB', (W_, H_), (24, 34, 62)); d = ImageDraw.Draw(im); cx, cy = W_ / 2, H_ / 2
    gold, cream, red = (186, 140, 62), (226, 212, 178), (128, 30, 34)
    d.rectangle((14, 14, W_ - 14, H_ - 14), outline=gold, width=10); d.rectangle((40, 40, W_ - 40, H_ - 40), outline=cream, width=3)
    for r, c, w in ((420, gold, 8), (400, cream, 3), (300, gold, 3)): d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=w)
    for k in range(32):
        a = k * math.pi / 16; r0, r1 = (400, 372) if k % 2 else (400, 350)
        d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a)), fill=cream, width=3)
    for k in range(16):                                        # the points: long for the cardinals, shorter between
        a = k * math.pi / 8; L = 380 if k % 4 == 0 else (270 if k % 2 == 0 else 190); w = 34 if k % 4 == 0 else 24
        tip = (cx + L * math.sin(a), cy - L * math.cos(a)); l = (cx + w * math.sin(a - math.pi / 2), cy - w * math.cos(a - math.pi / 2)); r = (cx + w * math.sin(a + math.pi / 2), cy - w * math.cos(a + math.pi / 2))
        d.polygon([tip, l, (cx, cy)], fill=red if k == 0 else (gold if k % 4 == 0 else cream)); d.polygon([tip, r, (cx, cy)], fill=(90, 20, 24) if k == 0 else ((140, 100, 40) if k % 4 == 0 else (180, 168, 140)))
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 64)
    for t, a in (('N', 0), ('E', 90), ('S', 180), ('W', 270)):
        x, y = cx + 455 * math.sin(math.radians(a)), cy - 455 * math.cos(math.radians(a)); d.text((x - 22, y - 36), t, font=f, fill=gold)
    p = os.path.join(TEX, 'compass.png'); im.save(p); return p

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.05, .08, .2), rough=.8, tex=T['damask'], scale=.75, amt=.4, sheen=.3, bump=.1)
    wood = mat('wood', (.22, .12, .06), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    trim = mat('trim', (.15, .08, .04), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.22, .12, .06), rough=.3, tex=T['planks'], scale=.32, amt=.55, coat=.6, bump=.15)
    stars = imgmat('stars', os.path.join(ART, 'map-ceiling.png'), rough=.8, emit=.15)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    globe_m = mat('globeglow', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4))
    room_shell(W, D, Hh, wall, wood, floor, mat('c0', (.1, .1, .2), rough=.9), trim, dado=1.0, rail=2.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, Hh - .01)); cp = bpy.context.active_object; cp.scale = (W - .4, D - .4, 1); cp.rotation_euler = (math.pi, 0, 0); cp.data.materials.append(stars)
    box((W - .3, .15, .15), (0, D / 2 - .45, Hh - .08), gilt, .02); box((W - .3, .15, .15), (0, -D / 2 + .45, Hh - .08), gilt, .02)
    box((.15, D - .3, .15), (W / 2 - .45, 0, Hh - .08), gilt, .02); box((.15, D - .3, .15), (-W / 2 + .45, 0, Hh - .08), gilt, .02)
    box((3.0, 2.6, .014), (0, 0, .007), mat('rug', (.35, .25, .12), rough=.95, sheen=.5, tex=T['nap'], scale=1.2, amt=.3), 0)
    rg = plane_img(compass_png(), 2.9, 2.5, (0, 0, .0145), (0, 0, 0), rough=.95)                  # a compass-rose rug, north toward the chart
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2
    frame_pic(os.path.join(ART, 'map-chart.png'), 3.4, 2.2, (0, FY - .06, 1.85), (math.pi / 2, 0, 0), gilt, name='chart', border=.1)
    sh = []
    for z in (2.35, 2.0): sh.append(box((.25, 1.8, .03), (RX - .13, -.7, z), wood, .006))
    rnd = random.Random(3)
    for k in range(10):
        z = 2.365 if k < 5 else 2.015; y = -1.45 + (k % 5) * .35
        sh.append([sph(.05, (RX - .13, y, z + .05), mat('shell%d' % k, (.9, .8, .7), rough=.3, coat=.6), (1, 1.4, .8)), cyl(.04, .14, (RX - .13, y, z + .07), mat('bott%d' % k, (.3, .6, .4), rough=.05, transmission=.8)),
                   box((.1, .1, .1), (RX - .13, y, z + .05), mat('box%d' % k, (.3, .1, .1), rough=.5), .02)][k % 3])
    hot('shelves', *sh)
    gb = [lathe([(.25, 0), (.05, .06), (.04, .8), (.08, .85)], (RX - .7, 1.4, 0), wood), sph(.3, (RX - .7, 1.4, 1.15), mat('globe', (.55, .65, .55), rough=.4, tex=T['marble'], scale=1.5, amt=.5))]
    bpy.ops.mesh.primitive_torus_add(major_radius=.33, minor_radius=.012, location=(RX - .7, 1.4, 1.15), rotation=(math.pi / 2, .4, 0)); r = bpy.context.active_object; r.data.materials.append(brass); gb.append(r)
    hot('globe', *gb)
    door(BY, 'x', 0, .95, 2.2, wood, trim, brass, 'door')
    pc = [box((1.0, .7, .9), (1.6, BY + .4, .45), wood, .015)]
    for k in range(7): pc.append(box((.92, .01, .1), (1.6, BY + .755, .1 + k * .12), wood, .004)); pc.append(box((.12, .02, .03), (1.6, BY + .765, .12 + k * .12), brass, .004))
    hot('plan', *pc)
    frame_pic(os.path.join(ART, 'map-tides.png'), .5, .7, (-1.5, BY + .06, 1.75), (math.pi / 2, 0, math.pi), gilt, name='tides', border=.05)
    frame_pic(os.path.join(ART, 'map-seacharts.png'), 3.4, 1.1, (LX + .06, 0, 2.05), (math.pi / 2, 0, math.pi / 2), gilt, name='charts', border=.07)
    for sy in (-1.2, 1.2): gas_sconce((LX + .02, sy, 1.35), (1, 0), brass, globe_m)
    br = [lathe([(.22, 0), (.26, .35), (.22, .7)], (LX + .35, -1.9, 0), mat('barrel', (.35, .22, .1), rough=.6, tex=T['woodv'], scale=2, amt=.5))]
    for k in range(8): br.append(cyl(.03, .8, (LX + .35 + .1 * math.cos(k), -1.9 + .1 * math.sin(k), .85), mat('roll%d' % k, (.85, .8, .65), rough=.85)))
    hot('barrel', *br)
    sc = [box((.5, 1.0, .5), (LX + .3, -.7, .25), mat('chest', (.25, .14, .07), rough=.5, coat=.3), .03)]
    for sy in (-.35, .35): sc.append(box((.52, .05, .52), (LX + .3, -.7 + sy, .25), brass, .006))
    hot('chest', *sc)
    sb = [cyl(.07, .35, (LX + .3, -.6, .6), mat('bottle', (.85, .95, .9), rough=.02, transmission=1), rot=(math.pi / 2, 0, 0)), box((.02, .18, .12), (LX + .3, -.6, .62), mat('sails', (.9, .88, .8), rough=.8), 0)]
    sb.append(box((.04, .2, .03), (LX + .3, -.6, .55), mat('hull', (.3, .15, .07), rough=.5), .01)); hot('ship', *sb)
    ts = [cyl(.03, .9, (LX + .8, 1.4, 1.35), brass, rot=(0, -.4, .3), r2=.045)]
    for k in range(3): a = k * 2.1; ts.append(cyl(.012, 1.2, (LX + .8 + .2 * math.cos(a), 1.4 + .2 * math.sin(a), .6), wood, rot=(.25 * math.sin(a), -.25 * math.cos(a), 0)))
    hot('telescope', *ts)
    area((0, 0, Hh - .3), 130, 3.8, (1, .84, .66))
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
