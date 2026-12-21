"""The carved walnut frame round every page (assets/img/rail.jpg and pilaster.jpg), 21 Dec 2026. Replaces the image-generator frame.
A running acanthus scroll drawn as a height map (a stem winding from spiral to spiral, leaves thrown off either side, turned beads along
the edges), cut into a slab in Blender and rendered with the house's scanned walnut (Poly Haven) and brass beads. Tiles along its length.
   python3 tools/frame_walnut.py [rail pilaster] [--quick]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
W, H = 864, 174; K = 3                      # finished size; the relief is cut at three times that
TILE = 432                                  # one full wave of the scroll (two spirals); twice along the length

def puff(mask, r, p=.5):
    d = cv2.distanceTransform((mask > 127).astype(np.uint8), cv2.DIST_L2, 5) / (r * K); return np.clip(d, 0, 1) ** p
class Relief:
    def __init__(s): s.w = W * K; s.h = H * K; s.z = np.zeros((s.h, s.w), np.float32)
    def add(s, pts, r, top, p=.5, vein=None):
        """one leaf or lobe: an outline puffed up into a rounded form, laid over what is there; drawn three times so it wraps"""
        pts = np.asarray(pts, np.float32)
        for dx in (-W, 0, W):
            m = np.zeros((s.h, s.w), np.uint8); q = (pts + (dx, 0)) * K
            if q[:, 0].max() < 0 or q[:, 0].min() > s.w: continue
            cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            h = cv2.GaussianBlur(puff(m, r, p), (0, 0), .55 * K) * top
            if vein is not None:
                v = np.full((s.h, s.w), 255, np.uint8); vv = (np.asarray(vein, np.float32) + (dx, 0)) * K
                cv2.polylines(v, [np.round(vv * 16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4)
                dv = cv2.distanceTransform((v > 127).astype(np.uint8), cv2.DIST_L2, 5) / K; h = h * (1 - .5 * np.exp(-np.minimum(dv / 1.5, 9) ** 2))
            on = m > 127; s.z[on] = np.maximum(s.z[on] * .55, h[on])      # a leaf laid over another sinks what is under it
def stroke(pts, w):
    """outline of a tapering stroke along pts, half-widths w"""
    p = np.asarray(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1); w = np.asarray(w)[:, None]
    return np.concatenate([p + n * w, (p - n * w)[::-1]])
def leaf(R, base, ang, L, wid, bend=0., top=.8, lobes=4, side=1):
    """an acanthus leaf: a curling spine with rounded lobes down both sides, each with its own hollow"""
    n = 40; t = np.linspace(0, 1, n); a = ang + bend * t ** 1.4; x = np.cumsum(np.cos(a)) * L / n; y = np.cumsum(np.sin(a)) * L / n; sp = np.stack([base[0] + x, base[1] + y], 1)
    for k in range(lobes):
        u = .12 + .72 * k / lobes; i = int(u * (n - 1)); s_ = wid * (1.05 - .55 * u)
        for sg in (-1, 1):
            la = a[i] + sg * (.95 - .35 * u); q = np.linspace(0, 1, 14); ll = s_ * 1.35
            lx = sp[i, 0] + np.cumsum(np.cos(la - sg * .8 * q)) * ll / 14; ly = sp[i, 1] + np.cumsum(np.sin(la - sg * .8 * q)) * ll / 14
            lw = s_ * .42 * np.sin(np.pi * np.clip(q * .88 + .1, 0, 1)) ** .7; pts = np.stack([lx, ly], 1); R.add(stroke(pts, lw), s_ * .34, top * (.72 + .1 * (k % 2)), vein=pts[1:-2])
    R.add(stroke(sp, wid * .36 * np.sin(np.pi * np.clip(t * .9 + .09, 0, 1)) ** .6), wid * .3, top, vein=sp[2:-3])

def scroll():
    R = Relief(); mid = H / 2; A = 41; oval = np.linspace(0, 6.283, 28)
    wave = lambda x: mid + A * np.cos(2 * np.pi * x / TILE); slope = lambda x: math.atan2(-A * 2 * math.pi / TILE * math.sin(2 * math.pi * x / TILE), 1)
    for j in range(4):                                # behind: big leaves filling the triangles between the spirals, both sides of the stem
        x = j * TILE / 2; up = 1 if j % 2 == 0 else -1
        for (dx, da, L, wd, bd, t_) in ((70, -.95, 62, 21, 1.5, .58), (88, .55, 58, 19, -1.7, .56), (128, -1.35, 50, 18, 1.9, .54), (138, .75, 52, 17, -1.5, .52)):
            q = x + dx; leaf(R, (q, wave(q)), slope(q) + up * da, L, wd, up * bd, t_, 5)
    xs = np.linspace(-20, W + 20, 700)                # the stem itself, one long wave
    R.add(stroke(np.stack([xs, wave(xs)], 1), 4.6 + .8 * np.cos(4 * np.pi * xs / TILE)), 4.6, .8)
    for j in range(4):                                # in each bow of the wave a branch winds up into a spiral
        x = j * TILE / 2; up = 1 if j % 2 == 0 else -1; cx, cy = x + 4, mid - up * 6
        th = np.linspace(0, 1, 190); r = 43 * (1 - th) ** .72 + 7; an = math.pi * .93 - 2 * math.pi * 1.5 * th; ex = 1 + .55 * np.clip(1 - th * 5, 0, 1) ** 1.5
        sp = np.stack([cx + r * ex * np.cos(an) * 1.16, cy + up * r * np.sin(an)], 1)
        for (u, da, L, wd, bd) in ((.2, .75, 34, 13, -1.4), (.33, .8, 32, 12, -1.5), (.46, .8, 28, 11, -1.5), (.6, .8, 20, 8, -1.4)):   # leaves off the back of it
            i = int(u * 189); tan = math.atan2(sp[i + 1, 1] - sp[i, 1], sp[i + 1, 0] - sp[i, 0]); leaf(R, sp[i], tan + up * da, L, wd, up * bd, .7, 4)
        R.add(stroke(sp, 5.4 - 2.4 * th), 4.4, .9)
        i = 6; tan = math.atan2(sp[i + 1, 1] - sp[i, 1], sp[i + 1, 0] - sp[i, 0]); leaf(R, sp[i] - (10 * math.cos(tan), 10 * math.sin(tan)), tan - up * .1, 58, 17, -up * .5, 1.0, 5)   # the calyx where it parts
        for k in range(6):                             # a flower in the eye
            fa = k * 2 * math.pi / 6 + j; R.add(np.stack([cx + 8.6 * math.cos(fa) + 5.6 * np.cos(oval), cy + 8.6 * math.sin(fa) + 5.6 * np.sin(oval)], 1), 5.5, .95)
        R.add(np.stack([cx + 5 * np.cos(oval), cy + 5 * np.sin(oval)], 1), 5, 1.15)
    z = R.z
    yy = (np.arange(R.h) + .5) / K; edge = np.zeros(R.h, np.float32)          # the mouldings along both edges
    for (c, w_, t_) in ((7, 7, .62), (27.5, 2.6, .6), (H - 7, 7, .62), (H - 27.5, 2.6, .6)): edge = np.maximum(edge, t_ * np.sqrt(np.clip(1 - ((yy - c) / w_) ** 2, 0, 1)))
    inside = (yy > 31) & (yy < H - 31); z[~inside, :] = 0
    return np.maximum(z, edge[:, None])

def build(name):
    def fn():
        s = reset(); u = .001; z = cv2.GaussianBlur(scroll(), (0, 0), 1.1) * .013
        z += np.random.default_rng(4).normal(0, .00004, z.shape)
        st = 1; hh, ww = z.shape; X, Y = np.meshgrid(np.arange(ww) / K * u, (hh - 1 - np.arange(hh)) / K * u); v = np.stack([X, Y, z], -1).reshape(-1, 3)
        idx = np.arange(hh * ww).reshape(hh, ww); a, b, c, d = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]; f = np.stack([a, b, c, d], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('relief'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel().astype(np.float32)); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update()
        wd = mat('walnut', (.115, .05, .024), rough=.42, coat=.3, tex=TX['woodv'] if 'woodv' in TX else TX['wood'], scale=1000 / W * 3, amt=.5, bump=.12, rot=math.pi / 2)
        nt = wd.node_tree; P = nt.nodes['Principled BSDF']; L = nt.links.new        # dark wax left in the hollows, wear on the high places
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], sep.inputs[0]); rp = nt.nodes.new('ShaderNodeMapRange'); L(sep.outputs['Z'], rp.inputs['Value'])
        rp.inputs['From Max'].default_value = .012; rp.inputs['To Min'].default_value = .12; rp.inputs['To Max'].default_value = 1.5
        old = P.inputs['Base Color'].links[0].from_socket; mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; L(old, mu.inputs[0]); L(rp.outputs[0], mu.inputs['Scale']); L(mu.outputs[0], P.inputs['Base Color'])
        me.materials.append(wd); objs = []
        for k in (-1, 0, 1):
            o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); o.location.x = k * W * u; objs.append(o)
        bm_ = brass((.5, .31, .11), .34); n = 80; p = W / n * u                       # turned brass beads: 80 to the length, so they wrap
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=5.2 * u); b0 = bpy.context.active_object; b0.data.materials.append(bm_)
        for pl in b0.data.polygons: pl.use_smooth = True
        for yb in (19.5, H - 19.5):
            for i in range(-6, n + 6):
                o = bpy.data.objects.new('b', b0.data); bpy.context.collection.objects.link(o); o.location = ((i + .5) * p, yb * u, .0045)
        b0.hide_render = True
        vert = name == 'pilaster'
        cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = W * u; cam = bpy.data.objects.new('c', cd); s.collection.objects.link(cam); s.camera = cam
        cam.location = (W * u / 2, H * u / 2, 1); cam.rotation_euler = (0, 0, math.pi / 2 if vert else 0)
        s.render.resolution_x, s.render.resolution_y = (H * K, W * K) if vert else (W * 2, H * 2)
        ang = cam.rotation_euler.z                                                    # light always falls from the upper left of the finished strip
        for (dx, dy, dz, e, col, sz) in ((-1, 1.1, 1.05, 5.6, (1, .86, .66), .06), (1.2, -.6, 1.3, .55, (.6, .7, .9), .3)):
            ld = bpy.data.lights.new('s', 'SUN'); ld.energy = e; ld.color = col; ld.angle = sz; l = bpy.data.objects.new('s', ld); s.collection.objects.link(l)
            v_ = Vector((dx * math.cos(ang) - dy * math.sin(ang), dx * math.sin(ang) + dy * math.cos(ang), dz)); l.rotation_euler = v_.to_track_quat('Z', 'Y').to_euler()
        s.render.film_transparent = False; s.world.node_tree.nodes['Background'].inputs[1].default_value = .5; s.cycles.samples = 16 if QUICK else 64
        t = '/tmp/frame-' + name + '.png'; s.render.filepath = t; bpy.ops.render.render(write_still=True)
        im = Image.open(t).convert('RGB').resize((H, W) if vert else (W, H), Image.LANCZOS); im.save(os.path.join(ROOT, 'assets/img', name + '.jpg'), quality=88); print('wrote', name)
    return fn
if __name__ == '__main__': run({'rail': build('rail'), 'pilaster': build('pilaster')})
