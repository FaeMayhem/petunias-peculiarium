"""The bathroom's dressing gown, made again (29 Dec 2026): the first one's sleeve cut raggedly into its body. This changes the scene the room was baked from
WITHOUT `build`: the old gown comes out, the new one goes into `shell` on a free strip of the walls' map, only its own patch is baked, and the export is run.
Also closes the gap between the tile panels under the window (their edges were 4 mm apart and caught the light).

    python3 tools/bath_gown.py make            the scene (from scene-baked.blend, so it can be run again) and the painted colour
(the scene it starts from is the first bathroom one: commit 75806ff of the branch `scenes`, saved as scene-baked.blend in the work folder)
    python3 tools/bath_gown.py look out.png    a Cycles picture of it
    python3 tools/bath_gown.py bake            its patch in every light map, then run: python3 tools/bath_bake.py export, and the sun's (tools/room_sun.py)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy
from roombake import *                     # noqa
import roombake as RB
import bath_bake as BB
B = RB.R.WORK; X0, Y0, Z0, L = -.685, -2.128, 1.905, 1.29                  # the middle, the wall side, the peg's height, the length (4 ft 3)
RECTS = {'body': (6, 1880, 880, 162), 'sleeveL': (896, 1880, 390, 77), 'sleeveR': (896, 1965, 390, 77), 'tailL': (1640, 1860, 380, 40), 'tailR': (1640, 1908, 380, 40), 'peg': (1640, 1956, 90, 80)}      # px of a 2048 map
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bump = lambda x, w: np.exp(-(x / w) ** 2)

def half(v): return .022 + .185 * np.clip(v / .27, 0, 1) ** .7 + .05 * ss(.2, L, v)
def edge(v): return .02 - .13 * v / L                                       # where the front's right side lies over the left
def body(s, v):
    a = np.abs(s); D = .035 + .085 * ss(0, .34, v) + .02 * ss(.5, L, v); d = D * np.sqrt(np.clip(1 - a ** 2.6, 0, 1))
    warp = s + .035 * np.sin(2.1 * v + 1.3) + .05 * np.sin(5.3 * s + .8) * ss(.2, 1.1, v); f = 0
    for k, w, p in ((3.7, 1., .4), (6.1, .6, 1.9), (10.3, .22, .2)): f = f + w * (np.sqrt(np.sin(warp * k * 1.57 + p) ** 2 + .02) - .62)
    d = d + .062 * ss(.18, 1.05, v) * f * (1 - a ** 5) + .016 * ss(.1, .3, v) * (1 - ss(.45, .8, v)) * f + .008 * ss(.06, .25, v) * (1 - ss(.3, .7, v)) * np.sin(s * 9 + v * 14)
    e = edge(v); d = d + .017 * ss(-.012, .012, s - e) * ss(.02, .1, v)      # the overlap
    for side in (1, -1):                                                   # the shawl collar, a rolled band down either side to the waist
        q = collar(s, v, side); d = d + .009 * q * (1 + .25 * np.sin(v * 9 + side))
    d = d + .012 * bump(v - .012, .02)                                      # the loop's gather
    return np.maximum(d, .004)
def collar(s, v, side):
    e = edge(v); w = .34 * (1 - ss(.36, .66, v)) * ss(-.02, .05, v) + .01; c = (s - e) * side - (.02 if side < 0 else 0)
    return ss(0, .02, c) * (1 - ss(w - .03, w, c)) * (1 - ss(.6, .66, v))
def sleeve(side):
    def f(u, t):                                                           # u -1..1 across, t 0..1 down
        v = .1 + .7 * t; cx = side * (.075 + .125 * ss(0, .32, t) + .012 * np.sin(t * 5 + side)); w = .035 + .03 * ss(0, .3, t) + .006 * ss(.8, 1, t); cuff = ss(.845, .86, t)
        x = cx + u * (w + .006 * cuff); s = np.clip(x / half(v), -.97, .97)
        r = np.sqrt(np.clip(1 - u ** 2, 0, 1)); cr = .013 * np.sin(t * 34 + u * 2.4 * side + 1.2 * np.sin(t * 9)) * bump(t - .47, .24) + .013 * np.sin(u * 5 + 1 + t * 2) * ss(.2, .6, t) * (1 - u ** 4)
        d = body(s * .93, v) * .9 - .012 + (.012 + .046 * ss(.02, .3, t) + .007 * cuff) * r + cr * r
        return x, d, v + .008 * u * side
    return f
def tail(side):
    def f(u, t):
        v0, n = (.63, .5) if side < 0 else (.63, .36); v = v0 + n * t; x = side * (.12 - .02 * t) + .010 * np.sin(t * 6 + side) + u * (.021 + .003 * np.sin(t * 9))
        return x, body(x / half(v), v) + .007 + .004 * np.sin(t * 11 + side * 2) + .003 * (1 - u * u), v
    return f

def grid(name, fn, nu, nt, m):
    u, t = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nt + 1)); x, d, v = fn(u, t); rx, ry, rw, rh = RECTS[name]
    P = np.stack([X0 + x, Y0 + d, Z0 - v], -1).reshape(-1, 3); uv = np.stack([(rx + t * rw) / 2048, (ry + (u + 1) / 2 * rh) / 2048], -1).reshape(-1, 2); F = []
    for j in range(nt):
        for i in range(nu): a = j * (nu + 1) + i; F.append((a, a + nu + 1, a + nu + 2, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F); me.update()
    if sum(p.normal.y * p.area for p in me.polygons) < 0: me.flip_normals()
    for n in ('UVMap', 'atlas'):
        l = me.uv_layers.new(name=n)
        for lp in me.loops: l.data[lp.index].uv = uv[lp.vertex_index]
    me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def paint():
    """its colour, straight onto the walls' colour map: a dark red wool, the collar, cuffs and sash in a deeper silk"""
    f = os.path.join(B, 'alb-shell.png'); keep = os.path.join(B, 'alb-shell-before-gown.png')
    if not os.path.exists(keep): os.system('cp "%s" "%s"' % (f, keep))
    A = cv2.imread(keep, cv2.IMREAD_UNCHANGED); K = A.shape[0]; q = K / 2048; rng = np.random.default_rng(4); wool, silk = np.array([.40, .055, .11]), np.array([.17, .02, .055])
    srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
    for n, (rx, ry, rw, rh) in RECTS.items():
        x0, x1, y0, y1 = [int(round(z * q)) for z in (rx - 3, rx + rw + 3, ry - 3, ry + rh + 3)]; T, U = np.meshgrid((np.arange(x0, x1) + .5) / q, (np.arange(y0, y1) + .5) / q); t = np.clip((T - rx) / rw, 0, 1); u = np.clip((U - ry) / rh, 0, 1) * 2 - 1
        m = np.zeros_like(t); nz = cv2.GaussianBlur(rng.normal(size=t.shape), (0, 0), 1.2) * 1.4 + cv2.GaussianBlur(rng.normal(size=t.shape), (0, 0), 14) * 9
        if n == 'body': v = t * L; m = np.maximum(collar(u, v, 1), collar(u, v, -1)); hem = ss(1.262, 1.266, v) * (1 - ss(1.268, 1.272, v)); nz = nz - 2.2 * hem
        elif n[:2] == 'sl': m = ss(.845, .86, t)
        elif n[:2] == 'ta': m = np.ones_like(t)
        c = wool + (silk - wool) * m[..., None]; c = c * (1 + .06 * np.clip(nz, -4, 4) * (1 - .6 * m))[..., None]
        if n[:2] == 'ta': c = c * (1 - .5 * ss(.955, .96, t))[..., None]
        if n == 'peg': c = np.broadcast_to(np.array([.7, .7, .68]), c.shape)
        o = srgb(np.clip(c, 0, 1)); r = slice(K - y1, K - y0); A[r, x0:x1, :3] = (o[::-1, :, ::-1] * 255 + .5).astype(np.uint8); A[r, x0:x1, 3] = 255      # cv2 rows run down, the map's up
    cv2.imwrite(f, A)

