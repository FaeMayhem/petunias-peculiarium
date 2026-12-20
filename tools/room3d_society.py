"""The Lantern & Lancet Society room, rebuilt in 3D (16 Dec 2026, Marie: "it looks like a series of sinks with mirrors... needs an
utter rehaul with a table in the middle of the room"; "can't tell the robes hanging on the wall are robes"; shackles "more prominent
and on the floor"). The style sample for the whole house.

You stand near the back of the room, by the cupboard door you came in through. Ahead, the long Society table runs down the middle
of the room to the crest. On the right: the members' hooded robes on their pegs, the glass case of instruments, the dissection
table with iron rings let into the floor beside it, the roll and the ballot box. On the left: Petunia's door (P. P. PRIVATE),
the minute book on its lectern, the radiator. Behind you: the way back to the hall. Overhead: the old gasolier, wired for bulbs.

Run:  python3 tools/room3d_society.py [face ...] [--quick]   then   python3 tools/rooms_finish.py society
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_blender as PB
from PIL import Image, ImageDraw, ImageFont

ROOM = 'society'
W, D, Hh = 6.0, 8.0, 3.5
EYE = (0, -1.4, 1.55)

def pictures():
    """the flat things that are best drawn: the crest, the roll, the instrument board, labels"""
    import rooms_art3 as R3, rooms_art11 as R11
    out = {}
    im = Image.new('RGBA', (360, 430), (40, 14, 20, 255)); R3.crest(im, 180, 215, 2.0); p = os.path.join(TEX, 'crest.png'); im.save(p); out['crest'] = p
    im = Image.new('RGBA', (700, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 50)
    d.rectangle((0, 0, 700, 160), fill=(214, 200, 168, 255)); d.rectangle((6, 6, 694, 154), outline=(90, 60, 30, 255), width=4)
    t = 'LANTERN & LANCET'; d.text((350 - d.textlength(t, font=F) / 2, 42), t, font=F, fill=(70, 24, 20, 255))
    p = os.path.join(TEX, 'banner.png'); im.save(p); out['banner'] = p
    im = Image.new('RGB', (440, 640), (226, 214, 184)); d = ImageDraw.Draw(im); rnd = random.Random(4)
    F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34); F3 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 17)
    d.text((220 - d.textlength('THE ROLL', font=F2) / 2, 26), 'THE ROLL', font=F2, fill=(90, 30, 20)); d.line((60, 76, 380, 76), fill=(120, 80, 50), width=2)
    for k, y in enumerate(range(100, 600, 30)):
        d.text((60, y), 'No. %d' % (k + 1), font=F3, fill=(100, 70, 50)); d.line((130, y + 18, 130 + rnd.randint(140, 250), y + 14 + rnd.randint(-3, 3)), fill=(50, 30, 20) if k % 5 else (110, 20, 20), width=2)
    p = os.path.join(TEX, 'roll.png'); im.save(p); out['roll'] = p
    im = Image.new('RGBA', (680, 160), (0, 0, 0, 0)); R11.tool_rack(im, 10, 10, 670, 150)
    p = os.path.join(TEX, 'instruments.png'); im.save(p); out['instruments'] = p
    im = Image.new('RGB', (300, 60), (176, 136, 64)); d = ImageDraw.Draw(im); F4 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 30)
    for name, t in (('plate-pp', 'P. P.  PRIVATE'), ('plate-hall', 'TO THE HALL')):
        im2 = im.copy(); d2 = ImageDraw.Draw(im2); d2.rectangle((2, 2, 297, 57), outline=(110, 80, 30), width=3); d2.text((150 - d2.textlength(t, font=F4) / 2, 12), t, font=F4, fill=(50, 30, 10))
        p = os.path.join(TEX, name + '.png'); im2.save(p); out[name] = p
    im = Image.new('RGB', (300, 220), (232, 224, 200)); d = ImageDraw.Draw(im)
    for y in range(30, 210, 16): d.line((20, y, 140 - (y % 3) * 10, y), fill=(60, 40, 30), width=2); d.line((160, y, 280 - (y % 5) * 8, y), fill=(60, 40, 30), width=2)
    d.line((150, 0, 150, 220), fill=(180, 170, 150), width=3); d.text((24, 6), 'MINUTES', fill=(110, 20, 20))
    p = os.path.join(TEX, 'minutes.png'); im.save(p); out['minutes'] = p
    return out

def robe(x, y, z, col, hood_col, m_peg, seed):
    """a hooded robe hung on a peg: a full cloak with deep folds, the hood hanging down its back, the sleeves' weight showing"""
    rnd = random.Random(seed); bm = bmesh.new(); NA, NZ = 48, 40; rows = []
    L = 1.55; ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for j in range(NZ + 1):
        t = j / NZ; zz = -t * L
        r0 = .05 + .3 * min(1, t * 3.5) ** .7 + .06 * t                    # gathered at the peg, shoulders, then a full skirt
        amp = .02 + .07 * t
        row = []
        for i in range(NA + 1):
            a = -math.pi * .97 + 2 * math.pi * .97 * i / NA
            f = 1 + amp / r0 * (math.sin(7 * a + ph[0]) * .7 + math.sin(11 * a + ph[1] + t * 2) * .35)
            rr = r0 * f
            row.append(bm.verts.new((rr * math.sin(a), .02 + rr * math.cos(a) * .45, zz)))   # flattened against the wall (+x is along the wall here)
        rows.append(row)
    for j in range(NZ):
        for i in range(NA): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new('robe'); bm.to_mesh(me); o = bpy.data.objects.new('robe', me); bpy.context.collection.objects.link(o)
    cm = mat('robe%d' % seed, col, rough=.85, sheen=.6, tex=None)
    o.data.materials.append(cm); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    o.modifiers.new('s', 'SOLIDIFY').thickness = .012; o.modifiers.new('ss', 'SUBSURF').levels = 1
    # the hood: a soft pointed bag hanging down the back from the collar, lying against the cloak
    hood = sph(.2, (0, .1, -.32), mat('hood%d' % seed, hood_col, rough=.85, sheen=.6), (.9, .5, 1.25))
    hood.parent = o
    tip = cyl(.11, .26, (0, .1, -.6), hood.data.materials[0], r2=.01); tip.parent = o
    # a cord tie at the neck
    tie = cyl(.008, .3, (.05, -.1, -.2), mat('cord', (.6, .45, .15), rough=.5), rot=(0, .2, 0)); tie.parent = o
    o.location = (x, y, z); o.rotation_euler = (0, 0, math.pi / 2)          # on the right wall: its back to the wall
    peg = sph(.035, (x + .02, y, z + .03), m_peg)
    return [o, hood, tip, tie, peg]

