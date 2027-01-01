"""Pictures, lamps and trimmed curtains for a finished 3D room, without baking the room again (31 Dec 2026, Marie: "Every suggestion you give in 1 through 5... all of them implement").

    python3 tools/dress.py add <room>        the room from its own room.glb, what is new hung in it, laid out on a map of its own (work folder: /home/claude/scratch/dress-<room>)
    python3 tools/dress.py look <room> "x,y,z;x,y,z;lens" out.png        a quick Cycles picture
    python3 tools/dress.py bake <room>       the new things' colour and light; for a new lamp, the light it adds to the room
    python3 tools/dress.py export <room>     assets/<room>-baked/: room.glb, room.json, alb-loose, lm-loose-*, and the lm-* of the source a new lamp joined

It needs no saved scene: gltfpack opens the room.glb, Blender reads it, and the lights are in room.json. What is new is one loose thing, `loose_dress` (tools/roombake.py, loose()), so the page needs nothing either.
A new lamp's light is baked by itself and added to the map of the source it switches with. After it, run tools/papers.py paint <room> again: it lays the pictures' soft shadows on the wall (tools/dress/<room>.json)."""
import sys, os, json, math, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, bmesh
import roombake as RB, props_cosy as PC
from roombake import *                       # noqa
from mathutils.bvhtree import BVHTree
GP = os.environ.get('PEC_GLTFPACK', '/home/claude/scratch/three170/node_modules/.bin/gltfpack')
SPEC = {
 'music': {'walls': 14, 'big': 1.32, 'keep': .5, 'pin': [('sea-c', 'front', 0, 1.87), ('concert', 'front', .76, 1.74), ('waltz', 'front', 1.29, 1.76), ('nocturne', 'front', -.75, 1.76), ('sil1', 'front', -1.2, 1.95), ('sil4', 'front', -1.2, 1.48)], 'lamps': []},
 'land': {'walls': 15, 'big': 1.2, 'keep': .5, 'not': [('right', -1.62, -.3, 9)], 'lamps': [('gas', (2.294, -1.9, 2.3), (-1, 0), 17)], 'win': ['left']},
 'wing': {'walls': 12, 'up': {'far': 2.4, 'sconce': 1.25}, 'big': 1.25, 'keep': .5, 'lamps': [('sconce', (-.546, -3.75, 2.2), (1, 0), 15), ('sconce', (-.546, -6.7, 2.2), (1, 0), 13)]},
 'society': {'walls': 17, 'big': 1.15, 'keep': .45, 'lamps': [('sconce', (-2.994, -.1, 2.15), (1, 0), 18), ('sconce', (2.994, .8, 2.15), (-1, 0), 18), ('sconce', (-2.994, 3.05, 2.15), (1, 0), 18), ('sconce', (2.994, 3.05, 2.15), (-1, 0), 18)]},
 'hall': {'walls': 0, 'up': {'gas': 1.4, 'sconce': 1.3}, 'lamps': [('sconce', (1.894, 3.72, 2.12), (-1, 0), 26), ('sconce', (-1.894, 3.3, 2.12), (1, 0), 26), ('sconce', (-1.894, -.78, 2.15), (1, 0), 22), ('sconce', (1.894, -3.75, 2.12), (-1, 0), 24), ('sconce', (-1.894, -3.75, 2.12), (1, 0), 24)]},
 'library': {'walls': 0, 'lamps': [], 'win': ['left']}, 'astro': {'walls': 0, 'up': {'gas': 1.5}, 'lamps': [], 'win': ['right', 'front']}, 'seance': {'walls': 0, 'lamps': [], 'door': (-1.425, .97, 2.7)}, 'penelope': {'walls': 0, 'lamps': [], 'win': ['left'], 'plain': True}}