def make():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-baked.blend')); D = bpy.data.objects
    import bmesh
    for n in ('things', 'hidden'):
        me = D[n].data; I = {i for i, m in enumerate(me.materials) if m.name in ('coat55', 'lin56')}; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in I], context='FACES'); bm.to_mesh(me); bm.free()
    k = 0
    for n in ('shell', 'hidden'):
        o = D[n]; M = o.matrix_world; Mi = M.inverted()
        for vx in o.data.vertices:
            p = M @ vx.co
            if -2.26 < p.x < -2.13 and .343 < abs(p.y) < .362 and p.z < 1.63: p.y = math.copysign(.352, p.y); vx.co = Mi @ p; k += 1
    print('joint: %d corners moved' % k)
    coat = bpy.data.materials['coat55']; b = coat.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value = .35
    if 'BAKE' not in coat.node_tree.nodes: print('coat has no BAKE node')
    O = [grid('body', lambda u, t: (u * half(t * L), body(u, t * L), t * L), 64, 84, coat), grid('sleeveL', sleeve(-1), 18, 44, coat), grid('sleeveR', sleeve(1), 18, 44, coat), grid('tailL', tail(-1), 4, 26, coat), grid('tailR', tail(1), 4, 20, coat)]
    nk = bpy.data.materials['nickel']; rx, ry, rw, rh = RECTS['peg']                        # the peg it hangs from
    def ring(R, h, name):
        n = 14; P = [(X0 + r * math.cos(2 * math.pi * i / n), y, Z0 + .012 + r * math.sin(2 * math.pi * i / n) + dz) for (r, y, dz) in R for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(R) - 1) for i in range(n)]
        me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); me.update(); c = np.mean(P, 0)
        if sum((p.center.x - c[0]) * p.normal.x + (p.center.z - c[2]) * p.normal.z for p in me.polygons) < 0: me.flip_normals()
        for un in ('UVMap', 'atlas'):
            l = me.uv_layers.new(name=un)
            for lp in me.loops: i, j = lp.vertex_index % (n + 1), lp.vertex_index // (n + 1); l.data[lp.index].uv = ((rx + rw * i / n) / 2048, (ry + rh * j / (len(R) - 1)) / 2048)
        me.materials.append(nk); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
    O.append(ring([(.026, -2.199, 0), (.026, -2.193, 0), (.008, -2.188, 0), (.007, -2.09, .004), (.014, -2.082, .006), (.016, -2.072, .008), (.012, -2.062, .008), (.001, -2.058, .008)], 0, 'peg'))
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.join(); O[0].name = 'gown'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, 'scene-gown.blend')); paint()          # the gown still by itself: what `bake` and `look` use
    sh = D['shell']; bpy.ops.object.select_all(action='DESELECT'); D['gown'].select_set(True); sh.select_set(True); bpy.context.view_layer.objects.active = sh; bpy.ops.object.join()
    print([u.name for u in sh.data.uv_layers], len(sh.data.polygons)); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, 'scene.blend'))