def build(quick=False):
    s = reset()
    T = gen_textures(); P = pictures()
    # ---------------------------------------------------------------- materials
    wallpaper = mat('wall', (.08, .13, .19), rough=.8, tex=T['damask'], scale=.75, amt=.55, sheen=.35, bump=.15)
    wains = mat('wains', (.2, .09, .045), rough=.4, tex=T['woodv'], scale=.9, amt=.45, coat=.4, bump=.1)
    trim = mat('trim', (.16, .07, .035), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.22, .12, .06), rough=.5, tex=T['planks'], scale=.32, amt=.55, coat=.18, bump=.2)   # duller varnish: the wall lamps made white blobs on the boards (20 Dec)
    ceil = mat('ceil', (.55, .5, .42), rough=.9, tex=T['plaster'], scale=.5, amt=.25)
    mahog = mat('mahog', (.19, .06, .03), rough=.25, tex=T['wood'], scale=.8, amt=.5, coat=.8, bump=.05)
    oak = mat('oak', (.3, .17, .08), rough=.4, tex=T['woodv'], scale=1.0, amt=.45, coat=.3)
    velvet = mat('velvet', (.32, .03, .07), rough=.9, sheen=1.0, tex=T['nap'], scale=2, amt=.25)
    rug = mat('rug', (.28, .05, .06), rough=.95, sheen=.6, tex=T['nap'], scale=1.2, amt=.35)
    rugb = mat('rugb', (.5, .36, .12), rough=.9, sheen=.4, tex=T['nap'], scale=1.2, amt=.3)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15, bump=.02)
    iron = mat('iron', (.05, .045, .045), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4, bump=.3)
    zinc = mat('zinc', (.5, .52, .52), metal=.9, rough=.35, tex=T['scratch'], scale=2, amt=.25)
    wax = mat('wax', (.9, .86, .74), rough=.5)
    flame = mat('flame', (1, .7, .3), emit=((1, .6, .2), 30))
    bulb = mat('bulb', (1, .85, .6), emit=((1, .78, .45), 18))
    glass = mat('glass', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4))
    china = mat('china', (.9, .88, .83), rough=.2, coat=.6)
    pewter = mat('pewter', (.45, .45, .44), metal=.9, rough=.35)
    paper = mat('paper', (.85, .8, .68), rough=.9)
    blackball = mat('ball', (.02, .02, .02), rough=.15, coat=1)
    ink = mat('ink', (.04, .02, .02), rough=.6)
    # ---------------------------------------------------------------- the room
    room_shell(W, D, Hh, wallpaper, wains, floor, ceil, trim, dado=1.05, rail=2.5)
    coffered(W, D, Hh, mat('ctrim', (.42, .36, .28), rough=.7, tex=T['plaster'], scale=.8, amt=.2), step=1.0, rose_at=(0, 1.65), rose_m=mat('rose', (.6, .55, .46), rough=.8))
    # the rug under the table, with a border
    box((3.2, 4.9, .012), (0, 1.55, .006), rugb, 0); box((2.9, 4.6, .016), (0, 1.55, .009), rug, 0)
    # ---------------------------------------------------------------- the long table and its chairs
    ty0, ty1, tw, th = -.1, 3.4, 1.15, .76; tl = ty1 - ty0; tc = (ty0 + ty1) / 2
    top = box((tw, tl, .06), (0, tc, th - .03), mahog, .015); apron = box((tw - .1, tl - .1, .12), (0, tc, th - .12), mahog, .01)
    legs = [lathe([(.05, 0), (.04, .05), (.035, .2), (.055, .35), (.04, .5), (.045, .62), (.05, .7)], (sx * (tw / 2 - .1), yy, 0), mahog)
            for sx in (-1, 1) for yy in (ty0 + .12, tc, ty1 - .12)]
    table_parts = [top, apron] + legs
    for k, yy in enumerate((.35, 1.15, 1.95, 2.75)):
        for sx in (-1, 1):
            table_parts += chair((sx * .85, yy, 0), math.pi / 2 * sx, mahog, velvet)
            # places laid: a plate, a goblet, a little card
            px = sx * .33
            table_parts.append(cyl(.11, .012, (px, yy, th + .006), china)); table_parts.append(cyl(.075, .014, (px, yy, th + .012), china))
            g = lathe([(.03, 0), (.006, .01), (.005, .08), (.035, .1), (.035, .17), (.0, .17)], (px + sx * -.16, yy + .14, th), pewter); table_parts.append(g)
    head = chair((0, ty1 + .42, 0), math.pi, mahog, velvet); table_parts += head
    hot('table', *table_parts)
    hot('headchair', *head)
    for k, cy_ in enumerate((.75, 2.35)): candelabrum((0, cy_, th), brass, wax, flame, arms=3, name='candelabrum%d' % (k + 1))
    # the minute decanter of Corpse Reviver, for after meetings
    dec = lathe([(.05, 0), (.07, .05), (.07, .14), (.025, .2), (.02, .26), (.03, .27), (.0, .27)], (.15, 3.1, th), mat('decanter', (.7, .45, .2), rough=.05, transmission=.85))
    stopper = sph(.03, (.15, 3.1, th + .3), mat('stopper', (.8, .7, .5), rough=.05, transmission=.9)); hot('reviver', dec, stopper)
    # ---------------------------------------------------------------- the front wall: the crest above the head of the table
    frame_pic(P['crest'], .9, 1.07, (0, D / 2 - .06, 2.25), (math.pi / 2, 0, 0), brass, name='crest')
    bn = plane_img(P['banner'], 1.1, .25, (0, D / 2 - .05, 1.5), (math.pi / 2, 0, 0)); hot('crest', bn)
    for sx in (-1, 1):
        gas_sconce((sx * 1.5, D / 2 - .02, 1.95), (0, -1), brass, glass)
        # two of the surgeons the Society admires (Warren, who held the knife at the first ether operation; Morton, who held the ether)
        frame_pic(os.path.join(ROOT, 'images/ep03', 'warren-daguerreotype-met.jpg' if sx < 0 else 'morton-nlm.jpg'), .55, .7, (sx * 2.3, D / 2 - .06, 2.05), (math.pi / 2, 0, 0), brass, name='portrait-' + ('warren' if sx < 0 else 'morton'))
    # ---------------------------------------------------------------- the right wall (x = +3)
    RX = W / 2
    # the robes on their pegs: five hooded robes, crimson and black
    rail = box((.06, 1.9, .08), (RX - .04, -2.85, 1.98), oak, .01)
    robes = [rail]
    for k in range(5):
        yy = -3.65 + k * .4
        robes += robe(RX - .08, yy, 1.96, (.22, .02, .04) if k % 2 == 0 else (.03, .025, .03), (.18, .02, .03) if k % 2 == 0 else (.025, .02, .025), brass, k)
    hot('robes', *robes)
    # the glass case of instruments above a low cabinet
    case = [box((.12, 1.7, 1.0), (RX - .08, -.5, 1.75), mahog, .01)]
    case.append(plane_img(P['instruments'], 1.55, .37, (RX - .145, -.5, 1.85), (math.pi / 2, 0, -math.pi / 2)))
    case.append(box((.005, 1.56, .86), (RX - .16, -.5, 1.75), mat('caseglass', (.9, .95, 1), rough=.02, transmission=1), 0))
    # extra real instruments on the case's lower shelf: a bone saw and a mallet in 3D
    case.append(box((.03, .5, .07), (RX - .2, -.9, 1.32), zinc, .004)); case.append(cyl(.025, .14, (RX - .2, -.6, 1.32), oak, rot=(math.pi / 2, 0, 0)))
    hot('instruments', *case)
    # the dissection table: a zinc slab with a raised rim and a drain, on a cast-iron pedestal, tilted a little toward its foot
    dx, dyc = 1.75, -.45
    slab = [box((.75, 1.95, .05), (dx, dyc, .92), zinc, .02)]
    for (sx, sy, lx, ly) in ((0, -1, .75, .04), (0, 1, .75, .04), (-1, 0, .04, 1.95), (1, 0, .04, 1.95)):
        slab.append(box((lx, ly, .05), (dx + sx * .355, dyc + sy * .955, .96), zinc, .006))
    slab.append(cyl(.03, .02, (dx, dyc - .85, .95), iron))
    slab.append(lathe([(.32, 0), (.3, .04), (.12, .1), (.09, .3), (.12, .55), (.09, .7), (.2, .88), (.2, .9)], (dx, dyc, 0), iron))
    slab.append(cyl(.09, .12, (dx, dyc - .85, .2), pewter))                                   # the bucket under the drain
    slab.append(box((.55, .8, .02), (dx, dyc + .4, .955), mat('sheet', (.85, .84, .8), rough=.95)))   # a folded sheet
    hot('slab', *slab)
    # iron rings let into the floor beside it, chains lying loose on the boards, the shackles open
    im_ = iron
    rings = []
    def floor_ring(cx, cy, ang, n=5, seed=1):
        objs_before = set(bpy.data.objects)
        # 16 Dec (Marie): "more prominent, and on the floor": a big plate let into the boards, a heavy ring, a chain of hand-sized links
        plate = cyl(.14, .03, (cx, cy, .015), im_, verts=6)
        for k in range(6): sph(.018, (cx + .1 * math.cos(k * math.pi / 3), cy + .1 * math.sin(k * math.pi / 3), .032), im_, (1, 1, .5))
        bpy.ops.mesh.primitive_torus_add(major_radius=.045, minor_radius=.016, location=(cx, cy, .05), rotation=(math.pi / 2, 0, ang)); bpy.context.active_object.data.materials.append(im_)
        PB.ring(im_, (cx + .15 * math.cos(ang), cy + .15 * math.sin(ang), .022), R=.14, r=.022, rot=(0, math.radians(6), ang))
        rr = random.Random(seed); pts = [(cx + .3 * math.cos(ang), cy + .3 * math.sin(ang), .02)]
        a = ang
        for k in range(n):
            a += rr.uniform(-.45, .45); pts.append((pts[-1][0] + .14 * math.cos(a), pts[-1][1] + .14 * math.sin(a), .02))
        PB.chain(im_, pts, R=.055, r=.014)
        PB.shackle_open(im_, (pts[-1][0] + .12 * math.cos(a), pts[-1][1] + .12 * math.sin(a), .02), (math.radians(90), 0, a), R=.09, band=.045, open_ang=55)
        return [o for o in bpy.data.objects if o not in objs_before and o.type == 'MESH']
    for k, (rx, ry, ra, rn) in enumerate(((1.05, -1.3, 215, 5), (1.05, .5, 150, 5), (2.5, -1.7, 235, 4), (2.5, .85, 125, 4))):
        hot('ring%d' % (k + 1), *floor_ring(rx, ry, math.radians(ra), rn, k + 1))
    # the roll of members, framed; the ballot box on its stand
    frame_pic(P['roll'], .62, .9, (RX - .03, 1.55, 1.75), (math.pi / 2, 0, -math.pi / 2), trim, name='roll')
    bb = [lathe([(.18, 0), (.14, .05), (.05, .1), (.04, .8), (.16, .86), (.16, .88)], (RX - .4, 2.7, 0), mahog)]
    bb.append(box((.36, .3, .22), (RX - .4, 2.7, .99), mahog, .02)); bb.append(box((.12, .01, .03), (RX - .4, 2.55, 1.06), brass, .002))
    bb.append(sph(.04, (RX - .44, 2.62, 1.14), blackball)); bb.append(sph(.04, (RX - .34, 2.72, 1.14), mat('wball', (.85, .84, .8), rough=.15, coat=1)))
    hot('ballot', *bb)
    # ---------------------------------------------------------------- the left wall (x = -3)
    LX = -W / 2
    door(LX, 'y', -.9, .95, 2.2, mat('ppdoor', (.18, .05, .08), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.6), trim, brass, 'ppdoor')
    pl = plane_img(P['plate-pp'], .5, .1, (LX + .05, -.9, 2.42), (math.pi / 2, 0, math.pi / 2)); hot('ppdoor', pl)
    # the lectern with the minute book
    lec = [lathe([(.2, 0), (.15, .05), (.05, .12), (.04, .95), (.06, 1.0)], (LX + .55, .25, 0), oak)]
    lec.append(box((.45, .55, .04), (LX + .55, .25, 1.08), oak, .01, rot=(0, .35, 0)))        # the top tilts toward you, as a lectern does
    for sy in (-.13, .13):                                                                      # the open book: two page blocks and a red cover
        lec.append(box((.34, .25, .035), (LX + .56, .25 + sy, 1.115), mat('pages', (.88, .82, .68), rough=.9), .006, rot=(0, .35, 0)))
    lec.append(box((.37, .54, .012), (LX + .555, .25, 1.096), mat('cover', (.35, .04, .05), rough=.5), .004, rot=(0, .35, 0)))
    pg = plane_img(P['minutes'], .32, .48, (0, 0, 0), (0, 0, 0))
    pg.matrix_world = Matrix.Translation((LX + .565, .25, 1.142)) @ Matrix.Rotation(.35, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z')
    lec.append(pg)
    hot('minutes', *lec)
    lamp_l = gas_sconce((LX + .02, 1.25, 1.95), (1, 0), brass, glass)
    # a radiator (the furnace is in the cellar)
    rad = [box((.12, .045, .62), (LX + .12, -2.4 + k * .07, .45), mat('radiator', (.35, .3, .26), metal=.6, rough=.5), .015) for k in range(12)]
    rad += [box((.1, .9, .04), (LX + .12, -2.0, .14), iron, .01)]
    hot('radiator', *rad)
    frame_pic(os.path.join(ROOT, 'images/ep03/hinckley-first-operation-under-ether.jpg'), 1.3, .95, (LX + .03, -2.35, 1.95), (math.pi / 2, 0, math.pi / 2), brass, name='ether-painting')
    # ---------------------------------------------------------------- the back wall (y = -4): the cupboard door back to the hall
    door(-D / 2, 'x', 0, 1.0, 2.2, mat('backdoor', (.13, .08, .05), rough=.4, tex=T['woodv'], scale=1, amt=.45), trim, brass, 'backdoor')
    pl = plane_img(P['plate-hall'], .5, .1, (0, -D / 2 + .05, 2.42), (math.pi / 2, 0, math.pi)); hot('backdoor', pl)
    for sx in (-1, 1): gas_sconce((sx * 1.45, -D / 2 + .02, 1.95), (0, 1), brass, glass)
    # ---------------------------------------------------------------- the gasolier over the table, converted to electric bulbs
    gz = Hh - .05
    gs = [cyl(.015, .9, (0, tc, gz - .45), brass), lathe([(.0, 0), (.12, .05), (.08, .14), (.02, .2)], (0, tc, gz - 1.08), brass)]
    for k in range(6):
        a = k * math.pi / 3; ax, ay = math.cos(a) * .45, math.sin(a) * .45
        gs.append(cyl(.012, .46, (ax / 2, tc + ay / 2, gz - 1.0), brass, rot=(math.pi / 2, 0, a + math.pi / 2)))
        gs.append(cyl(.04, .05, (ax, tc + ay, gz - .98), brass))
        gs.append(sph(.045, (ax, tc + ay, gz - .91), bulb, (1, 1, 1.3)))
        point((ax, tc + ay, gz - .91), 14, (1, .78, .5), .04)
    hot('gasolier', *gs)
    lamp_at('bulb', (0, tc, gz - .95), 1.3)
    # a soft fill, so nothing is lost in the dark (Marie, 15 Dec: "you can't actually see anything in the background")
    area((0, 0, Hh - .1), 260, 5.5, (1, .82, .62), rot=(0, 0, 0))
    area((0, -3.2, 2.2), 60, 3, (1, .8, .6), rot=(math.pi / 2, 0, 0))
    # ---------------------------------------------------------------- the drawn look: thin ink lines
    s.render.use_freestyle = True; s.render.line_thickness_mode = 'ABSOLUTE'; s.render.line_thickness = 1.1
    vl = s.view_layers[0]; vl.use_freestyle = True; fs = vl.freestyle_settings
    ls_ = fs.linesets[0] if fs.linesets else fs.linesets.new('ink')
    ls_.select_by_visibility = True; ls_.select_by_edge_types = True
    ls_.select_silhouette = True; ls_.select_border = False; ls_.select_crease = True; ls_.select_contour = True
    if not ls_.linestyle: ls_.linestyle = bpy.data.linestyles.new('ink')
    ls_.linestyle.color = (.06, .03, .02); ls_.linestyle.alpha = .75; ls_.linestyle.thickness = 1.1
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv
    faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build(quick)
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412
        s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
