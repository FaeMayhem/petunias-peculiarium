"""Small things that were still flat drawings in the house, modelled in 3D (17 Dec 2026, Marie: "Scan the entire build for flat items.
I don't want flat items where they shouldn't be flat.")
  vials:      the four hidden glowing vials in the study (house.js VIALS)  -> assets/house/vial-<name>.png
  souvenirs:  the nine souvenirs on the map room shelf (rooms.js SOUV)    -> assets/rooms/souv-<n>.png
   python3 tools/props_curios3d.py [vial-nightshade souv-0 ...] [--quick]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
from PIL import Image, ImageDraw, ImageFont
import bmesh

SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'; SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SERIF_I = '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-BoldItalic.ttf'
def bgr(im): a = np.array(im.convert('RGB')); return a[:, :, ::-1].copy()
def card_mat(name, im, rough=.8): return imgmatc(name, bgr(im), rough=rough)
def cloth_mesh(name, w, h, nx, ny, fn, m):
    """a grid sheet whose points are placed by fn(u, v) -> (x, y, z)"""
    verts = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new(); k = 0
    for p_ in me.polygons:
        for li in p_.loop_indices: vi = me.loops[li].vertex_index; uv.data[li].uv = ((vi % (nx + 1)) / nx, (vi // (nx + 1)) / ny)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    for p_ in me.polygons: p_.use_smooth = True
    return o

# ------------------------------------------------------------------------------------------------ the hidden vials
VIALS = {'nightshade': (.58, .28, 1.), 'donot': (.52, .88, .31), 'laudanum': (1., .37, .65), 'prussian': (.24, .53, 1.)}
def vial(name):
    def fn():
        col = VIALS[name]; s = reset()
        gl = glass((.92, .96, .97), rough=.04)
        o = lathe([(0, 0), (.012, 0), (.016, .004), (.016, .045), (.012, .055), (.006, .062), (.006, .075), (.0075, .078), (0, .078)], (0, 0, 0), gl, segs=40)
        o.modifiers.new('s', 'SOLIDIFY').thickness = .0012
        lathe([(0, .002), (.0145, .002), (.0145, .036), (0, .036)], (0, 0, 0), mat('potion_' + name, tuple(c * .8 for c in col), rough=.1, emit=(col, 1.2)), segs=32)
        lathe([(0, .07), (.0058, .07), (.0068, .088), (0, .09)], (0, 0, 0), mat('cork', (.5, .33, .18), rough=.85, tex=TX['nap'], scale=30, amt=.4), segs=20)
        cyl(.0003, .03, (.0, -.017, .062), mat('string', (.7, .62, .45), rough=.9), rot=(.2, 0, 0), verts=6)
        P.plane(.014, .01, (0, -.0165, .04), (math.pi / 2, 0, 0), mat('vlabel', (.9, .85, .7), rough=.9))
        floor_shadow()
        shoot(s, 'assets/house/vial-%s.png' % name, elev=8, target=((64, 128), (4, 4, 60, 124)))
    return fn

# ------------------------------------------------------------------------------------------------ the map room souvenirs
def souv_dance():
    s = reset()
    im = Image.new('RGB', (300, 420), (239, 228, 200)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 291, 411), outline=(138, 106, 58), width=4)
    d.text((150, 46), 'PICKWICK CLUB', font=ImageFont.truetype(SERIF_B, 26), fill=(90, 50, 30), anchor='mm'); d.text((150, 80), '1925', font=ImageFont.truetype(SERIF, 22), fill=(90, 50, 30), anchor='mm')
    f = ImageFont.truetype(SERIF_I, 22)
    for k, (dn, who) in enumerate((('1. Fox Trot', 'J. M.'), ('2. Waltz', 'R. D.'), ('3. Tango', 'E. F.'), ('4. Charleston', ''))):
        y = 140 + k * 62; d.text((24, y), dn, font=f, fill=(70, 40, 25)); d.line((170, y + 26, 276, y + 26), fill=(138, 106, 58), width=2)
        if who: d.text((180, y), who, font=ImageFont.truetype(SERIF_I, 24), fill=(60, 60, 70))
    tilt = math.radians(-14)
    box((.06, .0015, .084), (0, .0009, .042), mat('dback', (.86, .8, .66), rough=.8), 0, rot=(tilt, 0, 0))
    P.plane(.06, .084, (0, -.0008 - .042 * math.sin(-tilt) * 0, .042), (math.pi / 2 + tilt, 0, 0), card_mat('dcard', im))
    box((.012, .012, .004), (0, .02, .002), mat('dstand', (.3, .18, .1), rough=.6), .001)
    cyl(.0016, .055, (.042, -.015, .002), mat('pencil', (.15, .25, .45), rough=.4), rot=(0, math.pi / 2, math.radians(30)), verts=8)
    cyl(.0004, .05, (.03, -.006, .03), mat('cord', (.55, .12, .14), rough=.8), rot=(math.radians(10), math.radians(35), 0), verts=5)
    floor_shadow(); return s
def souv_matchbox():
    s = reset()
    lab = Image.new('RGB', (400, 260), (200, 74, 48)); d = ImageDraw.Draw(lab); d.rectangle((14, 14, 385, 245), outline=(240, 220, 180), width=6)
    d.text((200, 100), 'SAFETY', font=ImageFont.truetype(SERIF_B, 54), fill=(240, 225, 190), anchor='mm'); d.text((200, 170), 'MATCHES', font=ImageFont.truetype(SERIF_B, 40), fill=(240, 225, 190), anchor='mm')
    shell = box((.055, .036, .016), (0, .0, .008), mat('mbox', (.85, .78, .62), rough=.8), .0008)
    P.plane(.05, .032, (0, 0, .0162), (0, 0, 0), card_mat('mlab', lab))
    drawer = box((.052, .033, .012), (.032, -.002, .007), mat('mdrawer', (.86, .8, .66), rough=.8), .0005)
    box((.048, .029, .011), (.034, -.002, .0085), mat('minside', (.75, .66, .5), rough=.9), .0003)
    blk = mat('spider', (.02, .015, .012), rough=.35, coat=.4)
    sph(.0045, (.036, -.002, .016), blk, (1, 1.2, .7)); sph(.0032, (.036, .005, .0155), blk)
    for k in range(4):
        for sgn in (-1, 1):
            a = math.radians(-60 + k * 35); L = .012
            cyl(.0006, L, (.036 + sgn * L * .45 * math.cos(a), -.001 + L * .45 * math.sin(a), .0175), blk, rot=(0, math.radians(90 + sgn * 20), a if sgn > 0 else math.pi - a), verts=5)
    floor_shadow(); return s
def souv_veil():
    s = reset()
    net = np.zeros((256, 256, 4), np.uint8); net[..., :3] = 12
    for k in range(0, 256, 8): net[k:k + 2, :, 3] = 255; net[:, k:k + 2, 3] = 255
    for k in range(0, 256, 32): cv2.circle(net, (k + 16, (k * 3) % 256), 6, (12, 12, 12, 255), 2)
    path = '/tmp/room3d-tex/veilnet.png'; cv2.imwrite(path, net)
    m = bpy.data.materials.new('veil'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(path); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (6, 6, 6)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0])
    nt.links.new(ti.outputs['Alpha'], bs.inputs['Alpha']); bs.inputs['Base Color'].default_value = (.01, .01, .012, 1); bs.inputs['Roughness'].default_value = .6
    rnd = random.Random(4)
    def fn(u, v):
        x = (u - .5) * .09; y = (v - .5) * .07
        z = .006 + .012 * math.sin(u * 7 + 1) * math.sin(v * 5) + .01 * math.exp(-((u - .3) ** 2 + (v - .6) ** 2) * 12) + .004 * math.sin(u * 23 + v * 9)
        return (x + .004 * math.sin(v * 11), y, max(.0005, z))
    o = cloth_mesh('veil', .09, .07, 40, 32, fn, m); o.modifiers.new('s', 'SOLIDIFY').thickness = .0006
    cyl(.0012, .06, (.0, .03, .002), mat('bramble', (.2, .14, .08), rough=.8), rot=(0, math.pi / 2, .3), verts=6)
    floor_shadow(); return s
def souv_ether():
    """Morton's ether inhaler, 1846 (21 Dec 2026, Marie: "an anesthetic pear-shaped glass", not a bell jar): a pear-shaped glass globe lying
    on its side in a wooden cradle, a sponge inside, a brass mouthpiece with its valve at the narrow end and an open neck on top for the air"""
    s = reset(); w = woodm((.12, .06, .03), 'cradle'); br = brass((.75, .52, .22), rough=.3)
    prof = [(0, 0), (.012, .001), (.021, .008), (.025, .02), (.024, .032), (.019, .044), (.011, .054), (.006, .062), (.0055, .072)]
    g = lathe(prof, (0, 0, 0), glass(rough=.02), segs=48); g.modifiers.new('s', 'SOLIDIFY').thickness = .0012
    g.rotation_euler = (0, math.pi / 2, 0); g.location = (-.036, 0, .027)
    sp = sph(.016, (-.016, 0, .025), mat('sponge', (.75, .6, .3), rough=1, tex=TX['nap'], scale=40, amt=.6, bump=.8), (1.2, 1, .8))
    d = sp.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('sp', 'CLOUDS'); t.noise_scale = .004; d.texture = t; d.strength = .003
    cyl(.0065, .012, (.04, 0, .027), br, rot=(0, math.pi / 2, 0), verts=24)                       # the valve housing
    cyl(.0045, .016, (.054, 0, .027), br, rot=(0, math.pi / 2, 0), verts=24, r2=.007)             # the mouthpiece, flaring
    neck = cyl(.0045, .012, (-.014, 0, .055), glass(rough=.02), verts=24); cyl(.0048, .003, (-.014, 0, .061), br, verts=24)   # the air inlet
    for x in (-.03, .012): box((.008, .034, .016), (x, 0, .008), w, bevel=.002)                  # the cradle
    box((.06, .03, .004), (-.009, 0, .002), w, bevel=.001)
    floor_shadow(); return s
def souv_linen():
    s = reset(); m = mat('linen', (.55, .45, .3), rough=.95, tex=TX['nap'], scale=25, amt=.5, bump=.5)
    def fn(u, v):   # a roll of linen bandage, its last turn coming loose and trailing across the shelf
        if u < .75:
            a = u / .75 * 6 * math.pi; r = .004 + u / .75 * .011
            return (r * math.cos(a), r * math.sin(a), .001 + v * .02)
        t = (u - .75) / .25; x0, y0 = .015, 0
        return (x0 + t * .04, y0 - t * .012 + .002 * math.sin(t * 9), .001 + v * .02 * (1 - t) + .0015 * t + (v * .02 * t * 0))
    o = cloth_mesh('linen', 1, 1, 160, 6, fn, m); o.modifiers.new('s', 'SOLIDIFY').thickness = .0008
    floor_shadow(); return s
def souv_wishbone():
    """a turkey's furcula (21 Dec 2026, Marie: the old one read as a tuning fork): two flattened arms springing from a rounded joint, bowing
    outward and closing a little toward their tips, thinning as they go, with the small flat keel-plate at the joint; no stem"""
    s = reset(); b = bone_mat('wish', (.86, .78, .6))
    for sgn in (-1, 1):
        pp = [(0, 0, .003), (sgn * .008, .01, .003), (sgn * .017, .024, .003), (sgn * .023, .04, .003), (sgn * .024, .054, .003), (sgn * .021, .064, .003)]
        cu = bpy.data.curves.new('wb', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0024; cu.bevel_resolution = 4; cu.use_fill_caps = True
        spl = cu.splines.new('NURBS'); spl.points.add(len(pp) - 1)
        for q, c, rad in zip(spl.points, pp, (1.25, 1.1, .95, .8, .7, .6)): q.co = (c[0], c[1], c[2], 1); q.radius = rad
        spl.order_u = 4; spl.use_endpoint_u = True
        o = bpy.data.objects.new('wb', cu); bpy.context.collection.objects.link(o); o.data.materials.append(b); o.scale = (1, 1, .65)   # flattened, as bird bone is
        sph(.0017, (sgn * .021, .064, .003), b, (1, 1.3, .7))
    sph(.0042, (0, -.0012, .003), b, (1.25, 1.0, .6))          # the rounded joint
    sph(.0032, (0, -.0045, .0025), b, (1.0, .7, .35))          # the little keel plate under it
    floor_shadow(); return s
def souv_ticket():
    s = reset()
    im = Image.new('RGB', (420, 220), (226, 196, 120)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 409, 209), outline=(120, 60, 30), width=4)
    d.text((210, 58), 'AUSTIN & STONE’S', font=ImageFont.truetype(SERIF_B, 30), fill=(110, 40, 30), anchor='mm')
    d.text((210, 112), 'ADMIT ONE', font=ImageFont.truetype(SERIF_B, 44), fill=(40, 25, 15), anchor='mm')
    d.text((210, 168), 'Ten Cents · Scollay Square', font=ImageFont.truetype(SERIF_I, 22), fill=(110, 40, 30), anchor='mm')
    m = card_mat('ticket', im, rough=.7)
    def fn(u, v): return ((u - .5) * .07, (v - .5) * .036 * math.cos(math.radians(60)), .002 + .006 * (u - .5) ** 2 + (v - .5) * .036 * math.sin(math.radians(60)) + .018)
    o = cloth_mesh('ticket', 1, 1, 24, 6, fn, m); o.modifiers.new('s', 'SOLIDIFY').thickness = .0005
    o.rotation_euler.z = math.radians(-6)
    floor_shadow(); return s
def souv_cheese():
    s = reset()
    bm = bmesh.new(); r, h, a = .04, .03, math.radians(40)
    vs = [bm.verts.new((0, 0, 0)), bm.verts.new((r, 0, 0)), bm.verts.new((r * math.cos(a), r * math.sin(a), 0)),
          bm.verts.new((0, 0, h)), bm.verts.new((r, 0, h)), bm.verts.new((r * math.cos(a), r * math.sin(a), h))]
    for f in ((0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)): bm.faces.new([vs[i] for i in f])
    me = bpy.data.meshes.new('cheese'); bm.to_mesh(me); o = bpy.data.objects.new('cheese', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat('cheese', (.9, .72, .3), rough=.6, sheen=.2)); o.location = (-.02, -.01, .006); o.rotation_euler.z = math.radians(-70)
    for (x, y, z) in ((.0, .0, .02), (.012, -.006, .012)): sph(.004, (x, y, z), mat('hole', (.55, .4, .12), rough=.8))
    chk = np.zeros((128, 128, 3), np.uint8); chk[:] = (240, 240, 240)
    for i in range(8):
        for j in range(8):
            if (i + j) % 2 == 0: chk[i * 16:(i + 1) * 16, j * 16:(j + 1) * 16] = (40, 40, 170)
    cm = imgmatc('gingham', chk, rough=.9)
    def fn(u, v):   # a cloth thrown half over the wedge
        x = (u - .5) * .08; y = (v - .5) * .07; z = .002 + .03 * math.exp(-((x + .005) ** 2 + (y + .005) ** 2) / .0004) * (1 if u < .7 else .6) + .002 * math.sin(u * 30)
        return (x + .01, y, z)
    c = cloth_mesh('cloth', 1, 1, 40, 36, fn, cm); c.modifiers.new('s', 'SOLIDIFY').thickness = .0008
    cyl(.035, .004, (.0, .0, .001), mat('plate', (.9, .9, .88), rough=.2, coat=.6), verts=48)
    floor_shadow(); return s
def souv_whiskey():
    """Episode 7: the brown bottle, corked hard, a finger of it left, and a label in what someone in Brooklyn believed was French"""
    from props_study import wrap_label
    s = reset(); gm = glass((.42, .17, .05), rough=.05)
    b = lathe([(.0, 0), (.0135, 0), (.015, .0015), (.015, .040), (.013, .046), (.0062, .052), (.0056, .068), (.0072, .069), (.0072, .073), (.0056, .073)], (0, 0, 0), gm, segs=72)
    lathe([(.0, .002), (.0132, .002), (.0132, .010), (.0, .010)], (0, 0, 0), mat('spirit', (.30, .11, .02), rough=.15, coat=.5), segs=48)
    lathe([(.0, .066), (.0050, .066), (.0056, .080), (.0052, .082), (.0, .082)], (0, 0, 0), mat('cork', (.62, .42, .24), rough=.95), segs=32)
    im = Image.new('RGB', (420, 330), (226, 208, 164)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 409, 319), outline=(120, 40, 30), width=6)
    d.text((210, 80), 'TRÉ VIEUX', font=ImageFont.truetype(SERIF_I, 42), fill=(110, 40, 30), anchor='mm')
    d.text((210, 165), 'WHISKEY', font=ImageFont.truetype(SERIF_B, 58), fill=(36, 22, 14), anchor='mm')
    d.text((210, 252), 'du Paris, France', font=ImageFont.truetype(SERIF_I, 38), fill=(110, 40, 30), anchor='mm')
    wrap_label((0, 0, .013), .0155, .024, imgmatc('wlabel', bgr(im), rough=.85), arc=2.3)
    floor_shadow(); return s
def _cord(pts, r, m, name='cord'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for q, c in zip(sp.points, pts): q.co = (*c, 1)
    sp.order_u = 4; sp.use_endpoint_u = True; o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o
def souv_receiver():
    """Episode 8 (1 Jan 2027): the receiver off a telephone of 1910, black hard rubber with a flared ear-cap, lying on its side, its brown cloth cord cut and frayed"""
    s = reset(); before = set(bpy.data.objects); rub = mat('rubber', (.018, .016, .015), rough=.32, coat=.35, tex=TX['scratch'], scale=3, amt=.1, bump=.02); br = brass((.75, .52, .22), rough=.3)
    lathe([(0, 0), (.0052, 0), (.0066, .0014), (.0068, .006), (.0082, .016), (.0086, .034), (.0092, .046), (.0122, .055), (.0172, .060), (.0176, .0615)], (0, 0, 0), rub, segs=64)
    lathe([(.0176, .0615), (.0190, .0622), (.0196, .0645), (.0192, .0685), (.0165, .0702), (.0120, .0694), (.0075, .0668), (.0030, .0660), (0, .0660)], (0, 0, 0), rub, segs=64)
    lathe([(.0070, .0068), (.0078, .0070), (.0078, .0092), (.0073, .0094)], (0, 0, 0), br, segs=48)
    for k in range(30): a = 2 * math.pi * k / 30; cyl(.0007, .0052, (.0192 * math.cos(a), .0192 * math.sin(a), .0658), rub, verts=6)         # the milled edge you unscrew it by
    parts = [o for o in bpy.data.objects if o not in before]; e = bpy.data.objects.new('recv', None); bpy.context.collection.objects.link(e)
    for o in parts: o.parent = e
    e.rotation_euler = (0, math.radians(82), math.radians(-24)); e.location = (-.034, .010, .0095)
    tail = mat('clothcord', (.20, .115, .055), rough=.95, tex=TX['nap'], scale=40, amt=.6, bump=.5); copper = mat('copper', (.62, .28, .13), rough=.35, metal=1.)
    path = [(-.033, .0098, .0095), (-.044, .014, .008), (-.050, .006, .003), (-.046, -.010, .0020), (-.026, -.020, .0020), (-.004, -.016, .0020), (.012, -.021, .0020), (.030, -.026, .0022), (.040, -.024, .0035)]
    _cord(path, .0018, tail); rnd = random.Random(8)
    for k in range(9): a = k * .7; _cord([(.0395, -.0241, .0034), (.0435, -.0236 + .0011 * math.cos(a), .0040 + .0011 * math.sin(a)), (.047 + rnd.uniform(0, .003), -.0235 + .0042 * math.cos(a), .0046 + .0036 * math.sin(a))], .00026, copper if k % 2 else tail)
    floor_shadow(); return s
def souv_barrel():
    """Episode 9 (1 Jan 2027): a torn scrap of brown wrapping paper, and the long curled wood shavings it was found in"""
    s = reset(); rnd = random.Random(9); n = np.zeros((300, 420, 3), np.float32) + np.array([150, 108, 66], np.float32); g = np.random.default_rng(9)
    n += g.normal(0, 7, (300, 420, 1)); n += cv2.GaussianBlur(g.normal(0, 60, (300, 420, 1)).astype(np.float32), (0, 0), 9)[..., None] * 1.5
    for _ in range(260): x, y = rnd.randint(0, 419), rnd.randint(0, 299); cv2.line(n, (x, y), (x + rnd.randint(-14, 14), y + rnd.randint(-4, 4)), (118, 82, 48), 1)
    im = Image.fromarray(np.clip(n, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); f = ImageFont.truetype(SERIF_I, 34)
    for k, w in enumerate((250, 190, 220)):                                                                     # a tradesman's hand, too faded to read: loops, not words
        pts = [(60 + t * w / 60, 90 + k * 56 + 9 * math.sin(t * 1.15 + k) + 5 * math.sin(t * .47 + k * 2)) for t in range(61)]; d.line(pts, fill=(74, 48, 30), width=3)
    paper_ = imgmatc('brownpaper', bgr(im), rough=.95)
    def fn(u, v):
        x = (u - .5) * .066; y = (v - .5) * .046; edge = .0016 * math.sin(v * 31 + 1) + .0011 * math.sin(v * 67); ed2 = .0014 * math.sin(u * 27) + .001 * math.sin(u * 71 + 2)
        if u > .97: x += edge * 1.6
        if v > .97: y += ed2 * 1.6
        z = .004 + .020 * v + .0035 * math.sin(u * 5 + 1) + .0022 * abs(math.sin(u * 9 + v * 6)) + .010 * max(0, u - .72) ** 1.3
        return (x - .010, y + .004, z)
    o = cloth_mesh('scrap', 1, 1, 70, 46, fn, paper_); o.modifiers.new('s', 'SOLIDIFY').thickness = .0004
    tones = [mat('shav%d' % k, c, rough=.72, tex=TX['nap'], scale=30, amt=.25, bump=.12) for k, c in enumerate(((.78, .55, .30), (.70, .46, .23), (.84, .63, .38)))]
    def shaving(cx, cy, cz, r, turns, w, ax, tilt, m):
        def g_(u, v):
            a = u * turns * 2 * math.pi; rr = r * (.55 + .45 * u) * (1 + .05 * math.sin(a * 3)); p = (rr * math.cos(a), (v - .5) * w + u * w * 1.5, rr * math.sin(a)); y, z = p[1] * math.cos(tilt) - p[2] * math.sin(tilt), p[1] * math.sin(tilt) + p[2] * math.cos(tilt)
            return (cx + p[0] * math.cos(ax) - y * math.sin(ax), cy + p[0] * math.sin(ax) + y * math.cos(ax), max(.0006, cz + z))
        o_ = cloth_mesh('shaving', 1, 1, int(28 * turns), 4, g_, m); o_.modifiers.new('s', 'SOLIDIFY').thickness = .00035
    for k in range(17):
        x = -.046 + .0054 * k + rnd.uniform(-.004, .004); r = rnd.uniform(.0042, .0078); shaving(x, -.020 + rnd.uniform(-.006, .010), r + rnd.uniform(0, .004), r, rnd.uniform(1.4, 2.6), rnd.uniform(.005, .009), rnd.uniform(0, 6.28), rnd.uniform(-.3, .3), tones[k % 3])
    for k in range(7): r = rnd.uniform(.0045, .0075); shaving(.030 + rnd.uniform(-.006, .014), rnd.uniform(-.010, .012), r + .003 + .002 * k, r, rnd.uniform(1.4, 2.4), .007, rnd.uniform(0, 6.28), rnd.uniform(-.3, .3), tones[(k + 1) % 3])
    floor_shadow(); return s
SOUV = [souv_dance, souv_matchbox, souv_veil, souv_ether, souv_linen, souv_wishbone, souv_ticket, souv_cheese, souv_whiskey, souv_receiver, souv_barrel]
def souv(k):
    def fn():
        s = SOUV[k](); shoot(s, 'assets/rooms/souv-%d.png' % k, elev=18, target=((172, 124), (8, 6, 164, 118)))
    return fn

# ------------------------------------------------------------------------------------------------ the bath snake
def snake():
    """a garter snake rising out of the bath drain in an S, its head up, tongue out: olive-black with three pale yellow stripes"""
    s = reset()
    path = [(-.06, 0, -.01), (-.05, -.01, .03), (.02, 0, .05), (.04, .0, .1), (-.01, -.004, .14), (-.03, -.004, .19), (.02, -.01, .23), (.06, -.02, .235)]
    cu = bpy.data.curves.new('snake', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .011; cu.bevel_resolution = 6; cu.use_fill_caps = True
    spl = cu.splines.new('NURBS'); spl.points.add(len(path) - 1)
    for q, c in zip(spl.points, path): q.co = (c[0], c[1], c[2], 1)
    for i, q in enumerate(spl.points): q.radius = 1.0 if i < len(path) - 2 else .75
    spl.order_u = 4; spl.use_endpoint_u = True; spl.resolution_u = 24
    body = bpy.data.objects.new('snake', cu); bpy.context.collection.objects.link(body)
    bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.convert(target='MESH'); body = bpy.context.active_object
    if not body.data.uv_layers:   # wrap the stripes round the body: u along the length, v round it
        uv = body.data.uv_layers.new(); vs = body.data.vertices; zs = [v.co.z for v in vs]; z0, z1 = min(zs), max(zs)
        for p_ in body.data.polygons:
            for li in p_.loop_indices:
                co = vs[body.data.loops[li].vertex_index].co; uv.data[li].uv = ((co.z - z0) / (z1 - z0 + 1e-6), .5 + math.atan2(co.y, co.x) / (2 * math.pi))
    st = np.zeros((64, 512, 3), np.uint8); st[:] = (30, 52, 38)                      # olive-black (BGR)
    for y0 in (6, 30, 54): st[y0 - 3:y0 + 3, :] = (90, 200, 225)                      # three pale yellow stripes along the body
    for x in range(0, 512, 9): st[:, x:x + 1] = (st[:, x:x + 1] * .7).astype(np.uint8)  # scale rows
    m = imgmatc('snakeskin', st, rough=.3); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .6
    body.data.materials.append(m)
    hd = sph(.014, (.066, -.022, .236), mat('shead', (.1, .14, .08), rough=.3, coat=.6), (1.5, 1, .7))
    for sy in (-1, 1): sph(.0028, (.074, -.022 + sy * .009, .24), mat('seye', (.9, .7, .1), rough=.1, coat=1))
    tg = mat('stongue', (.6, .05, .06), rough=.4)
    cyl(.0008, .02, (.093, -.022, .232), tg, rot=(0, math.pi / 2, 0), verts=6)
    for sy in (-1, 1): cyl(.0006, .01, (.106, -.022 + sy * .003, .232), tg, rot=(0, math.pi / 2, sy * .4), verts=6)
    cyl(.018, .004, (-.06, 0, -.016), mat('drain', (.6, .55, .45), metal=1, rough=.3), verts=32)   # the brass drain it comes out of
    shoot(s, 'assets/rooms/bath-snake.png', elev=4, target=((240, 260), (6, 4, 234, 256)))

T = {'snake': snake}
for n in VIALS: T['vial-' + n] = vial(n)
for k in range(len(SOUV)): T['souv-%d' % k] = souv(k)
if __name__ == '__main__': run(T)
