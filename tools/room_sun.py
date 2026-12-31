"""The real sun through a room's window (29 Dec 2026, segment 5b of the rebuild).

The sun's own patch is NOT baked: the page works it out live from the real sun's place (assets/house3d/house.js, "the sun").
All this tool adds is the light that BOUNCES off the patch into the rest of the room, baked once for one middling sun, which the
page then scales by how much sun is really coming in. It works from the room's SAVED scene, so nothing else is baked again
and the map layout is untouched: two new files beside the room's others, and one `sun` entry in assets/house3d/house.json.

    python3 tools/room_sun.py <room> bounce [alt off]   lm-shell-sun.webp, lm-things-sun.webp, and `sun` in house.json   (about 10 minutes)
    python3 tools/room_sun.py <room> ref <alt> <off>    a Cycles picture with a true sun, to hold the page's patch against (PEC_STAND, PEC_CAM, PEC_PX, PEC_SAMPLES)

alt: the sun's height in degrees. off: its bearing less the window's `heading` (0 = straight in at the window, + = clockwise seen
from above). The bounce is baked at alt 40, off 15 unless told otherwise. The scene is <work folder>/scene.blend, as for the bakes
(PEC_BAKE_DIR); a new chat fetches it from the branch `scenes`.
"""
import sys, os, math, json, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
room = sys.argv[1]; importlib.import_module(room + '_bake')
import roombake as RB
from roombake import R, bpy, np, Vector
import cv2
from PIL import Image

def sun_dir(alt, off):
    """the way TO the sun in the room's own metres; the window is in the -x wall, or the +x wall if the room says winwall right"""
    sg = 1 if R.EXTRA.get('winwall') == 'right' else -1; a, o = math.radians(alt), math.radians(off)
    return Vector((sg * math.cos(o) * math.cos(a), -sg * math.sin(o) * math.cos(a), math.sin(a)))

def add_sun(alt, off, strength, name='L_sun'):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = strength; d.angle = math.radians(.53); d.color = (1, 1, 1)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.rotation_euler = (-sun_dir(alt, off)).to_track_quat('-Z', 'Y').to_euler(); return o

def matt():
    for m in bpy.data.materials:                                    # as the light bakes have it: everything matt, glass lets light through
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            b = m.node_tree.nodes['Principled BSDF']; i = b.inputs['Metallic']
            for l in list(i.links): m.node_tree.links.remove(l)
            i.default_value = 0.; b.inputs['Transmission Weight'].default_value = 0.
            if 'glass' in m.name:
                nt = m.node_tree; b.inputs['Alpha'].default_value = 1.; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
                nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])

def smooth(a, g, r):
    g = np.cbrt(np.clip(np.nan_to_num(g[..., :3]).mean(axis=2), 0, None)); m = (g > 1e-3).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.); top = float(np.percentile(a[m > 0], 99.5)); a = np.minimum(a, top); out = np.zeros_like(a); w = np.zeros_like(m)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            k = math.exp(-(dx * dx + dy * dy) / (r * r * .5)); G = np.roll(g, (dy, dx), (0, 1)); W = k * np.roll(m, (dy, dx), (0, 1)) * np.exp(-((G - g) / (.06 * (g + .05))) ** 2); w += W; out += W[..., None] * np.roll(a, (dy, dx), (0, 1))
    return out / np.maximum(w, 1e-6)[..., None] * m[..., None]

