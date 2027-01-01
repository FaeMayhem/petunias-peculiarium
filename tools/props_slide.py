"""The microscope slide, Episode 9's find (31 Dec 2026): a strip of plate glass with a square cover glass over a dried brown smear,
   a narrow paper label at one end written in Petunia's ink. It lies in the study's desk drawer from 3 January (assets/weekly.js).
   python3 tools/props_slide.py [--quick]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_study import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def smear_png(path, n=700):
    """the smear: a thin brown drop dried darker round its rim, crazed and flaking, clear at the edges"""
    rng = np.random.default_rng(1872); yy, xx = np.mgrid[0:n, 0:n] / (n - 1.) * 2 - 1
    def noise(f):
        g = rng.random((f + 3, f + 3)).astype(np.float32); return cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC)
    a = np.arctan2(yy, xx); r = np.hypot(xx * .92, yy * 1.12) + (noise(4) - .5) * .30 + (noise(13) - .5) * .09
    body = np.clip((.66 - r) / .06, 0, 1); rim = np.exp(-((r - .60) / .055) ** 2); rim2 = np.exp(-((r - .44) / .03) ** 2)
    dens = body * (.56 + .22 * noise(9) + .5 * rim + .16 * rim2)
    pts = rng.random((170, 2)) * 2 - 1; d = np.sort(np.stack([np.hypot(xx - p[0], yy - p[1]) for p in pts]), 0)
    dens *= np.clip((d[1] - d[0]) / .012, .62, 1)                                  # the cracks between the flakes
    for _ in range(26):                                                             # a few loose flecks outside it
        x, y = rng.normal(0, .55, 2); dens = np.maximum(dens, .6 * (np.hypot(xx - x, yy - y) < rng.uniform(.006, .02)))
    img = np.zeros((n, n, 4), np.uint8); t = np.clip(dens, 0, 1)[..., None]
    img[..., :3] = ((1 - t) * np.array([126, 56, 22]) + t * np.array([44, 10, 5])).astype(np.uint8); img[..., 3] = (np.clip(dens * 1.7, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(img).save(path); return path

def label(path):
    W, H = 420, 640; im = Image.new('RGB', (W, H), (231, 219, 188)); d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype(os.path.join(ROOT, 'tools/room3d-art/IMFeENit28P.ttf'), s)
    d.rectangle((16, 16, W - 17, H - 17), outline=(70, 44, 30), width=5)
    for s, y, z in (('Man,', 90, 136), ('or horse?', 232, 100), ('1872', 430, 136)):
        w = d.textlength(s, font=f(z)); d.text(((W - w) / 2, y), s, font=f(z), fill=(48, 30, 24))
    d.line((90, 395, W - 90, 395), fill=(70, 44, 30), width=3)
    a = np.asarray(im).astype(np.float32); n = cv2.resize(np.random.default_rng(3).random((20, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    Image.fromarray(np.clip(a * (.9 + .16 * n[..., None]), 0, 255).astype(np.uint8)).save(path); return path

def flat(w, d, loc, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(0, 0, 0)); o = bpy.context.object; o.scale = (w, d, 1); o.data.materials.append(m); return o

def picture(name, path, rough):
    """a picture with its own transparency laid on a plane"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough; return m

def slide():
    s = reset(); k = 10.                                                            # ten times life size: 3 x 1 inches
    W, D, H = .0762 * k, .0254 * k, .0014 * k
    tmp = '/tmp/'; body = mat('plate', (.50, .66, .58), rough=.04); bs = body.node_tree.nodes['Principled BSDF']; bs.inputs['Alpha'].default_value = .30
    edge = mat('edge', (.16, .42, .32), rough=.12)
    g = box((W, D, H), (0, 0, H / 2), body, bevel=.0015 * k / 10)
    for y in (-1, 1): box((W, .004, H), (0, y * D / 2, H / 2), edge, bevel=.001)    # the green you see in the cut edge of old plate glass
    for x in (-1, 1): box((.004, D, H), (x * W / 2, 0, H / 2), edge, bevel=.001)
    sm = flat(D * .74, D * .74, (.05, 0, H + .0008), picture('smear', smear_png(tmp + 'smear.png'), .55))
    cov = mat('cover', (.72, .82, .78), rough=.03); cov.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .05
    c = D * .84; box((c, c, .0026), (.05, .002, H + .0030), cov, bevel=.0006, rot=(0, 0, math.radians(2.5)))
    rim = mat('balsam', (.62, .44, .18), rough=.2); rim.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .55   # the cement gone amber round the cover glass
    for dx, dy, w, d in ((0, c / 2, c, .0035), (0, -c / 2, c, .0035), (c / 2, 0, .0035, c), (-c / 2, 0, .0035, c)): box((w, d, .003), (.05 + dx, .002 + dy, H + .003), rim, bevel=.0008)
    lb = flat(.16, D * .92, (-W / 2 + .092, 0, H + .0009), picture('label', label(tmp + 'slab.png'), .9))
    for o in list(bpy.context.scene.objects):
        o.select_set(False)
    e = bpy.data.objects.new('turn', None); bpy.context.collection.objects.link(e)
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: o.parent = e
    e.rotation_euler = (0, 0, math.radians(20)); bpy.context.view_layer.update()
    floor_shadow(); shoot(s, SC + 'slide.png', elev=62, anchor='mid', target=((560, 330), (26, 22, 534, 300)), samples=40 if '--quick' in sys.argv else 160)

if __name__ == '__main__': slide()