room = sys.argv[2]; S = SPEC[room]; DEST = os.path.join(ROOT, 'assets/%s-baked' % room); W0 = '/home/claude/scratch/dress-' + room; os.makedirs(W0, exist_ok=True)
INFO = json.loads(subprocess.check_output(['git', '-C', ROOT, 'show', '%s:assets/%s-baked/room.json' % (os.environ.get('PEC_BASE', '7bfed355'), room)])); WW, DD, HH = INFO['size']
RB.setup(room, INFO['size'], INFO['sources'], INFO['stands'], {}, []); RB.R.WORK = W0; RB.R.BLEND = os.path.join(W0, 'scene.blend'); RB.R.GROUPS = {}; RB.R.STANDS = {k: (v['at'], v['look'], v['fov']) for k, v in INFO['stands'].items()}

def was(f): return subprocess.check_output(['git', '-C', ROOT, 'show', '%s:assets/%s-baked/%s' % (os.environ.get('PEC_BASE', '7bfed355'), room, f)])
def open_room():
    open(os.path.join(W0, 'in.glb'), 'wb').write(was('room.glb')); subprocess.run([GP, '-i', os.path.join(W0, 'in.glb'), '-o', os.path.join(W0, 'plain.glb'), '-noq', '-kn', '-km', '-kv'], check=True, capture_output=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    bpy.ops.import_scene.gltf(filepath=os.path.join(W0, 'plain.glb')); E = {o.name: o for o in bpy.data.objects}; bpy.context.view_layer.update()
    for o in [o for o in E.values() if o.type == 'MESH']:
        k = o; g = None
        while k and not g: g = k.name.split('.')[0].split('_')[0] if k.name.split('.')[0].split('_')[0] in ('shell', 'things', 'glows', 'mirror') else None; k = k.parent
        M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M; o['g'] = g
    for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
    for g in ('shell', 'things', 'glows', 'mirror'):
        L = [o for o in bpy.data.objects if o.get('g') == g]
        if not L: continue
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; len(L) > 1 and bpy.ops.object.join(); o = bpy.context.active_object; o.name = g; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if o.data.uv_layers: o.data.uv_layers[0].name = 'atlas'
    for g in ('shell', 'things'):                                 # the finished colours, for the light that comes back off them
        f = os.path.join(W0, 'alb-%s.png' % g); Image.open(os.path.join(DEST, 'alb-%s.webp' % g)).convert('RGB').resize((2048, 2048), Image.LANCZOS).save(f); im = bpy.data.images.load(f); done = {}
        for i, m in enumerate(bpy.data.objects[g].data.materials):
            q = m.copy() if m.name in {x.name for x in bpy.data.objects['things' if g == 'shell' else 'shell'].data.materials} and g == 'things' else m; bpy.data.objects[g].data.materials[i] = q; q['name0'] = m.name; q.use_nodes = True; nt = q.node_tree; nt.nodes.clear(); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.name = 'Principled BSDF'; out = nt.nodes.new('ShaderNodeOutputMaterial'); b.inputs['Roughness'].default_value = .7; nt.links.new(b.outputs[0], out.inputs[0])
            u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs[0], n.inputs[0])
    for g in ('glows', 'mirror'):
        if g in bpy.data.objects: o = bpy.data.objects[g]; o.visible_shadow = False; o.visible_diffuse = False; [m.__setitem__('name0', m.name) for m in o.data.materials]
    for n, l in INFO['lights'].items():
        if n.startswith('L_sky'):
            w = INFO.get('win'); fr = INFO.get('front'); d = bpy.data.lights.new(n, 'AREA'); d.shape = 'RECTANGLE'; d.energy = l['watts']; o = bpy.data.objects.new(n, d); bpy.context.collection.objects.link(o); o.location = l['at']
            side = abs(l['at'][0]) > WW / 2 - .05; d.size, d.size_y = (w[3], w[1]) if side and w else (fr[1], fr[3]) if fr else (1.2, .5); o.rotation_euler = (0, math.copysign(math.pi / 2, l['at'][0]), 0) if side else (-math.pi / 2, 0, 0)
        else: o = point(l['at'], l['watts'], l['col'], l['r'], name=n)
        o.name = n; o.data['old'] = 1

