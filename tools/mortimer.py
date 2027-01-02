"""Uncle Mortimer's portrait, in oils (2 Jan 2027, the study in 3D). The old one was a cartoon and looked like a sticker in a real room. The sitter is MakeHuman's stock old man
(CC0), lit by one window; the picture is then worked over into brush strokes and varnished. Bald, white side-whiskers, black coat, a red stud: as he always was. His eyes are left
out of the picture's own stare: he looks at whoever is painting him.   python3 tools/mortimer.py out.webp"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from roombake import *                     # noqa
import props_automaton as AU, props_medium as PM, props_cosy as PC, props_china as CH, mh_body as MB
from mathutils.bvhtree import BVHTree
OLD = {'body/universal-female-old-averagemuscle-averageweight': .9, 'body/caucasian-female-old': 1, 'face/neck/neck-double-incr': .3, **{'face/%s' % (k % {'s': q}): w for q in 'lr' for k, w in (('cheek/%(s)s-cheek-volume-decr', .6), ('cheek/%(s)s-cheek-inner-decr', .4), ('eyes/%(s)s-eye-bag-incr', .8), ('eyes/%(s)s-eye-eyefold-angle-down', .7), ('eyes/%(s)s-eye-scale-decr', .35))}, 'face/mouth/mouth-upperlip-height-decr': .6, 'face/mouth/mouth-lowerlip-height-decr': .5, 'face/chin/chin-prominent-incr': .35, 'face/chin/chin-height-incr': .3, 'face/nose/nose-width1-incr': .3, 'face/nose/nose-volume-incr': .35, 'face/forehead/forehead-trans-backward': .3}   # (the stock of ages here is the old woman's; the nose, the jaw and the whiskers do the rest)

def have(n): return os.path.exists(os.path.join(MB.MH, 'targets', n + '.target'))

def main_(out):
    s = reset(); T = gen_textures(); rn = random.Random(4); tg = {k: v for k, v in {**OLD, 'face/head/head-rectangular': .5, 'face/nose/nose-hump-incr': .5, 'face/nose/nose-scale-vert-incr': .3, 'face/mouth/mouth-angles-down': .5, 'face/chin/chin-width-incr': .3}.items() if have(k)}; print('targets', list(tg))
    b = MB.build_body(tg, 'mort'); E = [b.helper('l-eye'), b.helper('r-eye')]; C = [sum(p, Vector()) / len(p) for p in E]; R = max((p - C[0]).length for p in E[0]); ez = C[0].z
    skin = mat('mskin', (.52, .3, .2), rough=.5, coat=.1); ob = AU.settle(b, lambda c: c.z > ez - .175 and abs(c.x) < (.095 if c.z > ez - .1 else .058), 2); ob.data.materials.clear(); ob.data.materials.append(skin)
    for v in ob.data.vertices:                                                # the creases of a man who has been disappointed for forty years
        p = v.co; h_ = p.z - ez
        if p.y < C[0].y + .03 and abs(p.x) < .06:
            k = math.exp(-((h_ - .052) / .018) ** 2) * (1 - (p.x / .06) ** 2); p.y += .0011 * k * math.sin(h_ * 900 + 3 * math.cos(p.x * 40)) ; k2 = math.exp(-((h_ - .016) / .014) ** 2 - ((abs(p.x) - .006) / .0025) ** 2); p.y += .0013 * k2
    nt = skin.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Subsurface Weight'].default_value = .25; bs.inputs['Subsurface Radius'].default_value = (.012, .005, .003)
    tree = BVHTree.FromPolygons([tuple(v.co) for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
    eye = imgmat('meye', AU.eye_picture(os.path.join(PM.TEX, 'mort-eye.png')), .05, 0.); hair = mat('mhair', (.7, .68, .62), rough=.8, sheen=.3)
    for c in C:
        r = R * .97; e = PM.ico(r, (0, 0, 0), eye, 4); l = e.data.uv_layers.active or e.data.uv_layers.new(name='UVMap')
        for lp in e.data.loops: p = e.data.vertices[lp.vertex_index].co; l.data[lp.index].uv = (.5 + p.x / r * .5, .5 + p.z / r * .5) if p.y < 0 else (.02, .02)
        e.rotation_euler = (.0, 0, -.3); e.location = c
    # whiskers, brows, a fringe of white round the back: short locks combed down and back off the skin
    def tuft(x0, z0, d, L_, w, n=3):
        h = tree.ray_cast(Vector((x0, -.6 if abs(x0) < .06 else z0 * 0 - .0, z0)), Vector((0, 1, 0))) if abs(x0) < .062 else tree.ray_cast(Vector((math.copysign(.3, x0), d[3], z0)), Vector((-math.copysign(1, x0), 0, 0)))
        if not h[0]: return
        p, nn = Vector(h[0]), Vector(h[1]); D = Vector(d[:3]).normalized()
        for k in range(n): q = p + Vector((rn.gauss(0, .003), rn.gauss(0, .004), rn.gauss(0, .003))); DD = (D + Vector([rn.gauss(0, .22) for _ in range(3)])).normalized(); CH.tube([tuple(q - nn * .001), tuple(q + DD * L_ * .5 + nn * .006), tuple(q + DD * L_ + nn * .003)], [w, w * .8, w * .15], hair, 4, 'lock')
    for sx in (-1, 1):
        for _ in range(460): z = ez - rn.uniform(-.02, .082); y = C[0].y + .062 - (ez - z) * .32 + rn.uniform(-.02, .022); tuft(sx * .09, z, (sx * .25, -.15, -1, y), rn.uniform(.014, .03), .0009)
        for _ in range(420): z = ez + rn.uniform(-.06, .05); tuft(sx * .09, z, (sx * .1, 1, -.5, C[0].y + rn.uniform(.095, .15)), rn.uniform(.015, .035), .0009)
        for _ in range(90): u = rn.random(); tuft(sx * (.014 + .036 * u), ez + .021 + .006 * math.sin(PI_ * u) + rn.uniform(-.002, .002), (sx * 1, -.25, .1 - .5 * u, 0), rn.uniform(.008, .014), .0007, 2)
    # the coat, the collar, the stud
    cloth = mat('mcoat', (.008, .008, .01), rough=.85, sheen=.3, tex=T['nap'], scale=5, amt=.2); lin = mat('mlinen', (.62, .6, .54), rough=.9); nk = ez - .17; cy = C[0].y + .085
    def coat(u, v): a = u * 2 * PI_; w = .075 + (.25 - .075) * min(1, v * 1.5) ** .55; d = .085 + .045 * min(1, v * 1.7); return Vector((math.sin(a) * w, cy + .02 - math.cos(a) * d * (1 + .1 * math.cos(a)), nk + .018 - .36 * v ** 1.5 - .035 * min(1, v * 3)))
    PC._grid('coat', 64, 20, coat, cloth, thick=.008, out=(0, -1, 0)); PC._grid('collar', 50, 6, lambda u, v: Vector((math.sin(u * 2 * PI_) * (.071 + .004 * v), cy + .008 - math.cos(u * 2 * PI_) * (.078 + .004 * v), nk - .012 + .058 * v - .018 * max(0, math.cos(u * 2 * PI_)) ** 8 * v)), lin, thick=.002, out=(0, -1, 0))
    for sx in (-1, 1): PC._grid('lapel', 8, 14, lambda u, v, sx=sx: Vector((sx * (.006 + .07 * u * math.sin(PI_ * min(1, .25 + v * .75)) + .03 * (1 - v)), cy - .112 - .03 * min(1, v * 1.4) - .004 * u, nk - .02 - .24 * v)), mat('msilk', (.02, .02, .024), rough=.35, sheen=.4), thick=.004, out=(0, -1, 0))
    PC._grid('shirt', 6, 10, lambda u, v: Vector(((u - .5) * .07 * (1 - .75 * v), cy - .1 - .028 * min(1, v * 1.4), nk - .012 - .17 * v)), lin, thick=.002, out=(0, -1, 0)); [PC._grid('tie', 10, 8, lambda u, v, sx=sx: Vector((sx * (.004 + .05 * u), cy - .113 - .006 * math.sin(PI_ * u), nk - .012 + (v - .5) * (.012 + .03 * math.sin(PI_ * min(1, u * .8 + .1))))), cloth, thick=.006, out=(0, -1, 0)) for sx in (-1, 1)]; PM.ico(.0058, (0, cy - .137, nk - .075), mat('mstud', (.5, .01, .015), rough=.1, coat=1.), 3)
    ob.rotation_mode = 'XYZ'
    bg = bpy.data.meshes.new('bg'); bg.from_pydata([(-2, .9, ez - 2), (2, .9, ez - 2), (2, .9, ez + 2), (-2, .9, ez + 2)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('bg', bg); bpy.context.collection.objects.link(o); bg.materials.append(mat('mbg', (.045, .038, .022), rough=.9))
    def area_(loc, e, size, col, at): L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.size = size; L.color = col; q = bpy.data.objects.new('a', L); bpy.context.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    at = (0, 0, ez - .05); area_((-1.1, -1.3, ez + .7), 42, .5, (1, .88, .68), at); area_((1.6, -.9, ez), 4, 1., (.7, .8, 1), at); area_((.5, .4, ez + .4), 5, .6, (1, .8, .55), (0, .8, ez)); area_((.9, .5, ez + .5), 7, .3, (1, .9, .75), at)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); bpy.context.collection.objects.link(co); co.location = (-.42, -1.45, ez - .02); co.rotation_euler = (Vector((0, 0, ez - .065)) - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 85; cam.sensor_width = 24; cam.sensor_fit = 'HORIZONTAL'; s.camera = co
    s.render.engine = 'CYCLES'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 720, 920; s.render.filepath = '/home/claude/scratch/mort.png'; s.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True); paint(out)

def paint(out, src='/home/claude/scratch/mort.png'):
    """strokes: short dabs laid along the form, big ones first, then smaller where there is something to see; a canvas, a varnish gone brown, fine cracks"""
    im = cv2.imread(src).astype(np.float32); h, w = im.shape[:2]; rg = np.random.default_rng(2); g = cv2.GaussianBlur(cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 4).astype(np.float32); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); cv = cv2.GaussianBlur(im, (0, 0), 9).copy()
    for r, n, th in ((13, 5000, 0), (7, 14000, 5), (3.5, 30000, 9), (1.8, 34000, 14)):
        ref = cv2.GaussianBlur(im, (0, 0), r * .55); er = np.abs(ref - cv).sum(2); X, Y = rg.integers(0, w, n), rg.integers(0, h, n)
        for x, y in zip(X, Y):
            if er[y, x] < th and r < 13: continue
            a = math.atan2(gy[y, x], gx[y, x]) + PI_ / 2 + rg.normal(0, .18); L_ = r * rg.uniform(1.6, 3.4); c = ref[y, x] * rg.uniform(.94, 1.06) + rg.normal(0, 2.2, 3); cv2.line(cv, (int(x - math.cos(a) * L_), int(y - math.sin(a) * L_)), (int(x + math.cos(a) * L_), int(y + math.sin(a) * L_)), [float(v) for v in c], max(1, int(r)), cv2.LINE_AA)
    det = im - cv2.GaussianBlur(im, (0, 0), 3); cv = cv + det * .35; lum = cv.mean(2); rel = (lum - cv2.GaussianBlur(lum, (0, 0), 2)); cv += cv2.Sobel(rel, cv2.CV_32F, 1, 1, ksize=3)[..., None] * .5
    yy, xx = np.mgrid[0:h, 0:w]; cv *= (1 + .035 * np.sin(xx * 2.1) * np.sin(yy * 2.1))[..., None]; v = 1 - .5 * np.clip((((xx / w - .5) / .62) ** 2 + ((yy / h - .47) / .66) ** 2), 0, 1.3) ** 1.6; cv *= v[..., None]; cv = cv * np.array((.74, .93, 1.02)) + np.array((6, 9, 12)); cv2.imwrite(out, np.clip(cv, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 86]); print('wrote', out)

PI_ = math.pi
if __name__ == '__main__': paint(sys.argv[1]) if '--paint' in sys.argv else main_(sys.argv[1])
