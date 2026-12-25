"""What lies in the study's desk drawer, in 3D (17 Dec 2026, Marie: "I don't want flat items where they shouldn't be flat").
The drawer itself was already a Blender render; its contents were SVG drawings. These are seen from above, as you look into it.
   python3 tools/props_drawer.py [lockbox sigil envelope pipe tins] [--quick]
Writes assets/house/drawer-lockbox.png, drawer-sigil.png, drawer-envelope.png (sealed, the address stays live text on top),
drawer-envelope-open.png, drawer-pipe.png, and drawer-tin-<blend>.png for each tobacco blend in potions.js."""
import sys, os, math, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
from PIL import Image, ImageDraw, ImageFont

H = 'assets/house/'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'; SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SERIF_I = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf'
def bgr(im): a = np.array(im.convert('RGB')); return a[:, :, ::-1].copy()
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lin(c): return tuple(x ** 2.2 for x in c)
def top_plane(w, h, z, m, x=0, y=0, rot=0.):
    return P.plane(w, h, (x, y, z), (0, 0, rot), m)

def lockbox():
    s = reset(); br = brass((.72, .5, .2), rough=.32)
    box((.15, .096, .05), (0, 0, .025), br, .006)
    box((.152, .098, .012), (0, 0, .051), brass((.8, .58, .26), rough=.28), .004)          # the lid's lip
    lab = Image.new('RGB', (600, 80), (205, 160, 80)); d = ImageDraw.Draw(lab)
    d.text((300, 40), 'BRING  YOUR  CUP', font=ImageFont.truetype(SERIF_B, 46), fill=(70, 46, 14), anchor='mm')
    top_plane(.12, .016, .0575, imgmatc('lbplate', bgr(lab), rough=.35), y=.03)
    for cx in (-.045, 0, .045):                                                           # three dials, each a little drum in a window
        box((.032, .022, .003), (cx, -.008, .0572), mat('lbwin', (.06, .04, .02), rough=.6), .001)
        d_ = cyl(.008, .028, (cx, -.008, .055), mat('lbdial', (.93, .89, .78), rough=.5), rot=(0, math.pi / 2, 0), verts=24)
        for k in range(10): box((.029, .0005, .0006), (cx, -.008 - .0072 * math.cos(k * .63), .055 + .0072 * math.sin(k * .63)), mat('lbline', (.5, .4, .25), rough=.6), 0, rot=(k * .63, 0, 0))
        cyl(.004, .006, (cx + .018, -.008, .055), br, rot=(0, math.pi / 2, 0), verts=16)  # the thumb wheel
    cyl(.006, .004, (0, -.05, .03), br, rot=(math.pi / 2, 0, 0), verts=20)                 # the keyhole escutcheon
    floor_shadow(); shoot(s, H + 'drawer-lockbox.png', elev=62, target=((300, 192), (6, 6, 294, 186)))