def free(walls=None):
    """where paper shows and nothing stands before it: for each wall, a grid of 2 cm squares between the dado and the picture rail"""
    P, F, mt = [], [], []
    for g in ('shell', 'things', 'glows'):
        me = bpy.data.objects[g].data; b = len(P); P += [v.co.copy() for v in me.vertices]; F += [tuple(b + i for i in p.vertices) for p in me.polygons]; mt += [me.materials[p.material_index]['name0'] for p in me.polygons]
    T = BVHTree.FromPolygons(P, F); out = {}; q = .02; z0, z1 = 1.12, __import__('papers').RAIL[room] - .07
    for name, n, L, D_ in (('front', Vector((0, -1, 0)), WW, DD / 2), ('back', Vector((0, 1, 0)), WW, DD / 2), ('left', Vector((1, 0, 0)), DD, WW / 2), ('right', Vector((-1, 0, 0)), DD, WW / 2)):
        nu, nz = int((L - .2) / q), int((z1 - z0) / q); A = np.zeros((nz, nu), bool)
        for i in range(nu):
            u = -L / 2 + .1 + (i + .5) * q
            for j in range(nz):
                z = z0 + (j + .5) * q; w = Vector((u, D_ * -n.y, z)) if n.y else Vector((D_ * -n.x, u, z)); h = T.ray_cast(w + n * .42, -n, .5); A[j, i] = h[0] is not None and mt[h[2]].startswith('wall') and abs((h[0] - w).dot(n)) < .03
        for l in S['lamps']:                                      # and room for the new lamps
            if (n.x and l[2][0] == n.x) or (n.y and l[2][1] == n.y): c = int(((l[1][1] if n.x else l[1][0]) + L / 2 - .1) / q); A[int((l[1][2] - .34 - z0) / q):, max(0, c - 9):max(0, c + 10)] = False
        for w_, u0, u1, top in S.get('not', []):                  # what stands well out from the wall and would hide them: the piano's music
            if w_ == name: A[:int((top - z0) / q), int((u0 + L / 2 - .1) / q):int((u1 + L / 2 - .1) / q)] = False
        out[name] = (A, n, D_, L, z0, q)
    return out
def hang(seed=3):
    """crowds of pictures, the big ones first and near eye level, the small ones round them"""
    import gallery; todo = list(gallery.HANG[room])[:S['walls']]; W_ = free(); put = []; tot = {k: v[0].sum() for k, v in W_.items()}; used = {k: 0 for k in W_}; print({k: round(float(v) * 4e-4, 2) for k, v in tot.items()}, 'square metres of bare paper'); gap = .035; first = {}
    for n, k, u, z in S.get('pin', []):                              # a wall arranged by hand
        n, w, h, fr = next(t for t in todo if t[0] == n); todo = [t for t in todo if t[0] != n]; w, h = w * S.get('big', 1), h * S.get('big', 1); b = {'gilt': .042, 'walnut': .03, 'black': .024}[fr]; put.append((n, w, h, fr, b, k, u, z)); W_[k][0][:] = False
    for (n, w, h, fr) in todo:
        w, h = w * S.get('big', 1), h * S.get('big', 1); b = {'gilt': .042, 'walnut': .03, 'black': .024}[fr]; best = None; fw, fh = w + 2 * b + gap, h + 2 * b + gap
        for k, (A, nrm_, D_, L, z0, q) in W_.items():
            if used[k] + fw * fh / 4e-4 > S['keep'] * tot[k] + 400: continue
            I = cv2.integral((~A).astype(np.uint8)); cw, ch = int(math.ceil(fw / q)), int(math.ceil(fh / q))
            if cw >= A.shape[1] or ch >= A.shape[0]: continue
            bad = I[ch:, cw:] - I[:-ch, cw:] - I[ch:, :-cw] + I[:-ch, :-cw]; js, is_ = np.where(bad == 0)
            if not len(js): continue
            cz = z0 + (js + ch / 2) * q; cu = (is_ + cw / 2) * q
            if k in first: F_ = first[k]; dist = np.min([np.hypot(cu - f[0], (cz - f[1]) * 1.05) for f in F_], 0) + .35 * np.hypot(cu - F_[0][0], cz - 1.72)
            else: mid = np.median(np.where(A.any(0))[0]) * q; dist = abs(cz - 1.72) * 1.2 + .12 * abs(cu - mid) + 1.05 - .9 * min(1, tot[k] / max(tot.values()))
            i = int(np.argmin(dist)); v = float(dist[i]) + .9 * used[k] / max(1, tot[k])
            if best is None or v < best[0]: best = (v, k, js[i], is_[i], cw, ch)
        if not best: print('no room for', n); continue
        v, k, j, i, cw, ch = best; A, nrm_, D_, L, z0, q = W_[k]; A[j:j + ch, i:i + cw] = False; used[k] += cw * ch; u, z = -L / 2 + .1 + (i + cw / 2) * q, z0 + (j + ch / 2) * q; first.setdefault(k, []).append(((i + cw / 2) * q, z)); put.append((n, w, h, fr, b, k, u, z))
    print(len(put), 'pictures hung:', {k: sum(p[5] == k for p in put) for k in W_}); return put
