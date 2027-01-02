"""The shared machinery for a room in the realistic style (28 Dec 2026, segment 3 of the rebuild).

The parlor (tools/parlor_bake.py) was the worked example and still carries its own copy of this. Every room after it uses this
module instead: one script per room (tools/hall_bake.py is the first) that builds the furniture and the lights, then hands the
joining, the map layout, the bakes and the export to here. The steps and their names are the parlor's:

    python3 tools/<room>_bake.py build              the scene, joined into two meshes with one map layout each
    python3 tools/<room>_bake.py albedo             the colour of every surface
    python3 tools/<room>_bake.py light <src> <shell|things>     one light, one mesh   (PEC_LM_PX, PEC_LM_SAMPLES)
    python3 tools/<room>_bake.py ref                a Cycles picture from a stand (PEC_STAND, PEC_CAM, PEC_REF, PEC_SAMPLES, PEC_PX, PEC_TAG)
    python3 tools/<room>_bake.py export             assets/<room>-baked/: room.glb, the maps as WebP, room.json

A room script calls `setup(...)` with its sizes, sources, stands, taps and solids, defines `build()` that makes the scene and
returns (shell_objects, mirror_object_or_None), and ends with `main(build)`.
Building again lays the maps out differently (the packing is not repeatable), so after `build` every bake must be run again.
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
from PIL import Image

R = type('Room', (), {})()                  # the room's settings, filled by setup()

def setup(room, size, sources, stands, taps, solid, dim=None, finer=(), groups=None, win=None, door=None, first='door', extra=None):
    R.room = room; R.W, R.D, R.Hh = size; R.SOURCES = tuple(sources); R.STANDS = stands; R.TAPS = taps; R.SOLID = solid; R.DIM = dim or {}
    R.FINER = tuple(finer); R.GROUPS = groups or {'shell': 4096, 'things': 4096}; R.WIN = win; R.DOOR = door; R.FIRST = first; R.EXTRA = extra or {}
    R.WORK = os.environ.get('PEC_BAKE_DIR', '/home/claude/scratch/%s-bake' % room); os.makedirs(R.WORK, exist_ok=True)
    R.DEST = os.path.join(ROOT, 'assets', '%s-baked' % room); R.BLEND = os.path.join(R.WORK, 'scene.blend')
    return R

def light(name, loc, energy, col, radius):
    return point(loc, energy, col, radius, name=name)

def glow(name, col, emit_col, strength, rough=.35):
    """a material for a thing that gives light (a globe, a shade, embers): glow_<source>_<what>, switched with its source"""
    m = mat(name, col, rough=rough, emit=(emit_col, strength)); m['emit'] = strength; return m

def loose(key, objs, alt=None, first=False, pivot=None):
    """things that the page moves, swaps or takes away (31 Dec 2026, Petunia's kitchen: the table's eleven spreads, the cat's two places, nine bells): each stays a mesh of its own, `loose_<key>`,
    and all of them share a third set of maps, `loose`. alt = a word shared by things that take each other's place (only one of them is there at a time; each is baked with the others gone, and
    none of them is there while the room itself is baked); first = the one that is there to begin with; pivot = the point it swings about. Call it before finish(); the meshes are joined there."""
    R.__dict__.setdefault('LOOSE', []).append((key, [o for o in objs if o], alt, bool(first), pivot)); return objs

def _loose_objs(): return [o for o in bpy.data.objects if o.name.startswith('loose_')]
def _loose_info(): return json.loads(bpy.context.scene.get('loose', '{}'))
def show_loose(only_=None, room=False):
    """which loose things are in the picture. room: the room's own bakes (no alternatives at all). only_: one alternative, with its rivals gone. Neither: the first of each"""
    L = _loose_info()
    for o in _loose_objs():
        d = L.get(o.name[6:], {}); a = d.get('alt')
        o.hide_render = bool(a) and (room or (not d.get('first') if only_ is None or L.get(only_, {}).get('alt') != a else o.name[6:] != only_))

def face_out(bm, open_too=False):
    """turn every closed piece the right way out. An open one (a cut face, a label, a cloth) stays as it was made: Blender would only be guessing (31 Dec: the tag on the pie turned its back)"""
    left = set(bm.faces)
    while left:
        f = left.pop(); C = {f}; st = [f]; closed = True
        while st:
            for e in st.pop().edges:
                if len(e.link_faces) != 2: closed = False
                for g in e.link_faces:
                    if g not in C: C.add(g); st.append(g)
        left -= C
        if closed: bmesh.ops.recalc_face_normals(bm, faces=list(C)); continue
        if open_too:
            c = sum((f.calc_center_median() for f in C), Vector()) / len(C); A = sum(f.calc_area() for f in C); v = sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in C) / 3
            if v < -.02 * A ** 1.5: bmesh.ops.reverse_faces(bm, faces=list(C))                 # a nearly whole shape that is inside out (the cat, cut flat where he sits). Never a dish or a cup's lining: they look the same to this sum, and the plates lost their tops by it (31 Dec)

def lean(parts, n=3400, key='ham'):
    """a sculpted thing brought down to n faces (its name begins with `key`)"""
    for o in parts:
        if o.type == 'MESH' and len(o.data.polygons) > n * 1.3: m = o.modifiers.new('lean', 'DECIMATE'); m.ratio = n / sum(len(p.vertices) - 2 for p in o.data.polygons); only(o); bpy.ops.object.modifier_apply(modifier='lean'); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    return parts

def turn_out(o):
    """the furniture's closed shapes that were made inside out (both hams, 31 Dec): they would be thrown away as unseen"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); left = set(bm.faces); n = {}
    while left:
        f = left.pop(); C = {f}; st = [f]; closed = True
        while st:
            for e in st.pop().edges:
                if len(e.link_faces) != 2: closed = False
                for g in e.link_faces:
                    if g not in C: C.add(g); st.append(g)
        left -= C
        if not closed or len(C) < 6: continue
        q = next(iter(C)).verts[0].co.copy(); v = 0.
        for f in C:
            w = [x.co - q for x in f.verts]
            for a, b in zip(w[1:], w[2:]): v += w[0].dot(a.cross(b))
        if v < -1e-9: bmesh.ops.reverse_faces(bm, faces=list(C)); m = me.materials[f.material_index].name; n[m] = n.get(m, 0) + 1
    if n: print('turned the right way out:', n)
    bm.to_mesh(me); bm.free()

def seen_only(o):
    """a loose thing without the faces no visitor can see (undersides, the insides of closed shapes): they had taken over a third of the loose map. Seen from anywhere a visitor can stand, eyes at 4 ft 5 to 5 ft 5"""
    from mathutils.bvhtree import BVHTree
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); face_out(bm, o.name.startswith('loose_cat')); bm.to_mesh(me); bm.free(); glass = {i for i, m in enumerate(me.materials) if 'glass' in m.name}      # a jar doesn't hide what is in it
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons if p.material_index not in glass]); c = [o.matrix_world @ Vector(q) for q in o.bound_box]; c = sum(c, Vector()) / 8; M = o.matrix_world.inverted()
    E = [c + Vector((r * math.cos(a), r * math.sin(a), 0)) for r in (.5, .95, 1.7, 2.8) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]; E = [M @ Vector((q.x, q.y, z)) for q in E if abs(q.x) < R.W / 2 - .15 and abs(q.y) < R.D / 2 - .15 for z in (1.34, 1.64)]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); gone = []
    for f in bm.faces:
        if f.material_index in glass: continue
        q = f.calc_center_median(); n = f.normal; ok = False
        for p in [q] + [q.lerp(v.co, .8) for v in f.verts]:
            p = p + n * .0005
            if any((e - p).dot(n) > 0 and tree.ray_cast(p, (e - p).normalized(), (e - p).length)[0] is None for e in E): ok = True; break
        if not ok: gone.append(f)
    print('%s: %d of %d faces never seen' % (o.name, len(gone), len(bm.faces))); bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free()

def bake_apart(L, img, mk_, mg):
    """bake several meshes that share one map, each in its own circumstances: mk_(k) sets them up and bakes, with no margin. Blender's own margin would run over the pieces beside it that an earlier bake had
    filled (31 Dec: dark blotches on the onions), so the edges are drawn out here, once, when all are in"""
    a = None
    for k in range(len(L)): mk_(k); b = pixels(img).copy(); a = b if a is None else np.where((b[..., :3].max(axis=2) > 0)[..., None], b, a)
    m = a[..., :3].max(axis=2) > 0; full = m.copy()
    for _ in range(mg):
        w = cv2.blur(m.astype(np.float32), (3, 3)) * 9; c = np.stack([cv2.blur(np.where(m, a[..., i], 0).astype(np.float32), (3, 3)) * 9 for i in range(a.shape[2])], -1); new = ~m & (w > .5); a[new] = c[new] / w[new][:, None]; m |= new
    return a, full

def sky_light(loc, rot, w, h, energy=220, name='L_sky'):
    """the sky's light through an opening: a white area light, which the page tints and dims by the hour and the weather"""
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size = h; ld.size_y = w; ld.energy = energy; ld.color = (1, 1, 1)
    lo = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = rot; lo.visible_camera = False; return lo


