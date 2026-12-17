"""The moon as an orb (17 Dec 2026, Marie: the moon "looks like a flat paper plate against the sky. Can that be an orb?").
A sphere with darker seas and craters, lit by the sun from the side its phase needs, a faint earthshine on the dark part;
24 phases, from new (0) through full (12) back round. The site shows the one nearest tonight's age.
   python3 tools/props_moon.py   ->  assets/rooms/moon/moon-00.png ... moon-23.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *

OUTD = os.path.join(ROOT, 'assets', 'rooms', 'moon'); os.makedirs(OUTD, exist_ok=True)

def moon_tex(px=1024):
    rng = np.random.default_rng(1969)
    base = np.full((px // 2, px), 205, np.float32)
    n = cv2.resize(rng.normal(0, 1, (8, 16)).astype(np.float32), (px, px // 2), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.normal(0, 1, (32, 64)).astype(np.float32), (px, px // 2), interpolation=cv2.INTER_CUBIC)
    base -= np.clip(n * 50 + 10, 0, 90)                                   # the seas
    base += n2 * 8
    for k in range(260):                                                  # craters: a dark floor and a bright rim
        x, y = int(rng.uniform(0, px)), int(rng.uniform(px * .05, px * .45)); r = int(abs(rng.normal(0, 1)) * 10 + 3)
        cv2.circle(base, (x, y), r, -18, -1, cv2.LINE_AA) if False else None
        m = np.zeros_like(base); cv2.circle(m, (x, y), r, 1, -1, cv2.LINE_AA); base -= m * 16
        m2 = np.zeros_like(base); cv2.circle(m2, (x, y), r, 1, max(1, r // 4), cv2.LINE_AA); base += m2 * 22
    img = np.clip(base, 0, 255).astype(np.uint8)
    return cv2.merge([img, (img * .98).astype(np.uint8), (img * .96).astype(np.uint8)])

def render(i, n=24):
    s = reset(); s.cycles.samples = 48
    w = s.world.node_tree.nodes['Background']; w.inputs[1].default_value = 0.
    tex = moon_tex(); m = imgmatc('moonsurf', tex, rough=.95)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35
    im = [x for x in nt.nodes if x.type == 'TEX_IMAGE'][0]; nt.links.new(im.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    # earthshine: the dark part glows faintly
    b.inputs['Emission Color'].default_value = (.35, .4, .55, 1); b.inputs['Emission Strength'].default_value = .025
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=48, location=(0, 0, 0)); o = bpy.context.active_object
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.rotation_euler = (0, 0, math.radians(-90))
    ph = i / n; a = 2 * math.pi * ph
    d = Vector((math.sin(a), math.cos(a), .05)).normalized()          # towards the sun: behind at new, beside at the quarters, behind us at full
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = 4.5; ld.angle = .01; ld.color = (1, .97, .9)
    l = bpy.data.objects.new('sun', ld); bpy.context.collection.objects.link(l); l.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = 2.5
    c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); s.camera = c; c.location = (0, -10, 0); c.rotation_euler = (math.pi / 2, 0, 0)
    s.render.resolution_x = s.render.resolution_y = 160
    path = os.path.join(OUTD, 'moon-%02d.png' % i); s.render.filepath = path; bpy.ops.render.render(write_still=True)
    # a soft halo of light round the lit part, by how much of it is lit
    im_ = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32); lit = (1 - math.cos(a)) / 2
    lum = im_[:, :, :3].mean(-1) * im_[:, :, 3] / 255
    halo = cv2.GaussianBlur(lum, (0, 0), 9) * (.9 * lit + .1)
    disc = im_[:, :, 3] / 255
    body = np.clip(lum / 120., .16, 1.) * disc * 255                      # the unlit part shows only faintly, as earthshine does
    out_a = np.clip(body + halo * 1.3 * (1 - disc), 0, 255)
    col = np.where(im_[:, :, 3:4] > 0, im_[:, :, :3], np.array([205, 225, 240], np.float32))
    im_[:, :, :3] = col; im_[:, :, 3] = out_a
    cv2.imwrite(path, np.clip(im_, 0, 255).astype(np.uint8)); print('wrote', path, flush=True)

if __name__ == '__main__':
    for i in range(24): render(i)