def cloth_strip(P, drop, out, m, w=.012):
    """a bullion fringe hung along any line of points"""
    d = [0.]; [d.append(d[-1] + (P[i + 1] - P[i]).length) for i in range(len(P) - 1)]; L = d[-1]; nw = max(4, int(L / .02)); nu = nw * 4
    def at(s): i = min(len(P) - 2, max(0, int(np.searchsorted(d, s, 'right')) - 1)); t = (s - d[i]) / max(1e-6, d[i + 1] - d[i]); return P[i].lerp(P[i + 1], t)
    def fn(u, v): p = at(u * L) + out * (.004 * math.cos(u * nw * 2 * math.pi) * (.4 + .6 * v) + .003); return p - Vector((0, 0, drop * v))
    o = PC._grid('fringe', nu, 2, fn, PC.STR['m'], uv=lambda u, v: (u * L / .3, v * .3), out=out); c = PC._cord([at(i / 24 * L) + out * .004 for i in range(25)], .0075, m, res=1); return [o, c]
def drape(wall, wt, ww, top, cloth, gold, plain=False, lo=1.05, side=.5, hang=False, fwd=0.):
    """a swagged valance over a window with a tail each side, fringed; and a tie round each curtain"""
    n = {'left': Vector((1, 0, 0)), 'right': Vector((-1, 0, 0)), 'front': Vector((0, -1, 0)), 'back': Vector((0, 1, 0))}[wall]; along = Vector((0, 1, 0)) if n.x else Vector((1, 0, 0)); base = -n * ((WW if n.x else DD) / 2) + along * wt; O = []
    def P(u, off, z): return base + along * u + n * (off + fwd) + Vector((0, 0, z))
    hw = ww / 2 + side; zt = top + .06
    if not plain:
        k = 3 if ww > 1.2 else 2; sw = 2 * hw / k * 1.12
        for i in range(k):
            c = -hw + sw / 2 / 1.12 + i * 2 * hw / k; dp = .46 if (k == 3 and i == 1) else .4
            def fn(u, v, c=c, dp=dp, i=i):
                a = 4 * u * (1 - u); z = zt - v * (.07 + dp * a ** .75); f = math.sin(v * 5.5 * math.pi) * .017 * a; return P(c + (u - .5) * sw * (1 - .06 * v), .245 + (.012 if i % 2 else 0) + f + .035 * a * v, z)
            O.append(PC._grid('swag', 34, 26, fn, cloth, uv=lambda u, v: (u, v * .6), out=n)); O += cloth_strip([Vector(fn(q / 30, 1.)) for q in range(31)], .055, n, gold)
        for sg in (-1, 1):
            def tail(u, v, sg=sg): x = sg * (hw - .02 - u * .27); L = .5 + .42 * (1 - u); return P(x, .262 + .02 * math.sin(u * 4 * 2 * math.pi) * (.5 + .5 * v), zt - v * L)
            O.append(PC._grid('tail', 48, 14, tail, cloth, uv=lambda u, v: (u * .4, v), out=n)); O += cloth_strip([Vector(tail(q / 40, 1.)) for q in range(41)], .05, n, gold)
        for c in [-hw + .0] + [-hw + (i + 1) * 2 * hw / k for i in range(k - 1)] + [hw]: O += [sph(.034, tuple(P(c, .285, zt + .005)), gold)] + PC.tassel(tuple(P(c, .3, zt - .05)), gold, 1.6)
    for sg in (-1, 1):                                                   # the tie-back: a cord round the curtain, a tassel hanging from it
        c = sg * (ww / 2 + (.29 if side == .5 else side * .55)); r = .2 if side == .5 else side * .62
        if plain: c, r = sg * (ww / 2 + .26), .176
        if hang:                                                         # a door's curtain, drawn in at the tie
            def cur(u, v, c=c, sg=sg): z = zt - .02 - v * (zt - .05); g = math.exp(-((z - lo) / .3) ** 2); hw_ = side * (.62 - .2 * g) if z > lo else side * (.6 - .18 * g); return P(c + (u - .5) * 2 * hw_, .16 + math.sin(u * 7 * 2 * math.pi) * (.03 + .012 * v) * (1 - .3 * g), z)
            O.append(PC._grid('portiere', 70, 40, cur, cloth, uv=lambda u, v: (u * .8, v * 2), out=n))
        ring = [P(c + r * math.cos(a) * 1.12, .16 + .075 * math.sin(a), lo + .05 * math.cos(a) * sg) for a in np.linspace(0, 2 * math.pi, 25)]; O.append(PC._cord([Vector(q) for q in ring], .012 if not plain else .01, gold, closed=False, res=2)); O += PC.tassel(tuple(P(c - sg * .1, .25, lo - .03)), gold, 2.2 if not plain else 1.5)
    return O