def room_shell_gaps(W, D, Hh, wall, wains, floor, ceil, trim, dado=1.0, rail=2.35, gaps=None, floor_hole=None, ceil_hole=None, panels=True):
    """room3d's room_shell, but any number of openings in a wall: gaps = {'left': [(t0, t1, top), ...], ...}. Skirting, dado and
    panels stop at every door and window frame, and the wall above each opening is filled in."""
    gaps = gaps or {}
    def slab(z, m, hole):                                                    # hole: (x0, x1, y0, y1), a stairwell or a hatch
        if not hole: box((W, D, .1), (0, 0, z), m, 0); return
        x0, x1, y0, y1 = hole
        for (a0, a1, b0, b1) in ((-W / 2, x0, -D / 2, D / 2), (x1, W / 2, -D / 2, D / 2), (x0, x1, -D / 2, y0), (x0, x1, y1, D / 2)):
            if a1 - a0 > .01 and b1 - b0 > .01: box((a1 - a0, b1 - b0, .1), ((a0 + a1) / 2, (b0 + b1) / 2, z), m, 0)
    slab(-.05, floor, floor_hole); slab(Hh + .05, ceil, ceil_hole)
    for (nm, sx, sy, along) in (('front', 0, D / 2, 'x'), ('back', 0, -D / 2, 'x'), ('right', W / 2, 0, 'y'), ('left', -W / 2, 0, 'y')):
        L = W if along == 'x' else D; inward = Vector((-sx, -sy, 0)).normalized()
        def at(t, off, z): return (t, sy + inward.y * off, z) if along == 'x' else (sx + inward.x * off, t, z)
        def sz(l, th, h): return (l, th, h) if along == 'x' else (th, l, h)
        gs = sorted(gaps.get(nm, [])); segs = []; t = -L / 2
        for g in gs: segs.append((t, g[0])); t = g[1]
        segs.append((t, L / 2))
        for (t0, t1) in segs:
            l = t1 - t0; c = (t0 + t1) / 2
            if l <= .01: continue
            box(sz(l, .1, Hh), at(c, -.05, Hh / 2), wall, 0)
            box(sz(l, .03, dado), at(c, .015, dado / 2), wains, .004)
            box(sz(l, .05, .18), at(c, .025, .09), trim, .006)
            box(sz(l, .06, .05), at(c, .03, dado), trim, .01)
            n = max(1, int(l / .62)) if panels else 0
            for k in range(n):
                tt = t0 + (k + .5) * l / n
                box(sz(l / n - .12, .02, dado - .38), at(tt, .035, dado / 2 + .04), wains, .012)
        cuts = [(g[0], g[1]) for g in gs if g[2] > rail - .02]; t = -L / 2                    # the picture rail runs on over a door lower than itself (it used to stop at every door)
        for (c0, c1) in cuts + [(L / 2, L / 2)]:
            if c0 - t > .01: box(sz(c0 - t, .035, .035), at((t + c0) / 2, .018, rail), trim, .008)
            t = c1
        for g in gs:
            if Hh - g[2] > .01: box(sz(g[1] - g[0], .1, Hh - g[2]), at((g[0] + g[1]) / 2, -.05, (Hh + g[2]) / 2), wall, 0)
        box(sz(L, .16, .12), at(0, .06, Hh - .06), trim, .02)
        box(sz(L, .09, .08), at(0, .03, Hh - .16), trim, .015)


def sconce(loc, ax, brass, shade_m, name, watts=16):
    """a gas bracket on a wall (the parlor's): a round back plate, an arm out into the room, a tap, a gallery and a tulip shade, with its
    light inside. ax is (dx, dy): which way the arm points, one of them 0. shade_m is a glow_sconce_... material."""
    x, y, z = loc; dx, dy = ax; rot = (0, math.pi / 2, 0) if dx else (math.pi / 2, 0, 0)
    parts = [cyl(.05, .012, (x, y, z), brass, rot=rot, verts=24), cyl(.03, .03, (x + dx * .015, y + dy * .015, z), brass, rot=rot, verts=16)]
    parts.append(cyl(.009, .2, (x + dx * .1, y + dy * .1, z + .01), brass, rot=rot, verts=10, bevel=0))
    parts.append(cyl(.009, .09, (x + dx * .2, y + dy * .2, z + .05), brass, verts=10, bevel=0))
    parts.append(box((.012 + abs(dy) * .03, .012 + abs(dx) * .03, .008), (x + dx * .1, y + dy * .1, z - .02), brass, .002))
    parts.append(lathe([(.012, 0), (.02, .012), (.045, .02), (.047, .03), (.02, .034)], (x + dx * .2, y + dy * .2, z + .09), brass, segs=24))
    g = lathe([(.03, 0), (.062, .03), (.075, .075), (.068, .12), (.058, .15), (.066, .17)], (x + dx * .2, y + dy * .2, z + .115), shade_m, segs=32); g.visible_shadow = False; parts.append(g)
    light(name, (x + dx * .2, y + dy * .2, z + .2), watts, (1, .78, .5), .05)
    return parts


def door_plate(words, wall, along, z=2.43, w=.4, sub=None, back=None, px=300, h=60, high=None):
    """a brass name plate over a door, standing just proud of the door's frame so the frame never hides it. wall: 'left' | 'right' | 'front' | 'back'"""
    from room3d import label_png
    high = high or w * h / px; W2, D2 = R.W / 2, R.D / 2; o = .068
    at, rz = {'left': ((-W2 + o, along, z), math.pi / 2), 'right': ((W2 - o, along, z), -math.pi / 2), 'front': ((along, D2 - o, z), 0), 'back': ((along, -D2 + o, z), math.pi)}[wall]
    bk = back or mat('platebrass', (.5, .36, .14), metal=1, rough=.35); n = Vector((math.sin(rz), -math.cos(rz), 0)); c = Vector(at) - n * .034
    box((w + .03, .064, high + .03), tuple(c), bk, .006, rot=(0, 0, rz))
    return plane_img(label_png(words, sub, bg=(176, 136, 64), fg=(50, 30, 10), w=px, h=h), w, high, tuple(Vector(at) + n * .001), (math.pi / 2, 0, rz), name='label-' + words.split()[-1].lower())


