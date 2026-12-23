"""Penelope's room, rebuilt in 3D (16 Dec 2026). A 1920s reporter's room on the landing: cream paper, green panelling.

Ahead: her desk under the case wall (a corkboard of clippings and photographs joined with red string; the site pins the current
story over it), the typewriter, the candlestick telephone, the press camera, the green banker's lamp, a stack of papers.
Right: her first front page, framed; the brass daybed with its striped quilt and the cloche hat on the bedpost; a clear wall
lamp above it (Marie: the floating jar was unclear); the cathedral radio that plays her reports.
Behind: the door to the landing; her trench coat on the stand (cloth-simulated) with the fedora; a steamer trunk with travel
labels, and a suitcase on top (Marie, 16 Dec).
Left: the window onto the live sky with pearls on the sill; a bookcase of detective stories; the portable gramophone; a fern.

Run:  python3 tools/room3d_penelope.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py penelope
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import house_props2 as HP                  # 23 Dec 2026: the last primitive props remade (Marie: scan the house for anything that escaped)
QUICK = '--quick' in sys.argv
from PIL import Image, ImageDraw, ImageFont

ROOM = 'penelope'
W, D, Hh = 4.6, 5.0, 3.2
EYE = (0, -.2, 1.55)

def corkboard_png():
    rnd = random.Random(7); im = Image.new('RGB', (900, 560), (168, 124, 76)); d = ImageDraw.Draw(im)
    for _ in range(4000): x, y = rnd.randrange(900), rnd.randrange(560); g = rnd.randint(-30, 30); d.point((x, y), fill=(168 + g, 124 + g, 76 + g))
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 15); pins = []
    for k in range(9):
        x, y = 40 + (k % 3) * 290 + rnd.randint(-20, 20), 30 + (k // 3) * 175 + rnd.randint(-10, 10); w, h = rnd.randint(150, 210), rnd.randint(100, 130)
        photo = k in (1, 5, 7)
        d.rectangle((x, y, x + w, y + h), fill=(236, 230, 214) if not photo else (60, 58, 56), outline=(120, 110, 90))
        if photo: d.rectangle((x + 8, y + 8, x + w - 8, y + h - 8), fill=(110, 104, 96)); d.ellipse((x + w / 2 - 20, y + 20, x + w / 2 + 20, y + 60), fill=(150, 140, 128))
        else:
            d.text((x + 8, y + 6), ['FORTY DEAD', 'CLUB INQUIRY', 'NO ONE TO BLAME?', 'MOLASSES SUIT', 'MEDIUM EXPOSED', 'PONZI ARRESTED'][k % 6], font=F, fill=(30, 20, 16))
            for yy in range(y + 30, y + h - 8, 9): d.line((x + 8, yy, x + w - 10 - rnd.randint(0, 40), yy), fill=(120, 110, 100), width=2)
        pins.append((x + w // 2, y + 4))
    for a, b in ((0, 4), (4, 8), (2, 4), (1, 3), (5, 7), (6, 4)): d.line((pins[a], pins[b]), fill=(170, 20, 20), width=3)
    for p in pins: d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=(200, 30, 30))
    p = os.path.join(TEX, 'cork.png'); im.save(p); return p
def frontpage_png():
    im = Image.new('RGB', (420, 560), (236, 228, 206)); d = ImageDraw.Draw(im); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 30)
    F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 22); F3 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 15)
    d.text((210 - d.textlength('THE BOSTON DAILY', font=F2) / 2, 14), 'THE BOSTON DAILY', font=F2, fill=(20, 16, 14)); d.line((20, 46, 400, 46), fill=(20, 16, 14), width=3)
    d.rectangle((20, 60, 400, 120), fill=(20, 16, 14)); d.text((210 - d.textlength('PICKWICK CLUB', font=F) / 2, 66), 'PICKWICK CLUB', font=F, fill=(236, 228, 206))
    d.text((210 - d.textlength('COLLAPSES', font=F) / 2, 130), 'COLLAPSES', font=F, fill=(20, 16, 14)); d.text((24, 176), 'by P. Pickman', font=F3, fill=(90, 20, 20))
    for c in range(3):
        for y in range(204, 540, 10): d.line((24 + c * 128, y, 24 + c * 128 + 110 - (y * 7 % 30), y), fill=(110, 104, 96), width=2)
    p = os.path.join(TEX, 'frontpage.png'); im.save(p); return p


def quilt_png(px=1024):
    """a patchwork of squares in Penelope's colours, with stitching"""
    from PIL import Image, ImageDraw
    import random as R
    rnd = R.Random(5); im = Image.new('RGB', (px, px), (240, 232, 210)); d = ImageDraw.Draw(im); n = 8; t = px // n
    cols = [(214, 82, 92), (242, 230, 190), (80, 112, 176), (240, 214, 100), (170, 200, 220), (230, 170, 180)]
    for i in range(n):
        for j in range(n):
            c = cols[(i * 3 + j * 2 + rnd.randint(0, 1)) % len(cols)]
            d.rectangle((i * t + 3, j * t + 3, (i + 1) * t - 3, (j + 1) * t - 3), fill=c)
            if (i + j) % 3 == 0: d.polygon([(i * t + 3, j * t + 3), ((i + 1) * t - 3, j * t + 3), (i * t + 3, (j + 1) * t - 3)], fill=cols[(i + j + 2) % len(cols)])
            for k in range(0, t, 12): d.point((i * t + k, j * t + 6), (90, 70, 60)); d.point((i * t + 6, j * t + k), (90, 70, 60))
    p = os.path.join(TEX, 'pen-quilt.png'); im.save(p); return p