def add():
    open_room(); T = gen_textures(); PC.textures(T); OBJ = []; new = {'shadows': [], 'lamps': []}
    fr = {'gilt': mat('dressgilt', (.62, .42, .16), rough=.38, metal=.7, tex=T['wood'], scale=3, amt=.3), 'walnut': mat('dresswalnut', (.17, .085, .04), rough=.45, tex=T['wood'], scale=2, amt=.5, coat=.3), 'black': mat('dressblack', (.025, .022, .024), rough=.35, coat=.4)}
    brass = mat('dressbrass', (.62, .42, .16), rough=.32, metal=.75)
    if S['walls']:
        import gallery; ROT = {'front': (math.pi / 2, 0, 0), 'back': (math.pi / 2, 0, math.pi), 'left': (math.pi / 2, 0, math.pi / 2), 'right': (math.pi / 2, 0, -math.pi / 2)}
        for (n, w, h, f, b, k, u, z) in hang():
            nx = {'front': (u, DD / 2 - .004, z), 'back': (u, -DD / 2 + .004, z), 'left': (-WW / 2 + .004, u, z), 'right': (WW / 2 - .004, u, z)}[k]; before = set(bpy.data.objects); frame_pic(gallery.picture(n), w, h, nx, ROT[k], fr[f], depth=.03, border=b); got = [o for o in bpy.data.objects if o not in before]; OBJ += got
            for o in got:
                for m in o.data.materials:
                    if m.name.startswith('pic'): m.name = 'dresspic-' + n
            new['shadows'].append([k, round(u, 3), round(z, 3), round(w + 2 * b, 3), round(h + 2 * b, 3)])
    for wl in S.get('win', []):
        c0 = next((m for m in bpy.data.objects['things'].data.materials if m['name0'].startswith(('curt', 'farcurt'))), None); col = {'library': (.26, .03, .035), 'land': (.3, .03, .05), 'astro': (.2, .025, .045), 'penelope': (.5, .25, .26)}[room]; cloth = mat('dresscloth', col, rough=.9, tex=T['nap'], scale=2.5, amt=.3, sheen=.6); gold = mat('dressgold', (.55, .36, .12) if room != 'penelope' else (.3, .42, .36), rough=.6, tex=T['nap'], scale=6, amt=.3, sheen=.3)
        w = INFO['front'] if wl == 'front' else INFO['win']; OBJ += drape(wl, w[0], w[1], w[2] + w[3] + .2, cloth, gold, S.get('plain'))
    if S.get('door'): d = S['door']; OBJ += drape('back', d[0], d[1], d[2], mat('dresscloth', (.13, .02, .085), rough=.9, tex=T['nap'], scale=2.5, amt=.3, sheen=.7), mat('dressgold', (.55, .36, .12), rough=.6, tex=T['nap'], scale=6, amt=.3, sheen=.3), side=.22, hang=True, fwd=.16)
    shade = [o for o in bpy.data.objects['glows'].data.materials if 'sconce' in o.name or o.name == 'glow_gas_shade']; g0 = shade[0] if shade else None
    for i, (src, loc, ax, watts) in enumerate(S['lamps']):
        before = set(bpy.data.objects); tmp = mat('tmpshade', (1, 1, 1)); RB.sconce(loc, ax, brass, tmp, 'L_new%d' % i, watts); got = [o for o in bpy.data.objects if o not in before]
        for o in got:
            if o.type == 'LIGHT': new['lamps'].append(['L_%s%d' % (src, 90 + i), src, [round(v, 4) for v in o.location], o.data.energy, [round(v, 3) for v in o.data.color], round(o.data.shadow_soft_size, 4)]); continue
            if any(m == tmp for m in o.data.materials): o.data.materials.clear(); o.data.materials.append(g0); o.name = 'newglow%d' % i; o.visible_shadow = False
            else: OBJ.append(o)
    bpy.context.view_layer.update(); OBJ = [o for o in OBJ if o.name in bpy.data.objects]
    for o in OBJ: o.hide_render = False
    def join(L, name): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o
    o = join(OBJ, 'loose_dress'); me = o.data; bm = bmesh.new(); bm.from_mesh(me); side = {'x': WW / 2 - .012, 'y': DD / 2 - .012}
    if S['walls']: bmesh.ops.delete(bm, geom=[f for f in bm.faces if (abs(f.calc_center_median().x) > side['x'] and abs(f.normal.x) > .9 and f.normal.x * f.calc_center_median().x > 0) or (abs(f.calc_center_median().y) > side['y'] and abs(f.normal.y) > .9 and f.normal.y * f.calc_center_median().y > 0)], context='FACES')        # backs against the wall
    bm.to_mesh(me); bm.free(); uv0 = me.uv_layers.active.name if me.uv_layers else None; me.uv_layers.active = me.uv_layers.new(name='atlas'); plain = [not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) for m in me.materials]; me.polygons.active = next((p.index for p in me.polygons if plain[p.material_index]), 0)
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); lay = me.uv_layers['atlas'].data; wt = [1.7 if m.name.startswith('dresspic') else .8 for m in me.materials]
    for p in me.polygons:
        for l in p.loop_indices: lay[l].uv *= wt[p.material_index]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0024, margin_method='ADD', shape_method='AABB', rotate=False); bpy.ops.object.mode_set(mode='OBJECT')
    if uv0:
        for m in me.materials:                                          # a picture is laid on by its own coordinates, whatever map is active
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.projection == 'FLAT' and not n.inputs[0].is_linked: u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = uv0; m.node_tree.links.new(u.outputs[0], n.inputs[0])
    for m in me.materials:
        nt = m.node_tree; m['name0'] = m.name
        if 'BAKE' not in nt.nodes: u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs[0], n.inputs[0])
    c = [Vector(q) for q in o.bound_box]; s = bpy.context.scene; s['loose'] = json.dumps({'dress': {'box': [round(f(q[i] for q in c), 3) for i in range(3) for f in (min, max)]}}); s['new'] = json.dumps(new); os.makedirs(os.path.join(ROOT, 'tools/dress'), exist_ok=True); json.dump(new, open(os.path.join(ROOT, 'tools/dress/%s.json' % room), 'w'))
    area = sum(p.area for p in me.polygons); print('loose_dress: %d faces, %.1f square metres, %d materials' % (len(me.polygons), area, len(me.materials))); bpy.ops.wm.save_as_mainfile(filepath=RB.R.BLEND)