def check_maps(o, N=4096):
    """no piece may share its place on the map with another: count the dots that two islands both claim, and stop if there are more than a few edge ones"""
    me = o.data; n = len(me.uv_layers['atlas'].data) * 2; u = np.empty(n, np.float32); me.uv_layers['atlas'].data.foreach_get('uv', u); u = u.reshape(-1, 2); own = np.zeros((N, N), np.int32); par = list(range(len(me.polygons)))
    def root(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    at = {}
    for p in me.polygons:
        for l in p.loop_indices:
            k = (me.loops[l].vertex_index, round(float(u[l, 0]), 6), round(float(u[l, 1]), 6))
            if k in at: par[root(p.index)] = root(at[k])
            else: at[k] = p.index
    sh = me.attributes.get('sheet'); first = {}                                              # neighbours on one sheet share an edge, which is not a mistake
    if sh:
        for p in me.polygons:
            i = sh.data[p.index].value
            if i: par[root(p.index)] = root(first.setdefault(i, p.index))
    bad = {}
    for p in me.polygons:
        q = u[p.loop_start:p.loop_start + p.loop_total] * N; q = np.c_[q[:, 0], N - q[:, 1]]; c = q.mean(0); q = c + (q - c) * .96 - .5
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 1; r = own[y0:y1, x0:x1]
        if not r.size: continue
        m = np.zeros(r.shape, np.uint8); cv2.fillPoly(m, [np.round(q - [x0, y0]).astype(np.int32)], 1); g = root(p.index) + 1; m = m > 0; b = m & (r != 0) & (r != g)
        if b.any(): bad[me.materials[p.material_index].name] = bad.get(me.materials[p.material_index].name, 0) + int(b.sum())
        r[m] = g
    print(o.name, 'map: %.0f%% used, %d dots claimed twice' % (100 * (own > 0).mean(), sum(bad.values())), bad)
    if sum(bad.values()) > 1500 and not os.environ.get('PEC_ANYWAY'): raise SystemExit('the map of %s has pieces on top of each other: pack it again' % o.name)


def hide_unseen(shell, things, eyes_n=170):
    """take out of `things` every face no visitor can ever see (backs, undersides, joints): rays from a spread of places a head could be.
    They become 'hidden': there for the shadows, never baked, never exported."""
    import random
    from mathutils.bvhtree import BVHTree
    me = things.data; see = {i for i, m in enumerate(me.materials) if 'glass' in m.name}; vs = [v.co.copy() for v in me.vertices]; n0 = len(vs); vs += [v.co.copy() for v in shell.data.vertices]
    tree = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons if p.material_index not in see] + [tuple(v + n0 for v in p.vertices) for p in shell.data.polygons])
    rnd = random.Random(4); eyes = [Vector(v[0]) for v in R.STANDS.values()]
    W, D = R.W, R.D
    while len(eyes) < eyes_n:
        e = Vector((rnd.uniform(-W / 2 + .3, W / 2 - .3), rnd.uniform(-D / 2 + .3, D / 2 - .3), rnd.choice((.95, 1.25, 1.5, 1.65))))
        if tree.find_nearest(e)[3] > .16: eyes.append(e)
    for e in R.EXTRA.get('eyes', ()): eyes.append(Vector(e))
    sheet = me.attributes.get('sheet'); keep = lambda p: False                    # the parts of a bookcase that go on sheets cost next to nothing: keep every one that could come into view
    if sheet: keep = lambda p: (lambda k, z: k in (3, 7) or (k in (2, 5) and z < 1.7) or (k == 4 and z > 1.2))(sheet.data[p.index].value % 8 if sheet.data[p.index].value else 0, p.center.z)
    seen = bytearray(len(me.polygons)); strict = R.EXTRA.get('strict')       # strict: a big face must be seen itself to stay (its corner being seen isn't enough), and is looked for in more places
    for p in me.polygons:
        if keep(p): seen[p.index] = 1; continue
        c = p.center; n = p.normal; pts = [c] + ([c.lerp(vs[v], .8) for v in p.vertices] if p.area > 4e-4 else [])
        if strict and p.area > 2e-3:
            v_ = [vs[v] for v in p.vertices]; pts += [a.lerp(c, g_) for a in v_ for g_ in (.003, .009)]; pts += [a.lerp(b, f_).lerp(c, g_) for a, b in zip(v_, v_[1:] + v_[:1]) for f_ in (.06, .25, .5, .75) for g_ in (.03, .45)]
        for q in pts:
            q = q + n * .0015
            for e in eyes:
                d = e - q
                if d.dot(n) <= 0: continue
                if tree.ray_cast(q, d.normalized(), d.length)[0] is None: seen[p.index] = 1; break
            if seen[p.index]: break
    touch = bytearray(n0)
    for p in me.polygons:
        if seen[p.index]:
            for v in p.vertices: touch[v] = 1
    bpy.ops.object.select_all(action='DESELECT'); things.select_set(True); bpy.context.view_layer.objects.active = things
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    k = 0
    for p in me.polygons: p.select = not (seen[p.index] if strict and p.area > 2e-3 else any(touch[v] for v in p.vertices)); k += p.select
    print('things: %d of %d faces never seen' % (k, len(me.polygons)))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    next(o for o in bpy.context.selected_objects if o is not things and o.name != things.name).name = 'hidden'


def weigh(o):
    """what the things' faces are spent on: the ten heaviest materials, by faces and by separate pieces"""
    me = o.data; n = len(me.polygons); mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi); c = np.bincount(mi, minlength=len(me.materials)); ar = np.empty(n, np.float32); me.polygons.foreach_get('area', ar); a = np.bincount(mi, weights=ar, minlength=len(me.materials))
    print('heaviest:', ', '.join('%s %d (%.1f m2)' % (me.materials[k].name, c[k], a[k]) for k in np.argsort(-c)[:14]))