def bounce(alt=40., off=15.):
    px = int(os.environ.get('PEC_LM_PX', 1024)); smp = int(os.environ.get('PEC_LM_SAMPLES', 128)); tops = {}
    has_loose = 'loose' in RB.opened()                               # a room with loose things (Petunia's kitchen): they get the bounce too, each with its rivals gone (31 Dec)
    for name in ('things', 'shell') + (('loose',) if has_loose else ()):
        f = os.path.join(R.WORK, 'lm-%s-sun.npy' % name)
        if name == 'loose' and not os.path.exists(f):
            was = RB.opened
            def with_sun(): s = was(); add_sun(alt, off, 1.); return s
            RB.opened = with_sun; RB.bake_light('sun', 'loose'); RB.opened = was
        if not os.path.exists(f):
            s = RB.opened(); s.cycles.samples = smp; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.sample_clamp_indirect = float(os.environ.get('PEC_CLAMP', 8))
            RB.sources(s, ()); add_sun(alt, off, 1.); matt(); RB.show_loose(room=True)
            o = bpy.data.objects[name]; img = bpy.data.images.new('lm', px, px, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
            RB.aim(o, img); RB.only(o)
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'}, margin=8, use_clear=True)      # only what has bounced: the page draws the patch itself
            a = RB.pixels(img)[..., :3]; np.save(f, a.astype(np.float16)); print('sun bounce', name, px, smp, 'mean %.4f max %.2f' % (a.mean(), a.max()))
        a = np.nan_to_num(np.load(f).astype(np.float32), nan=0., posinf=0., neginf=0.); lum = a.max(axis=2); mk = lum > 0
        top = float(np.percentile(lum[mk], 99.8)) if mk.any() else 1.
        if int(os.environ.get('PEC_SMOOTH', 0)) and name != 'loose':      # a small window's bounce comes out blotchy: PEC_SMOOTH=9 (the bathroom) evens it out, guided by the clean sky map so edges stay
            a = smooth(a, np.load(f.replace('-sun', '-sky')).astype(np.float32), int(os.environ['PEC_SMOOTH'])); lum = a.max(axis=2); mk = lum > 0; top = float(np.percentile(lum[mk], 99.8)) if mk.any() else 1.
        e = cv2.medianBlur(np.cbrt(np.clip(a / top, 0, 1)), 3); e = cv2.bilateralFilter(e, 7, .05, 2.2); e = cv2.bilateralFilter(e, 5, .035, 1.6)
        q = np.clip(e * 255 + np.random.default_rng(5).uniform(-.5, .5, e.shape), 0, 255).astype(np.uint8)
        Image.fromarray(q).save(os.path.join(R.DEST, 'lm-%s-sun.webp' % name), quality=90, method=6); tops[name] = round(top, 5)
    hj = os.path.join(RB.ROOT, 'assets', 'house3d', 'house.json'); h = json.load(open(hj, encoding='utf-8'))
    h['rooms'][room].setdefault('sun', {}).update({'at': [alt, off], 'tops': tops}); json.dump(h, open(hj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('sun bounce written', tops)

def ref(alt, off):
    s = RB.opened(); RB.sources(s, ('sky',)); add_sun(alt, off, float(os.environ.get('PEC_SUN', 5.)))
    if 'hidden' in bpy.data.objects: bpy.data.objects['hidden'].visible_camera = False
    s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 48)); s.cycles.use_denoising = True
    w, h = [int(v) for v in os.environ.get('PEC_PX', '960x600').split('x')]; s.render.resolution_x, s.render.resolution_y = w, h
    a, b, f = R.STANDS[os.environ.get('PEC_STAND', R.FIRST)]
    if os.environ.get('PEC_CAM'): a, b, f = os.environ['PEC_CAM'].split(';'); a = [float(v) for v in a.split(',')]; b = [float(v) for v in b.split(',')]; f = float(f)
    a = Vector(a); b = Vector(b); s.camera.location = a; s.camera.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.angle_y = math.radians(f)
    s.render.filepath = os.path.join(R.WORK, 'sunref-%g-%g%s.png' % (alt, off, os.environ.get('PEC_TAG', ''))); s.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); print('ref', s.render.filepath)

if __name__ == '__main__':
    step = sys.argv[2] if len(sys.argv) > 2 else ''; n = [float(v) for v in sys.argv[3:5]]
    if step == 'bounce': bounce(*n)
    elif step == 'ref': ref(*n)
    else: print(__doc__)