def drape_quilt(cx, cy, top, w, L, hang, tex):
    """a quilt laid over a mattress (top at height `top`, width w, length L along y) that falls over both long edges by `hang`,
    with soft folds where it bends and a turned-back band at the head"""
    import bmesh
    bm = bmesh.new(); nx, ny = 40, 80; W2 = w / 2; flat = w + 2 * hang
    verts = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u = i / nx; v = j / ny; s = (u - .5) * flat                     # distance across the unfolded quilt
            y = cy - L / 2 + v * L
            if abs(s) <= W2: x, z = s, top + .02 * math.cos(s / W2 * math.pi / 2)
            else:
                over = abs(s) - W2; ang = min(over / .06, 1) * math.pi / 2       # rounds the edge, then hangs
                x = math.copysign(W2 + .06 * math.sin(ang) + max(0, over - .06 * math.pi / 2) * .12, s)
                z = top - (.06 * (1 - math.cos(ang)) + max(0, over - .06 * math.pi / 2))
                x += math.copysign(.012 * math.sin(v * 31 + i) * min(1, over / .1), s)   # folds in the hanging part
            row.append(bm.verts.new((cx + x, y, z)))
        verts.append(row)
    uv = bm.loops.layers.uv.new()
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / nx, b / ny * 2)
    me = bpy.data.meshes.new('quilt'); bm.to_mesh(me); o = bpy.data.objects.new('quilt', me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new('quilt'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .9; b.inputs['Sheen Weight'].default_value = .5
    me.materials.append(m)
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = .02
    return o

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.66, .58, .42), rough=.8, tex=T['damask'], scale=.8, amt=.3, sheen=.2, bump=.1)
    wains = mat('wains', (.16, .26, .24), rough=.45, tex=T['woodv'], scale=.9, amt=.25, coat=.4)
    trim = mat('trim', (.12, .2, .18), rough=.4, coat=.4)
    floor = mat('floor', (.3, .18, .09), rough=.3, tex=T['planks'], scale=.32, amt=.55, coat=.6, bump=.15)
    ceil = mat('ceil', (.75, .7, .6), rough=.9, tex=T['plaster'], scale=.5, amt=.2)
    oak = mat('oak', (.3, .18, .09), rough=.4, tex=T['woodv'], scale=1, amt=.45, coat=.4)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15)
    black = mat('black', (.02, .02, .02), rough=.3, coat=.8)
    rug = mat('rug', (.12, .22, .4), rough=.95, sheen=.5, tex=T['nap'], scale=1.2, amt=.3)
    room_shell(W, D, Hh, wall, wains, floor, ceil, trim, dado=1.0, rail=2.3)
    box((2.6, 2.0, .014), (0, 0, .007), rug, 0)
    # ---------------------------------------------------------------- ahead: the desk under the case wall
    FY = D / 2
    cw = [box((1.9, .05, 1.2), (0, FY - .03, 1.95), oak, .02), plane_img(corkboard_png(), 1.8, 1.1, (0, FY - .057, 1.95), (math.pi / 2, 0, 0))]
    hot('board', cw[1]); hot('casewall', *cw)
    dk = [box((1.6, .65, .05), (0, FY - .4, .76), oak, .01)]
    for sx in (-.65, .65): dk.append(box((.3, .6, .72), (sx, FY - .4, .37), oak, .01))
    for sx in (-.65, .65):
        for k in range(3): dk.append(box((.24, .01, .18), (sx, FY - .705, .15 + k * .22), oak, .004)); dk.append(sph(.015, (sx, FY - .72, .15 + k * .22), brass))
    hot('desk', *dk)
    tw = [box((.4, .3, .12), (0, FY - .45, .85), black, .03), box((.36, .12, .1), (0, FY - .35, .95), black, .03, rot=(.5, 0, 0)),
          box((.3, .01, .25), (0, FY - .3, 1.08), mat('page', (.95, .93, .88), rough=.9), 0, rot=(-.2, 0, 0)), cyl(.03, .44, (0, FY - .32, .98), black, rot=(0, math.pi / 2, 0))]
    for r in range(4):
        for k in range(9): tw.append(cyl(.011, .01, (-.16 + k * .04, FY - .58 + r * .035, .85 + r * .02), mat('key', (.9, .88, .8), rough=.3)))
    hot('typewriter', *tw)
    ph = [lathe([(.06, 0), (.05, .02), (.015, .05), (.013, .26), (.03, .28), (.035, .3)], (-.55, FY - .4, .785), black), cyl(.022, .1, (-.5, FY - .35, .95), black, rot=(0, .3, 0))]
    hot('phone', *ph)
    cam = [box((.16, .12, .16), (.45, FY - .45, .87), black, .02), cyl(.04, .07, (.45, FY - .53, .87), black, rot=(math.pi / 2, 0, 0)), cyl(.06, .02, (.52, FY - .45, 1.0), mat('flash', (.85, .85, .85), metal=1, rough=.15), rot=(.4, 0, 0))]
    hot('camera', *cam)
    lp = [box((.18, .12, .02), (.68, FY - .4, .79), brass, .004), cyl(.012, .25, (.68, FY - .38, .92), brass), cyl(.06, .3, (.68, FY - .42, 1.07), mat('greenglass', (.05, .4, .2), rough=.05, transmission=.6, emit=((.2, .8, .4), .5)), rot=(0, math.pi / 2, 0))]
    point((.68, FY - .5, 1.0), 14, (1, .85, .6), .05); lamp_at('lamp', (.68, FY - .42, 1.04), 1.1)
    hot('banker', *lp)
    pp = [box((.4, .3, .02 + k * .0), (-.72, FY - .28, .79 + k * .025), mat('np%d' % k, (.85, .82, .75), rough=.9), .002, rot=(0, 0, .08 * k)) for k in range(6)]
    hot('papers', *pp)
    chair((0, FY - 1.15, 0), 0, oak, mat('seat', (.3, .1, .08), rough=.7))
    # ---------------------------------------------------------------- right: the front page, the daybed, the wall lamp, the radio
    RX = W / 2
    frame_pic(frontpage_png(), .55, .73, (RX - .03, -.6, 1.8), (math.pi / 2, 0, -math.pi / 2), mat('frame', (.06, .05, .04), rough=.4, coat=.5), name='frontpage')
    db = []
    for (sy, h) in ((-1.9, 1.05), (.6, .8)):
        for sx in (-.4, 0):
            db.append(cyl(.025, h, (RX - .45 + sx, sy, h / 2), brass)); db.append(sph(.04, (RX - .45 + sx, sy, h + .02), brass))
        for z in (h * .45, h * .9): db.append(cyl(.015, .42, (RX - .65, sy, z), brass, rot=(0, math.pi / 2, 0)))
    db.append(box((.85, 2.45, .25), (RX - .5, -.65, .45), mat('mattress', (.85, .83, .78), rough=.85), .08))
    # the quilt (20 Dec: it was eight flat coloured slabs): one patchwork quilt in her four colours, draped over the mattress
    # and hanging down both long sides, a soft pillow at the head, folded back a little at the top
    db.append(drape_quilt(RX - .5, -.65, .58, .86, 2.4, .34, quilt_png()))
    db.append(sph(.2, (RX - .5, -1.6, .66), mat('pillow', (.95, .93, .9), rough=.85, sheen=.3), (1.6, .75, .45)))
    db += HP.cloche(RX - .45, .6, .86, mat('cloche', (.3, .1, .35), rough=.85, sheen=.7, tex=T['nap'], scale=5, amt=.35), mat('clocheband', (.08, .04, .06), rough=.4, sheen=.5), tilt=(.35, -.2, .4))
    hot('daybed', *db)
    wl = [box((.04, .12, .2), (RX - .02, -.65, 2.35), brass, .01), cyl(.012, .2, (RX - .12, -.65, 2.4), brass, rot=(0, math.pi / 2, 0)),
          lathe([(.12, 0), (.05, .14)], (RX - .22, -.65, 2.28), mat('wlshade', (1, .9, .7), rough=.3, transmission=.5, emit=((1, .85, .6), 4)))]
    point((RX - .22, -.65, 2.3), 14, (1, .8, .55), .05); lamp_at('lamp', (RX - .22, -.65, 2.32), 1.1)
    hot('walllamp', *wl)
    rd = [box((.3, .45, .55), (RX - .2, 1.4, .3), oak, .02), cyl(.22, .3, (RX - .2, 1.4, .58), oak, rot=(0, math.pi / 2, 0))]
    rd.append(box((.01, .3, .22), (RX - .36, 1.4, .58), mat('cloth', (.5, .4, .25), rough=.9), 0))
    for sy in (-.1, .1): rd.append(cyl(.025, .02, (RX - .36, 1.4 + sy, .32), brass, rot=(0, math.pi / 2, 0)))
    rd.append(box((.01, .2, .04), (RX - .365, 1.4, .4), mat('dial', (.95, .85, .6), emit=((1, .8, .4), 1.5)), 0))
    hot('radio', *rd)
    # ---------------------------------------------------------------- behind: the door, the coat stand, the steamer trunk
    BY = -D / 2
    door(BY, 'x', 0, .95, 2.2, mat('reddoor', (.4, .05, .06), rough=.35, coat=.5), trim, brass, 'door')
    cs = [lathe([(.25, 0), (.03, .05), (.025, 1.85), (.05, 1.9)], (1.3, BY + .45, 0), oak)]
    for a in range(4): cs.append(cyl(.012, .18, (1.3 + .08 * math.cos(a * 1.57), BY + .45 + .08 * math.sin(a * 1.57), 1.82), oak, rot=(.6 * math.sin(a * 1.57), -.6 * math.cos(a * 1.57), 0)))
    cs += hung_coat((1.3, BY + .55, 1.8), (.32, .24, .13), length=1.05, lining=(.35, .3, .22), facing=math.pi)
    cs.append(lathe([(.0, 0), (.19, .01), (.19, .03), (.1, .05), (.09, .15), (.0, .16)], (1.3, BY + .45, 1.92), mat('fedora', (.2, .17, .13), rough=.8)))
    hot('coat', *cs)
    tr = [box((1.0, .55, .6), (-1.3, BY + .35, .32), mat('trunk', (.12, .2, .3), rough=.6, coat=.3), .02)]
    for z in (.1, .55): tr.append(box((1.02, .57, .04), (-1.3, BY + .35, z), mat('trunkband', (.35, .22, .1), rough=.5), .006))
    for sx in (-.45, .45): tr.append(box((.05, .57, .62), (-1.3 + sx, BY + .35, .32), brass, .006))
    for k, (t, c) in enumerate((('PARIS', (200, 60, 50)), ('CAIRO', (220, 180, 60)), ('NEW YORK', (60, 90, 160)))):
        tr.append(plane_img(label_png(t, bg=c, fg=(250, 245, 230), w=200, h=120), .18, .11, (-1.6 + k * .28, BY + .63, .35 + (k % 2) * .1), (math.pi / 2, 0, math.pi)))
    tr.append(box((.7, .3, .4), (-1.3, BY + .35, .82), mat('suitcase', (.45, .3, .15), rough=.5, coat=.3), .03)); tr.append(box((.18, .04, .05), (-1.3, BY + .2, 1.04), mat('handle', (.2, .12, .06), rough=.6), .01))
    hot('trunk', *tr)
    # ---------------------------------------------------------------- left: the window, pearls, the bookcase, the gramophone, the fern
    LX = -W / 2
    window(LX, 'y', 0, 1.1, 1.7, .9, trim, mat('curt', (.85, .55, .6), rough=.85, sheen=.4), name='window')
    # her pearls (21 Dec 2026, Marie couldn't tell what they were): a strand lying in a loose loop on the sill, its gold clasp open, beside the
    # little red velvet box it came out of
    pm = mat('pearl', (.95, .93, .88), rough=.12, coat=1); pe = []
    for k in range(46):
        t = k / 46 * 2 * math.pi * .93; r_ = 1 + .12 * math.sin(2 * t)
        pe.append(sph(.0085, (LX + .16 + .05 * r_ * math.cos(t), -.2 + .1 * r_ * math.sin(t), .918), pm))
    pe.append(cyl(.006, .012, (LX + .16 + .05 * math.cos(2 * math.pi * .95), -.2 + .1 * math.sin(2 * math.pi * .95), .918), mat('clasp', (.8, .6, .25), metal=1, rough=.25), rot=(0, math.pi / 2, 0)))
    vel = mat('jvel', (.45, .03, .06), rough=.9, sheen=1.)
    pe.append(box((.07, .09, .035), (LX + .16, -.02, .928), vel, .006)); pe.append(box((.07, .01, .06), (LX + .16, -.065, .97), vel, .004, rot=(-.35, 0, 0)))
    hot('pearls', *pe)
    hot('bookcase', *bookcase(-2.2, -1.2, LX + .02, 'y', .05, 1.4, 3, oak, 61, depth=.3))
    gr = [box((.35, .35, .2), (LX + .3, 1.6, .7), mat('gramcase', (.4, .1, .1), rough=.5, coat=.4), .02), cyl(.15, .01, (LX + .3, 1.6, .81), black)]
    gr.append(box((.35, .35, .6), (LX + .3, 1.6, .3), oak, .02)); gr.append(cyl(.012, .2, (LX + .35, 1.65, .87), brass, rot=(0, .9, 0)))
    hot('gramophone', *gr)
    # a Boston fern (21 Dec 2026, Marie: it read as a palm tree): a low turned plant stand, a terracotta pot, and long fronds that rise from
    # the soil, arch out and fall over the rim, each with little leaflets down both sides
    fx, fy = LX + .35, .95; fe = [lathe([(.16, 0), (.05, .03), (.04, .5), (.17, .53), (.17, .56)], (fx, fy, 0), oak, segs=32),
                                   lathe([(.1, 0), (.15, .22), (.16, .24)], (fx, fy, .56), mat('pot', (.6, .3, .2), rough=.6), segs=32)]
    fr = mat('frond', (.14, .38, .1), rough=.65, sheen=.3); rng_ = random.Random(9)
    for k in range(34):
        a = k * 2 * math.pi / 34 + rng_.uniform(-.15, .15); L_ = .38 + rng_.uniform(-.1, .14); up = rng_.uniform(.45, 1.0)
        base = Vector((fx, fy, .78)); prev = base
        for j in range(10):
            t = (j + 1) / 10; out = L_ * t; z = .78 + L_ * (up * t - (up + .55) * t * t)          # rises, then falls past the rim
            pt = Vector((fx + math.cos(a) * out, fy + math.sin(a) * out, z)); seg = pt - prev; w = .035 * (1 - .8 * t)
            leaf = box((w * 2, seg.length * 1.1, .004), (0, 0, 0), fr, 0); leaf.rotation_mode = 'QUATERNION'   # made at the origin, turned, then placed
            leaf.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(seg.normalized()); leaf.location = (prev + pt) / 2; fe.append(leaf); prev = pt
    hot('fern', *fe)
    area((0, 0, Hh - .1), 170, 3.8, (1, .86, .7)); area((0, -2.0, 2.0), 40, 2.5, (1, .85, .7), rot=(math.pi / 2, 0, 0))
    settle_cloth(70)
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