def sheets(o):
    """big flat things made of thousands of pieces (the library's bookcases, 28 Dec: 2,500 books, every shelf edge; packed one by one they left four fifths of the map empty and
    everything blurred) go on the map as whole sheets, the way they stand: a mesh that wants this carries a face number `sheet` (0 = no, else section * 8 + kind) and a map layer
    `strip` in metres, and the room's `sheets` says how finely each kind is drawn. A stand-in rectangle for each sheet is packed among the other pieces, and the sheet follows it.
    Returns a function to call after packing, or None."""
    me = o.data; at = me.attributes.get('sheet'); lay = me.uv_layers.get('strip')
    if not at or not lay: return None
    n = len(me.polygons); sid = np.empty(n, np.int32); at.data.foreach_get('value', sid); tot = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', tot); area = np.empty(n, np.float32); me.polygons.foreach_get('area', area)
    def got(l): a = np.empty(len(l.data) * 2, np.float32); l.data.foreach_get('uv', a); return a.reshape(-1, 2)
    u = got(me.uv_layers['atlas']); q = got(lay); lp = np.repeat(sid, tot); start = np.r_[0, np.cumsum(tot)[:-1]]; ua = np.zeros(n)
    for k in range(1, tot.max() - 1): ok = tot > k + 1; a, b, c = u[start[ok]], u[start[ok] + k], u[start[ok] + k + 1]; ua[ok] += .5 * ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    big = (sid == 0) & (area > 1e-3); sc = float(np.median(np.sqrt(np.abs(ua[big]) / area[big]))); fine = R.EXTRA.get('sheets', {}); jobs = []; V, F, UV = [], [], []
    for i in np.unique(sid[sid > 0]):
        m = lp == i; v = q[m]; lo, hi = v.min(0) - .002, v.max(0) + .002; k = sc * fine.get(int(i) % 8, 1.); w, h = (hi - lo) * k; z = len(jobs) * 2.; jobs.append((m, lo, hi)); nv = len(V); V += [(0, z, 0), (w, z, 0), (w, z + h, 0), (0, z + h, 0)]; F.append((nv, nv + 1, nv + 2, nv + 3)); UV += [(0, 0), (w, 0), (w, h), (0, h)]
    pm = bpy.data.meshes.new('standins'); pm.from_pydata(V, [], F); po = bpy.data.objects.new('standins', pm); bpy.context.collection.objects.link(po); l = pm.uv_layers.new(name='atlas'); l.data.foreach_set('uv', np.array(UV, np.float32).ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    for p, i in zip(me.polygons, sid): p.select = bool(i == 0); p.hide = bool(i)                # hidden faces are left out of the packing
    for p in pm.polygons: p.select = True
    po.select_set(True); print('sheets', len(jobs), ', pixels a metre before packing %.0f' % (sc * 4096))
    def after():
        u = got(me.uv_layers['atlas']); c = got(pm.uv_layers['atlas']).reshape(-1, 4, 2)
        for (m, lo, hi), r in zip(jobs, c): t = (q[m] - lo) / (hi - lo); u[m] = r[0] + t[:, :1] * (r[1] - r[0]) + t[:, 1:] * (r[3] - r[0])
        for p in me.polygons: p.hide = False
        me.uv_layers['atlas'].data.foreach_set('uv', u.ravel()); r = c[0]; print('a front is drawn at %.0f pixels a metre' % (4096 * np.linalg.norm(r[1] - r[0]) / (jobs[0][2] - jobs[0][1])[0])); bpy.data.objects.remove(po); me.update()
    return after


def finish(shell, glass, bounds=None):
    """after the room script has made everything: join into shell, things, glows (and keep the mirror), lay the maps out, save the scene.
    `shell` is the list of the room's own boxes (walls, floor, ceiling, breast); `glass` the mirror object or None; `bounds` a list of
    (lo, hi) boxes for the buried-face test (the shell's own boxes by default)."""
    s = bpy.context.scene; W, D, Hh = R.W, R.D, R.Hh; lo_ = []; linfo = {}
    for key, objs, alt, first, pivot in getattr(R, 'LOOSE', []):                             # the loose things: one mesh each, kept out of `things`
        for c in objs:                                                                       # the picture rooms' round things (balls of 960 faces) are far finer than a phone needs; turned and drawn shapes are left as they are
            n_ = sum(p.loop_total - 2 for p in c.data.polygons) if c.type == 'MESH' else 0
            if n_ > 500 and not c.name.startswith(('turned', 'tube', 'cat')): bpy.context.view_layer.objects.active = c; md = c.modifiers.new('few', 'DECIMATE'); md.ratio = max(.18, 260 / n_); bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.ops.object.convert(target='MESH')
        bpy.ops.object.select_all(action='DESELECT')
        for c in objs:
            c.hide_render = False; c.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
        o = bpy.context.active_object; o.name = 'loose_' + key; lo_.append(o)
        c = [o.matrix_world @ Vector(q) for q in o.bound_box]; d = {'box': [round(f(q[i] for q in c), 3) for i in range(3) for f in (min, max)]}
        if alt: d['alt'] = alt
        if first: d['first'] = 1
        if pivot: s.cursor.location = pivot; bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); d['pivot'] = [round(v, 4) for v in pivot]
        linfo[key] = d
    s['loose'] = json.dumps(linfo)
    helpers = [o for o in bpy.data.objects if o.type == 'MESH' and o.hide_render and o not in shell and o not in lo_]   # collision shapes, ghost boxes: never joined in (removed after the cloth is settled)
    glows = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('glow_') and o not in lo_]
    for c in [o for o in bpy.data.objects if o.type == 'CURVE']:                            # curves must be meshes, or they are left behind
        bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c; bpy.ops.object.convert(target='MESH')
    things = [o for o in bpy.data.objects if o.type == 'MESH' and o not in shell and o not in glows and o is not glass and o not in helpers and o not in lo_]
    def join(objs, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.hide_render = False; o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.make_single_user(object=True, obdata=True)
        bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o
    if bounds is None:
        bounds = [(Vector([min(c[i] for c in bb) for i in range(3)]), Vector([max(c[i] for c in bb) for i in range(3)])) for bb in
                  ([o.matrix_world @ Vector(c) for c in o.bound_box] for o in shell if len(o.data.vertices) == 8)]
    sh_o = join(shell, 'shell'); th_o = join(things, 'things')
    for o in helpers: bpy.data.objects.remove(o)
    if glows: join(glows, 'glows').visible_shadow = False
    else: bpy.data.objects.new('glows', bpy.data.meshes.new('glows')); bpy.context.collection.objects.link(bpy.data.objects['glows'])
    if glass is None: bpy.data.objects.new('mirror', bpy.data.meshes.new('mirror')); bpy.context.collection.objects.link(bpy.data.objects['mirror'])
    bm = bmesh.new(); bm.from_mesh(sh_o.data); bm.faces.ensure_lookup_table()
    def inside(p): return any(lo.x < p.x < hi.x and lo.y < p.y < hi.y and lo.z < p.z < hi.z for (lo, hi) in bounds)
    keep = R.EXTRA.get('keep_outside', False)
    def buried(f):
        c = f.calc_center_median()
        if not keep and (abs(c.x) > W / 2 + .001 or abs(c.y) > D / 2 + .001 or c.z < -.001 or c.z > Hh + .001): return True
        return all(inside(q_ + f.normal * .002) for q_ in [c] + [c + (v.co - c) * .85 for v in f.verts])
    gone = [f for f in bm.faces if buried(f)]
    print('shell: %d of %d faces buried or outside' % (len(gone), len(bm.faces)))
    bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(sh_o.data); bm.free()
    turn_out(th_o); hide_unseen(sh_o, th_o); weigh(th_o)
    for o in (sh_o, th_o):
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        uv = o.data.uv_layers.new(name='atlas'); o.data.uv_layers.active = uv
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        # Blender lays the whole map out in the proportions of the ACTIVE FACE's picture: a rug or a long sign there squashed pieces to a fifth of their size (30 Dec, today's office). Make a plain face active
        plain = [not any(n.type == 'TEX_IMAGE' and n.image and n.image.size[0] != n.image.size[1] for n in m.node_tree.nodes) for m in o.data.materials]; o.data.polygons.active = next((p.index for p in o.data.polygons if plain[p.material_index]), 0)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        if o is th_o and R.FINER:
            k_ = np.array([next((k for (n, k) in R.FINER if m.name.startswith(n)), 1.) for m in o.data.materials]); np_ = len(o.data.polygons)
            mi = np.empty(np_, np.int32); o.data.polygons.foreach_get('material_index', mi); tot = np.empty(np_, np.int32); o.data.polygons.foreach_get('loop_total', tot)
            uv = o.data.uv_layers['atlas']; u_ = np.empty(len(uv.data) * 2, np.float32); uv.data.foreach_get('uv', u_); uv.data.foreach_set('uv', (u_.reshape(-1, 2) * np.repeat(k_[mi], tot)[:, None]).ravel())
        after = sheets(o)
        bpy.ops.object.mode_set(mode='EDIT')
        if not after: bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(margin=.0011, margin_method='ADD', shape_method='CONCAVE')
        bpy.ops.object.mode_set(mode='OBJECT')
        if after: after(); check_maps(o)
        else:
            for way in (dict(margin=.0011, rotate=False), dict(margin=.0018), None):      # now and then the packing, turning pieces about, lays long thin ones over each other (the bathroom's black tiles, 29 Dec): pack again without turning them
                try: check_maps(o); break
                except SystemExit:
                    if not way: raise
                    print('packing again,', way); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin_method='ADD', shape_method='CONCAVE', **way); bpy.ops.object.mode_set(mode='OBJECT')
        for m in o.data.materials:
            nt = m.node_tree
            if 'BAKE' in nt.nodes: continue
            u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'
            nt.links.new(u.outputs['UV'], n.inputs['Vector'])
        print(o.name, sum(p.loop_total - 2 for p in o.data.polygons), 'triangles,', len(o.data.polygons), 'faces,', len(o.data.materials), 'materials')
    for o in lo_: seen_only(o)
    if lo_:                                                                                  # the loose things' own map: every one laid out by itself, brought to one scale, packed together
        for o in lo_:
            if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
            o.data.uv_layers.active = o.data.uv_layers.new(name='atlas'); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.select_all(action='DESELECT')
        for o in lo_: o.select_set(True)
        bpy.context.view_layer.objects.active = lo_[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        if R.EXTRA.get('finer_loose'):                                                       # a loose thing with a face on it: R.FINER counts here too (Nancy, 2 Jan)
            bpy.ops.object.mode_set(mode='OBJECT')
            for o in lo_:
                k_ = np.array([next((k for (n, k) in R.FINER if m.name.startswith(n)), 1.) for m in o.data.materials]); np_ = len(o.data.polygons); mi = np.empty(np_, np.int32); o.data.polygons.foreach_get('material_index', mi); tot = np.empty(np_, np.int32); o.data.polygons.foreach_get('loop_total', tot); uv = o.data.uv_layers['atlas']; u_ = np.empty(len(uv.data) * 2, np.float32); uv.data.foreach_get('uv', u_); uv.data.foreach_set('uv', (u_.reshape(-1, 2) * np.repeat(k_[mi], tot)[:, None]).ravel())
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(margin=R.EXTRA.get('loose_margin', .0036), margin_method='ADD', shape_method='CONCAVE', rotate=False); bpy.ops.object.mode_set(mode='OBJECT')
        for o in lo_:
            for m in o.data.materials:
                nt = m.node_tree
                if 'BAKE' in nt.nodes: continue
                u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs['UV'], n.inputs['Vector'])
        print('loose: %d things, %d triangles' % (len(lo_), sum(p.loop_total - 2 for o in lo_ for p in o.data.polygons)))
    show_loose()
    s.cycles.diffuse_bounces = 4; s.cycles.sample_clamp_indirect = 8.
    a, b, f = R.STANDS[R.FIRST]
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); bpy.context.collection.objects.link(co); s.camera = co
    co.location = a; co.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler()
    cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(f); cam.clip_start = .05
    bpy.ops.wm.save_as_mainfile(filepath=R.BLEND); print('saved', R.BLEND)