def bake():
    s = opened(); new = json.loads(s['new'])
    for m in bpy.data.materials:
        if m.name.startswith('glow_') and 'emit' not in m: m['emit'] = 0.              # the lamps' own points of light do the lighting
    bpy.ops.wm.save_as_mainfile(filepath=RB.R.BLEND); RB.albedo()
    def rename(tag):                                                      # as the source it belongs to, or by itself
        s = bpy.context.scene
        for i, l in enumerate(new['lamps']): o = bpy.data.objects.get('L_new%d' % i) or bpy.data.objects.get(l[0]); o.name = 'L_new%d' % i if tag else l[0]
        bpy.ops.wm.save_as_mainfile(filepath=RB.R.BLEND)
    if new['lamps']:
        opened(); rename(True); os.environ['PEC_LM_SAMPLES'] = '128'
        for g in ('shell', 'things'): RB.bake_light('new', g)
        opened(); rename(False)
    os.environ['PEC_LM_SAMPLES'] = '52'; os.environ['PEC_LM_PX'] = '1024'
    for src in INFO['sources']: RB.bake_light(src, 'loose')

def export():
    import papers; s = opened(); new = json.loads(s['new']); info = json.load(open(os.path.join(DEST, 'room.json'))); base = json.loads(was('room.json')); info.update({k: base[k] for k in ('tops', 'lights', 'mats')}); RB.R.DEST = DEST
    al = cv2.imread(os.path.join(W0, 'alb-loose.png'), cv2.IMREAD_UNCHANGED); Image.fromarray(cv2.cvtColor(al[..., :3], cv2.COLOR_BGR2RGB)).save(os.path.join(DEST, 'alb-loose.webp'), quality=86, method=6); info['loose'] = json.loads(s['loose']); info['tops']['loose'] = {src: round(RB.encode('loose', src, al[..., 3]), 5) for src in INFO['sources']}
    for src in {l[1] for l in new['lamps']}:
        for g in ('shell', 'things'):                                      # what was there, and the new lamps' light on top of it
            top = base['tops'][g][src]; old = (np.asarray(Image.open(io.BytesIO(was('lm-%s-%s.webp' % (g, src)))).convert('RGB'), np.float32) / 255) ** 3 * top; inc = np.nan_to_num(np.load(os.path.join(W0, 'lm-%s-new.npy' % g)).astype(np.float32)); inc = cv2.resize(inc, old.shape[1::-1], interpolation=cv2.INTER_AREA) if inc.shape != old.shape else inc; q = np.cbrt(np.maximum(inc, 0)); q = cv2.bilateralFilter(cv2.medianBlur(q, 3), 7, .06, 2.4); a = old + q ** 3; lum = a.max(2); t = float(np.percentile(lum[lum > 0], 99.85)); a *= np.minimum(1, t / np.maximum(lum, 1e-9))[..., None]
            rng = np.random.default_rng(5); Image.fromarray(np.clip(np.cbrt(a / t) * 255 + rng.uniform(-.5, .5, a.shape), 0, 255).astype(np.uint8)).save(os.path.join(DEST, 'lm-%s-%s.webp' % (g, src)), quality=90, method=6); info['tops'][g][src] = round(t, 5); print(g, src, 'top', top, '->', round(t, 4), 'mean', round(float(old.mean()), 4), '->', round(float(a.mean()), 4))
    for src, k in S.get('up', {}).items():                                 # a source turned up, by its tops
        for g in info['tops']:
            if src in info['tops'][g]: info['tops'][g][src] = round(info['tops'][g][src] * k, 5)
    for l in new['lamps']: info['lights'][l[0]] = {'at': l[2], 'watts': l[3], 'col': l[4], 'r': l[5], 'quiet': 1}
    for m in bpy.data.objects['loose_dress'].data.materials:
        b = m.node_tree.nodes['Principled BSDF']; info['mats']['dresspic' if m['name0'].startswith('dresspic') else m['name0']] = {k: round(b.inputs[i].default_value, 3) for k, i in (('rough', 'Roughness'), ('metal', 'Metallic'), ('coat', 'Coat Weight'), ('sheen', 'Sheen Weight'))}
    L = [o for o in bpy.data.objects if o.type == 'MESH']; gl = [o for o in L if o.name.startswith('newglow')]
    for o in L:
        for l in [l.name for l in o.data.uv_layers if l.name != 'atlas']: o.data.uv_layers.remove(o.data.uv_layers[l])
    if gl: bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in gl + [bpy.data.objects['glows']]]; bpy.context.view_layer.objects.active = bpy.data.objects['glows']; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
    by = {}
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:           # plain materials, with the names the page knows
        for i, m in enumerate(o.data.materials):
            m = m or bpy.data.materials['glow_gas_shade']
            n = m.get('name0', m.name); n = 'dresspic' if n.startswith('dresspic') else n          # one material for all the pictures: one thing for a phone to draw, not seventeen
            if n not in by: q = bpy.data.materials.new('x'); by[n] = q
            o.data.materials[i] = by[n]
    for m in list(bpy.data.materials):
        if m not in by.values(): m.name = 'old-' + m.name
    for n, m in by.items(): m.name = n
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in bpy.data.objects if o.type == 'MESH']; raw = os.path.join(W0, 'raw.glb'); bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_tangents=False, export_animations=False)
    subprocess.run([GP, '-i', raw, '-o', os.path.join(DEST, 'room.glb'), '-cc', '-kn', '-km', '-kv', '-vtf', '-vp', '15'], check=True); json.dump(info, open(os.path.join(DEST, 'room.json'), 'w'), indent=1); print(room, 'room.glb', len(was('room.glb')) // 1000, '->', os.path.getsize(os.path.join(DEST, 'room.glb')) // 1000, 'kB')

KINDS = ('concert', 'waltz', 'nocturne', 'dirge', 'polka', 'clefs', 'lyre', 'petunia', 'fern', 'poppy', 'feather', 'moths', 'sea', 'diploma', 'instruments', 'crest', 'heavens', 'gray', 'sil')
def taps():
    """a place to tap for every picture that was hung (hung-<kind><n>; the words are HUNG in assets/house3d/house.js) and for every new lamp (sconce9<n>, which the room's own sconce lines answer)"""
    s = opened(); new = json.loads(s['new']); f = os.path.join(DEST, 'room.json'); info = json.load(open(f)); T = {k: v for k, v in info['taps'].items() if not k.startswith(('hung-', 'sconce9'))}; me = bpy.data.objects['loose_dress'].data; seen = {}
    for i, m in enumerate(me.materials):
        if not m['name0'].startswith('dresspic-'): continue
        P = [me.vertices[v].co for p in me.polygons if p.material_index == i for v in p.vertices]; lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]; kind = next(k for k in KINDS if m['name0'][9:].startswith(k)); seen[kind] = seen.get(kind, -1) + 1
        for k in (0, 1):                                              # a picture is thin: give the finger a little depth
            if hi[k] - lo[k] < .05: lo[k] -= .025; hi[k] += .025
        T['hung-%s%d' % (kind, seen[kind])] = [round(q, 3) for k in range(3) for q in (lo[k], hi[k])]
    for i, l in enumerate(new['lamps']): x, y, z = l[2]; T['sconce9%d' % i] = [round(q, 3) for q in (x - .13, x + .13, y - .13, y + .13, z - .25, z + .15)]
    info['taps'] = T; json.dump(info, open(f, 'w'), indent=1); print(room, len(T), 'taps;', seen)

def look():
    s = opened(); s.cycles.samples = 20; s.cycles.use_denoising = False; a, b, l = sys.argv[3].split(';'); a, b = (Vector(map(float, q.split(','))) for q in (a, b)); c = bpy.data.cameras.new('c'); c.lens = float(l); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = a; o.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; s.render.resolution_x, s.render.resolution_y = 900, 600; s.render.filepath = sys.argv[4]; s.view_settings.exposure = 1.2
    for m in bpy.data.objects['glows'].data.materials: m.use_nodes = True
    bpy.ops.render.render(write_still=True)
if __name__ == '__main__': {'add': add, 'bake': bake, 'export': export, 'look': look, 'taps': taps}[sys.argv[1]]()
