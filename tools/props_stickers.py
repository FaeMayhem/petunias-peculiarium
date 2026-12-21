"""The notice board's graveyard stickers and jars, modelled in Blender (21 Dec 2026), replacing the image-generator ones:
four gravestones, an obelisk, a coffin, a raven, a cemetery lantern, an eyeball in a jar and a heart in a jar.
The slate's winged skull and the marble's willow are cut as height maps, in the manner of the real stones at Copp's Hill.
   python3 tools/props_stickers.py [gravestone-death-head ...] [--quick]     (each twice its old size, same shape)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import sdf3d as D
OLD = {'gravestone-cross': (145, 200), 'gravestone-death-head': (160, 200), 'gravestone-leaning': (183, 200), 'gravestone-willow': (164, 200), 'obelisk': (107, 200),
       'coffin': (84, 200), 'raven-perched': (156, 200), 'cemetery-lantern': (79, 200), 'eyeball-jar': (104, 200), 'heart-jar': (107, 200)}
def out(name, s, **k):
    W, H = OLD[name]; W *= 2; H *= 2; shoot(s, 'assets/stickers/%s.png' % name, target=((W, H), (4, 4, W - 4, H - 4)), **k)

def stone_m(col, name='stone', moss=.5, rough=.88, veins=False):
    """scanned stone with lichen, and moss on whatever faces up or sits low"""
    m = mat(name, col, rough=rough, tex=TX['plaster'], scale=3.1, amt=.5, bump=.25); nt = m.node_tree; L = nt.links.new; P = nt.nodes['Principled BSDF']
    def N(t, **kw):
        n = nt.nodes.new(t)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    geo = N('ShaderNodeNewGeometry'); up = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], up.inputs[0]); po = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], po.inputs[0])
    n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 8; L(geo.outputs['Position'], n1.inputs['Vector'])
    low = N('ShaderNodeMapRange'); L(po.outputs['Z'], low.inputs['Value']); low.inputs['From Max'].default_value = .45; low.inputs['To Min'].default_value = .16; low.inputs['To Max'].default_value = -.05
    a = N('ShaderNodeMath', operation='MULTIPLY_ADD'); L(up.outputs['Z'], a.inputs[0]); a.inputs[1].default_value = .16; L(low.outputs[0], a.inputs[2])
    b = N('ShaderNodeMath', operation='ADD'); L(a.outputs[0], b.inputs[0]); L(n1.outputs[0], b.inputs[1])
    r = N('ShaderNodeMapRange'); L(b.outputs[0], r.inputs['Value']); r.inputs['From Min'].default_value = .74 - .2 * moss; r.inputs['From Max'].default_value = .86 - .2 * moss
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 60; L(geo.outputs['Position'], n2.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB'); L(n2.outputs[0], ramp.inputs[0]); ramp.color_ramp.elements[0].color = (.03, .045, .008, 1); ramp.color_ramp.elements[0].position = .35; ramp.color_ramp.elements[1].color = (.16, .19, .045, 1); ramp.color_ramp.elements[1].position = .7
    n3 = N('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 14; n3.inputs['Detail'].default_value = 6; L(geo.outputs['Position'], n3.inputs['Vector']); lr = N('ShaderNodeMapRange'); L(n3.outputs[0], lr.inputs['Value']); lr.inputs['From Min'].default_value = .57; lr.inputs['From Max'].default_value = .66; lr.inputs['To Max'].default_value = .45
    old = P.inputs['Base Color'].links[0].from_socket
    wv = N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 3.2 if veins else 5; wv.inputs['Detail'].default_value = 12; wv.inputs['Distortion'].default_value = 1.6 if veins else .4; L(geo.outputs['Position'], wv.inputs['Vector'])
    wr = N('ShaderNodeValToRGB'); L(wv.outputs[0], wr.inputs[0]); e = wr.color_ramp.elements; e[0].position, e[1].position = (.44, .5) if veins else (.3, .7); e[0].color = (.55, .55, .55, 1) if not veins else (1, 1, 1, 1); e[1].color = (1.25, 1.22, 1.15, 1) if not veins else (.62, .63, .66, 1)
    if veins: x3 = e.new(.54); x3.color = (1, 1, 1, 1)
    wm = N('ShaderNodeVectorMath', operation='MULTIPLY'); L(old, wm.inputs[0]); L(wr.outputs[0], wm.inputs[1]); old = wm.outputs[0]          # weather stains, or the marble's veins
    m1 = N('ShaderNodeMix', data_type='RGBA'); L(lr.outputs[0], m1.inputs['Factor']); L(old, m1.inputs['A']); m1.inputs['B'].default_value = (.42, .42, .34, 1)
    m2 = N('ShaderNodeMix', data_type='RGBA'); L(r.outputs[0], m2.inputs['Factor']); L(m1.outputs['Result'], m2.inputs['A']); L(ramp.outputs[0], m2.inputs['B']); ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .02; ao.samples = 8; ag = N('ShaderNodeMapRange'); L(ao.outputs['AO'], ag.inputs['Value']); ag.inputs['From Min'].default_value = .45; ag.inputs['From Max'].default_value = .95; ag.inputs['To Min'].default_value = .16
    fin = N('ShaderNodeVectorMath', operation='SCALE'); L(m2.outputs['Result'], fin.inputs[0]); L(ag.outputs[0], fin.inputs['Scale']); L(fin.outputs[0], P.inputs['Base Color']); return m      # two centuries of dirt in the cutting

def grass(x0, x1, y0=-.12, y1=.12, n=420, h=.1, seed=2):
    rnd = random.Random(seed); v = []; f = []
    for k in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1); hh = h * rnd.uniform(.35, 1.1) * (.6 + .8 * abs((x - (x0 + x1) / 2) / (x1 - x0) * 2)); a = rnd.uniform(0, math.pi); w = .0035; lx = rnd.uniform(-.5, .5) * hh; ly = rnd.uniform(-.4, .4) * hh; i = len(v)
        ca, sa = math.cos(a) * w, math.sin(a) * w
        v += [(x - ca, y - sa, -.01), (x + ca, y + sa, -.01), (x + lx * .35 + ca * .7, y + ly * .35 + sa * .7, hh * .6), (x + lx * .35 - ca * .7, y + ly * .35 - sa * .7, hh * .6), (x + lx, y + ly, hh)]
        f += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    me = bpy.data.meshes.new('grass'); me.from_pydata(v, [], f); o = bpy.data.objects.new('grass', me); bpy.context.collection.objects.link(o)
    me.materials.append(mat('grass', (.13, .17, .045), rough=.7, sheen=.2)); return o

PX = 900     # height-map pixels to the metre
def slab(outline, T, m, relief=None, depth=.012, top=1.0, half=.4):
    """a headstone: the outline (x, z) cut from stone T thick, its face carved by relief(canvas) -> heights"""
    bm = bmesh.new(); vs = [bm.verts.new((x, T / 2, z)) for x, z in outline]; bm.faces.new(vs); me = bpy.data.meshes.new('slab'); bm.to_mesh(me); o = bpy.data.objects.new('slab', me); bpy.context.collection.objects.link(o)
    so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = T - .028; so.offset = 0; me.materials.append(m)      # its front sits behind the deepest cut
    for v in me.vertices: v.co.y = .014
    w_, h_ = int(2 * half * PX), int((top + .1) * PX); mask = np.zeros((h_, w_), np.uint8)
    q = np.array([((x + half) * PX, h_ - (z + .05) * PX) for x, z in outline], np.float32); cv2.fillPoly(mask, [np.round(q).astype(np.int32)], 255)
    e = np.clip(cv2.distanceTransform(mask, cv2.DIST_L2, 5) / (.012 * PX), 0, 1); hgt = -(1 - np.sqrt(1 - (1 - e) ** 2)) * .012 - (e < .12) * .017
    pt = lambda x, z: ((x + half) * PX, h_ - (z + .05) * PX)
    if relief: hgt = hgt + cv2.GaussianBlur(relief(np.zeros((h_, w_), np.float32), pt), (0, 0), 1.1) * depth
    rn = np.random.default_rng(5); hgt = hgt + cv2.resize(rn.normal(0, 1, (h_ // 14, w_ // 14)).astype(np.float32), (w_, h_), interpolation=cv2.INTER_CUBIC) * .0009
    st = 2; ys, xs = np.arange(0, h_, st), np.arange(0, w_, st); X, Y = np.meshgrid(xs, ys); inside = mask[::st, ::st] > 0
    v = np.stack([X / PX - half, -T / 2 - .001 - hgt[::st, ::st], (h_ - Y) / PX - .05], -1).reshape(-1, 3); idx = np.arange(v.shape[0]).reshape(inside.shape)
    ok = inside[:-1, :-1] & inside[1:, :-1] & inside[1:, 1:] & inside[:-1, 1:]; f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[ok]
    fm = bpy.data.meshes.new('face'); fm.from_pydata(v.tolist(), [], f.tolist()); fm.polygons.foreach_set('use_smooth', np.ones(len(fm.polygons), bool)); fm.materials.append(m)
    fo = bpy.data.objects.new('face', fm); bpy.context.collection.objects.link(fo); fo.parent = o; return o
def poly(c, pts, pt, h, r=.012, mode='max'):
    m = np.zeros(c.shape, np.uint8); q = np.array([pt(*p) for p in pts], np.float32); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    d = np.clip(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / (r * PX), 0, 1) ** .5 * h; on = m > 127
    c[on] = np.maximum(c[on] * .5, d[on]) if mode == 'max' else c[on] - d[on]; return c
def oval(x, z, rx, rz, n=40): a = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.stack([x + rx * np.cos(a), z + rz * np.sin(a)], 1)
def line(c, pts, pt, w, h):
    m = np.zeros(c.shape, np.uint8); cv2.polylines(m, [np.round(np.array([pt(*p) for p in pts]) * 16).astype(np.int32)], False, 255, max(1, int(w * PX)), cv2.LINE_AA, 4); c += m.astype(np.float32) / 255 * h; return c
def words(c, s, x, z, size, pt, h, font='seguisb'):
    from PIL import ImageFont, ImageDraw
    im = Image.new('L', (c.shape[1], c.shape[0]), 0); fp = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf') if os.path.exists(p))
    ImageDraw.Draw(im).text(pt(x, z), s, font=ImageFont.truetype(fp, int(size * PX)), fill=255, anchor='mm'); c += np.asarray(im, np.float32) / 255 * h; return c
def head_outline(w, sh, r, ears=.09, n=30):
    """square shoulders, little round ears and a high round top, as on the old slates"""
    p = [(-w, -.05), (-w, sh)]
    a = np.linspace(math.pi, 0, n // 2); p += [(-w + ears + ears * math.cos(t), sh + ears * math.sin(t)) for t in a]
    a = np.linspace(math.pi, 0, n); p += [(r * math.cos(t), sh + (r + .01) * math.sin(t)) for t in a]
    a = np.linspace(math.pi, 0, n // 2); p += [(w - ears + ears * math.cos(t), sh + ears * math.sin(t)) for t in a]
    return p + [(w, sh), (w, -.05)]

def death_head():
    s = reset()
    def rel(c, pt):
        for sg in (-1, 1):                                                       # wings, three rows of feathers
            for row, (L, n, z0, h) in enumerate(((.19, 7, .75, .75), (.135, 6, .765, .9), (.08, 5, .78, 1.05))):
                for k in range(n):
                    a = math.radians(28 - k * (62 / n)); x0, y0 = .052 + k * .002, z0 + .028 - k * .009; t = np.linspace(0, 1, 12); wv = .0105 * np.sin(np.pi * np.clip(t * .8 + .15, 0, 1)) ** .6
                    px = x0 + L * t * math.cos(a); pz = y0 + L * t * math.sin(a) - .03 * t ** 2 * (1 + row * .2); q = np.concatenate([np.stack([px, pz + wv], 1), np.stack([px, pz - wv], 1)[::-1]]); q[:, 0] *= sg; poly(c, q, pt, h, .008)
        poly(c, oval(0, .80, .064, .062), pt, 1.7, .05); poly(c, [(-.036, .765), (.036, .765), (.03, .708), (-.03, .708)], pt, 1.45, .03)   # the skull
        for sg in (-1, 1): poly(c, oval(sg * .025, .797, .0165, .018), pt, 1.5, .01, 'cut')
        poly(c, [(0, .782), (-.009, .762), (.009, .762)], pt, 1.1, .006, 'cut')
        for z in (.744, .727): line(c, [(-.031, z), (.031, z)], pt, .0028, -.6)
        for k in range(-3, 4): line(c, [(k * .0088, .748), (k * .0088, .71)], pt, .0022, -.55)
        for sg in (-1, 1):                                                       # borders: a vine of paired leaves
            for x in (.235, .315): line(c, [(sg * x, .06), (sg * x, .62)], pt, .004, -.55)
            for k in range(8):
                z = .1 + k * .066
                for d in (-1, 1): poly(c, [(sg * .275, z), (sg * .275 + d * .018, z + .012), (sg * .275 + d * .03, z + .042), (sg * .275 + d * .008, z + .034)], pt, .7, .008)
        line(c, [(-.31, .655), (.31, .655)], pt, .004, -.55)
        words(c, 'MEMENTO', 0, .575, .066, pt, -.75); words(c, 'MORI', 0, .485, .066, pt, -.75)
        for k, w in enumerate((.17, .15, .18, .12)): line(c, [(-w, .39 - k * .06), (w, .39 - k * .06)], pt, .006, -.35)
        return c
    slab(head_outline(.36, .66, .25, .055), .07, stone_m((.15, .16, .178), 'slate', moss=.05, rough=.6), rel, .017); grass(-.41, .41, h=.09); floor_shadow(0); out('gravestone-death-head', s, elev=4, yaw=0)

def willow():
    s = reset(); rnd = random.Random(7)
    def rel(c, pt):
        poly(c, [(-.27, .3), (.27, .3), (.27, .66)] + [(.27 * math.cos(t), .66 + .2 * math.sin(t)) for t in np.linspace(0, math.pi, 30)] + [(-.27, .66)], pt, 1.0, .006, 'cut')
        c2 = np.zeros_like(c); poly(c2, [(-.02, .34), (.02, .34), (.012, .5), (.018, .66), (-.012, .68), (-.01, .5)], pt, 1., .012)
        for sg in (-1, 1):                                                       # boughs arch over and the strands hang
            for (R_, top) in ((.07, .79), (.13, .80), (.19, .76), (.235, .7)):
                b = [(sg * R_ * t, .6 + (top - .6) * math.sin(math.pi * .62 * t)) for t in np.linspace(0, 1, 12)]; line(c2, b, pt, .007, .6)
                for k in range(4, 12):
                    x, z = b[k]; L = rnd.uniform(.16, .33); L = min(L, z - .37); st_ = [(x + sg * .012 * math.sin(3 * u + k), z - L * u) for u in np.linspace(0, 1, 9)]; line(c2, st_, pt, .0035, .4)
                    for (u, w) in zip(range(1, 9), (-1, 1) * 4): lx, lz = st_[u]; line(c2, [(lx, lz), (lx + w * .008, lz - .014)], pt, .004, .4)
        poly(c2, [(-.09, .33), (.09, .33), (.05, .352), (-.05, .352)], pt, .8, .01)
        words(c, 'IN MEMORY', 0, .23, .05, pt, -.8)
        for k, w in enumerate((.18, .13)): line(c, [(-w, .165 - k * .05), (w, .165 - k * .05)], pt, .005, -.4)
        return c + np.clip(c2, 0, 1.3)
    o = [(-.34, -.05), (-.34, .66)] + [(.34 * math.cos(t), .66 + .26 * math.sin(t)) for t in np.linspace(math.pi, 0, 40)] + [(.34, .66), (.34, -.05)]
    slab(o, .1, stone_m((.4, .4, .37), 'marble', moss=.3), rel, .017); grass(-.4, .4, h=.1, seed=4); floor_shadow(0); out('gravestone-willow', s, elev=4)

def rough_mod(o, k=.012, size=.12):
    b = o.modifiers.new('v', 'REMESH'); b.mode = 'VOXEL'; b.voxel_size = .008; t = bpy.data.textures.new('c', 'CLOUDS'); t.noise_scale = size; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = k; d.mid_level = .5
    for p in o.data.polygons: p.use_smooth = True
    return o
def cross():
    s = reset(); m = stone_m((.3, .29, .26), 'old', moss=.95)
    def f(P):
        d = D.box(P, (0, 0, .59), (.072, .055, .42), .012); B = lambda c, h_: D.box(P, c, h_, .012)
        for (c, h_) in (((0, 0, .74), (.25, .055, .072)), ((-.25, 0, .74), (.024, .064, .098)), ((.25, 0, .74), (.024, .064, .098)), ((0, 0, 1.0), (.098, .064, .024)), ((0, 0, .16), (.18, .11, .065)), ((0, 0, .05), (.26, .15, .055))): d = D.U(d, B(c, h_), .004)
        r = np.linalg.norm(P[..., [0, 2]] - np.array([0, .74], np.float32), axis=-1); d = D.S(d, D.box(np.stack([r - .05, P[..., 1], P[..., 2] * 0], -1), (0, -.058, 0), (.004, .007, 1.)), .002)       # a ring cut where the arms meet
        n_ = np.sin(P[..., 0] * 41 + P[..., 2] * 23) * np.sin(P[..., 2] * 37 - P[..., 1] * 29) + .6 * np.sin(P[..., 0] * 93 + P[..., 1] * 71) * np.sin(P[..., 2] * 88); return d + .0032 * n_
    v_ = D.mesh(f, (-.3, -.18, -.02), (.3, .18, 1.06), .006); D.to_blender(*v_).data.materials.append(m)
    grass(-.34, .34, h=.12, seed=6); floor_shadow(0); out('gravestone-cross', s, elev=7, yaw=-14)
def leaning():
    s = reset(); m = stone_m((.33, .32, .28), 'old', moss=.8); o = [(-.27, -.1), (-.28, .7), (-.25, .82), (-.16, .88), (-.05, .9), (.02, .84), (.09, .86), (.16, .79), (.2, .8), (.26, .7), (.27, -.1)]
    t = slab(o, .1, m, lambda c, pt: (words(c, 'HERE LYES', -.0, .62, .058, pt, -.6), [line(c, [(-w, .53 - k * .07), (w, .53 - k * .07)], pt, .007, -.45) for k, w in enumerate((.19, .16, .2, .11, .17))], c)[-1], .012, top=1.); t.rotation_euler = (math.radians(-6), math.radians(17), math.radians(4)); t.location.x = -.06
    rnd = random.Random(3)
    for k in range(13):
        r = rnd.uniform(.035, .075); q = sph(r, (rnd.uniform(-.36, .42), rnd.uniform(-.2, -.06), r * .45), m, scale=(1.25, 1, .72)); q.rotation_euler = (rnd.random(), rnd.random(), rnd.random() * 3); rough_mod(q, .03, .05)
    grass(-.46, .5, -.2, .14, 520, .13, 8); floor_shadow(0); out('gravestone-leaning', s, elev=8)
def obelisk():
    s = reset(); m = stone_m((.62, .61, .57), 'marble', moss=.05, rough=.6, veins=True); f = lambda r1, r2, h, z: cyl(r1 * math.sqrt(2) / 2, h, (0, 0, z + h / 2), m, rot=(0, 0, math.pi / 4), verts=4, r2=r2 * math.sqrt(2) / 2, bevel=.004)
    f(.62, .6, .09, 0); f(.5, .49, .08, .09); f(.38, .37, .26, .17); f(.43, .43, .035, .43); f(.36, .32, .03, .465); f(.27, .165, .95, .495); f(.165, .004, .12, 1.445)
    grass(-.36, .36, -.34, .3, 420, .09, 9); floor_shadow(0); out('obelisk', s, elev=8, yaw=-24)

def coffin():
    s = reset(); w = woodm((.085, .036, .018), rough=.4, coat=.45, vertical=True); O_ = [(-.13, 0), (-.28, 1.42), (-.17, 1.9), (.17, 1.9), (.28, 1.42), (.13, 0)]; br = brass((.5, .33, .12), .35)
    def prism(k, y, t, dz=0):
        bm = bmesh.new(); c = np.mean(O_, 0); vs = [bm.verts.new((c[0] + (x - c[0]) * k, 0, c[1] + (z - c[1]) * (1 - (1 - k) * .4))) for x, z in O_]; bm.faces.new(vs); me = bpy.data.meshes.new('p'); bm.to_mesh(me); o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o)
        a = o.modifiers.new('s', 'SOLIDIFY'); a.thickness = t; a.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 3; o.location.y = y; me.materials.append(w); return o
    prism(.97, .16, .34); prism(1.04, -.03, .04); prism(.86, -.06, .03); prism(.7, -.08, .02)
    pl = lathe([(0, 0), (.055, 0), (.062, .004), (.05, .009), (0, .01)], (0, -.09, 1.38), br, rot=(math.pi / 2, 0, 0)); pl.scale = (1, 1.35, 1)
    box((.018, .012, .3), (0, -.095, 1.0), br, bevel=.004); box((.12, .012, .018), (0, -.095, 1.07), br, bevel=.004)
    for (z, x) in ((.35, .155), (.95, .22), (1.55, .245)):
        for sg in (-1, 1): sph(.014, (sg * x, -.055, z), br)
    for z in (.4, .95, 1.42):                                                     # handles along the near side
        x = -(.13 + (.15) * min(z / 1.42, 1)) - .012; cyl(.012, .2, (x, .13, z), br, rot=(0, 0, 0)); [sph(.02, (x + .006, .13, z + d), br) for d in (-.1, .1)]
    out('coffin', s, elev=6, yaw=-26, anchor='center')

def raven():
    s = reset(); import props_creatures as C; ft = C.feathers(); ft.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .25
    def body(P):
        d = D.cap(P, (-.055, 0, .185), (.038, 0, .262), .068, .072); d = D.U(d, D.cap(P, (.04, 0, .28), (.082, 0, .335), .055, .044), .04); d = D.U(d, D.ell(P, (.098, 0, .352), (.05, .042, .043)), .03)
        u = (P[..., 0] + .25) * -.72 + (P[..., 2]) * -.69; an = np.arctan2(P[..., 1], (P[..., 2] - .2) * .72 - P[..., 0] * .69)          # small feathers lie down the body like slates
        row = u / .0165; k_ = np.floor(row); fr = row - k_; sc = np.abs(((an * 5.5 + .5 * (k_ % 2)) % 1) - .5) * 2; d = d - .003 * np.clip(fr - .55 * sc ** 2, 0, 1) * np.clip((.13 - P[..., 0]) / .06, 0, 1)
        for k in range(9):                                                        # the shaggy throat
            a = k * .22; d = D.U(d, D.cap(P, (.085 + .012 * math.sin(k * 2.1), (k % 3 - 1) * .018, .318 - k * .0045), (.082 + .01 * math.cos(k), (k % 3 - 1) * .02, .285 - k * .006), .011, .002), .006)
        d = D.U(d, D.ell(P, (.135, 0, .356), (.03, .019, .021)), .012)
        for sy in (-1, 1):                                                        # each wing: coverts, then long flight feathers laid like slats
            for r_ in range(3):
                for k in range(6 - r_):
                    x0, z0 = .035 - r_ * .032 - k * .004, .29 - r_ * .03 - k * .014; L = .062 + r_ * .012; d = D.U(d, D.cap(P, (x0, sy * (.066 - r_ * .002), z0), (x0 - L * .85, sy * (.064 - r_ * .006), z0 - L * .62), .0135, .006), .0022)
            for k in range(8): d = D.U(d, D.cap(P, (-.02 - k * .004, sy * (.058 - k * .003), .235 - k * .009), (-.19 - k * .006 + abs(k - 2) * .012, sy * (.024 - k * .0012), .098 - k * .008 + k * .004), .0105, .0045), .0018)
        for k in range(5): d = D.U(d, D.cap(P, (-.1, (k - 2) * .009, .15), (-.262 + abs(k - 2) * .008, (k - 2) * .011, .035 + abs(k - 2) * .003 + (k - 2) * .007), .013, .010), .003)     # the tail
        return d
    C.sculpt(body, (-.3, -.11, -.01), (.2, .11, .42), ft, step=.0024)
    bk = mat('beak', (.025, .025, .028), rough=.32, coat=.3)
    def beak(P): return D.S(D.U(D.U(D.cap(P, (.13, 0, .359), (.196, 0, .356), .0165, .0085), D.cap(P, (.196, 0, .356), (.216, 0, .34), .0085, .002), .008), D.cap(P, (.13, 0, .349), (.2, 0, .347), .012, .005), .003), D.box(P, (.18, 0, .3478), (.045, .03, .0002)), .0006)
    C.sculpt(beak, (.09, -.04, .31), (.23, .04, .39), bk, step=.0012)
    for sy in (-1, 1): sph(.0072, (.112, sy * .0375, .364), mat('bead', (.03, .018, .01), rough=.03, coat=1.))
    bark = mat('bark', (.1, .075, .05), rough=.95, tex=TX['wood'], scale=6, amt=.7, bump=.9)
    def branch(P):
        w_ = .004 * np.sin(P[..., 0] * 90 + P[..., 2] * 60) + .003 * np.sin(P[..., 0] * 210 - P[..., 1] * 150); d = D.cap(P, (-.12, 0, -.05), (.03, 0, .035), .05, .034); d = D.U(d, D.cap(P, (.02, 0, .03), (.13, .01, .075), .032, .02), .02); d = D.U(d, D.cap(P, (.12, .01, .072), (.2, .0, .135), .02, .012), .012); d = D.U(d, D.cap(P, (.09, 0, .06), (.17, -.02, .02), .02, .008), .015); d = D.U(d, D.cap(P, (-.1, 0, -.04), (.08, .02, -.075), .05, .02), .03); return d + w_
    C.sculpt(branch, (-.2, -.09, -.14), (.24, .09, .17), bark, step=.0035)
    for (x, sy, zt) in ((-.012, -.03, .072), (.034, .026, .085)):
        curve_leg = D.mesh(lambda P: D.cap(P, (x - .004, sy, .16), (x, sy, zt), .0085, .0055), (x - .04, sy - .03, .04), (x + .04, sy + .03, .2), .002); D.to_blender(*curve_leg).data.materials.append(bk)
        for a in (-.5, 0, .5): v = D.mesh(lambda P: D.U(D.cap(P, (x, sy, zt), (x + .03, sy + a * .03, zt + .006), .005, .004), D.cap(P, (x + .03, sy + a * .03, zt + .006), (x + .044, sy + a * .042, zt - .012), .004, .001), .003), (x - .02, sy - .05, zt - .04), (x + .07, sy + .05, zt + .03), .0016); D.to_blender(*v).data.materials.append(bk)
    out('raven-perched', s, elev=4, yaw=8, anchor='center', key=1.7)

def lantern():
    s = reset(); m = mat('castiron', (.06, .052, .042), rough=.5, metal=.75, tex=TX['scratch'], scale=5, amt=.4, bump=.12); g = glass((.95, .85, .62), rough=.12); n = 6; tw = math.pi / 6
    lathe([(0, 0), (.15, 0), (.155, .02), (.12, .045), (.075, .07), (.045, .1), (.06, .13), (.04, .16), (.035, .24), (.055, .27), (.1, .31), (.165, .34), (.17, .36), (0, .365)], (0, 0, 0), m, segs=6)
    for k in range(n):
        a = k * math.pi / 3 + 0; a2 = a + math.pi / 3; r0, r1 = .13, .15; p0 = (r0 * math.cos(a), r0 * math.sin(a), .36); p1 = (r1 * math.cos(a), r1 * math.sin(a), .72)
        v = Vector(p1) - Vector(p0); c = (Vector(p0) + Vector(p1)) / 2; b = cyl(.009, v.length, c, m, verts=10); b.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); sph(.017, (p1[0] * 1.06, p1[1] * 1.06, .74), m); cyl(.012, .06, (p1[0] * 1.06, p1[1] * 1.06, .775), m, verts=8, r2=.001)
        q0 = (r0 * math.cos(a2), r0 * math.sin(a2), .36); q1 = (r1 * math.cos(a2), r1 * math.sin(a2), .72); me = bpy.data.meshes.new('pane'); me.from_pydata([[x * .96, y * .96, z] for x, y, z in (p0, q0, q1, p1)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('pane', me); bpy.context.collection.objects.link(o); me.materials.append(g)
        for (zz, rr) in ((.385, .131), (.70, .149)):
            x0, y0, x1, y1 = rr * math.cos(a), rr * math.sin(a), rr * math.cos(a2), rr * math.sin(a2); b = box((math.hypot(x1 - x0, y1 - y0), .012, .02), ((x0 + x1) / 2, (y0 + y1) / 2, zz), m, bevel=.003, rot=(0, 0, math.atan2(y1 - y0, x1 - x0)))
        th = np.linspace(0, math.pi, 12); mid = (np.array(p1[:2]) + np.array(q1[:2])) / 2; dr = (np.array(q1[:2]) - np.array(p1[:2])) / 2     # a pointed arch in the head of each pane
        for sg in (-1, 1):
            cu = bpy.data.curves.new('a', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0045; sp = cu.splines.new('POLY'); L_ = [(1 - t, .56 + .13 * math.sin(t * math.pi / 2)) for t in np.linspace(0, 1, 10)]; sp.points.add(9)
            for w_, (t, z) in zip(sp.points, L_): xy = mid + dr * t * sg; w_.co = (xy[0], xy[1], z, 1)
            o = bpy.data.objects.new('a', cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    lathe([(0, .72), (.185, .72), (.19, .735), (.17, .75), (.12, .8), (.09, .86), (.075, .87), (.075, .9), (.09, .905), (.05, .95), (.022, 1.02), (.03, 1.035), (.014, 1.05), (.02, 1.075), (.002, 1.13), (0, 1.13)], (0, 0, 0), m, segs=6)
    cyl(.026, .13, (0, 0, .43), mat('wax', (.85, .78, .6), rough=.5, emit=((1, .6, .25), .25))); fl = sph(.014, (0, 0, .525), glow((1, .62, .22), 26)); fl.scale = (.8, .8, 2.1); lamp_glow((0, 0, .53), 2.2, (1, .62, .28), .02)
    out('cemetery-lantern', s, elev=7, yaw=12)

def eye_ball(A, r=.012):
    """an eye looking along -y: the white, an iris ringed dark with fine spokes, a pupil, a clear cornea, veins creeping in from the back, the nerve"""
    sc = mat('sclera', (.86, .82, .74), rough=.28, coat=.5); sc.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .3; sph(r, (0, 0, 0), sc)
    px = 512; a = np.zeros((px, px, 3), np.uint8); a[:] = (190, 205, 215); c = px // 2; rnd = random.Random(2); cv2.circle(a, (c, c), 250, (40, 38, 30), -1, cv2.LINE_AA); cv2.circle(a, (c, c), 228, (120, 104, 78), -1, cv2.LINE_AA)
    for k in range(220):
        t = rnd.random() * 6.283; r0, r1 = rnd.uniform(90, 130), rnd.uniform(150, 226); q = rnd.uniform(.6, 1.6); cv2.line(a, (int(c + r0 * math.cos(t)), int(c + r0 * math.sin(t))), (int(c + r1 * math.cos(t)), int(c + r1 * math.sin(t))), tuple(int(min(255, v * q)) for v in (150, 135, 100)), 2, cv2.LINE_AA)
    cv2.circle(a, (c, c), 98, (6, 6, 6), -1, cv2.LINE_AA); im_ = imgmatc('iris', a, rough=.25); R_ = .0062; n = 40; v = [(0, 0, 0)]; f = []; uv = [(.5, .5)]
    for k in range(n): t = k * 2 * math.pi / n; v.append((R_ * math.cos(t), 0, R_ * math.sin(t))); uv.append((.5 + .49 * math.cos(t), .5 + .49 * math.sin(t)))
    rings = 8; v = []; uv = []
    for i in range(rings + 1):
        for k in range(n): t = k * 2 * math.pi / n; q = R_ * i / rings; v.append((q * math.cos(t), -math.sqrt((r * 1.012) ** 2 - q * q), q * math.sin(t))); uv.append((.5 + .49 * i / rings * math.cos(t), .5 + .49 * i / rings * math.sin(t)))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(rings) for k in range(n)]
    me = bpy.data.meshes.new('iris'); me.from_pydata(v, [], f); ul = me.uv_layers.new()
    for l in me.loops: ul.data[l.index].uv = uv[l.vertex_index]
    me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); o = bpy.data.objects.new('iris', me); bpy.context.collection.objects.link(o); me.materials.append(im_)
    ve = A.flesh('evein', (.55, .07, .05), sss=.1); cyl(.0021, .011, (.001, .0155, 0), A.flesh('nerve', (.75, .55, .42)), rot=(math.pi / 2, 0, .1), verts=20)
    for k in range(16):
        ph = k * 6.283 / 16 + rnd.uniform(-.15, .15); cu = bpy.data.curves.new('v', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00016; sp = cu.splines.new('POLY'); sp.points.add(13)
        for i, w_ in enumerate(sp.points): th = math.radians(150 - 100 * i / 13 * rnd.uniform(.97, 1.0)); ph += rnd.uniform(-.1, .1); w_.co = (1.004 * r * math.sin(th) * math.cos(ph), -1.004 * r * math.cos(th), 1.004 * r * math.sin(th) * math.sin(ph), 1); w_.radius = 1.2 - i / 13
        o = bpy.data.objects.new('v', cu); bpy.context.collection.objects.link(o); cu.materials.append(ve)

def in_jar(what):
    def fn():
        import props_anatomy as A
        s = reset()
        if what == 'heart': A.heart(); col, k = (.8, .43, .1), .66
        else: eye_ball(A); col, k = (.42, .6, .42), 2.9
        if what == 'heart':                                                       # the coronary vessels, laid on the surface by casting down onto it
            bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); rv, bv = A.flesh('cor', (.45, .04, .03)), A.flesh('corv', (.16, .14, .26)); rnd = random.Random(5)
            def lay(p2, r0, m_):
                q = []
                for (x, z) in p2:
                    hit, loc, *_ = s.ray_cast(dg, Vector((x, -.3, z)), Vector((0, 1, 0)))
                    if hit: q.append(loc + Vector((0, -r0 * .3, 0)))
                if len(q) < 3: return
                cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r0; sp = cu.splines.new('POLY'); sp.points.add(len(q) - 1)
                for i, (w_, c_) in enumerate(zip(sp.points, q)): w_.co = (*c_, 1); w_.radius = 1 - .7 * i / len(q)
                o = bpy.data.objects.new('c', cu); s.collection.objects.link(o); cu.materials.append(m_)
            def branch(x, z, a, L, r0, m_, depth=0):
                p = []; n = 16
                for i in range(n):
                    p.append((x, z)); a += rnd.uniform(-.16, .16); x += math.cos(a) * L / n; z += math.sin(a) * L / n
                    if depth < 2 and i in (4, 7, 10, 13): branch(x, z, a + (1 if (i // 3) % 2 else -1) * rnd.uniform(.5, .9), L * .42, r0 * .55, m_, depth + 1)
                lay(p, r0, m_)
            branch(.016, .02, math.radians(-72), .075, .0017, rv); branch(.02, .018, math.radians(-70), .07, .0013, bv); branch(-.02, .022, math.radians(-105), .06, .0014, rv); branch(-.004, .02, math.radians(-95), .05, .0011, rv)
        bpy.context.view_layer.update(); obs = [o for o in s.objects if o.type in ('MESH', 'CURVE')]; root = bpy.data.objects.new('root', None); s.collection.objects.link(root)
        for o in obs:
            if o.parent is None: mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
        root.scale = (k,) * 3; root.rotation_euler = (0, .2, 0) if what == 'heart' else (math.radians(-10), 0, math.radians(-24)); root.location = (0, 0, .078 if what == 'heart' else .07)
        r, h = .068, .19; prof = [(0, 0), (r - .006, 0), (r, .006), (r, h - .03), (r * .92, h - .014), (r * .72, h - .002), (r * .7, h + .01), (r * .8, h + .014), (r * .8, h + .022), (r * .7, h + .026)]
        gl = lathe(prof, (0, 0, 0), glass((.93, .97, .95), rough=.01), segs=72); gl.modifiers.new('s', 'SOLIDIFY').thickness = .0022
        bk = cyl(r - .0025, h - .038, (0, 0, (h - .03) / 2), mat('spirits', col, rough=.6, emit=(col, .42)), verts=96, bevel=.004); bm = bmesh.new(); bm.from_mesh(bk.data)     # the back half only: colour with the light behind it
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=bk.matrix_world.inverted() @ Vector((0, .004, 0)), plane_no=(0, -1, 0), clear_outer=True); bm.to_mesh(bk.data)
        lathe([(r - .012, h - .035), (r - .0045, h - .0335)], (0, 0, 0), mat('meniscus', (.9, .92, .85), rough=.1, alpha=.5), segs=64)
        cyl(r * .72, .034, (0, 0, h + .036), mat('cork', (.42, .27, .13), rough=.92, tex=TX['nap'], scale=9, amt=.55, bump=.4), verts=48, bevel=.004)
        out(what + '-jar', s, elev=6)
    return fn
T = {'gravestone-death-head': death_head, 'gravestone-willow': willow, 'gravestone-cross': cross, 'gravestone-leaning': leaning, 'obelisk': obelisk, 'coffin': coffin, 'raven-perched': raven, 'cemetery-lantern': lantern, 'eyeball-jar': in_jar('eyeball'), 'heart-jar': in_jar('heart')}
if __name__ == '__main__': run(T)