# -------------------------------------------------------------------------------------------------------------- a room that is already modelled
def gasolier(loc, brass, globe_m, top, arms=3, reach=.4, watts=32, src='gas'):
    """a gasolier hanging from the ceiling (the parlor's): a rod, a turned body, an arm and a globe for each light. loc is the middle, at the arms' height"""
    x, y, gz = loc; cyl(.014, top - gz + .12, (x, y, (top + gz - .12) / 2), brass, verts=14)
    lathe([(.0, 0), (.03, .01), (.05, .05), (.03, .09), (.045, .13), (.02, .17), (.014, .2)], (x, y, gz - .14), brass, segs=28)
    for k in range(arms):
        a = math.radians(90 + 360 / arms * k); ax, ay = math.cos(a), math.sin(a)
        cyl(.011, reach, (x + ax * reach / 2, y + ay * reach / 2, gz - .08), brass, rot=(0, math.pi / 2, a), verts=10)
        lathe([(.012, 0), (.03, .02), (.04, .05), (.012, .06)], (x + ax * reach, y + ay * reach, gz - .09), brass, segs=20)
        sph(.075, (x + ax * reach, y + ay * reach, gz + .04), globe_m, (1, 1, .95)).visible_shadow = False
        light('L_%s%d' % (src, k), (x + ax * reach, y + ay * reach, gz + .04), watts, (1, .78, .5), .075)

def adopt(M, gaps, dado=1.0, rail=2.35, candle=3., look=None, glows=None, place=None, rose=True):
    """use a picture room's own script (tools/room3d_<room>.py, imported as M) instead of modelling the room again (segment 4, the music room). Its
    build() is run as it is, with four of its helpers swapped for this file's: the shell gets a real opening for every door (`gaps`, as in room_shell_gaps) and is
    remembered; every candle's point light joins the source `candle`; gas brackets become `sconce`s; the big soft light the pictures were lit with is left out, so the room
    needs lamps of its own (add them after: gasolier(), sconce()). Flames become glowing things. `look` = {material name: settings} changes a material as it is made (the
    house's woodwork, say). `glows` = {material name: (glow name, colour, light's colour, strength)} makes a lit thing of the picture room switchable. `place(loc, energy)` answers
    for each of its point lights: None leaves it out, (name, energy) says which source it belongs to (without it they are all candles). Returns (shell, brass)."""
    st = {'shell': None, 'n': 0, 'k': 0, 'brass': None}; mat0 = M.mat
    def shell_(W_, D_, H_, wall, wains, floor, ceil, trim, **kw):
        before = set(bpy.data.objects); room_shell_gaps(W_, D_, H_, wall, wains, floor, ceil, trim, dado=dado, rail=rail, gaps=gaps, floor_hole=kw.get('floor_hole'), ceil_hole=kw.get('ceil_hole'), panels=kw.get('wains_panels', True))
        if rose: lathe([(.0, -.06), (.05, -.06), (.12, -.045), (.2, -.02), (.26, -.03), (.34, -.015), (.36, 0)], (0, 0, H_ - .005), mat0('rose', (.6, .55, .46), rough=.85), segs=48)
        st['shell'] = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    def mat_(name, col, *a, **kw):
        kw = {**kw, **((look or {}).get(name) or {})}
        if glows and name in glows: return glow(*glows[name])
        if name == 'flame': return glow('glow_candle_flame', col, (1, .6, .2), 3.)
        if 'col' in kw: col = kw.pop('col')
        m = mat0(name, col, *a, **kw)
        if name.startswith('brass') and st['brass'] is None: st['brass'] = m
        return m
    def point_(loc, energy, col=(1, .72, .42), radius=.03, name='lamp'):
        if place:
            q = place(loc, energy); return light(q[0], loc, q[1], col, max(radius, .02)) if q else None
        st['k'] += 1; return light('L_candle%d' % (st['k'] - 1), loc, energy * candle, col, max(radius, .02))
    def sconce_(loc, axis, brass, glass, name=None):
        sh = bpy.data.materials.get('glow_sconce_shade') or glow('glow_sconce_shade', (.95, .9, .78), (1, .78, .5), 2.2); x, y, z = loc; W2, D2 = R.W / 2, R.D / 2
        p = (math.copysign(W2 - .006, x), y, z) if axis[0] else (x, math.copysign(D2 - .006, y), z); st['n'] += 1; o = sconce(p, axis, brass, sh, 'L_sconce%d' % (st['n'] - 1)); M.hot('sconce%d' % (st['n'] - 1), *o); return o
    M.room_shell = shell_; M.mat = mat_; M.point = point_; M.gas_sconce = sconce_; M.area = lambda *a, **k: None; M.lamp_at = lambda *a, **k: None
    M.build(); return st['shell'], st['brass']