def look(out):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-gown.blend')); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 640, 900; s.render.resolution_percentage = 100
    from mathutils import Vector
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(co); a = Vector((-1.0, -.35, 1.5)); co.location = a; co.rotation_euler = (Vector((X0, -2.1, 1.25)) - a).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(48); s.camera = co
    im = bpy.data.images.load(os.path.join(B, 'alb-shell.png')); m = bpy.data.materials['coat55']; nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'atlas'; nt.links.new(uv.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    s.render.filepath = out; bpy.ops.render.render(write_still=True)

def bake():
    """only the gown's own patch, laid into the walls' light maps (kept as they were in *-before-gown.npy)"""
    sys.argv = ['room_sun.py', 'bath']; import room_sun as RS
    op = lambda: (bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-gown.blend')), bpy.context.scene)[1]; RB.opened = op
    ed = np.zeros((1024, 1024), bool)                                       # the .npy rows run down, the map's up
    for (rx, ry, rw, rh) in RECTS.values(): ed[::-1][(ry - 3) // 2:(ry + rh + 4) // 2, (rx - 3) // 2:(rx + rw + 4) // 2] = True
    def lay(src):
        f = os.path.join(B, 'lm-shell-%s.npy' % src); keep = f.replace('.npy', '-before-gown.npy')
        if not os.path.exists(keep): os.system('cp "%s" "%s"' % (f, keep))
        a = np.load(keep); g = np.load(os.path.join(B, 'lm-gown-%s.npy' % src)); print(src, 'before in the strip', float(a[ed].max()), 'gown', float(g[ed].mean())); a[ed] = g[ed]; np.save(f, a)
    for src in ('gas', 'candle', 'geyser', 'sky'):
        os.environ['PEC_LM_SAMPLES'] = '512' if src == 'sky' else '256'; os.environ['PEC_CLAMP'] = '1' if src == 'sky' else '8'; RB.bake_light(src, 'gown'); lay(src)
    s = op(); s.cycles.samples = 512; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.sample_clamp_indirect = 1.; RB.sources(s, ()); RS.add_sun(40., 15., 1.); RS.matt()
    o = bpy.data.objects['gown']; img = bpy.data.images.new('lm', 1024, 1024, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; RB.aim(o, img); RB.only(o)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'}, margin=8, use_clear=True); np.save(os.path.join(B, 'lm-gown-sun.npy'), RB.pixels(img)[..., :3].astype(np.float16)); lay('sun')

{'make': make, 'look': lambda: look(sys.argv[2]), 'bake': bake}[sys.argv[1]]()
