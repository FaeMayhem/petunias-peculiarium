"""The bathroom, rebuilt in 3D (16 Dec 2026, Marie: "a 1920s style tiled bathroom, with specific interest in doing homage to the
green bathroom in The Shining"; a homage, not a copy of the set). Mint-to-bilious green subway tile to shoulder height with a black
border, a hexagon mosaic floor, nickel fittings, a hard overhead light a little too bright, warm candles to answer it.

Ahead: the claw-foot tub under a ring rail and a big rain shower head, its curtain bunched at one end; candles on the rim;
botanical plates either side; a shelf of bath oils. Left: the water closet with its high cistern and chain, a small frosted
window, the copper geyser. Right: the washstand and the mirror you write in, towels on a rail, a shelf with soap and a razor.
Behind: the console table (flowers, oils, towels; the jar goes here when you lift it out), a little sea painting, the door,
the dressing gown, the linen basket.

Anchors for the moving pieces: a-gflame, a-chain, a-stream, a-surface, a-steam, a-jarin, a-jarout, a-pour, a-basin, a-bowl (the
toilet, where the tentacle comes up), a-drain (the tub, where the snake comes up), a-curtain (where the spiders run down).
Run:  python3 tools/room3d_bath.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py bath
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import house_props2 as HP                  # 23 Dec 2026: the last primitive props remade (Marie: scan the house for anything that escaped)
QUICK = '--quick' in sys.argv
from PIL import Image, ImageDraw

ROOM = 'bath'
W, D, Hh = 4.4, 4.4, 3.2
EYE = (0, 0, 1.55)

def anchor(key, size, loc):
    o = box(size, loc, None, 0); o.hide_render = True; hot(key, o); return o
def subway_png():
    im = Image.new('RGB', (1024, 1024), (40, 70, 52)); d = ImageDraw.Draw(im); rnd = random.Random(2)
    for r in range(32):
        off = 0 if r % 2 else 64
        for c in range(-1, 9):
            g = rnd.randint(-8, 8); d.rectangle((c * 128 + off + 3, r * 32 + 3, c * 128 + off + 125, r * 32 + 29), fill=(120 + g, 178 + g, 128 + g))
    p = os.path.join(TEX, 'subway.png'); im.save(p); return p
def hex_png():
    """white hexagon mosaic with black rosettes, seamless: 32 columns across, 36 rows down"""
    NX, NY = 32, 36; sx = 32.0; r = sx / math.sqrt(3); sy = 1.5 * r; Wd, Ht = int(NX * sx), int(round(NY * sy))
    im = Image.new('RGB', (Wd, Ht), (40, 44, 40)); d = ImageDraw.Draw(im); rnd = random.Random(5)
    shade = {(i, j): 226 + rnd.randint(-8, 4) for i in range(NX) for j in range(NY)}
    def black(i, j):                                                       # a rosette: a centre and its six neighbours, every 8 x 6
        i, j = i % NX, j % NY; ci, cj = (i // 8) * 8 + 4, (j // 6) * 6 + 3
        if (i, j) == (ci, cj): return True
        if j == cj and abs(i - ci) == 1: return True
        if abs(j - cj) == 1: return i - ci in (0, 1)                     # cj is an odd (shifted) row: its neighbours above and below are i and i + 1
        return False
    for j in range(-1, NY + 1):
        for i in range(-1, NX + 1):
            cx = i * sx + (j % 2) * sx / 2; cy = j * sy
            col = (24, 28, 24) if black(i, j) else (shade[(i % NX, j % NY)],) * 3
            d.polygon([(cx + (r - 1.8) * math.cos(math.pi / 3 * k + math.pi / 6), cy + (r - 1.8) * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)], fill=col)
    p = os.path.join(TEX, 'hex.png'); im.save(p); return p

def build():
    s = reset(); T = gen_textures()
    tile = img_wall_mat(subway_png(), .7, rough=.12, coat=.8)
    upper = mat('upper', (.55, .62, .45), rough=.8, tex=T['plaster'], scale=.6, amt=.2)
    floor = img_floor_mat(hex_png(), .9, rough=.15, coat=.6)
    ceil = mat('ceil', (.75, .76, .68), rough=.9, tex=T['plaster'], scale=.5, amt=.2)
    black = mat('blacktile', (.02, .03, .025), rough=.1, coat=.9)
    nickel = mat('nickel', (.8, .8, .78), metal=1, rough=.12)
    porcelain = mat('porcelain', (.93, .93, .9), rough=.08, coat=1)
    wood = mat('wood', (.25, .14, .07), rough=.4, tex=T['woodv'], scale=1, amt=.4, coat=.4)
    copper = mat('copper', (.75, .35, .2), metal=1, rough=.22)
    # walls: tile to shoulder height with a black border, then pale green paint
    room_shell(W, D, Hh, upper, tile, floor, ceil, black, dado=1.6, rail=2.4, wains_panels=False)
    # ---------------------------------------------------------------- ahead: the tub, the shower, the curtain
    FY = D / 2
    tb = [lathe([(.0, 0), (.32, .02), (.36, .25), (.38, .55), (.4, .58)], (0, FY - .45, .18), porcelain, segs=48)]
    tb[0].scale = (2.1, 1, 1)
    for sx in (-.6, .6):
        for sy in (-.22, .22): tb.append(sph(.06, (sx, FY - .45 + sy, .1), mat('brassfoot', (.75, .55, .2), metal=1, rough=.25), (1, 1, 1.4)))
    tb.append(box((1.4, .55, .02), (0, FY - .45, .62), mat('tubinside', (.88, .9, .88), rough=.1), 0))
    hot('tub', *tb)
    anchor('a-surface', (1.4, .5, .02), (0, FY - .45, .66)); anchor('a-steam', (1.5, .02, .7), (0, FY - .5, 1.1)); anchor('a-drain', (.12, .1, .02), (-.55, FY - .45, .64))
    anchor('a-jarin', (.35, .02, .5), (-.1, FY - .4, .9))
    fx = [cyl(.025, .3, (.72, FY - .15, .95), nickel), cyl(.02, .2, (.72, FY - .25, 1.1), nickel, rot=(math.pi / 2, 0, 0))]
    for sx in (-.08, .08): fx.append(cyl(.03, .04, (.72 + sx, FY - .12, 1.0), porcelain, rot=(math.pi / 2, 0, 0)))
    anchor('a-stream', (.03, .02, .35), (.72, FY - .33, .85))
    sh = [cyl(.015, 2.0, (.75, FY - .1, 1.4), nickel), cyl(.012, .5, (.75, FY - .35, 2.42), nickel, rot=(math.pi / 2, 0, 0)), cyl(.16, .03, (.75, FY - .6, 2.38), nickel)]
    for k in range(32):
        a = k * 2 * math.pi / 32; sh.append(box((.03, .01, .03), (.75 + .3 * math.cos(a) * 3, FY - .45 + .3 * math.sin(a), 2.55), nickel, 0)) if False else None
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.014, major_segments=64, minor_segments=8, location=(0, FY - .45, 2.55))
    rg = bpy.context.active_object; rg.scale = (.98, .45, 1); rg.data.materials.append(nickel); bpy.ops.object.shade_smooth(); rail = [rg]
    rail.append(cyl(.012, 1.9, (0, FY - .02, 2.55), nickel, rot=(0, math.pi / 2, 0)))
    cur = []
    cm_ = mat('curtain', (.62, .8, .66), rough=.5, sheen=.3)
    # the curtain (20 Dec: the stiff panels read as cardboard): thin cloth hung from the ring rail, bunched in soft pleats at one end
    import bmesh
    bm = bmesh.new(); na, nz = 90, 30; rows = []
    for j in range(nz + 1):
        z = 2.53 - j / nz * 1.75; row = []
        for i in range(na + 1):
            t = i / na; a = math.pi * (.6 + .42 * t)
            pleat = .045 * math.sin(t * 46) * (1 - .3 * j / nz)
            x = -(.98 + pleat) * math.cos(a); y = FY - .45 - (.44 + pleat * .6) * math.sin(a)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for j in range(nz):
        for i in range(na): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new('curtain'); bm.to_mesh(me); co = bpy.data.objects.new('curtain', me); bpy.context.collection.objects.link(co)
    for pg in me.polygons: pg.use_smooth = True
    me.materials.append(mat('curtain', (.62, .8, .66), rough=.55, sheen=.5, transmission=.25))
    co.modifiers.new('thick', 'SOLIDIFY').thickness = .004
    cur.append(co)
    hot('shower', *(fx + sh + rail + cur)); anchor('a-curtain', (.02, .5, 1.6), (-.95, FY - .65, 1.5))
    cd = []
    for k, (x, h) in enumerate(((-.8, .18), (-.7, .12), (.9, .15))):
        cd.append(cyl(.025, h, (x, FY - .2, .72 + h / 2), mat('wax', (.92, .88, .76), rough=.5)))
        cd.append(sph(.01, (x, FY - .2, .72 + h + .02), mat('flame', (1, .7, .3), emit=((1, .6, .2), 30)), (1, 1, 2.2))); point((x, FY - .22, .72 + h + .04), 2.5, (1, .6, .28), .01)
        lamp_at('candle', (x, FY - .2, .72 + h + .02), .6)
    hot('candles', *cd)
    for k, (x, nm) in enumerate(((-1.5, 'foxglove'), (1.5, 'nightshade'))):
        im = Image.new('RGB', (300, 420), (236, 230, 210)); d = ImageDraw.Draw(im)
        d.line((150, 400, 150, 60), fill=(60, 100, 50), width=6)
        for j in range(9):
            y = 80 + j * 34; c = (150, 60, 140) if nm == 'foxglove' else (30, 20, 40)
            d.ellipse((150 - 26 + (j % 2) * 18, y, 150 + 4 + (j % 2) * 18, y + 30), fill=c)
            d.ellipse((150 - 60, y + 10, 150 - 20, y + 26), fill=(80, 130, 60))
        p = os.path.join(TEX, 'plate-%s.png' % nm); im.save(p)
        frame_pic(p, .45, .62, (x, FY - .03, 2.15), (math.pi / 2, 0, 0), wood, name='plate%d' % (k + 1), border=.04)
    ol = [box((1.0, .15, .03), (0, FY - .08, 1.95), wood, .006)]
    for k in range(6): ol.append(bottle((-.4 + k * .16, FY - .1, 1.965), [(.03, 0), (.035, .08), (.012, .12), (.012, .15), (0, .15)], mat('og%d' % k, [(.9, .4, .6), (.5, .4, .9), (.9, .8, .3), (.4, .8, .6), (.9, .5, .3), (.5, .3, .15)][k], rough=.03, transmission=.8))[0])
    hot('oils', *ol)
    # ---------------------------------------------------------------- left: the WC, the frosted window, the geyser
    LX = -W / 2
    wc = [lathe([(.12, 0), (.15, .1), (.2, .38), (.23, .42)], (LX + .4, -1.4, 0), porcelain), box((.42, .5, .04), (LX + .4, -1.4, .44), wood, .02)]
    wc[0].scale = (1, 1.25, 1)
    wc.append(box((.45, .2, .3), (LX + .12, -1.4, 2.25), wood, .02)); wc.append(cyl(.025, 1.7, (LX + .15, -1.4, 1.35), copper))
    hot('wc', *wc); anchor('a-chain', (.02, .02, 1.0), (LX + .28, -1.25, 1.75)); anchor('a-bowl', (.02, .35, .2), (LX + .4, -1.4, .6))
    hot('a-chain2', cyl(.004, 1.0, (LX + .28, -1.25, 1.75), nickel), sph(.03, (LX + .28, -1.25, 1.22), porcelain))
    window(LX, 'y', -.05, .55, .8, 1.75, mat('wframe', (.9, .9, .85), rough=.4), name='window')
    hot('window', box((.01, .5, .75), (LX + .06, -.05, 2.15), mat('frost', (.85, .9, .85), rough=.6, transmission=.4), 0))
    gy = [cyl(.18, .9, (LX + .25, 1.35, 1.7), copper), lathe([(.18, 0), (.0, .15)], (LX + .25, 1.35, 2.15), copper), cyl(.03, .5, (LX + .25, 1.35, 1.0), copper)]
    gy.append(plane_img(label_png('LIGHT WITH', 'CAUTION', bg=(200, 180, 120), fg=(90, 20, 10), w=240, h=110), .2, .09, (LX + .44, 1.35, 1.55), (math.pi / 2, 0, math.pi / 2)))
    hot('geyser', *gy); anchor('a-gflame', (.02, .14, .12), (LX + .43, 1.35, 1.3))
    # ---------------------------------------------------------------- right: the washstand and mirror, the towels, the shelf
    RX = W / 2
    ws = [lathe([(.08, 0), (.06, .1), (.05, .7), (.25, .82), (.28, .86)], (RX - .3, .2, 0), porcelain), cyl(.02, .12, (RX - .1, .2, .95), nickel, rot=(0, math.pi / 2 + .3, 0))]
    ws.append(lathe([(.06, 0), (.08, .1), (.05, .2), (.07, .28)], (RX - .35, .45, .86), porcelain))
    hot('washstand', *ws); anchor('a-basin', (.02, .4, .06), (RX - .3, .2, .86)); anchor('a-pour', (.02, .1, .12), (RX - .4, .38, 1.06))
    mr = [box((.02, .9, 1.0), (RX - .04, .2, 1.75), mat('mirror', (.85, .87, .88), metal=1, rough=.02), .004), box((.02, .98, 1.08), (RX - .015, .2, 1.75), nickel, .006)]
    hot('mirror', mr[0]); hot('mirrorframe', *mr)
    tw = [cyl(.015, .9, (RX - .12, -1.45, 1.4), nickel, rot=(math.pi / 2, 0, 0))]
    for k, c in enumerate(((.95, .93, .9), (.55, .08, .1), (.85, .82, .7))):   # folded over the rail, the two falls hanging unevenly, a woven stripe
        tm = mat('towel%d' % k, c, rough=.95, sheen=.5, tex=T['nap'], scale=5, amt=.4, bump=.4)
        tw += HP.towel_over_rail(RX - .12, -1.75 + k * .3, 1.4, .26, .62 - .06 * k, .4, tm, mat('towelst%d' % k, (.55, .08, .1) if k != 1 else (.9, .88, .84), rough=.9), face=math.pi / 2, seed=k)
    hot('towels', *tw)
    sf = [box((.18, .7, .03), (RX - .09, 1.45, 1.35), porcelain, .006), box((.1, .07, .04), (RX - .1, 1.25, 1.385), mat('soap', (.8, .5, .4), rough=.5), .01),
          box((.02, .14, .02), (RX - .1, 1.45, 1.38), nickel, .002), cyl(.025, .1, (RX - .1, 1.65, 1.415), mat('laud', (.4, .2, .08), rough=.05, transmission=.8))]
    hot('shelf', *sf)
    # ---------------------------------------------------------------- behind: the console, the painting, the door, the gown, the basket
    BY = -D / 2
    cs = [box((1.0, .4, .05), (1.35, BY + .25, .85), wood, .01)] + [lathe([(.02, 0), (.025, .4), (.018, .82)], (1.35 + sx, BY + .25 + sy, 0), wood) for sx in (-.42, .42) for sy in (-.15, .15)]
    for k in range(3): cs.append(box((.3, .3, .06), (1.15, BY + .25, .15 + k * .07), mat('ft%d' % k, [(.95, .93, .9), (.6, .85, .65), (.9, .75, .8)][k], rough=.95, sheen=.5), .02))
    cs.append(lathe([(.05, 0), (.07, .1), (.04, .18)], (1.6, BY + .25, .875), mat('vase', (.8, .8, .9), rough=.05, transmission=.7)))
    for k in range(6): cs.append(sph(.04, (1.6 + .05 * math.cos(k), BY + .25 + .05 * math.sin(k), 1.13 + .03 * (k % 2)), mat('fl%d' % k, [(.9, .3, .4), (.95, .8, .9)][k % 2], rough=.8)))
    hot('console', *cs); anchor('a-jarout', (.25, .02, .3), (1.1, BY + .3, 1.02))
    im = Image.new('RGB', (360, 260), (60, 50, 70)); d = ImageDraw.Draw(im)
    for y in range(130): c = int(60 + y * .9); d.line((0, y, 360, y), fill=(c + 60, c, c + 20))
    d.rectangle((0, 130, 360, 260), fill=(30, 40, 60)); d.polygon([(250, 130), (262, 100), (264, 130)], fill=(20, 20, 26)); p = os.path.join(TEX, 'sea.png'); im.save(p)
    frame_pic(p, .5, .36, (1.35, BY + .03, 1.65), (math.pi / 2, 0, math.pi), mat('gilt', (.7, .5, .2), metal=.9, rough=.3), name='painting', border=.04)
    door(BY, 'x', 0, .9, 2.1, mat('door', (.85, .85, .8), rough=.4, coat=.4), wood, nickel, 'door')
    gw = hung_coat((-.8, BY + .2, 1.9), (.4, .06, .12), length=1.3, sleeves=True, sheen=.9, facing=math.pi)
    hot('gown', *gw)
    hot('basket', lathe([(.18, 0), (.22, .45), (.23, .5)], (-1.6, BY + .35, 0), mat('wicker', (.55, .42, .25), rough=.9, tex=T['nap'], scale=6, amt=.5)))
    # ---------------------------------------------------------------- light: the hard overhead, the candles
    ov = [cyl(.01, .5, (0, 0, Hh - .25), nickel), lathe([(.0, -.02), (.16, 0), (.2, .06), (.05, .15)], (0, 0, Hh - .65), mat('opal', (.95, .95, .9), rough=.3, transmission=.4, emit=((1, .95, .85), 1.6)))]
    point((0, 0, Hh - .7), 110, (1, .98, .9), .1); lamp_at('gas', (0, 0, Hh - .6), 1.1); hot('light', *ov)
    area((0, 0, Hh - .1), 60, 3, (.95, 1, .92))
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