def drop(M, pred=None, keys=()):
    """take things of the picture room out again, by what they were tapped as (`keys`) or by asking of each mesh (`pred(object, low corner, high corner)`)"""
    gone = set(); bpy.context.view_layer.update()
    for k in keys: gone |= {o.name for o in M.HOT.pop(k, []) if o}
    if pred:
        for o in bpy.data.objects:
            if o.type not in ('MESH', 'CURVE'): continue
            c = [o.matrix_world @ Vector(q) for q in o.bound_box]
            if pred(o, [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]): gone.add(o.name)
    for k in list(M.HOT): M.HOT[k] = [o for o in M.HOT[k] if o and o.name not in gone]
    for n in gone: bpy.data.objects.remove(bpy.data.objects[n])
    return len(gone)

def folds(LX, win, m, cw=.42, waves=9, floor=.03, off=.16):
    """a pair of curtains drawn back either side of a window in the side wall at LX, hanging in folds from a pole (the parlor's and the library's)"""
    wt, ww, sill, wh = win; sg = 1 if LX < 0 else -1; out = []
    for sy in (-1, 1):
        bm = bmesh.new(); nu, nv = 60, 24; rows = []; z1 = sill + wh + .2
        for j in range(nv + 1):
            v = j / nv; z = z1 - v * (z1 - floor)
            rows.append([bm.verts.new((LX + sg * (off + math.sin(i / nu * math.pi * waves) * (.022 + .02 * v) + math.sin(i / nu * math.pi * 4 + 1) * .012), wt + sy * (ww / 2 + .08 + i / nu * cw), z)) for i in range(nu + 1)])
        for j in range(nv):
            for i in range(nu): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        me = bpy.data.meshes.new('curtain'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('curtain', me); bpy.context.collection.objects.link(o)
        for p in me.polygons: p.use_smooth = True
        me.materials.append(m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .008; out.append(o)
    return out

def open_window(M, LX, win, trim_, brass=None, curt=None, energy=220, **kw):
    """a real opening in the side wall at LX (give the wall a gap for it), with room3d's sash frame, the sky's light, and a pole and curtains if there is cloth for them.
    The wall under it is `under_window()`"""
    wt, ww, sill, wh = win; sg = 1 if LX < 0 else -1; ws = window(LX, 'y', wt, ww, wh, sill, trim_); bpy.data.objects.remove(ws[0]); out = ws[1:]
    bpy.context.view_layer.update()
    for o, k in zip(out, (1., 1., .97, .97, .94, .9, .85, .85)):              # each bar a hair thinner than the one it crosses: faces in one plane hide each other, and leave holes
        mw = o.matrix_world.copy(); inv = mw.inverted(); P = [mw @ v.co for v in o.data.vertices]; cx = sum(q.x for q in P) / len(P)
        for v, q in zip(o.data.vertices, P): v.co = inv @ Vector((cx + (q.x - cx) * k, q.y, q.z))
    if curt:
        out.append(cyl(.016, ww + .9, (LX + sg * .16, wt, sill + wh + .22), brass, rot=(math.pi / 2, 0, 0), verts=14)); out += [sph(.03, (LX + sg * .16, wt + sy * (ww / 2 + .45), sill + wh + .22), brass) for sy in (-1, 1)]
        out += folds(LX, win, curt, **kw)
    sky_light((LX - sg * .2, wt, sill + wh / 2), (0, -sg * math.pi / 2, 0), ww, wh, energy); return out

def under_window(LX, win, wall, wains, trim, dado, panel=False):
    """the wall under a window, with its wainscot, skirting and rail carried across (the shell's opening runs to the floor): add it to the shell.
    The wainscot runs a little way behind its neighbours: their rounded edges had left a bright hairline at each side (31 Dec 2026, as in the bathroom)"""
    wt, ww, sill, wh = win; sg = 1 if LX < 0 else -1; d = min(dado, sill)
    o = [box((.1, ww, sill), (LX - sg * .05, wt, sill / 2), wall, 0), box((.03, ww + .012, d - .001), (LX + sg * .0143, wt, d / 2), wains, 0), box((.05, ww, .18), (LX + sg * .025, wt, .09), trim, 0)]
    if dado < sill: o.append(box((.06, ww, .05), (LX + sg * .03, wt, dado), trim, 0))
    return o

def backed(M):
    """the picture room's little brass labels were flat pictures hanging in the air: give each a plate behind it"""
    plane0 = M.plane_img
    def plane_(path, w, h, loc, rot, name=None, **k):
        o = plane0(path, w, h, loc, rot, name=name or ('label-' + os.path.basename(path)[6:-4].lower() if os.path.basename(path).startswith('label-') else None), **k)
        if os.path.basename(path).startswith('label-'):
            from mathutils import Euler
            n = Euler(rot).to_matrix() @ Vector((0, 0, 1)); b = bpy.data.materials.get('platebrass') or mat('platebrass', (.5, .36, .14), metal=1, rough=.35)
            box((w + .03, h + .03, .05), tuple(Vector(loc) - n * .0262), b, .004, rot=rot)
        return o
    M.plane_img = plane_

def carpet(name, w, l, field, fig, band, gold=(172, 130, 70), px=330, rich=True):
    """a woven carpet or runner drawn in code: a figured field, a band of stars between gold lines. Colours are (r, g, b); w and l in metres. Returns the picture's path"""
    c_ = lambda c: tuple(int(v) for v in c[::-1]); W_, L_ = int(w * px), int(l * px); im = np.zeros((L_, W_, 3), np.uint8); im[:] = c_(field); A = cv2.LINE_AA; q = px / 550
    sx, sy = 120 * q * 1.2, 90 * q * 1.2
    for y in range(-1, int(L_ / sy) + 2):
        for x in range(-1, int(W_ / sx) + 2):
            c = (int((x + (y % 2) * .5) * sx + W_ / 2 % sx), int(y * sy + sy / 2))
            for k in range(4): cv2.ellipse(im, (c[0] + int(16 * q * 1.2 * math.sin(k * 1.571)), c[1] - int(16 * q * 1.2 * math.cos(k * 1.571))), (int(8 * q * 1.2), int(16 * q * 1.2)), k * 90, 0, 360, c_(fig), -1, A)
            cv2.circle(im, c, max(2, int(6 * q)), c_(gold), -1, A)
    g = lambda v: max(1, int(v * q)); dk = tuple(int(v * .5) for v in field)
    for (i, t, c) in ((0, 34, dk), (34, 6, gold), (40, 96, band), (136, 6, gold), (150, 3, gold)): cv2.rectangle(im, (g(i + t // 2), g(i + t // 2)), (W_ - g(i + t // 2), L_ - g(i + t // 2)), c_(c), g(t))
    m = 88 * q; nx, ny = max(1, round((W_ - 2 * m) / (98 * q))), max(1, round((L_ - 2 * m) / (98 * q)))
    P = [(m + k * (W_ - 2 * m) / nx, e) for k in range(nx + 1) for e in (m, L_ - m)] + [(e, m + k * (L_ - 2 * m) / ny) for k in range(1, ny) for e in (m, W_ - m)]
    for (x, y) in P:
        for k in range(8): a = k * math.pi / 4; cv2.ellipse(im, (int(x + 15 * q * math.cos(a)), int(y + 15 * q * math.sin(a))), (g(13), g(6)), math.degrees(a), 0, 360, c_(gold) if k % 2 else c_([min(255, v + 45) for v in gold]), -1, A)
        cv2.circle(im, (int(x), int(y)), g(6), c_(band), -1, A)
    im = im * (1 + np.random.default_rng(4).normal(0, .07, (L_, W_, 1))); p = os.path.join(TEX, 'carpet-%s.png' % name); cv2.imwrite(p, np.clip(im, 0, 255).astype(np.uint8)); return p

def boxes_from_hot(M, pad=.02, skip=()):
    """the tap boxes, from what the picture room's script marked with hot(): the room in metres that each thing fills. Call before finish(); kept in the scene for the export"""
    bpy.context.view_layer.update(); out = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for k, objs in M.HOT.items():
        if k in skip or k.startswith('a-'): continue
        P = []                                                                             # every real point of it. (Blender's own boxes of turned or curved things are far too big: the harp's filled half the room, 28 Dec)
        for o in objs:
            if not o or o.type == 'EMPTY': continue
            e = o.evaluated_get(dg); me = e.to_mesh(); P += [e.matrix_world @ v.co for v in me.vertices] if me else []; e.to_mesh_clear()
        if P: out[k] = [round(v, 3) for i in range(3) for v in (min(q[i] for q in P) - pad, max(q[i] for q in P) + pad)]
    bpy.context.scene['taps'] = json.dumps(out); return out


# -------------------------------------------------------------------------------------------------------------- baking
def opened():
    bpy.ops.wm.open_mainfile(filepath=R.BLEND); return bpy.context.scene

def only(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def aim(o, img):
    for m in o.data.materials:
        n = m.node_tree.nodes['BAKE']; n.image = img; m.node_tree.nodes.active = n
        for x in m.node_tree.nodes: x.select = x.name == 'BAKE'

def sources(s, on):
    """switch the lights: on is the set of sources that are lit"""
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = not any(o.name.startswith('L_' + k) for k in on)
    for m in bpy.data.materials:
        if m.name.startswith('glow_'):
            m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = m['emit'] if any(m.name.startswith('glow_' + k) for k in on) else 0.

def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)[::-1]

def albedo():
    s = opened(); s.cycles.samples = 4; s.cycles.use_denoising = False
    for m in bpy.data.materials:
        if not m.use_nodes or 'BAKE' not in m.node_tree.nodes: continue
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        e = nt.nodes.new('ShaderNodeEmission'); src = b.inputs['Base Color']
        if src.is_linked: nt.links.new(src.links[0].from_socket, e.inputs['Color'])
        else: e.inputs['Color'].default_value = src.default_value
        nt.links.new(e.outputs[0], out.inputs['Surface'])
    for name, px in R.GROUPS.items():
        px = int(os.environ.get('PEC_ALB_PX', px))
        o = bpy.data.objects[name]; img = bpy.data.images.new('alb-' + name, px, px, alpha=True); img.generated_color = (0, 0, 0, 0)
        aim(o, img); only(o)
        bpy.ops.object.bake(type='EMIT', margin=max(4, px // 256), use_clear=True)
        a = pixels(img); cv2.imwrite(os.path.join(R.WORK, 'alb-%s.png' % name), cv2.cvtColor((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA))
        print('albedo', name, px, 'covered %.0f%%' % (100 * (a[..., 3] > .5).mean()))
    L = _loose_objs()
    if L:
        px = int(R.EXTRA.get('loose_px', 0)) or int(os.environ.get('PEC_ALB_PX', 4096)) // 2; img = bpy.data.images.new('alb-loose', px, px, alpha=True); img.generated_color = (0, 0, 0, 0)
        def one(k): o = L[k]; o.hide_render = False; aim(o, img); only(o); bpy.ops.object.bake(type='EMIT', margin=0, use_clear=True)
        a, full = bake_apart(L, img, one, max(3, px // 340)); a[..., 3] = full; cv2.imwrite(os.path.join(R.WORK, 'alb-loose.png'), cv2.cvtColor((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); print('albedo loose', px, 'covered %.0f%%' % (100 * (a[..., 3] > .5).mean()))

def bake_light(src, name):
    px = int(os.environ.get('PEC_LM_PX', 1024)); smp = int(os.environ.get('PEC_LM_SAMPLES', 96))
    s = opened(); s.cycles.samples = smp; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.sample_clamp_indirect = float(os.environ.get('PEC_CLAMP', 8)); sources(s, (src,))      # a small window's sky comes out speckled: PEC_CLAMP=1 PEC_LM_SAMPLES=384 (the bathroom)
    for m in bpy.data.materials:                                                          # every material is treated as matt for the light bakes
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            i = m.node_tree.nodes['Principled BSDF'].inputs['Metallic']
            for l in list(i.links): m.node_tree.links.remove(l)
            i.default_value = 0.
            m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.
            if 'glass' in m.name:
                nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = 1.; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
                nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    img = bpy.data.images.new('lm', px, px, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    if name == 'loose':                                                                   # every alternative by itself, its rivals gone; the ones that are always there, all at once
        L = _loose_objs(); info = _loose_info(); alts = [o for o in L if info.get(o.name[6:], {}).get('alt')]; rest = [o for o in L if o not in alts]; mg = max(1, px // 340)
        for o in L: aim(o, img)
        G = ([rest] if rest else []) + [[o] for o in alts]
        def one(k):
            grp = G[k]; show_loose(grp[0].name[6:] if grp[0] in alts else None); bpy.ops.object.select_all(action='DESELECT')
            for o in grp: o.hide_render = False; o.select_set(True)
            bpy.context.view_layer.objects.active = grp[0]; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'} if src == 'sun' else {'DIRECT', 'INDIRECT'}, margin=0, use_clear=True)
        a = bake_apart(G, img, one, max(2, px // 256))[0][..., :3]
    else:
        show_loose(room=True); o = bpy.data.objects[name]; aim(o, img); only(o)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8, use_clear=True)
    if name != 'loose': a = pixels(img)[..., :3]
    np.save(os.path.join(R.WORK, 'lm-%s-%s.npy' % (name, src)), a.astype(np.float16))
    print('light', src, name, px, smp, 'mean %.4f max %.2f' % (a.mean(), a.max()))

def ref():
    s = opened()
    for m in bpy.data.materials:                                                          # a pane lets the lamps through, as it does in the light bakes (28 Dec: the hall's cupboard came out black in the test picture)
        if m.name.endswith('glass-pane'):
            nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    on = tuple(x for x in os.environ.get('PEC_REF', ','.join(k for k in R.SOURCES if k != 'sky')).split(',') if x); sources(s, on)
    if 'hidden' in bpy.data.objects: bpy.data.objects['hidden'].visible_camera = False
    show_loose()
    for k in [x for x in os.environ.get('PEC_LOOSE', '').split(',') if x]:                # PEC_LOOSE=spread-evening0,cat-down : other alternatives than the first
        a = _loose_info().get(k, {}).get('alt')
        for o in _loose_objs():
            if _loose_info().get(o.name[6:], {}).get('alt') == a: o.hide_render = o.name[6:] != k
    s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 64)); s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = 1200, 750; s.render.filepath = os.path.join(R.WORK, 'ref-%s%s.png' % ('-'.join(on), os.environ.get('PEC_TAG', '')))
    if os.environ.get('PEC_STAND'):
        a, b, f = R.STANDS[os.environ['PEC_STAND']]; a = Vector(a); b = Vector(b)
        s.camera.location = a; s.camera.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.angle_y = math.radians(f)
    if os.environ.get('PEC_CAM'):
        a, b, f = os.environ['PEC_CAM'].split(';'); a = Vector([float(v) for v in a.split(',')]); b = Vector([float(v) for v in b.split(',')])
        s.camera.location = a; s.camera.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.angle_y = math.radians(float(f))
    if os.environ.get('PEC_PX'): s.render.resolution_x, s.render.resolution_y = [int(v) for v in os.environ['PEC_PX'].split('x')]
    s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('ref', s.render.filepath)


# -------------------------------------------------------------------------------------------------------------- export
def encode(name, src, mask):
    f = os.path.join(R.WORK, 'lm-%s-%s.npy' % (name, src))
    if not os.path.exists(f): print('NOT BAKED YET:', name, src); Image.new('RGB', (8, 8)).save(os.path.join(R.DEST, 'lm-%s-%s.webp' % (name, src))); return 1.
    a = np.load(f).astype(np.float32); a = np.nan_to_num(a, nan=0., posinf=0., neginf=0.)
    px = a.shape[0]; mk = cv2.resize(mask, (px, px), interpolation=cv2.INTER_AREA) > 0
    lum = a.max(axis=2); top = float(np.percentile(lum[mk], R.EXTRA.get('toppct', 99.8))) if mk.any() else 1.
    a = a * np.minimum(1, top / np.maximum(lum, 1e-9))[..., None]                             # past the top, dim all three colors together: cut one by one, the red goes first and the brick before the fire turned green (31 Dec)
    e = cv2.medianBlur(np.cbrt(np.clip(a / top, 0, 1)), 3)
    e = cv2.bilateralFilter(e, 7, .05, 2.2); e = cv2.bilateralFilter(e, 5, .035, 1.6)
    rng = np.random.default_rng(5); q = np.clip(e * 255 + rng.uniform(-.5, .5, e.shape), 0, 255).astype(np.uint8)
    Image.fromarray(q).save(os.path.join(R.DEST, 'lm-%s-%s.webp' % (name, src)), quality=int(os.environ.get('PEC_LM_Q', 90)), method=6)
    return top

def thrift(info):
    """for a room with very many small things (30 Dec, the medium's rooms: 250 materials): the colours are all on one map by now, so materials that only differ in colour are drawn as one. The page
    draws once for each, and a phone feels every draw. Glass, drinks and anything that glows keep their own"""
    kinds, was = {}, set()
    for name in R.GROUPS:
        o = bpy.data.objects[name]
        for sl in o.material_slots:
            m = sl.material; d = info['mats'].get(m.name)
            if not d or 'glass' in m.name or m.name.startswith(('liq', 'glow_')): continue
            k = (round(d['rough'] / .14), d['metal'] > .5, min(2, math.ceil(d['coat'] / .45)), min(2, math.ceil(d['sheen'] / .35)), d.get('dim'))
            if k in kinds: was.add(m.name); sl.material = kinds[k]
            else: kinds[k] = m
        only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.object.mode_set(mode='OBJECT')
    for n in was - {m.name for m in kinds.values()}: info['mats'].pop(n, None)
    print('thrift: %d kinds of surface instead of %d' % (len(kinds), len(kinds) + len(was)))

def export():
    os.makedirs(R.DEST, exist_ok=True); s = opened(); a0, b0, f0 = R.STANDS[R.FIRST]
    info = {'room': R.room, 'stand': a0, 'look': b0, 'fov': f0, 'size': [R.W, R.D, R.Hh], 'mats': {}, 'tops': {}, 'lights': {},
            'stands': {k: {'at': v[0], 'look': v[1], 'fov': v[2]} for k, v in R.STANDS.items()}, 'taps': {**json.loads(s.get('taps', '{}')), **R.TAPS}, 'solid': R.SOLID, 'sources': list(R.SOURCES)}
    if R.WIN: info['win'] = list(R.WIN)
    if R.DOOR: info['door'] = list(R.DOOR)
    info.update({k: v for k, v in R.EXTRA.items() if k in ('doors', 'arrive', 'name', 'heading')}); info.update(json.loads(s.get('info', '{}')))
    for o in bpy.data.objects:
        if o.type == 'LIGHT': info['lights'][o.name] = {'at': [round(v, 4) for v in o.location], 'watts': o.data.energy, 'col': [round(v, 3) for v in o.data.color], 'r': round(o.data.shadow_soft_size, 4), **({'quiet': 1} if o.data.get('quiet') else {})}
    for m in bpy.data.materials:
        if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        b = m.node_tree.nodes['Principled BSDF']; nt = m.node_tree
        d = {'rough': round(b.inputs['Roughness'].default_value, 3), 'metal': round(b.inputs['Metallic'].default_value, 3), 'coat': round(b.inputs['Coat Weight'].default_value, 3), 'sheen': round(b.inputs['Sheen Weight'].default_value, 3)}
        if m.name in R.DIM: d['dim'] = R.DIM[m.name]
        if m.name.startswith('glow_'): d['glow'] = m.name.split('_')[1]; d['emit'] = [round(v, 3) for v in b.inputs['Emission Color'].default_value[:3]] + [m['emit']]; d.update({'own': [round(v, 3) for v in b.inputs['Base Color'].default_value[:3]]} if not any(w in m.name for w in ('_sky_', '_flame', '_embers')) else {})   # its colour when it is out
        info['mats'][m.name] = d
        for n in list(nt.nodes):
            if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): nt.nodes.remove(n)
    for name in R.GROUPS:
        o = bpy.data.objects[name]
        for l in [l.name for l in o.data.uv_layers if l.name != 'atlas']: o.data.uv_layers.remove(o.data.uv_layers[l])
        al = cv2.imread(os.path.join(R.WORK, 'alb-%s.png' % name), cv2.IMREAD_UNCHANGED)
        Image.fromarray(cv2.cvtColor(al[..., :3], cv2.COLOR_BGR2RGB)).save(os.path.join(R.DEST, 'alb-%s.webp' % name), quality=R.EXTRA.get('albq', 86), method=6)
        info['tops'][name] = {src: round(encode(name, src, al[..., 3]), 5) for src in R.SOURCES}
    if _loose_objs():
        al = cv2.imread(os.path.join(R.WORK, 'alb-loose.png'), cv2.IMREAD_UNCHANGED); Image.fromarray(cv2.cvtColor(al[..., :3], cv2.COLOR_BGR2RGB)).save(os.path.join(R.DEST, 'alb-loose.webp'), quality=R.EXTRA.get('albq', 86), method=6)
        info['tops']['loose'] = {src: round(encode('loose', src, al[..., 3]), 5) for src in R.SOURCES}; info['loose'] = _loose_info()
        for o in _loose_objs():
            o.hide_render = False
            for l in [l.name for l in o.data.uv_layers if l.name != 'atlas']: o.data.uv_layers.remove(o.data.uv_layers[l])
    if R.EXTRA.get('thrift'): thrift(info)
    bpy.ops.object.select_all(action='DESELECT')
    for n in ('shell', 'things', 'mirror', 'glows'):
        if n in bpy.data.objects and len(bpy.data.objects[n].data.vertices): bpy.data.objects[n].select_set(True)
    for o in _loose_objs(): o.select_set(True)
    raw = os.path.join(R.WORK, 'room-raw.glb')
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_cameras=False, export_lights=False, export_tangents=False, export_animations=False)
    import subprocess, shutil
    gp = os.environ.get('PEC_GLTFPACK', '/home/claude/scratch/three170/node_modules/.bin/gltfpack')
    if os.path.exists(gp): subprocess.run([gp, '-i', raw, '-o', os.path.join(R.DEST, 'room.glb'), '-cc', '-kn', '-km', '-kv', '-vtf', '-vp', '15'], check=True)
    else: print('gltfpack not found: the mesh is left unpacked'); shutil.copy(raw, os.path.join(R.DEST, 'room.glb'))
    json.dump(info, open(os.path.join(R.DEST, 'room.json'), 'w'), indent=1)
    for f in sorted(os.listdir(R.DEST)): print('%8d  %s' % (os.path.getsize(os.path.join(R.DEST, f)), f))


def main(build, doc=''):
    step = sys.argv[1] if len(sys.argv) > 1 else ''
    if step == 'build': build()
    elif step == 'albedo': albedo()
    elif step == 'light': bake_light(sys.argv[2], sys.argv[3])
    elif step == 'ref': ref()
    elif step == 'export': export()
    else: print(doc or __doc__)
