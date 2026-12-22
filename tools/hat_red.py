"""Petunia's big burgundy hat (22 Dec 2026, Marie: "the red one with the little skull and the 5 pins and the ruffles and the feathers").
Period check: 1880s hats mostly sat high and narrow on top of the head, piled with feathers; the wide Gainsborough (picture) hat, brim
turned up at one side and loaded with plumes, was the showy exception. Petunia gets the exception, built the 1880s way: a burgundy
velvet-covered brim about 52 cm across, turned up sharply on her left, a moderate crown wrapped in a ruched velvet swag, a pleated
black lace ruffle under the brim edge, three black ostrich plumes and a cock-feather spray sweeping over the turned-up side, a small
bone skull pinned where the brim turns up, and five hat pins of 9 inches (23 cm) through the crown, heads out one side and points out
the other.
Built in the hat's own frame: the crown's base ring at z = 0, the front of the hat toward -y, her left toward +x.
   python3 tools/hat_red.py [--quick]          ->  /home/claude/scratch/hats/red-hat-{front,side,three}.png (a look on its own)
   import hat_red; hat_red.build() -> the hat's root empty (for putting on her head)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import bmesh
from mathutils import Vector, Matrix

R_BRIM, R_CROWN, H_CROWN = .26, .1, .145

def velvet(col, name):
    m = mat(name, col, rough=.7, sheen=.35, tex=TX['nap'], scale=8, amt=.3, bump=.08)
    m.node_tree.nodes['Principled BSDF'].inputs['Sheen Roughness'].default_value = .45
    m.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value = (.9, .35, .4, 1.)
    return m

def brim_z(x, y):
    """the brim's height: flat at the front and back with a soft droop, swept steeply up on her left (+x)"""
    r = math.hypot(x, y); a = math.atan2(y, x)
    t = max(0., (r - R_CROWN) / (R_BRIM - R_CROWN))
    up = max(0., math.cos(a)) ** 3 * .17 * t ** 1.4            # the turn-up, her left
    droop = -.025 * t * t * (1 - max(0., math.cos(a)))          # the rest dips a little at the edge
    return up + droop

