"""The map room in the realistic style (28 Dec 2026, segment 5 of the rebuild). 5 m square (16 ft 5), 3.4 m high (11 ft 2), off the hall's right (east) wall like the music room, so
its door (behind you as you come in, -y) is west and +y is EAST: the window-less wall of sea charts (-x) is north. No window.

Not made through adopt(): the picture room (tools/room3d_map.py) was mostly rough stand-ins, so only its globe, plan chest and door are used and the rest is new. The charts are
drawn from real coastlines by tools/map_charts.py. The ceiling is the real sky over Boston on the first midnight of November 2026, when the first story was told, with every star
overhead where it belongs; the compass on the floor points to the house plan's true north.
Light, one bake each: `gas` (a three-light gasolier), `sconce` (two gas brackets between the sea charts), `lamp` (a ship's lantern on the plan chest).
Things that come with the calendar (pins on the chart, souvenirs on the shelves) are NOT modelled in: `room.json` says where they go (`pins`, `souvenirs`), and the page puts them there.

    python3 tools/map_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import room3d as M
import props_furniture as PF, house_props2 as HP, attic_props as AT
from room3d_map import compass_png

W, D, Hh = 5.0, 5.0, 3.4
ART = os.path.join(HERE, 'room3d-art')
SOURCES = ('gas', 'sconce', 'lamp')
STANDS = {'door': ((0, -1.85, 1.55), (0, 2.5, 1.55), 60),                # just inside the door, facing the great chart (the first stand)
          'charts': ((1.1, .1, 1.5), (-2.5, .1, 1.55), 62),              # looking at the sea charts and the telescope
          'shelves': ((-.9, .1, 1.5), (2.5, -.1, 1.25), 62),             # looking at the souvenirs and the globe
          'back': ((0, 1.6, 1.5), (0, -2.5, 1.3), 62)}                   # by the great chart, looking back at the door
CH = (0, 2.1, 2.9, 1.876)                                               # the great chart: middle along the wall, height of its middle, width, height
SH = (-.6, 1.7, (1.12, 1.52, 1.92))                                      # the souvenir cabinet: middle along the wall, width, its shelves' tops
TAPS = {'door': [-.6, .6, -D / 2 - .1, -D / 2 + .15, 0, 2.3], 'gasolier': [-.45, .45, -.45, .45, 2.1, 3.2]}
PLQ = (-2.03, 1.66, .42, .27)                                             # the plaque for the ceiling: middle along the great chart's wall, height, width, height
SOLID = {'round': [[1.8, 1.45, .55], [-1.35, 1.35, .5], [-2.0, -1.95, .45]],                                # the globe, the telescope, the barrel
         'box': [[.85, 2.5, -2.5, -1.5], [2.0, 2.5, -1.6, .4], [-2.5, -1.75, -1.3, .1], [-1.7, 1.7, 2.3, 2.5]]}      # the plan chest, the cabinet, the sea chest
FINER = (('pic-chart', 3.), ('pic-tides', 2.6), ('pic-sea', 2.6), ('sky', 1.5), ('plaque', 4.), ('compass', 1.5), ('globemap', 2.2), ('label', 2.5), ('drawerlabel', 2.), ('cpaper', 1.5))
P = json.load(open(os.path.join(ART, 'chart-pins.json')))
setup('map', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', extra={'name': 'The map room', 'strict': True, 'eyes': [(1.75, y, z) for y in (-1.6, -1.1, -.6, -.1, .4) for z in (1.35, 1.65)] + [(x, -1.35, 1.6) for x in (1., 1.5, 1.9)] + [(-1.6, y, z) for y in (-1.6, -.6, .4, 1.6) for z in (1.35, 1.65)]})
WOOD = {'col': (.11, .055, .035), 'rough': .35, 'amt': .45, 'coat': .5}; TRIM = {'col': (.09, .045, .03), 'rough': .35, 'amt': .4, 'coat': .5}


def picture(name, path, w, h, at, wall, frame_m, border=.07, mount=None):
    """a chart in a moulded frame, hung flat on a wall: 'front' | 'left' | 'back' | 'right'"""
    n, rz = {'front': (Vector((0, -1, 0)), 0), 'left': (Vector((1, 0, 0)), math.pi / 2), 'back': (Vector((0, 1, 0)), math.pi), 'right': (Vector((-1, 0, 0)), -math.pi / 2)}[wall]; c = Vector(at); al = Vector((math.cos(rz), math.sin(rz), 0)); out = []
    out.append(box((w + .02, .02, h + .02), tuple(c + n * .012), frame_m, 0, rot=(0, 0, rz)))
    for (b0, b1, t) in ((0, border * .45, .03), (border * .4, border * .8, .045), (border * .75, border, .036)):          # three steps of moulding
        for s in (-1, 1):
            out.append(box((w + 2 * b1, t, b1 - b0), tuple(c + n * t / 2 + Vector((0, 0, s * (h / 2 + (b0 + b1) / 2)))), frame_m, .004, rot=(0, 0, rz))); out.append(box((b1 - b0, t * .985, h + 2 * b0 + .002), tuple(c + al * s * (w / 2 + (b0 + b1) / 2) + n * t / 2), frame_m, .004, rot=(0, 0, rz)))
    pl = plane_img(path, w, h, tuple(c + n * .0235), (math.pi / 2, 0, rz), name='pic-' + name, rough=.75); pl.data.materials[0].name = 'pic-' + name; out.append(pl); M.hot(name, *out); return out

def plaque_png(w=1260, h=810):
    """the brass plaque that says what the ceiling is (Marie, 28 Dec). Engraved and filled with black; the wording is a draft for her"""
    from PIL import ImageDraw, ImageFont
    im = Image.new('RGB', (w, h), (168, 122, 52)); a = np.asarray(im).astype(np.float32); rng = np.random.default_rng(6); br = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=.8); bl = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 70)
    y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); a *= (1 + br / br.std() * .035 + bl / bl.std() * .05)[..., None]; a *= 1 - np.exp(-e / 26.)[..., None] * np.array([.35, .42, .5]); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); ink = (34, 22, 10); F = lambda k, s: ImageFont.truetype(os.path.join(ART, 'IMFeEN%s28P.ttf' % k), s)
    d.rounded_rectangle((34, 34, w - 35, h - 35), 26, outline=ink, width=6); d.rounded_rectangle((50, 50, w - 51, h - 51), 18, outline=ink, width=2)
    def star(cx, cy, r, n=8):
        p = [(cx + (r if k % 2 == 0 else r * .36) * math.cos(math.pi * k / n - math.pi / 2), cy + (r if k % 2 == 0 else r * .36) * math.sin(math.pi * k / n - math.pi / 2)) for k in range(2 * n)]; d.polygon(p, fill=ink)
    star(w / 2, 124, 44); [(star(w / 2 + s * 110, 124, 20), star(w / 2 + s * 180, 124, 12)) for s in (-1, 1)]
    for (t, k, s, y_) in (('THE SKY OVER BOSTON', 'rm', 86, 202), ('at midnight, as the first of November began,', 'it', 60, 336), ('2026', 'rm', 118, 414), ('The night of the first story', 'it', 74, 590)):
        f = F(k, s); x_ = w / 2 - f.getlength(t) / 2; d.text((x_ + 2, y_ + 3), t, font=f, fill=(214, 170, 96)); d.text((x_, y_), t, font=f, fill=ink)
    p = os.path.join(TEX, 'map-plaque.png'); im.save(p); return p

def scroll(r, L, at, rot, m, seed):
    """a rolled chart: a loose coil of paper, open down the middle"""
    rnd = random.Random(seed); n, turns = 44, 2.6; bm = bmesh.new(); rows = []
    for e in (0, 1):
        rows.append([bm.verts.new((r * (.35 + .65 * k / n) * math.cos(turns * 2 * math.pi * k / n), r * (.35 + .65 * k / n) * math.sin(turns * 2 * math.pi * k / n), L * e + rnd.uniform(-.002, .002))) for k in range(n + 1)])
    for k in range(n): bm.faces.new((rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]))
    me = bpy.data.meshes.new('scroll'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('scroll', me); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = rot; me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0016; return o

def rod(a, b, r, m, r2=None, verts=18):
    a, b = Vector(a), Vector(b); d = b - a; o = cyl(r, d.length, tuple((a + b) / 2), m, rot=d.to_track_quat('Z', 'Y').to_euler(), verts=verts, r2=r2, bevel=0); return o


def build():
    reset(); T = gen_textures()
    wall = mat('wall', (.075, .115, .24), rough=.8, tex=T['damask'], scale=.75, amt=.45, sheen=.3, bump=.1); wood = mat('wood', WOOD['col'], rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5); trim = mat('trim', TRIM['col'], rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.17, .09, .045), rough=.4, tex=T['planks'], scale=.32, amt=.55, coat=.35, bump=.15); brass = mat('brass', (.7, .48, .19), metal=1, rough=.28, tex=T['scratch'], scale=3, amt=.15); gilt = mat('gilt', (.55, .37, .14), metal=.9, rough=.38, tex=T['scratch'], scale=2, amt=.3)
    before = set(bpy.data.objects); room_shell_gaps(W, D, Hh, wall, wood, floor, mat('c0', (.03, .035, .06), rough=.9), trim, dado=1.0, rail=2.86, gaps={'back': [(-.575, .575, 2.32)]}); shell = [o for o in bpy.data.objects if o not in before]
    FY, RX, BY, LX = D / 2, W / 2, -D / 2, -W / 2
    # ---------------------------------------------------------------- the ceiling: the sky, in a gilt frame
    q = W / 2 - .2; me = bpy.data.meshes.new('sky'); me.from_pydata([(-q, -q, Hh - .012), (-q, q, Hh - .012), (q, q, Hh - .012), (q, -q, Hh - .012)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))): uv.data[i].uv = c                                       # by position: +x (south) to the picture's right, +y (east) to its top
    so = bpy.data.objects.new('sky', me); bpy.context.collection.objects.link(so); me.materials.append(imgmat('sky', os.path.join(ART, 'sky-ceiling.png'), rough=.75)); M.hot('sky', so)
    for (s, i) in ((1, 0), (1, 1), (-1, 0), (-1, 1)): shell.append(box((W - .36, .07, .05) if i else (.07, W - .5, .05), (0, s * (q - .03), Hh - .03) if i else (s * (q - .03), 0, Hh - .031), gilt, .015))
    # ---------------------------------------------------------------- the floor: the compass, turned so that its north is the house's north (-x)
    bg = plane_img(compass_png(), 3.0, 2.6, (0, 0, .012), (0, 0, math.pi / 2), name='compass', rough=.95); bg.data.materials[0].name = 'compass'; M.hot('compass', bg)
    # ---------------------------------------------------------------- ahead (east): the great chart, with a brass lamp-rail over it
    x, z, w, h = CH
    mid = lambda o: sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)                   # (box() moves its origin to the room's middle)
    for o in [o for o in shell if abs(mid(o).z - 2.86) < .002 and mid(o).y > FY - .05]: shell.remove(o); bpy.data.objects.remove(o)                 # the picture rail stops at the chart's frame
    for s in (-1, 1): shell.append(box((W / 2 - w / 2 - .098, .035, .035), (s * (W / 2 + w / 2 + .098) / 2, FY - .018, 2.86), trim, .008))
    picture('chart', os.path.join(ART, 'chart-newengland.png'), w, h, (x, FY, z), 'front', gilt, border=.1)
    px_, pz, pw, ph = PLQ; plate = mat('plaquebrass', (.5, .34, .12), metal=.6, rough=.35); pq = [box((pw + .05, .018, ph + .05), (px_, FY - .0095, pz), wood, .006), box((pw + .004, .006, ph + .004), (px_, FY - .0215, pz), plate, .0015)]; f_ = plane_img(plaque_png(), pw, ph, (px_, FY - .0252, pz), (math.pi / 2, 0, 0), name='plaque', rough=.4); f_.data.materials[0].name = 'plaque'; pq.append(f_)
    pq += [sph(.0055, (px_ + sx * (pw / 2 - .008), FY - .025, pz + sz * (ph / 2 - .008)), brass, (1, .6, 1)) for sx in (-1, 1) for sz in (-1, 1)]; M.hot('plaque', *pq)
    # ---------------------------------------------------------------- left (north): three sea charts, gas between them; the chest, the barrel, the telescope
    for (n, f, y, w) in (('charts0', 'chart-islands.png', -1.52, .9), ('charts1', 'chart-desbarres-1775.jpg', 0, 1.27), ('charts2', 'chart-capeann.png', 1.52, .9)): picture(n, os.path.join(ART, f), w, w / (1.482 if n == 'charts1' else 1.06), (LX, y, 1.98), 'left', wood, border=.06); bpy.data.materials['pic-' + n].name = 'pic-sea' + n[-1]
    shade = glow('glow_sconce_shade', (.95, .9, .78), (1, .78, .5), 2.2)
    for k, y in enumerate((-.86, .86)): M.hot('sconce%d' % k, *sconce((LX + .006, y, 1.86), (1, 0), brass, shade, 'L_sconce%d' % k))
    leather = mat('strap', (.12, .06, .03), rough=.6, tex=T['nap'], scale=3, amt=.3); plank = mat('chestwood', (.16, .085, .045), rough=.6, tex=T['woodv'], scale=1.4, amt=.6, coat=.1, bump=.2); ironm = mat('iron', (.07, .065, .06), metal=.8, rough=.5, tex=T['stone'], scale=4, amt=.4)
    cx, cy = LX + .36, -.62; ch = [box((.5, 1.05, .4), (cx, cy, .25), plank, .01), box((.54, 1.09, .06), (cx, cy, .08), wood, .012)]                                                    # a sailor's chest: canted, iron-strapped, rope beckets
    bm = bmesh.new(); prof = [(-.265, .455), (.265, .455), (.265, .5), (.2, .545), (0, .56), (-.2, .545), (-.265, .5)]; e = [[bm.verts.new((cx + a, cy + s * .54, b)) for (a, b) in prof] for s in (-1, 1)]
    for i in range(len(prof)): bm.faces.new((e[0][i], e[0][(i + 1) % len(prof)], e[1][(i + 1) % len(prof)], e[1][i]))
    bm.faces.new(e[0][::-1]); bm.faces.new(e[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('lid'); bm.to_mesh(me); bm.free(); lid = bpy.data.objects.new('lid', me); bpy.context.collection.objects.link(lid); me.materials.append(plank); bv = lid.modifiers.new('b', 'BEVEL'); bv.width = .006; ch.append(lid)
    for y in (-.36, .36): ch.append(box((.006, .05, .4), (cx + .2525, cy + y, .25), ironm, .001)); ch.append(box((.006, .05, .05), (cx + .268, cy + y, .478), ironm, .001)); ch.append(box((.4, .05, .006), (cx, cy + y, .5585), ironm, .001)); [ch.append(sph(.008, (cx + .257, cy + y, zz), ironm)) for zz in (.12, .22, .32, .42)]
    ch += [box((.008, .11, .13), (cx + .253, cy, .385), ironm, .002), box((.01, .045, .1), (cx + .268, cy, .44), ironm, .002), cyl(.006, .006, (cx + .259, cy, .36), mat('hole', (.01, .01, .01), rough=1), rot=(0, math.pi / 2, 0), verts=12, bevel=0)]
    rope = mat('rope', (.42, .32, .19), rough=.95)
    for s in (-1, 1):
        pts = [(cx + .11 * math.sin(a), cy + s * (.525 + .035 * math.cos(a) ** 2 + .01), .38 - .09 * math.cos(a)) for a in np.linspace(-1.35, 1.35, 11)]; ch += [rod(a, b, .011, rope, verts=8) for a, b in zip(pts, pts[1:])] + [box((.03, .02, .06), (cx + sx * .115, cy + s * .53, .37), plank, .004) for sx in (-1, 1)]
    M.hot('chest', *ch)
    bx, by = LX + .42, -1.98; prof = [(.19, 0), (.225, .12), (.243, .28), (.245, .36), (.238, .48), (.215, .62), (.195, .72), (.178, .72), (.195, .6), (.2, .3)]; br = [lathe(prof, (bx, by, 0), mat('staves', (.2, .115, .06), rough=.65, tex=T['planks'], scale=1.6, amt=.6, bump=.25), segs=48)]                       # the barrel, hooped, and the charts in it
    for (zz, r) in ((.05, .205), (.16, .234), (.52, .236), (.66, .21)): br.append(lathe([(r + .001, 0), (r + .006, .002), (r + .006, .03), (r + .001, .032)], (bx, by, zz), ironm, segs=48))
    rnd = random.Random(5); papers = [mat('cpaper%d' % k, c, rough=.85, tex=T['nap'], scale=1.5, amt=.2) for k, c in enumerate(((.66, .56, .38), (.58, .47, .3), (.72, .64, .47)))]
    for k in range(9):
        a = k * 2.4; rr = .035 + .1 * math.sqrt(k / 9); br.append(scroll(rnd.uniform(.024, .038), rnd.uniform(.72, .98), (bx + rr * math.cos(a), by + rr * math.sin(a), .3), (rnd.uniform(-.1, .1) - .5 * rr * math.sin(a), .5 * rr * math.cos(a) + rnd.uniform(-.05, .1), a), papers[k % 3], k))
    M.hot('barrel', *br)
    tx, ty, tz = -1.35, 1.35, 1.22; tube = mat('tubebrass', (.72, .5, .2), metal=1, rough=.2, tex=T['scratch'], scale=4, amt=.1); dv = Vector((.55, .8, .3)).normalized(); c0 = Vector((tx, ty, tz + .1)); al = lambda t: tuple(c0 + dv * t)                 # a harbour telescope, pointing out to sea (east), a little up
    te = [rod(al(-.42), al(.5), .04, tube, .052, 32), rod(al(.47), al(.6), .06, tube, None, 32), rod(al(.585), al(.605), .064, brass, None, 32), rod(al(-.55), al(-.4), .031, brass, None, 28), rod(al(-.66), al(-.53), .024, tube, None, 24), rod(al(-.69), al(-.65), .034, brass, None, 24), rod(al(-.44), al(-.4), .046, brass, None, 28), rod(al(.0), al(.04), .053, brass, None, 28)]
    te.append(cyl(.024, .1, (tx, ty, tz + .02), brass, verts=20)); te.append(lathe([(.05, 0), (.055, .02), (.05, .05), (.03, .07)], (tx, ty, tz - .08), brass, segs=28)); fp = Vector(al(-.2)) + Vector((0, 0, .075)); te.append(rod(tuple(fp - dv * .12), tuple(fp + dv * .16), .013, brass)); te += [rod(tuple(fp + dv * s), tuple(fp + dv * s - Vector((0, 0, .04))), .005, brass, verts=8) for s in (-.06, .1)]
    for k in range(3):
        a = k * 2.0944 + .9; u = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-u.y, u.x, 0)); top = Vector((tx, ty, tz - .06)) + u * .045; foot = Vector((tx, ty, .012)) + u * .46; mid = top.lerp(foot, .55)
        te += [rod(tuple(top + sd * s * .022), tuple(mid + sd * s * .016), .011, wood, verts=10) for s in (-1, 1)]; te.append(rod(tuple(top.lerp(foot, .48)), tuple(foot), .0135, wood, .010, 12)); te.append(rod(tuple(foot + Vector((0, 0, .05))), tuple(foot - Vector((0, 0, .012))), .013, brass, .004, 12)); te.append(rod(tuple(mid - sd * .024), tuple(mid + sd * .024), .009, brass, verts=10))
        h_ = top.lerp(foot, .62); te.append(rod(tuple(h_), (tx, ty, h_.z - .02), .004, brass, verts=8))
    M.hot('telescope', *te)
    # ---------------------------------------------------------------- right (south): the souvenir cabinet, its shelves waiting; the globe
    y0, w, zs = SH; X = RX; z0, z1 = 1.02, 2.3; back = mat('velvet', (.09, .012, .02), rough=.95, sheen=.6, tex=T['nap'], scale=2, amt=.3); sh = [box((.02, w, z1 - z0), (X - .012, y0, (z0 + z1) / 2), back, 0)]
    for s in (-1, 1): sh.append(box((.24, .035, z1 - z0), (X - .121, y0 + s * (w / 2 + .0175), (z0 + z1) / 2), wood, .005))
    for t in zs: sh.append(box((.215, w, .022), (X - .131, y0, t - .011), wood, .004))
    sh += [box((.3, w + .16, .045), (X - .151, y0, z1 + .0225), wood, .012), box((.27, w + .11, .03), (X - .136, y0, z1 - .0152), wood, .006), box((.27, w + .11, .03), (X - .136, y0, z0 - .012), wood, .008)]
    for s in (-1, 1): sh.append(box((.18, .03, .16), (X - .092, y0 + s * w * .36, z0 - .107), wood, .02))
    lab = plane_img(M.label_png('SOUVENIRS', None, bg=(206, 164, 84), fg=(40, 22, 8), w=300, h=66), .3, .066, (X - .2735, y0, z1 - .0152 - .055), (math.pi / 2, 0, -math.pi / 2), name='label-souvenirs'); sh += [box((.006, .32, .08), (X - .2695, y0, z1 - .07), brass, .001), box((.02, .34, .1), (X - .256, y0, z1 - .0705), wood, .004)]; sh.append(lab)
    M.hot('shelves', *sh)
    M.hot('globe', *HP.globe(RX - .7, 1.45, wood, brass))
    # ---------------------------------------------------------------- behind (west): the door, the plan chest with the ship in her bottle and the lantern, the tide tables
    door(BY, 'x', 0, .95, 2.2, mat('dbl', (.15, .07, .035), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.5), trim, brass, 'door')
    px, py = 1.68, BY + .42; M.hot('plan', *PF.panel_case((1.25, .74, .94), (px, py, 0), math.pi, wood, cols=1, rows=8, kind='drawers', pull_m=brass, cornice=.03, plinth=.08, label_m=mat('drawerlabel', (.78, .7, .52), rough=.9)))
    top = max((o.matrix_world @ Vector(c)).z for o in M.HOT['plan'] for c in o.bound_box); print('the plan chest is', round(top, 3), 'high')
    import room3d_study as RS
    b4 = set(bpy.data.objects); RS.ship_in_bottle(0, 0, 0, mat('bottleglass', (.85, .95, .9), rough=.02, transmission=1)); ship = [o for o in bpy.data.objects if o not in b4]; bpy.context.view_layer.update()
    m4 = Matrix.Translation((px + .2, py + .12, top)) @ Matrix.Rotation(-math.pi / 2 + .2, 4, 'Z') @ Matrix.Scale(1.45, 4)
    for o in ship: o.matrix_world = m4 @ o.matrix_world
    M.hot('ship', *ship)
    lx, ly = px - .42, py - .02; lg = glow('glow_lamp_flame', (1, .8, .5), (1, .66, .3), 4.); L = [lathe([(.075, 0), (.078, .015), (.07, .03), (.07, .055), (.055, .065)], (lx, ly, top), tube, segs=32), lathe([(.06, 0), (.075, .012), (.07, .03), (.035, .07), (.03, .1), (.042, .105), (.042, .115), (0, .125)], (lx, ly, top + .225), tube, segs=32)]                 # a ship's lantern
    for k in range(4): a = k * math.pi / 2 + .5; L.append(cyl(.0045, .17, (lx + .064 * math.cos(a), ly + .064 * math.sin(a), top + .145), tube, verts=8, bevel=0))
    L.append(lathe([(.0545, 0), (.058, .08), (.0545, .16)], (lx, ly, top + .065), mat('lanternglass', (.95, .97, .95), rough=.04, transmission=1), segs=32)); fl = sph(.011, (lx, ly, top + .135), lg, (1, 1, 2.1)); fl.visible_shadow = False; L.append(fl); L.append(cyl(.012, .05, (lx, ly, top + .09), brass, verts=14))
    pts = [(lx + .07 * math.cos(a), ly, top + .3 + .075 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]; L += [rod(a, b, .003, tube, verts=6) for a, b in zip(pts, pts[1:])]; M.hot('lantern', *L); light('L_lamp', (lx, ly, top + .15), 11, (1, .68, .36), .025)
    M.hot('dividers', rod((px - .12, py + .16, top + .004), (px - .02, py + .3, top + .004), .0025, brass, .001, 8), rod((px - .12, py + .16, top + .004), (px - .16, py + .32, top + .004), .0025, brass, .001, 8), sph(.008, (px - .12, py + .16, top + .008), brass))
    picture('tides', os.path.join(ART, 'tides-1910.png'), .6, .84, (-1.45, BY, 1.72), 'back', wood, border=.055)
    globe = glow('glow_gas_globe', (.95, .9, .78), (1, .78, .5), 2.5); gasolier((0, 0, 2.42), brass, globe, Hh, watts=46)
    # where the calendar's things go: pins on the chart, souvenirs on the shelves (x, y, z in the room; the page dates them)
    cxm, czm, cw, chh = CH; info = {'pins': {k: [round(cxm + (u - .5) * cw, 4), round(FY - .024, 4), round(czm + (.5 - v) * chh, 4)] for k, (u, v) in P.items()}, 'souvenirs': {'x': round(X - .13, 3), 'from': round(y0 + w / 2 - .1, 3), 'to': round(y0 - w / 2 + .1, 3), 'tops': list(zs)}}; bpy.context.scene['info'] = json.dumps(info)
    boxes_from_hot(M, skip=('compass', 'sky', 'door', 'charts1', 'charts2', 'charts0')); t_ = json.loads(bpy.context.scene['taps'])
    for k, (y, w_) in enumerate(((-1.52, .9), (0, 1.27), (1.52, .9))): t_['charts%d' % k] = [LX - .02, LX + .08, y - w_ / 2 - .07, y + w_ / 2 + .07, 1.48, 2.48]
    t_['compass'] = [-1.3, 1.3, -1.5, 1.5, -.01, .03]; t_['sky'] = [-2.3, 2.3, -2.3, 2.3, Hh - .04, Hh]; bpy.context.scene['taps'] = json.dumps(t_)
    finish(shell, None)


if __name__ == '__main__':
    main(build, __doc__)