def sigil():
    s = reset()
    col = cv2.imread('/home/claude/scratch/sigil-c.png', cv2.IMREAD_UNCHANGED)
    a = col[..., 3:4].astype(np.float32) / 255; rgb = (col[..., :3].astype(np.float32) * a + 120 * (1 - a)).astype(np.uint8)
    m = imgmatc('sigilface', rgb, rough=.3); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = .85
    nt = m.node_tree; ti = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .9; bump.invert = True
    nt.links.new(ti.outputs['Color'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    cyl(.024, .004, (0, 0, .002), brass((.72, .5, .2), rough=.3), verts=96)
    bpy.ops.mesh.primitive_circle_add(radius=.0235, vertices=96, fill_type='NGON', location=(0, 0, .00405)); f_ = bpy.context.active_object
    uv = f_.data.uv_layers.new()
    for p_ in f_.data.polygons:
        for li in p_.loop_indices: co = f_.data.vertices[f_.data.loops[li].vertex_index].co; uv.data[li].uv = (co.x / .048 * (100 / 94) + .5, co.y / .048 * (100 / 94) + .5)
    f_.data.materials.append(m)
    shoot(s, H + 'drawer-sigil.png', elev=80, target=((200, 200), (6, 6, 194, 194)))

def envelope(open_=False):
    def fn():
        s = reset(); paper = mat('envpaper', (.9, .86, .74), rough=.85, tex=TX['nap'], scale=12, amt=.12)
        W_, H_ = .152, .096 if not open_ else .076
        box((W_, H_, .002), (0, 0, .001), paper, .0008)
        flap = mat('envflap', (.86, .8, .66), rough=.85, tex=TX['nap'], scale=12, amt=.12)
        if not open_:   # the flap, a shallow V down to the seal, and the wax seal stamped with a crossed lancet
            bm_v = [(-W_ / 2, H_ / 2), (W_ / 2, H_ / 2), (0, H_ / 2 - .052)]
            me = bpy.data.meshes.new('flap'); me.from_pydata([(x, y, .0023) for (x, y) in bm_v], [], [(0, 1, 2)]); me.update()
            o = bpy.data.objects.new('flap', me); bpy.context.collection.objects.link(o); o.data.materials.append(flap)
            wax = mat('wax', (.5, .06, .08), rough=.3, coat=.5)
            sd = cyl(.013, .003, (0, H_ / 2 - .052, .0035), wax, verts=40)
            for k in range(9): sph(.0035, (.0125 * math.cos(k * .7), H_ / 2 - .052 + .0125 * math.sin(k * .7), .0032), wax, (1, 1, .4))   # the spread edge
            box((.014, .0018, .0008), (0, H_ / 2 - .052, .0052), mat('waxst', (.32, .03, .05), rough=.4), 0, rot=(0, 0, .8))
            box((.014, .0018, .0008), (0, H_ / 2 - .052, .0052), mat('waxst2', (.32, .03, .05), rough=.4), 0, rot=(0, 0, -.8))
        else:
            bm_v = [(-W_ / 2, H_ / 2), (W_ / 2, H_ / 2), (0, H_ / 2 + .026)]
            me = bpy.data.meshes.new('flap'); me.from_pydata([(x, y, .0012) for (x, y) in bm_v], [], [(0, 1, 2)]); me.update()
            o = bpy.data.objects.new('flap', me); bpy.context.collection.objects.link(o); o.data.materials.append(flap)
        floor_shadow()
        shoot(s, H + ('drawer-envelope-open.png' if open_ else 'drawer-envelope.png'), elev=80, target=((320, 220), (8, 20 if not open_ else 60, 312, 212)))
    return fn

def pipe():
    """a briar pipe laid in the drawer, posed to match the old drawing: stem to the left, bowl to the right, its mouth where the ember shows"""
    s = reset(); u = .001
    briar = mat('briar', (.32, .16, .07), rough=.3, coat=.6, tex=TX['wood'], scale=20, amt=.35)
    ebon = mat('vulcanite', (.02, .015, .012), rough=.25, coat=.5)
    X = lambda x: x * u; Z = lambda y: -y * u
    pts = [(X(14), 0, Z(40)), (X(60), 0, Z(37)), (X(110), 0, Z(41)), (X(132), 0, Z(45))]
    cu = bpy.data.curves.new('stem', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 3.2 * u; cu.bevel_resolution = 4; cu.use_fill_caps = True
    spl = cu.splines.new('NURBS'); spl.points.add(len(pts) - 1)
    for q, c in zip(spl.points, pts): q.co = (c[0], c[1], c[2], 1)
    spl.order_u = 3; spl.use_endpoint_u = True; o = bpy.data.objects.new('stem', cu); bpy.context.collection.objects.link(o); o.data.materials.append(ebon)
    box((14 * u, 8 * u, 7 * u), (X(9), 0, Z(40)), ebon, 2 * u)                                                  # the bit
    cyl(5 * u, 14 * u, (X(128), 0, Z(45)), briar, rot=(0, math.pi / 2, 0), verts=24)                          # the shank
    cyl(5.4 * u, 2 * u, (X(122), 0, Z(45)), brass((.8, .58, .24), rough=.25), rot=(0, math.pi / 2, 0), verts=24)   # a brass band
    bowl = lathe([(0, 0), (16 * u, 0), (21 * u, 22 * u), (23 * u, 50 * u), (23 * u, 60 * u), (18 * u, 60 * u), (17 * u, 10 * u), (0, 10 * u)], (X(151), 0, Z(82)), briar, segs=48)
    cyl(17 * u, 2 * u, (X(151), 0, Z(26)), mat('dottle', (.06, .03, .02), rough=1), verts=32)                 # tobacco in the bowl
    fit = [Vector((0, 0, 0)), Vector((X(220), 0, Z(90))), Vector((0, 0, Z(90))), Vector((X(220), 0, 0))]
    floor_shadow(Z(92))
    shoot(s, H + 'drawer-pipe.png', elev=0, target=((440, 180), (0, 0, 440, 180)), fit=fit)

def tin(key, name, tcol, lcol):
    def fn():
        s = reset(); body = mat('tinbody', lin(hexc(tcol)), metal=.7, rough=.35); lid = mat('tinlid', lin(hexc(lcol)), metal=.75, rough=.3)
        box((.11, .075, .022), (0, 0, .011), body, .008)
        box((.112, .077, .01), (0, 0, .025), lid, .007)
        words = name.split(' '); l1 = ' '.join(words[:math.ceil(len(words) / 2)]); l2 = ' '.join(words[math.ceil(len(words) / 2):])
        lab = Image.new('RGB', (440, 260), (236, 222, 186)); d = ImageDraw.Draw(lab)
        d.rectangle((10, 10, 429, 249), outline=(90, 60, 30), width=5); d.rectangle((22, 22, 417, 237), outline=(150, 110, 60), width=2)
        d.text((220, 96), l1, font=ImageFont.truetype(SERIF_B, 44), fill=(58, 36, 20), anchor='mm'); d.text((220, 160), l2, font=ImageFont.truetype(SERIF_I, 40), fill=(58, 36, 20), anchor='mm')
        top_plane(.075, .044, .0302, imgmatc('tinlabel', bgr(lab), rough=.6))
        floor_shadow(); shoot(s, H + 'drawer-tin-%s.png' % key, elev=58, target=((240, 180), (6, 6, 234, 174)))
    return fn

def blends():
    src = open(os.path.join(ROOT, 'assets/potions.js'), encoding='utf-8').read()
    out = []
    for m in re.finditer(r"(\w+)\s*[:=]\s*\{\s*name:\s*'([^']+)',\s*tin:\s*'(#[0-9a-fA-F]{6})',\s*lid:\s*'(#[0-9a-fA-F]{6})'", src):
        k = m.group(1).replace('BLENDS.', ''); out.append((k, m.group(2), m.group(3), m.group(4)))
    return out

def keyring():
    """Marie's key ring (25 Dec 2026): a big iron ring with every key in the house on it, lying in the drawer. Only her devices can lift
    it; it opens the key ring straight from the study."""
    s = reset(); iron = mat('ringiron', (.06, .055, .05), metal=.7, rough=.4); rnd = random.Random(13)
    bpy.ops.mesh.primitive_torus_add(major_radius=.032, minor_radius=.0028, major_segments=72, location=(0, .01, .003)); bpy.context.active_object.data.materials.append(iron)
    cols = [(.72, .5, .2), (.6, .42, .18), (.06, .055, .05), (.75, .55, .25), (.55, .5, .45), (.7, .48, .2), (.08, .07, .06), (.66, .46, .2), (.5, .3, .15)]
    for k, c in enumerate(cols):
        a = -math.pi * .95 + k * (math.pi * .9 / (len(cols) - 1)) - .1     # fanned out below the ring
        m = brass(c, rough=.3) if c[0] > .3 else iron
        L = rnd.uniform(.055, .08); ca, sa = math.cos(a), math.sin(a)
        ox, oy = .032 * ca, .01 + .032 * sa
        bpy.ops.mesh.primitive_torus_add(major_radius=.009, minor_radius=.0022, major_segments=32, location=(ox + .006 * ca, oy + .006 * sa, .0035))
        bpy.context.active_object.data.materials.append(m)                                   # the bow
        cx, cy = ox + (.015 + L / 2) * ca, oy + (.015 + L / 2) * sa
        cyl(.0022, L, (cx, cy, .0035), m, rot=(0, math.pi / 2, a), verts=16)                  # the shank
        ex, ey = ox + (.015 + L) * ca, oy + (.015 + L) * sa
        box((.004, .012, .003), (ex - .006 * sa, ey + .006 * ca, .0035), m, .0006, rot=(0, 0, a))   # the bit
        if k % 2: box((.003, .006, .003), (ex - .004 * ca - .009 * sa, ey - .004 * sa + .009 * ca, .0035), m, .0005, rot=(0, 0, a))
    floor_shadow(); shoot(s, H + 'drawer-keyring.png', elev=80, target=((240, 240), (6, 6, 234, 234)))

T = {'keyring': keyring, 'lockbox': lockbox, 'sigil': sigil, 'envelope': envelope(False), 'envelope-open': envelope(True), 'pipe': pipe}
for (k, n, t, l) in blends(): T['tin-' + k] = tin(k, n, t, l)
if __name__ == '__main__':
    if 'tins' in sys.argv: sys.argv = [sys.argv[0]] + [k for k in T if k.startswith('tin-')]
    run(T)