def brim(m_top, m_under):
    bm = bmesh.new(); N, M = 96, 14; rings = []
    for j in range(M + 1):
        r = R_CROWN * .98 + (R_BRIM - R_CROWN * .98) * j / M
        ring = []
        for i in range(N):
            a = 2 * math.pi * i / N; x, y = r * math.cos(a), r * math.sin(a)
            ring.append(bm.verts.new((x, y, brim_z(x, y))))
        rings.append(ring)
    for j in range(M):
        for i in range(N): bm.faces.new((rings[j][i], rings[j][(i + 1) % N], rings[j + 1][(i + 1) % N], rings[j + 1][i]))
    me = bpy.data.meshes.new('brim'); bm.to_mesh(me); o = bpy.data.objects.new('hat_brim', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m_top); o.data.materials.append(m_under)
    so = o.modifiers.new('th', 'SOLIDIFY'); so.thickness = .006; so.material_offset = 1; so.use_rim = True
    sub = o.modifiers.new('s', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    # a corded edge round the brim
    pts = [Vector((R_BRIM * math.cos(2 * math.pi * i / N), R_BRIM * math.sin(2 * math.pi * i / N), 0)) for i in range(N)]
    for p in pts: p.z = brim_z(p.x, p.y)
    from props_study import curve
    curve(pts + [pts[0]], .004, m_top, 'brimcord')
    return o

def crown(m):
    """a moderate, slightly tapered crown, its top a little domed and dented"""
    prof = [(R_CROWN, 0), (R_CROWN * .99, .04), (R_CROWN * .96, .085), (R_CROWN * .9, H_CROWN - .008), (R_CROWN * .7, H_CROWN + .004), (R_CROWN * .3, H_CROWN + .008), (0, H_CROWN + .006)]
    o = lathe(prof, (0, 0, 0), m, segs=64, name='hat_crown')
    o.modifiers.new('s', 'SUBSURF').levels = 1
    return o

def ruched_swag(m, z0=.01, h=.05, n=22):
    """a band of velvet gathered round the crown: puffs between gathers, bunched into a knot at the back left"""
    bm = bmesh.new(); N, K = 240, 9; rows = []
    for k in range(K + 1):
        v = k / K; row = []
        for i in range(N):
            a = 2 * math.pi * i / N
            puff = .007 * abs(math.sin(n * a / 2)) ** .7 * math.sin(math.pi * v)
            r = R_CROWN * (1 - .04 * v) + .004 + puff
            z = z0 + h * v + .004 * math.sin(3 * a)
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rows.append(row)
    for k in range(K):
        for i in range(N): bm.faces.new((rows[k][i], rows[k][(i + 1) % N], rows[k + 1][(i + 1) % N], rows[k + 1][i]))
    me = bpy.data.meshes.new('swag'); bm.to_mesh(me); o = bpy.data.objects.new('hat_swag', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m); o.modifiers.new('th', 'SOLIDIFY').thickness = .002
    for p in me.polygons: p.use_smooth = True
    # the knot: three crushed loops of the swag at the back left, where the plumes start
    for k, (dx, dz, s_) in enumerate(((.0, .0, 1.), (.025, .02, .8), (-.02, .025, .75))):
        o2 = sph(.03 * s_, (R_CROWN * .55 + .045 + dx, R_CROWN * .55 + .02, z0 + h * .5 + dz), m, scale=(1.3, .8, .9)); o2.name = 'hat_knot'
    return o

def lace_ruffle(m, n=180):
    """a pleated black lace frill tucked under the brim's edge, peeping out below it"""
    bm = bmesh.new(); N = 360; top, bot = [], []
    for i in range(N):
        a = 2 * math.pi * i / N; pleat = .008 * math.sin(n * a)
        r0 = R_BRIM - .02; r1 = R_BRIM + .012 + pleat
        x0, y0 = r0 * math.cos(a), r0 * math.sin(a); x1, y1 = r1 * math.cos(a), r1 * math.sin(a)
        top.append(bm.verts.new((x0, y0, brim_z(x0, y0) - .004)))
        bot.append(bm.verts.new((x1, y1, brim_z(x1, y1) - .03 - .004 * math.cos(n * a))))
    for i in range(N): bm.faces.new((top[i], top[(i + 1) % N], bot[(i + 1) % N], bot[i]))
    me = bpy.data.meshes.new('lace'); bm.to_mesh(me); o = bpy.data.objects.new('hat_lace', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

def lace_mat():
    """black lace: a net with a scalloped pattern, cut out with alpha"""
    import numpy as np, cv2
    S = 256; a = np.zeros((S, S, 4), np.uint8)
    for k in range(0, S, 12): cv2.line(a, (k, 0), (k + S // 2, S), (20, 18, 18, 255), 1, cv2.LINE_AA); cv2.line(a, (k, 0), (k - S // 2, S), (20, 18, 18, 255), 1, cv2.LINE_AA)
    for cx in range(16, S, 64):
        for cy in range(16, S, 64): cv2.circle(a, (cx, cy), 14, (20, 18, 18, 255), 3, cv2.LINE_AA); cv2.circle(a, (cx, cy), 5, (20, 18, 18, 255), -1, cv2.LINE_AA)
    cv2.rectangle(a, (0, S - 16), (S, S), (20, 18, 18, 255), -1)
    fp = '/tmp/hat-lace.png'; cv2.imwrite(fp, a)
    m = bpy.data.materials.new('blacklace'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(fp)
    nt.links.new(im.outputs['Color'], b.inputs['Base Color']); nt.links.new(im.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .6
    try: m.blend_method = 'HASHED'
    except Exception: pass
    return m

def plume(base, direction, length, curl, m, seed=0, width=.05, droop=.6):
    """an ostrich plume: a curving quill with long soft barbs falling away on both sides; the tip curls over"""
    rnd = random.Random(seed); d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    up = side.cross(d).normalized()
    pts = []; p = Vector(base); dd = d.copy()
    for i in range(40):
        t = i / 39; pts.append(p.copy())
        ang = curl * t * t                                     # curls over toward the end
        dd = (d * math.cos(ang) - up * math.sin(ang)).normalized()
        p = p + dd * (length / 39)
    from props_study import curve
    curve(pts, .0016, m, 'quill', radii=[1 - .8 * i / 39 for i in range(40)])
    bm = bmesh.new()
    for i in range(2, 40):
        t = i / 39; q = pts[i]; tang = (pts[min(i + 1, 39)] - pts[i - 1]).normalized()
        sd = tang.cross(up).normalized(); upl = sd.cross(tang).normalized()
        w = width * math.sin(math.pi * min(1, t * 1.05)) ** .4
        for s_ in (-1, 1):
            for k in range(7):                                  # fine barbs, each a soft curved strand that falls away
                L = w * rnd.uniform(.55, 1.25); tw = rnd.uniform(-.3, .3)
                prev = None
                for j in range(5):
                    u = j / 4
                    c = q + tang * (k * .0012) + sd * s_ * L * u * (1 - .25 * u) - upl * L * droop * u * u * rnd.uniform(.8, 1.2) + tang * L * (.2 * u + tw * u * u)
                    wv = .0011 * (1 - .8 * u)
                    a_ = bm.verts.new(c + tang * wv); b_ = bm.verts.new(c - tang * wv)
                    if prev: bm.faces.new((prev[0], a_, b_, prev[1]))
                    prev = (a_, b_)
    me = bpy.data.meshes.new('barbs'); bm.to_mesh(me); o = bpy.data.objects.new('hat_plume', me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    for p_ in me.polygons: p_.use_smooth = True
    return o

def cock_spray(base, m, n=9, seed=3):
    """a spray of stiff glossy black cock-tail feathers, fanned out above the plumes"""
    rnd = random.Random(seed); from props_study import curve
    for k in range(n):
        a = math.radians(-40 + 80 * k / (n - 1)); L = rnd.uniform(.16, .24)
        d = Vector((.35 + .3 * math.cos(a), .15 * math.sin(a), .9)).normalized()
        pts = [Vector(base) + d * L * t + Vector((0, 0, -.06 * t * t)) + Vector((.05 * t * t, 0, 0)) for t in (0, .25, .5, .75, 1)]
        curve(pts, .004, m, 'cock', radii=[1, .9, .8, .5, .15])

def hat_pin(head_loc, direction, head, m_pin):
    """a 9-inch (23 cm) steel hat pin with an ornamental head: driven through the crown, head out one side, point out the other"""
    d = Vector(direction).normalized(); L = .23
    mid = Vector(head_loc) + d * L / 2
    o = cyl(.0011, L, mid, m_pin, verts=8, bevel=0); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.name = 'hat_pin'
    kind, col = head
    if kind == 'ball': sph(.007, head_loc, col)
    elif kind == 'drop': sph(.006, head_loc, col, scale=(1, 1, 1.5))
    elif kind == 'beetle': sph(.009, head_loc, col, scale=(1.3, .9, .6))
    elif kind == 'star':
        for k in range(6):
            a = k * math.pi / 3; sph(.003, Vector(head_loc) + Vector((.006 * math.cos(a), 0, .006 * math.sin(a))), col)
        sph(.004, head_loc, col)
    return o

def build(at=None):
    before = set(bpy.context.scene.objects)
    burg = velvet((.13, .008, .02), 'burgundy_velvet'); burg_dark = velvet((.07, .005, .012), 'burgundy_under')
    swag = velvet((.17, .01, .026), 'burgundy_swag')
    black_feather = mat('ostrich', (.012, .01, .012), rough=.85, sheen=.6)
    cock = mat('cockfeather', (.01, .012, .014), rough=.18, coat=.6)       # glossy, with a green-black sheen
    cock.node_tree.nodes['Principled BSDF'].inputs['Coat Tint'].default_value = (.4, 1., .6, 1.)
    brim(burg, burg_dark); crown(burg); ruched_swag(swag); lace_ruffle(lace_mat())
    # the plumes and the spray rise from the knot at the back left and sweep forward over the turned-up brim
    kb = Vector((R_CROWN * .55 + .05, R_CROWN * .55 + .02, .05))
    plume(kb, (.25, -.55, .8), .34, 2.4, black_feather, seed=1, width=.06)
    plume(kb + Vector((.01, .01, .0)), (.5, -.2, .75), .3, 2.0, black_feather, seed=2, width=.055)
    plume(kb + Vector((-.02, .02, .01)), (-.1, -.7, .7), .36, 2.6, black_feather, seed=4, width=.065)
    cock_spray(kb + Vector((0, 0, .02)), cock)
    # the little skull, bone with a hint of age, pinned where the brim turns up at the front left
    bm_ = P.bone_mat('hatskull', (.8, .74, .6))
    sx, sy = .21, -.08
    skull((sx, sy, brim_z(sx, sy) + .012), s=.26, m=bm_, rot=(math.radians(-15), math.radians(-60), math.radians(-25)), name='hat_skull')
    # five hat pins through the crown, slightly downward, heads on her right side, points out on her left
    steel = mat('steel', (.6, .6, .62), rough=.25, metal=1.)
    jet = mat('jet', (.01, .01, .012), rough=.08, coat=1.); pearl = mat('pearl', (.92, .88, .82), rough=.2, coat=.8, sheen=.3)
    garnet = mat('garnet', (.35, .01, .03), rough=.05, transmission=.4); brassm = brass(); beetle = mat('beetle', (.02, .12, .05), rough=.1, metal=.8, coat=1.)
    heads = [('ball', jet), ('drop', pearl), ('ball', garnet), ('star', brassm), ('beetle', beetle)]
    for k, hd in enumerate(heads):
        z = .035 + .014 * k; yy = -.05 + .025 * k
        hat_pin((-.115 - .006 * (k % 2), yy, z), (1, .08 * (k - 2), -.12), hd, steel)
    floor_shadow(-.03) if at is None else None
    return gather(before, at or (0, 0, 0), 1., (0, 0, 0), 'hat_red')

if __name__ == '__main__':
    s = reset(); s.cycles.samples = 24 if '--quick' in sys.argv else 96
    build()
    out = '/home/claude/scratch/hats'; os.makedirs(out, exist_ok=True)
    for nm, el, yw in (('three', 18, -35), ('front', 8, 0), ('side', 8, -90)):
        shoot(s, out + '/red-hat-%s.png' % nm, elev=el, yaw=yw, target=((700, 560), (10, 10, 690, 550)))
