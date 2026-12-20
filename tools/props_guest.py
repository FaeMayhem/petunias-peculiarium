"""The guest rooms' furniture in 3D (17 Dec 2026). See props3d.py.
   python3 tools/props_guest.py [bed-crazy nightstand ...] [--quick]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P

S = 'assets/society/'

# ------------------------------------------------------------------------------------------------ quilts
def quilt_png(kind, px=1024):
    rng = np.random.default_rng(hash(kind) % 999)
    img = np.zeros((px, px, 3), np.uint8)
    def bgr(c): return tuple(int(v) for v in c[::-1])
    if kind == 'crazy':
        cols = [(40, 38, 46), (52, 62, 98), (112, 32, 46), (72, 44, 90), (66, 92, 60), (150, 120, 60), (44, 52, 80), (96, 52, 96)]
        n = 9; c = px // n
        for i in range(n):
            for j in range(n):
                x0, y0 = i * c, j * c
                cv2.rectangle(img, (x0, y0), (x0 + c, y0 + c), bgr(cols[rng.integers(len(cols))]), -1)
                if rng.random() < .5:   # a diagonal half in another cloth, as crazy quilts do
                    pts = np.array([(x0, y0), (x0 + c, y0), (x0 + rng.integers(c // 3, c), y0 + c)])
                    cv2.fillPoly(img, [pts], bgr(cols[rng.integers(len(cols))]))
        for i in range(n + 1):     # feather stitching along the seams
            for k in range(0, px, 10):
                cv2.line(img, (i * c - 3, k), (i * c + 3, k + 5), (200, 205, 215), 1, cv2.LINE_AA)
                cv2.line(img, (k, i * c - 3), (k + 5, i * c + 3), (200, 205, 215), 1, cv2.LINE_AA)
    elif kind == 'ivy':
        img[:] = bgr((226, 216, 190))
        for r in range(6):
            y = int((r + .5) * px / 6); pts = [(x, int(y + 22 * math.sin(x / 60 + r))) for x in range(0, px, 8)]
            cv2.polylines(img, [np.array(pts)], False, bgr((60, 90, 50)), 3, cv2.LINE_AA)
            for x in range(20, px, 46):
                yy = int(y + 22 * math.sin(x / 60 + r)); s = 1 if (x // 46) % 2 else -1
                leaf = np.array([(x, yy), (x - 10, yy + s * 14), (x, yy + s * 26), (x + 10, yy + s * 14)])
                cv2.fillPoly(img, [leaf], bgr((54 + rng.integers(30), 100 + rng.integers(30), 52)), cv2.LINE_AA)
    elif kind == 'roses':
        img[:] = bgr((24, 18, 20))
        for i in range(70):
            x, y = rng.integers(0, px, 2); r = int(rng.integers(16, 26))
            cv2.circle(img, (int(x), int(y)), r, bgr((150, 20, 34)), -1, cv2.LINE_AA)
            for k in range(3): cv2.circle(img, (int(x), int(y)), r - 5 - k * 5, bgr((90 - k * 10, 10, 20)), 2, cv2.LINE_AA)
            for a in range(2):
                ang = rng.uniform(0, 6.3); lx, ly = int(x + math.cos(ang) * r * 1.4), int(y + math.sin(ang) * r * 1.4)
                cv2.ellipse(img, (lx, ly), (12, 6), math.degrees(ang), 0, 360, bgr((40, 70, 40)), -1, cv2.LINE_AA)
    elif kind == 'scales':
        img[:] = bgr((18, 40, 26)); r = 34
        for j in range(-1, px // (r // 2) + 2):
            for i in range(-1, px // r + 2):
                x = i * r + (r // 2 if j % 2 else 0); y = j * r // 2
                g = int(rng.integers(0, 50))
                cv2.circle(img, (x, y), r // 2 + 2, bgr((40 + g // 2, 120 + g, 60)), -1, cv2.LINE_AA)
                cv2.circle(img, (x, y), r // 2 + 2, bgr((14, 40, 20)), 2, cv2.LINE_AA)
    elif kind == 'star':
        img[:] = bgr((232, 224, 204)); n = 8; c = px // n
        for i in range(n):
            for j in range(n):
                cx, cy = int((i + .5) * c), int((j + .5) * c)
                pts = []
                for k in range(16):
                    a = k * math.pi / 8; rr = c * (.4 if k % 2 == 0 else .16); pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
                cv2.fillPoly(img, [np.array(pts, np.int32)], bgr((170, 24, 30)), cv2.LINE_AA)
        for i in range(n + 1):
            cv2.line(img, (i * c, 0), (i * c, px), bgr((200, 190, 168)), 2); cv2.line(img, (0, i * c), (px, i * c), bgr((200, 190, 168)), 2)
    elif kind == 'velvet':
        img[:] = bgr((36, 18, 40))
        for y in range(0, px, 64):
            for x in range(0, px, 64):
                cv2.circle(img, (x + (32 if (y // 64) % 2 else 0), y), 3, bgr((180, 130, 60)), -1, cv2.LINE_AA)
        img = cv2.GaussianBlur(img, (3, 3), 0)
    n = rng.normal(0, 6, (px, px, 1)).astype(np.float32)
    return np.clip(img.astype(np.float32) + n, 0, 255).astype(np.uint8)

def quilt_mat(kind):
    m = imgmatc('quilt-' + kind, quilt_png(kind), rough=.85)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = .5 if kind == 'velvet' else .12
    return m

def drape(L, W, T, hang, loc, m, wrinkle=.012, seed=1, both=False):
    """a quilt over a mattress: flat top L x W, hanging `hang` down the front and the foot; cube-UV'd, with soft folds"""
    bm = bmesh.new(); nx, ny = 40, 22
    xs = np.linspace(-L / 2 - hang, L / 2, nx + 1); ys = np.linspace(-W / 2 - hang, W / 2 + (hang if both else 0), ny + 1 + (ny // 2 if both else 0))
    vs = {}; flat = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            px, py, pz = x, y, 0.
            if x < -L / 2: pz = -(-L / 2 - x); px = -L / 2 - .02 * (pz / -hang)
            if y < -W / 2: pz = min(pz, -(-W / 2 - y)); py = -W / 2 - .02
            if y > W / 2: pz = min(pz, -(y - W / 2)); py = W / 2 + .02
            vs[i, j] = bm.verts.new((px, py, pz)); flat[vs[i, j]] = (x, y)
    for i in range(nx):
        for j in range(len(ys) - 1):
            bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6) for _ in range(4)]
    for v in bm.verts:
        x, y, z = v.co
        v.co.z += wrinkle * (math.sin(x * 9 + ph[0]) * math.sin(y * 7 + ph[1]) + .6 * math.sin(x * 23 + ph[2]))
        if z < -.02: v.co.y -= wrinkle * .8 * math.sin(x * 14 + ph[3]); v.co.x += wrinkle * .5 * math.sin(y * 17 + ph[2])
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            x, y = flat[l.vert]; l[uv].uv = ((x + L / 2 + hang) / (L + hang), (y + W / 2 + hang) / (W + hang * (2 if both else 1)))   # the unfolded grid (19 Dec)
    me = bpy.data.meshes.new('quilt'); bm.to_mesh(me); o = bpy.data.objects.new('quilt', me); bpy.context.collection.objects.link(o)
    o.location = loc; o.data.materials.append(m)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = T; so.offset = 1
    smooth_mod(o, 1); return o

def bed(kind):
    def fn():
        s = reset(); iron = ironm(); br = brass(); L, W = 1.95, 1.3; top = .62
        # iron bedstead: head at +x (tall), foot at -x; posts, rails, spindles, brass finials and the arched top rail
        for (x, h) in ((L / 2 + .02, 1.32), (-L / 2 - .02, .98)):
            for y in (-W / 2, W / 2):
                cyl(.022, h, (x, y, h / 2), iron, verts=20)
                sph(.034, (x, y, h + .025), br)
            # arched top rail across, with straight rails and spindles under it
            curve = bpy.data.curves.new('arch', 'CURVE'); curve.dimensions = '3D'; sp = curve.splines.new('BEZIER'); sp.bezier_points.add(2)
            hh = h - .06
            for k, (yy, zz) in enumerate(((-W / 2, hh - .02), (0, hh + .12), (W / 2, hh - .02))):
                bp = sp.bezier_points[k]; bp.co = (x, yy, zz); bp.handle_left_type = bp.handle_right_type = 'AUTO'
            curve.bevel_depth = .014; curve.bevel_resolution = 4
            ob = bpy.data.objects.new('arch', curve); bpy.context.collection.objects.link(ob); ob.data.materials.append(iron)
            for zz in (top - .14, top + .14, hh - .22):
                cyl(.011, W, (x, 0, zz), iron, rot=(math.pi / 2, 0, 0), verts=12)
            for k in range(1, 8):
                yy = -W / 2 + k * W / 8; cyl(.008, hh - .22 - (top - .14), (x, yy, (hh - .22 + top - .14) / 2), iron, verts=10)
                sph(.013, (x, yy, hh - .28), br)
        for y in (-W / 2, W / 2):
            box((L + .04, .03, .06), (0, y, top - .16), iron, bevel=.004)
        # mattress, ticking-striped, and the pillow at the head
        tick = mat('ticking', (.86, .83, .76), rough=.8, sheen=.3, tex=TX['nap'], scale=4, amt=.15)
        box((L - .02, W - .04, .2), (0, 0, top - .1), tick, bevel=.045)
        pil = cloth((.9, .88, .82), 'pillow', sheen=.3)
        for yy in ((-.3, .3) if W > 1.1 else (0,)):
            sph(.3, (L / 2 - .3, yy, top + .08), pil, scale=(.75, 1.0 if W > 1.1 else 1.4, .3))
        # the quilt
        drape(L - .45, W + .02, .025, .3, (-.22, 0, top + .015), quilt_mat(kind), seed=len(kind), both=True)
        # turned-down sheet at the top edge
        box((.12, W + .04, .03), (L / 2 - .62, 0, top + .035), mat('sheet', (.93, .91, .86), rough=.8), bevel=.012)
        floor_shadow()
        # seen from the foot, head against the wall: a new canvas (19 Dec); society.js places it at 196..640 on the front face
        shoot(s, S + 'bed-' + kind + '.png', elev=16, yaw=-90, target=((888, 960), (0, 0, 888, 960)))
    return fn

def nightstand():
    s = reset(); w = woodm((.13, .065, .035)); br = brass()
    box((.46, .4, .04), (0, 0, .69), w, bevel=.008)                    # top
    box((.42, .36, .62), (0, 0, .36), w, bevel=.006)                    # carcass
    box((.36, .01, .13), (0, -.183, .58), woodm((.16, .08, .04), 'w2'), bevel=.006)  # drawer front
    box((.36, .01, .36), (0, -.183, .29), woodm((.16, .08, .04), 'w3'), bevel=.006)  # door
    for z0, hh in ((.58, .1), (.29, .32)):                              # inset panel mouldings
        box((hh and .3, .008, hh), (0, -.19, z0), woodm((.11, .055, .03), 'w4'), bevel=.004)
    knob((0, -.19, .58), br, r=.014); knob((.13, -.19, .3), br, r=.013)
    for x in (-.19, .19):
        for y in (-.16, .16): box((.04, .04, .06), (x, y, .03), w, bevel=.006)
    floor_shadow(); shoot(s, S + 'nightstand.png', elev=6)

def desk():
    s = reset(); w = woodm((.14, .07, .035)); br = brass()
    box((1.1, .58, .035), (0, 0, .76), w, bevel=.008)
    box((1.0, .5, .12), (0, 0, .68), w, bevel=.004)                      # apron
    box((.34, .01, .08), (0, -.252, .68), woodm((.17, .085, .045), 'dr'), bevel=.004)
    knob((0, -.26, .68), br, r=.012)
    for x in (-.48, .48):
        for y in (-.22, .22): turned_leg(x, y, 0, .62, w, r=.028)
    # leather writing surface, a ledger, an inkwell with a quill
    box((.6, .34, .004), (0, .02, .78), mat('leather', (.06, .16, .08), rough=.6, tex=TX['nap'], scale=5, amt=.2))
    box((.26, .19, .03), (-.16, .02, .797), mat('ledger', (.12, .2, .12), rough=.6), bevel=.004, rot=(0, 0, .08))
    box((.25, .18, .028), (-.16, .02, .796), mat('pages', (.88, .84, .74), rough=.9), bevel=.002, rot=(0, 0, .08))
    lathe([(.0, 0), (.035, 0), (.04, .02), (.032, .05), (.015, .055), (.017, .07), (.0, .07)], (.34, .04, .778), ironm((.02, .02, .02), .2))
    q = cyl(.002, .2, (.355, .04, .9), mat('quill', (.94, .92, .88), rough=.6), rot=(0, math.radians(28), 0))
    floor_shadow(); shoot(s, S + 'desk.png', elev=10)

def dresser():
    s = reset(); w = woodm((.13, .065, .032)); df = woodm((.16, .08, .04), 'df'); br = brass()
    box((.96, .5, .04), (0, 0, 1.06), w, bevel=.01)
    box((.9, .46, .92), (0, 0, .58), w, bevel=.006)
    box((.94, .48, .06), (0, 0, .09), w, bevel=.01)                     # plinth
    zs = [.94, .74, .5, .26]; hs = [.16, .2, .22, .22]
    for z, h in zip(zs, hs):
        box((.84, .012, h), (0, -.233, z), df, bevel=.008)
        for x in (-.24, .24): knob((x, -.24, z), br, r=.016)
    for x in (-.42, .42):
        for y in (-.2, .2): lathe([(.03, 0), (.04, .02), (.035, .05), (.045, .06)], (x, y, 0), w, segs=20)
    floor_shadow(); shoot(s, S + 'dresser.png', elev=14, yaw=-24, target=((520, 600), (0, 0, 520, 600)))   # turned, so its top and side show (19 Dec)

def trunk():
    s = reset(); can = mat('canvas', (.26, .13, .06), rough=.65, tex=TX['nap'], scale=4, amt=.3, bump=.1)
    slat = woodm((.32, .18, .08), 'slat'); br = brass(); W, D, Hh = 1.0, .55, .52
    box((W, D, Hh), (0, 0, Hh / 2), can, bevel=.02)
    # domed lid: a half cylinder along x, squashed
    bm = bmesh.new(); N = 24; rows = []
    for xx in (-W / 2, W / 2):
        rows.append([bm.verts.new((xx, D / 2 * math.cos(math.pi * k / N), Hh + .16 * math.sin(math.pi * k / N))) for k in range(N + 1)])
    for k in range(N): bm.faces.new((rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]))
    bm.faces.new(rows[0]); bm.faces.new(list(reversed(rows[1])))
    me = bpy.data.meshes.new('lid'); bm.to_mesh(me); lid = bpy.data.objects.new('lid', me); bpy.context.collection.objects.link(lid)
    lid.data.materials.append(can)
    for p_ in lid.data.polygons: p_.use_smooth = True
    for x in (-.32, .32):   # slats over the lid
        bm = bmesh.new(); rr = []
        for xx in (x - .03, x + .03):
            rr.append([bm.verts.new((xx, (D / 2 + .012) * math.cos(math.pi * k / N), Hh + (.16 + .012) * math.sin(math.pi * k / N))) for k in range(N + 1)])
        for k in range(N): bm.faces.new((rr[0][k], rr[0][k + 1], rr[1][k + 1], rr[1][k]))
        me = bpy.data.meshes.new('ls'); bm.to_mesh(me); o = bpy.data.objects.new('ls', me); bpy.context.collection.objects.link(o)
        o.data.materials.append(slat); o.modifiers.new('s', 'SOLIDIFY').thickness = .012
    for x in (-.32, .32):      # wooden slats round the body and lid
        box((.06, D + .02, Hh), (x, 0, Hh / 2), slat, bevel=.008)
    for z in (.06, Hh - .05):
        box((W + .02, D + .02, .05), (0, 0, z), slat, bevel=.008)
    for x in (-W / 2, W / 2):  # brass corners
        for y in (-D / 2, D / 2):
            for z in (.03, Hh - .02): box((.06, .06, .06), (x, y, z), br, bevel=.01)
    box((.12, .02, .09), (0, -D / 2 - .01, Hh - .04), br, bevel=.01)     # lock
    lbl = R.label_png('CLOTHES', bg=(230, 222, 200), fg=(50, 40, 30), w=300, h=110)
    plane_l = P.plane(.22, .08, (-.08, -D / 2 - .012, Hh * .5), (math.pi / 2, 0, 0), imgmat('lbl', lbl, rough=.8))
    for x in (-W / 2 - .02, W / 2 + .02):    # leather handles
        box((.02, .16, .03), (x, 0, Hh * .62), mat('lh', (.1, .05, .02), rough=.5), bevel=.008)
    floor_shadow(); shoot(s, S + 'g-trunk.png', elev=10)

def shelf_board(L, loc, w, br=None, d=.2, brackets=True):
    x, y, z = loc
    box((L, d, .03), (x, y, z), w, bevel=.006)
    if brackets:
        for bx in (x - L / 2 + .12, x + L / 2 - .12):
            bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((0, 0, 0), (0, d * .9, 0), (0, d * .9, -.16))]
            bm.faces.new(vs); me = bpy.data.meshes.new('br'); bm.to_mesh(me)
            o = bpy.data.objects.new('br', me); bpy.context.collection.objects.link(o); o.location = (bx, y - d / 2, z - .015)
            o.data.materials.append(w); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .025; so.offset = 0

def gshelf(name, L, rows, skulls, seed):
    def fn():
        s = reset(); w = woodm((.2, .1, .045), 'shelfw')
        for k, z in enumerate(rows):
            shelf_board(L, (0, 0, z), w)
            R.books_mesh(-L / 2 + .04, L / 2 - .04 - .14 * len([q for q in skulls if q[0] == k]), .09, z + .015, .17, .14, .24, seed + k)
            for (r, x) in skulls:
                if r == k: skull((x, -.01, z + .015 + .11 * .7), s=.7, rot=(0, 0, math.radians(15 if x > 0 else -15)))
        shoot(s, S + name + '.png', elev=4, drop=(3, 10, 8, .45))
    return fn

def coatstand():
    s = reset(); w = woodm((.12, .06, .03), 'cs'); br = brass()
    lathe([(.03, 0), (.025, .1), (.02, 1.6), (.026, 1.62), (.03, 1.7), (.0, 1.76)], (0, 0, 0), w, segs=20)
    sph(.035, (0, 0, 1.79), w)
    for k in range(4):     # splayed feet
        a = k * math.pi / 2 + math.pi / 4
        f = cyl(.016, .42, (math.cos(a) * .17, math.sin(a) * .17, .07), w, rot=(0, math.radians(72), a), verts=12)
    for k in range(4):     # hooks
        a = k * math.pi / 2
        cyl(.008, .16, (math.cos(a) * .07, math.sin(a) * .07, 1.62), br, rot=(0, math.radians(60), a), verts=10)
    # the plum dressing gown and the green scarf, cloth-simulated off the hooks; a bowler on top
    objs = R.hung_coat((-.1, -.06, 1.6), (.15, .02, .07), length=1.05, flare=.2, lining=(.2, .03, .08), sleeves=True, facing=.5, frames=60)
    sfm = cloth((.06, .18, .12), 'scarf', sheen=.4)
    for sx, ln in ((.06, .62), (.13, .5)):
        bm = bmesh.new(); rows = []
        for k in range(21):
            t = k / 20; z = 1.64 - t * ln; x = sx + .015 * math.sin(t * 7)
            rows.append((bm.verts.new((x - .045, -.03 - .01 * math.sin(t * 5), z)), bm.verts.new((x + .045, -.03 - .01 * math.sin(t * 5 + 1), z))))
        for k in range(20): bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
        me = bpy.data.meshes.new('sc'); bm.to_mesh(me); o = bpy.data.objects.new('scarf', me); bpy.context.collection.objects.link(o)
        o.data.materials.append(sfm); o.modifiers.new('s', 'SOLIDIFY').thickness = .012; smooth_mod(o, 1)
        for f in range(7): cyl(.002, .05, (sx - .03 + f * .01, -.03, 1.64 - ln - .025), sfm, verts=6)
    R.settle_cloth(60)
    bk = mat('felt', (.03, .025, .03), rough=.7, sheen=.4)
    lathe([(.16, 0), (.17, .01), (.12, .02), (.105, .04), (.11, .12), (.08, .15), (.0, .16)], (.06, -.02, 1.7), bk, segs=40, rot=(math.radians(8), math.radians(-14), 0))
    # slippers
    sl = mat('slip', (.32, .04, .08), rough=.6, sheen=.6); fur = cloth((.92, .88, .85), 'fur')
    for x in (-.12, .14):
        sph(.1, (x, -.24, .03), sl, scale=(.48, 1.05, .32)); sph(.07, (x, -.27, .06), fur, scale=(.6, .7, .3))
    floor_shadow(); shoot(s, S + 'g-coatstand.png', elev=6)

def gramophone():
    s = reset(); w = woodm((.32, .2, .1), 'crate'); wd = woodm((.13, .065, .03), 'gbox')
    box((.78, .46, .44), (0, 0, .22), w, bevel=.005)
    t = R.label_png('RECORDS', bg=(150, 112, 70), fg=(60, 40, 25), w=260, h=70)
    P.plane(.2, .05, (-.2, -.232, .26), (math.pi / 2, 0, 0), imgmat('rec', t, rough=.9))
    rng = random.Random(4); cols = [(.55, .25, .4), (.3, .45, .3), (.1, .1, .1), (.15, .2, .4), (.6, .5, .15), (.5, .1, .1)]
    x = -.36
    while x < .34:       # record sleeves standing in the crate
        th = rng.uniform(.012, .025); hgt = rng.uniform(.18, .24)
        box((th, .4, hgt), (x, 0, .42 + hgt / 2 - .08), mat('sl%d' % int(x * 100), rng.choice(cols), rough=.6), bevel=.002, rot=(0, rng.uniform(-.06, .06), 0)); x += th + .004
    box((.5, .4, .16), (0, .02, .62), wd, bevel=.01)               # the machine on a board across the crate
    box((.56, .44, .02), (0, .02, .53), wd, bevel=.005)
    cyl(.17, .012, (0, .0, .71), mat('platter', (.05, .05, .05), rough=.3), verts=48)
    cyl(.15, .006, (0, .0, .72), mat('vinyl', (.02, .02, .02), rough=.18), verts=48)
    cyl(.04, .008, (0, .0, .724), mat('lab', (.6, .08, .1), rough=.6), verts=32)
    br = brass()
    cyl(.012, .28, (.16, .14, .84), br, rot=(math.radians(-15), math.radians(10), 0), verts=12)       # tone arm up to the horn
    # the horn: a flared lathe, green outside, dark inside, brass rim, tilted up and toward us
    hp = [(.02, 0), (.03, .12), (.06, .25), (.11, .35), (.19, .42), (.27, .45)]
    gm = mat('horn', (.04, .2, .1), rough=.35, coat=.4)
    h = lathe(hp, (.16, .16, .96), gm, segs=48, rot=(math.radians(-115), 0, math.radians(-25)))
    so = h.modifiers.new('s', 'SOLIDIFY'); so.thickness = .006
    bpy.ops.mesh.primitive_torus_add(major_radius=.27, minor_radius=.008)
    t = bpy.context.active_object; t.data.materials.append(br); t.parent = h; t.location = (0, 0, .45)
    floor_shadow(); shoot(s, S + 'gramophone.png', elev=8)

def ivyplant():
    s = reset(); pot = mat('terracotta', (.52, .2, .1), rough=.8, tex=TX['plaster'], scale=5, amt=.25)
    lathe([(.0, 0), (.09, 0), (.12, .16), (.13, .17), (.135, .2), (.12, .205), (.0, .19)], (0, 0, 0), pot, segs=40)
    cyl(.115, .01, (0, 0, .195), mat('soil', (.06, .04, .03), rough=1), verts=32)
    lm = leafmat((.06, .2, .06)); stm = mat('stem', (.15, .2, .08), rough=.7)
    for k in range(12):        # the bush: stems going up and out
        a = k * 2 * math.pi / 12
        vine((math.cos(a) * .04, math.sin(a) * .04, .21), 7 + k % 3 * 2, k * 7, lm, stm, leaf_size=.055,
             gravity=-.9, drift=(math.cos(a) * .4, math.sin(a) * .3), step=.03, spread=.3)
    for k, a in enumerate((-2.6, -.4, .6)):   # trailers over the rim
        vine((math.cos(a) * .12, math.sin(a) * .12 - .03, .2), 12 + k * 3, 90 + k, lm, stm, leaf_size=.045,
             gravity=.9, drift=(math.cos(a) * .8, -.2), step=.03, spread=.2)
    floor_shadow(); shoot(s, S + 'ivyplant.png', elev=12)

def kettle():
    s = reset(); cu = mat('copper', (.75, .35, .18), rough=.25, metal=1., tex=TX['scratch'], scale=3, amt=.12)
    lathe([(.0, 0), (.13, 0), (.15, .03), (.15, .08), (.12, .15), (.06, .19), (.05, .2), (.0, .2)], (0, 0, 0), cu, segs=48)
    lathe([(.0, 0), (.025, 0), (.02, .02), (.008, .04), (.0, .045)], (0, 0, .2), mat('knob', (.03, .03, .03), rough=.4), segs=20)
    sp = lathe([(.03, 0), (.02, .1), (.013, .17)], (.12, 0, .07), cu, segs=20, rot=(0, math.radians(55), 0))
    cu2 = bpy.data.curves.new('h', 'CURVE'); cu2.dimensions = '3D'; spl = cu2.splines.new('BEZIER'); spl.bezier_points.add(2)
    for k, (x, z) in enumerate(((-.09, .17), (0, .32), (.09, .17))):
        bp = spl.bezier_points[k]; bp.co = (x, 0, z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu2.bevel_depth = .009; o = bpy.data.objects.new('h', cu2); bpy.context.collection.objects.link(o); o.data.materials.append(mat('bk', (.02, .02, .02), rough=.4))
    floor_shadow(); shoot(s, S + 'kettle.png', elev=14, yaw=-10, target=((280, 240), (0, 0, 280, 240)))

def lamp_candle():
    s = reset(); br = brass()
    lathe([(.0, 0), (.09, 0), (.095, .008), (.08, .015), (.02, .02), (.018, .05), (.03, .055), (.03, .065), (.0, .065)], (0, 0, 0), br, segs=40)
    bpy.ops.mesh.primitive_torus_add(major_radius=.03, minor_radius=.006, location=(.1, 0, .03), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(br)
    wax = mat('wax', (.92, .88, .78), rough=.5); wax.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .4
    cyl(.016, .17, (0, 0, .15), wax, verts=24)
    sph(.012, (0, 0, .26), flame(), scale=(.6, .6, 1.6)); lamp_glow((0, -.02, .27), .6)
    floor_shadow(); shoot(s, S + 'lamp-candle.png', elev=10)

def lamp_oil():
    s = reset(); br = brass(); red = glass((.7, .06, .08), rough=.08)
    lathe([(.0, 0), (.06, 0), (.065, .01), (.03, .03), (.025, .07), (.035, .08), (.0, .08)], (0, 0, 0), br, segs=40)
    lathe([(.0, 0), (.04, 0), (.08, .03), (.085, .06), (.06, .1), (.025, .11), (.0, .11)], (0, 0, .08), red, segs=48)
    lathe([(.025, 0), (.03, .015), (.02, .025)], (0, 0, .19), br, segs=24)
    ch = lathe([(.022, 0), (.03, .03), (.032, .05), (.02, .09), (.018, .14)], (0, 0, .21), glass(), segs=32)
    ch.modifiers.new('s', 'SOLIDIFY').thickness = .002
    sph(.008, (0, 0, .25), flame(), scale=(.7, .7, 1.8)); lamp_glow((0, 0, .25), .5)
    floor_shadow(); shoot(s, S + 'lamp-oil.png', elev=8)

def lamp_dragonfly():
    s = reset(); bz = mat('bronze', (.32, .22, .1), rough=.4, metal=1.)
    lathe([(.0, 0), (.1, 0), (.1, .012), (.04, .03), (.015, .06), (.012, .4), (.02, .42), (.0, .43)], (0, 0, 0), bz, segs=40)
    # the shade: a mosaic of leaded glass, dragonflies picked out in amber over green, lit from inside
    px = 1024; img = np.zeros((px, px, 3), np.uint8); rng = np.random.default_rng(3)
    for y in range(0, px, 20):
        for x in range(0, px, 20):
            g = rng.integers(0, 40); img[y:y + 20, x:x + 20] = (40 + g // 2, 110 + g, 40)
    for k in range(6):
        cx = int(px * (k + .5) / 6); cy = int(px * .55)
        for dx in range(-90, 91, 20):
            for dy in (-20, 0):
                if abs(dx) > 10: img[cy + dy:cy + dy + 18, cx + dx:cx + dx + 18] = (30, 150 + rng.integers(0, 60), 220)
        img[cy - 60:cy + 60, cx - 8:cx + 8] = (20, 60, 120)
    for k in range(0, px, 20): img[k:k + 2, :] = 25; img[:, k:k + 2] = 25
    m = imgmatc('tiffany', img, rough=.3, emit=1.2)
    sh = lathe([(.24, 0), (.22, .06), (.17, .13), (.09, .18), (.02, .2)], (0, 0, .3), m, segs=64)
    bpy.context.view_layer.objects.active = sh; sh.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cylinder_project(); bpy.ops.object.mode_set(mode='OBJECT')
    sh.modifiers.new('s', 'SOLIDIFY').thickness = .004
    lamp_glow((0, 0, .36), 3.)
    floor_shadow(); shoot(s, S + 'lamp-dragonfly.png', elev=12)

def sconce():
    s = reset(); br = brass()
    box((.05, .02, .16), (0, .0, 0), br, bevel=.008)
    cu = bpy.data.curves.new('arm', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
    sp.bezier_points[0].co = (0, -.01, -.02); sp.bezier_points[1].co = (.0, -.16, .05)
    for bp in sp.bezier_points: bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = .01; o = bpy.data.objects.new('arm', cu); bpy.context.collection.objects.link(o); o.data.materials.append(br)
    lathe([(.0, 0), (.03, 0), (.04, .015), (.0, .02)], (0, -.16, .04), br, segs=24)
    sh = lathe([(.04, 0), (.06, .02), (.07, .12), (.055, .13)], (0, -.16, .06), glass((.98, .92, .8), rough=.35), segs=6)
    sh.modifiers.new('s', 'SOLIDIFY').thickness = .003
    sph(.01, (0, -.16, .1), flame(), scale=(.7, .7, 1.7)); lamp_glow((0, -.16, .11), .6)
    shoot(s, S + 'sconce.png', elev=4, yaw=-25, anchor='center', drop=(5, 8, 8, .4))

def smalldoor():
    s = reset(); g = mat('greendoor', (.06, .18, .1), rough=.5, coat=.2, tex=TX['woodv'], scale=2, amt=.25)
    fr = woodm((.08, .04, .02), 'df'); br = brass(); iron = ironm()
    W, Hh = .6, 1.1
    bm = bmesh.new(); prof = []
    for k in range(17):
        a = math.pi * k / 16; prof.append((W / 2 * math.cos(a), Hh - W / 2 + W / 2 * math.sin(a)))
    pts = [(W / 2, 0)] + prof + [(-W / 2, 0)]
    vs = [bm.verts.new((x, 0, z)) for (x, z) in pts]; bm.faces.new(vs)
    me = bpy.data.meshes.new('d'); bm.to_mesh(me); d = bpy.data.objects.new('door', me); bpy.context.collection.objects.link(d)
    d.data.materials.append(g); so = d.modifiers.new('s', 'SOLIDIFY'); so.thickness = .05; bv = d.modifiers.new('b', 'BEVEL'); bv.width = .008
    uvbox(d)
    # a frame round it, planks grooves, iron strap hinges, a brass knob and keyhole
    fm = bpy.data.objects.new('frame', me.copy()); bpy.context.collection.objects.link(fm); fm.scale = (1.12, 1, 1.06); fm.location.y = .03
    fm.data.materials.clear(); fm.data.materials.append(fr); fm.modifiers.new('s', 'SOLIDIFY').thickness = .04
    for x in (-.15, 0, .15): box((.006, .01, Hh - .1), (x, -.052, (Hh - .1) / 2), mat('groove', (.02, .06, .03), rough=.8))
    for z in (.2, Hh - .4): box((.32, .012, .04), (-.13, -.058, z), iron, bevel=.004)
    knob((.21, -.06, .5), br, r=.022); box((.012, .005, .03), (.21, -.055, .44), mat('kh', (.01, .01, .01)))
    wall_shadow(.06); shoot(s, S + 'smalldoor.png', elev=0, anchor='bottom')

def stove(state):
    def fn():
        s = reset(); iron = ironm((.03, .03, .03), .5); nick = mat('nickel', (.75, .75, .72), rough=.2, metal=1.)
        # a parlour stove: round iron belly with a mica window, nickel rails, a top and a collar for the pipe, on four legs
        lathe([(.0, .2), (.18, .2), (.22, .25), (.24, .36), (.24, .52), (.22, .64), (.18, .68), (.0, .68)], (0, 0, 0), iron, segs=48)
        box((.56, .44, .04), (0, 0, .7), iron, bevel=.008); box((.58, .46, .015), (0, 0, .725), nick, bevel=.004)
        cyl(.07, .14, (0, .03, .8), iron, verts=32); cyl(.075, .02, (0, .03, .76), nick, verts=32); cyl(.075, .02, (0, .03, .86), nick, verts=32)
        box((.5, .4, .06), (0, 0, .17), iron, bevel=.006)
        for x in (-.2, .2):
            for y in (-.15, .15): lathe([(.03, 0), (.02, .06), (.03, .13), (.04, .15)], (x, y, 0), iron, segs=16)
        bpy.ops.mesh.primitive_torus_add(major_radius=.245, minor_radius=.008, location=(0, 0, .44)); bpy.context.active_object.data.materials.append(nick)
        box((.18, .02, .13), (0, -.235, .44), nick, bevel=.006)
        win = mat('mica', (.15, .08, .04), rough=.2, emit=((1, .45, .12), 6. if state == 'lit' else 0.))
        box((.14, .02, .09), (0, -.24, .44), win, bevel=.004)
        for x in (-.03, .03): box((.006, .025, .09), (x, -.245, .44), iron)
        for k in range(5): box((.02, .02, .02), (-.08 + k * .04, -.215, .23), nick if state != 'lit' else glow((1, .4, .1), 4.))
        if state == 'lit':
            lamp_glow((0, -.32, .44), 4., (1, .5, .2), .05)
        if state == 'sheet':
            import sdf3d as D
            for o in list(bpy.context.scene.objects):
                if o.type in ('MESH', 'CURVE'): o.hide_render = True; o.hide_viewport = True
            def sheet(P):
                x, y, z = P[..., 0], P[..., 1], P[..., 2]
                ang = np.arctan2(y, x)
                hang = np.clip((.74 - z) / .74, 0, 1)                         # 0 at the top, 1 at the floor
                folds = (.012 + .03 * hang) * np.sin(ang * 9 + 2 * np.sin(z * 7)) + .01 * np.sin(ang * 23 + z * 11) * hang
                flare = .03 * hang ** 1.5
                rr = .06; q = np.stack([np.abs(x) - (.29 + flare) + rr, np.abs(y) - (.23 + flare) + rr, np.abs(z - .37) - .37 + rr], -1)
                d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - rr - folds
                d = D.U(d, D.cap(P, (0, .03, .7), (0, .03, .9), .085, .03), .06)        # over the pipe collar: a peak
                d = np.maximum(d, -z)
                return d
            v, f = D.mesh(sheet, (-.42, -.36, -.01), (.42, .36, .98), .006); o = D.to_blender(v, f, 'sheet')
            o.data.materials.append(cloth((.8, .77, .68), 'dust', sheen=.3))
        floor_shadow()
        shoot(s, S + {'lit': 'stove-lit.png', 'cold': 'stove.png', 'sheet': 'stove-sheet.png'}[state], elev=6)
    return fn

def stovepipe():
    s = reset(); iron = ironm((.03, .03, .03), .5)
    cyl(.07, 3.0, (0, 0, 1.5), iron, verts=32)
    for z in (.5, 1.4, 2.3): cyl(.076, .03, (0, 0, z), iron, verts=32)
    cyl(.012, .14, (0, -.07, 1.6), iron, rot=(math.pi / 2, 0, 0), verts=12)    # damper handle
    shoot(s, S + 'stovepipe.png', elev=0, anchor='center')

def pantry(open_):
    def fn():
        s = reset(); w = woodm((.12, .06, .03), 'pw'); br = brass(); W, D, Hh = 1.0, .4, 1.6
        box((W, D, .04), (0, 0, Hh), w, bevel=.01)
        for x in (-W / 2 + .02, W / 2 - .02): box((.04, D - .02, Hh - .1), (x, 0, Hh / 2 + .02), w, bevel=.004)
        box((W - .04, .02, Hh - .1), (0, D / 2 - .02, Hh / 2 + .02), w)
        box((W, D, .08), (0, 0, .04), w, bevel=.01)
        back = mat('back', (.32, .2, .1), rough=.7, tex=TX['woodv'], scale=2, amt=.3)
        box((W - .1, .01, Hh - .2), (0, D / 2 - .035, Hh / 2 + .02), back)
        lamp_glow((0, -.1, Hh - .15), 1.5, (1, .85, .65), .2)
        rng = random.Random(7)
        for z in (.18, .62, 1.06):   # shelves with jars, tins and plates
            box((W - .1, D - .08, .02), (0, .0, z), w)
            x = -.4
            while x < .38:
                k = rng.random(); col = rng.choice([(.55, .1, .1), (.15, .25, .45), (.2, .35, .2), (.6, .45, .15), (.4, .2, .4)])
                if k < .4:
                    j = lathe([(.0, 0), (.05, 0), (.055, .02), (.05, .13), (.035, .15), (.0, .15)], (x, .0, z + .01), glass((.85, .9, .85)), segs=24)
                    cyl(.046, .1, (x, .0, z + .065), mat('jam%d' % int(x * 99 + z * 9), col, rough=.4), verts=24)
                    cyl(.04, .02, (x, 0, z + .17), mat('lid', (.8, .1, .1), rough=.4) if rng.random() < .5 else br, verts=20); x += .13
                elif k < .7:
                    cyl(.05, .14, (x, 0, z + .08), mat('tin%d' % int(x * 99 + z * 9), col, rough=.35, metal=.4), verts=24); x += .12
                else:
                    box((.14, .1, .2), (x + .02, 0, z + .11), mat('box%d' % int(x * 99 + z * 9), (.85, .8, .7), rough=.8), bevel=.004); x += .18
        for k in range(5): cyl(.11, .012, (.22, .0, Hh + .03 + k * .013), mat('plate', (.93, .92, .88), rough=.3), verts=32)
        cyl(.06, .15, (-.25, 0, Hh + .095), mat('tintop', (.5, .08, .08), rough=.35, metal=.4), verts=24)
        gl = glass((.9, .92, .9), rough=.06)
        for side in (-1, 1):   # two glazed doors on hinges at the sides
            hx = side * (W / 2 - .03); ang = side * math.radians(-120 if open_ else 0)
            e = bpy.data.objects.new('hinge', None); bpy.context.collection.objects.link(e); e.location = (hx, -D / 2, 0)
            fr = []
            for (sx, sz, lx, lz) in ((.04, Hh - .12, -side * .02, Hh / 2 + .02), (.04, Hh - .12, -side * (W / 2 - .05), Hh / 2 + .02),
                                     (W / 2 - .06, .05, -side * (W / 4 - .01), .1), (W / 2 - .06, .05, -side * (W / 4 - .01), Hh - .05),
                                     (W / 2 - .06, .12, -side * (W / 4 - .01), .45)):
                b = box((sx, .025, sz), (hx + lx, -D / 2, lz), w, bevel=.005); b.parent = e; b.matrix_parent_inverse = e.matrix_world.inverted()
            pane = box((W / 2 - .1, .005, Hh - .6), (hx - side * (W / 4 - .01), -D / 2, (Hh + .5) / 2), gl, bevel=0)
            pane.parent = e; pane.matrix_parent_inverse = e.matrix_world.inverted()
            kb = knob((hx - side * (W / 2 - .07), -D / 2 - .02, .8), br, r=.012); kb.parent = e; kb.matrix_parent_inverse = e.matrix_world.inverted()
            e.rotation_euler = (0, 0, ang)
        floor_shadow(); shoot(s, S + ('pantry-open.png' if open_ else 'pantry.png'), elev=6)
    return fn

def maxdesk():
    s = reset()
    paper = mat('paper', (.9, .86, .74), rough=.85, tex=TX['plaster'], scale=6, amt=.12)
    # a rolled letter tied with green ribbon, labelled for Atticus
    sc = cyl(.03, .34, (-.32, 0, .03), paper, rot=(0, math.pi / 2, 0), verts=32)
    flat = box((.3, .16, .004), (-.37, -.05, .002), paper, bevel=.001, rot=(0, 0, .05))
    lbl = R.label_png('ATTICUS', bg=(236, 230, 210), fg=(40, 40, 40), w=300, h=80)
    P.plane(.11, .03, (-.4, -.035, .062), (math.radians(60), 0, 0), imgmat('atl', lbl, rough=.9))
    gr = mat('ribbon', (.05, .35, .2), rough=.5, sheen=.4)
    bpy.ops.mesh.primitive_torus_add(major_radius=.032, minor_radius=.004, location=(-.27, 0, .03), rotation=(0, math.pi / 2, 0)); bpy.context.active_object.data.materials.append(gr)
    for a in (-1, 1): box((.012, .006, .08), (-.27 + a * .01, -.03, .0), gr, rot=(math.radians(20), 0, a * .3))
    # two glass ink bottles on a green leather stand, quills in them
    st = mat('stand', (.04, .12, .07), rough=.45, coat=.3)
    box((.28, .14, .05), (0, 0, .025), st, bevel=.006)
    for x, c in ((-.065, (.02, .02, .03)), (.065, (.02, .12, .06))):
        sph(.045, (x, 0, .09), glass(c, rough=.05), scale=(1, 1, .9)); sph(.04, (x, 0, .09), mat('ink%d' % int(x * 99), c, rough=.1), scale=(1, 1, .85))
    cyl(.002, .26, (-.04, -.01, .22), mat('qw', (.95, .94, .9), rough=.6), rot=(0, math.radians(-22), 0), verts=8)
    cyl(.002, .26, (.09, .0, .22), mat('qb', (.04, .04, .04), rough=.5), rot=(0, math.radians(-26), 0), verts=8)
    # a ribbon microphone on a stand
    blk = mat('mic', (.06, .06, .07), rough=.35, metal=.5); chrome = mat('chrome', (.8, .8, .82), rough=.12, metal=1.)
    cyl(.09, .02, (.36, 0, .01), blk, verts=40); cyl(.012, .26, (.36, 0, .14), blk, verts=16)
    m = sph(.06, (.36, 0, .33), chrome, scale=(.8, .6, 1.2))
    for k in range(9): bpy.ops.mesh.primitive_torus_add(major_radius=.049 * math.sin(math.pi * (k + .5) / 9) + .002, minor_radius=.0022, location=(.36, 0, .33 - .065 + k * .0145)); t = bpy.context.active_object; t.scale = (1, .75, 1); t.data.materials.append(blk)
    floor_shadow(); shoot(s, S + 'maxdesk.png', elev=14)

def ivywin():
    # the ivy that climbs round the guest-room window: vines from the lower left up the frame; the canvas is the whole wall face
    s = reset(); lm = leafmat((.06, .19, .06)); stm = mat('stem', (.16, .18, .08), rough=.7)
    path = [Vector((0, 0, 0)), Vector((.02, 0, 1.0)), Vector((.08, 0, 1.45)), Vector((.4, 0, 1.55)), Vector((.95, 0, 1.52))]
    for k in range(3): guided_vine(path, 130 + k * 10, k * 11, lm, stm, leaf_size=.055, jitter=.045)
    for k, x in enumerate((.25, .45, .62, .8, .92)):
        vine((x, 0, 1.52), 6 + (k * 5) % 9, 60 + k, lm, stm, leaf_size=.045, gravity=1.4, drift=(0, 0), step=.035, spread=.15)
    shoot(s, S + 'ivywin.png', elev=0, anchor='bottom', drop=(3, 6, 6, .35))

def candelabra():
    s = reset(); bk = mat('blackiron', (.025, .022, .024), rough=.35, metal=.6)
    wax = mat('wax', (.94, .92, .86), rough=.5); wax.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .4
    lathe([(.0, 0), (.12, 0), (.11, .015), (.04, .04), (.02, .1), (.03, .12), (.015, .14), (.014, .4), (.025, .42), (.0, .43)], (0, 0, 0), bk, segs=40)
    for side in (-1, 1):
        cu = bpy.data.curves.new('arm', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        for k, (x, z) in enumerate(((0, .36), (side * .14, .3), (side * .2, .44))):
            bp = sp.bezier_points[k]; bp.co = (x, 0, z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
        cu.bevel_depth = .009; o = bpy.data.objects.new('arm', cu); bpy.context.collection.objects.link(o); o.data.materials.append(bk)
    for x, z in ((-.2, .44), (0, .43), (.2, .44)):
        lathe([(.0, 0), (.035, 0), (.03, .02), (.02, .03), (.0, .03)], (x, 0, z), bk, segs=24)
        h = .2 if x else .26
        cyl(.016, h, (x, 0, z + .03 + h / 2), wax, verts=20)
        sph(.011, (x, 0, z + .05 + h), flame(), scale=(.6, .6, 1.7)); lamp_glow((x, -.03, z + .06 + h), .5)
    floor_shadow(); shoot(s, S + 'c-candelabra.png', elev=6)

def roses():
    s = reset(); tin = mat('tin', (.2, .24, .28), rough=.35, metal=.8, tex=TX['scratch'], scale=3, amt=.2)
    lathe([(.0, 0), (.07, 0), (.07, .25), (.075, .26), (.0, .26)], (0, 0, 0), tin, segs=40)
    stm = mat('stem', (.06, .14, .05), rough=.6); lm = leafmat((.05, .15, .05))
    red = mat('rose', (.5, .01, .04), rough=.5, sheen=.6); blk = mat('rose2', (.04, .01, .02), rough=.5, sheen=.6)
    rng = random.Random(9)
    for k in range(9):
        a = rng.uniform(-.6, .6); top = Vector((math.sin(a) * .25, rng.uniform(-.06, .06), .45 + rng.uniform(0, .2)))
        cu = bpy.data.curves.new('st', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(1)
        sp.points[0].co = (0, 0, .2, 1); sp.points[1].co = (top.x, top.y, top.z, 1); cu.bevel_depth = .004
        o = bpy.data.objects.new('st', cu); bpy.context.collection.objects.link(o); o.data.materials.append(stm)
        m = red if k % 3 == 0 else blk
        for j in range(7):   # a rose: rings of cupped petals
            r = .012 + j * .006
            for q in range(3 + j):
                ang = q * 2 * math.pi / (3 + j) + j
                p = sph(.022 + j * .003, (top.x + math.cos(ang) * r * .6, top.y + math.sin(ang) * r * .6, top.z - j * .003), m, scale=(.5, .9, .7))
                p.rotation_euler = (math.radians(50 + j * 6), 0, ang)
        o2 = bpy.data.objects.new('lf', leaf_mesh()); bpy.context.collection.objects.link(o2); o2.data.materials.append(lm)
        o2.location = top * .7; o2.scale = (.05, .05, .05); o2.rotation_euler = (rng.uniform(.5, 1.5), 0, rng.uniform(0, 6))
    floor_shadow(); shoot(s, S + 'c-roses.png', elev=6)

def studio():
    s = reset(); alu = mat('alu', (.24, .24, .26), rough=.3, metal=.8); blk = mat('blk', (.03, .03, .035), rough=.4)
    # a laptop showing a waveform, with ON AIR in red
    px = 512; scr = np.zeros((380, px, 3), np.uint8); scr[:] = (18, 22, 16)
    rng = np.random.default_rng(4)
    for x in range(40, px - 40, 9):
        h = int(abs(rng.normal(0, 70)) + 10); cv2.line(scr, (x, 200 - h), (x, 200 + h), (110, 230, 120), 3, cv2.LINE_AA)
    cv2.putText(scr, 'ON AIR', (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (40, 40, 230), 2, cv2.LINE_AA)
    box((.34, .24, .012), (0, 0, .006), alu, bevel=.004)
    lid = box((.34, .012, .23), (0, .115, .125), alu, bevel=.004, rot=(math.radians(-12), 0, 0))
    P.plane(.31, .2, (0, .1, .128), (math.radians(90 - 12), 0, 0), imgmatc('screen', scr, rough=.2, emit=1.6))
    box((.3, .1, .002), (0, -.03, .013), blk)
    # headphones hung over the lid's top
    red = mat('cup', (.45, .03, .08), rough=.4)
    bpy.ops.mesh.primitive_torus_add(major_radius=.09, minor_radius=.008, location=(.06, .1, .25), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(blk)
    for x in (-.03, .15): cyl(.045, .035, (x, .1, .2), red, rot=(0, math.pi / 2, 0), verts=32)
    # a studio mic on a stand with a pop filter
    cyl(.09, .015, (.32, .05, .008), blk, verts=40); cyl(.01, .34, (.32, .05, .18), alu, verts=16)
    mic = sph(.05, (.32, .05, .42), mat('grille', (.18, .18, .2), rough=.35, metal=.7), scale=(.9, .9, 1.7))
    for k in range(8):
        bpy.ops.mesh.primitive_torus_add(major_radius=.047 * math.sin(math.pi * (k + .5) / 8) + .003, minor_radius=.002, location=(.32, .05, .42 - .075 + k * .02))
        t = bpy.context.active_object; t.data.materials.append(blk)
    pf = cyl(.07, .003, (.26, -.03, .43), mat('pop', (.1, .1, .1), rough=.8, alpha=.55), rot=(math.radians(80), 0, math.radians(30)), verts=40)
    floor_shadow(); shoot(s, S + 'c-studio.png', elev=8)

def tv():
    s = reset(); w = woodm((.2, .1, .05), 'tvw'); br = brass()
    box((.62, .5, .56), (0, 0, .62), w, bevel=.03)
    px = 600; scr = np.zeros((450, px, 3), np.uint8); scr[:] = (40, 70, 40)
    cv2.putText(scr, 'Whimsical', (110, 200), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, 1.8, (150, 230, 160), 2, cv2.LINE_AA)
    cv2.putText(scr, 'Blasphemy', (100, 270), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, 1.8, (150, 230, 160), 2, cv2.LINE_AA)
    scr = cv2.GaussianBlur(scr, (5, 5), 0); scr[::4] = (scr[::4] * .7).astype(np.uint8)
    sc = P.plane(.38, .3, (-.06, -.255, .62), (math.pi / 2, 0, 0), imgmatc('tvscr', scr, rough=.1, emit=1.4))
    P.plane(.38, .3, (-.06, -.262, .62), (math.pi / 2, 0, 0), glass((.95, .97, .95), rough=.02))
    for (sx, sz, x, z) in ((.44, .03, -.06, .785), (.44, .03, -.06, .455), (.03, .36, -.265, .62), (.03, .36, .145, .62)):
        box((sx, .025, sz), (x, -.262, z), br, bevel=.008)
    for z in (.72, .6): knob((.22, -.26, z), br, r=.025)
    for k in range(6): box((.08, .01, .006), (.22, -.255, .44 + k * .016), mat('grl', (.05, .05, .05)))
    for x in (-.24, .24):
        for y in (-.18, .18):
            cyl(.012, .36, (x * 1.05, y * 1.05, .17), mat('leg', (.05, .04, .03), rough=.4), rot=(math.radians(-8 if y < 0 else 8), math.radians(8 if x > 0 else -8), 0), verts=12)
    for a in (-1, 1):     # rabbit ears
        cyl(.004, .4, (.06 + a * .08, .1, 1.07), br, rot=(0, math.radians(a * 28), 0), verts=8); sph(.008, (.06 + a * .175, .1, 1.245), br)
    cyl(.03, .02, (.06, .1, .9), mat('ab', (.05, .04, .03)), verts=16)
    floor_shadow(); shoot(s, S + 'c-tv.png', elev=6)

def dragon_fig(loc, col, s=1., seed=0, rot=0.):
    """a little painted figurine of a dragon, sitting up, wings raised, curled tail, on a round base"""
    before = set(bpy.context.scene.objects)
    m = mat('dr%d' % seed, col, rough=.35, coat=.4); base = mat('drb%d' % seed, tuple(c * .55 for c in col), rough=.35, coat=.3)
    eye = mat('eye', (1, .9, .4), emit=((1, .85, .3), 2.))
    cyl(.07, .02, (0, 0, .01), base, verts=40)
    body = sph(.05, (0, 0, .07), m, scale=(.85, 1.1, 1.0)); body.rotation_euler = (math.radians(-25), 0, 0)
    neck = cyl(.017, .08, (0, -.04, .13), m, rot=(math.radians(-35), 0, 0), verts=16)
    head = sph(.024, (0, -.07, .17), m, scale=(.8, 1.5, .8))
    sph(.013, (0, -.1, .165), m, scale=(.8, 1.2, .7))
    for sx in (-1, 1):
        sph(.005, (sx * .013, -.085, .178), eye)
        cyl(.004, .03, (sx * .012, -.055, .195), m, rot=(math.radians(-50), sx * .3, 0), verts=8, r2=.0)
        bm = bmesh.new(); pts = [(0, 0, 0), (sx * .09, .03, .1), (sx * .07, .02, .04), (sx * .11, .03, .05), (sx * .06, .01, .0)]
        vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs); me = bpy.data.meshes.new('w'); bm.to_mesh(me)
        w = bpy.data.objects.new('wing', me); bpy.context.collection.objects.link(w); w.location = (sx * .02, .01, .1); w.data.materials.append(m)
        w.modifiers.new('s', 'SOLIDIFY').thickness = .004
        for y in (-.02, .025): sph(.016, (sx * .03, y, .03), m, scale=(.7, 1.1, .6))
    pts = [(0, .05, .04), (.03, .1, .03), (.08, .1, .05), (.1, .06, .08), (.085, .04, .1)]
    cu = bpy.data.curves.new('tl', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = sp.bezier_points[k]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = 1 - k / len(pts) * .8
    cu.bevel_depth = .009; o = bpy.data.objects.new('tail', cu); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    return gather(before, loc, s, (0, 0, rot), 'dragon')

def dragons():
    s = reset(); w = woodm((.2, .1, .045), 'shelfw'); shelf_board(1.2, (0, 0, 0), w, d=.18)
    cols = [(.06, .25, .1), (.45, .06, .04), (.55, .4, .1), (.12, .16, .4), (.03, .03, .035)]
    for k, (x, c, sc_) in enumerate(zip((-.45, -.23, .02, .26, .46), cols, (1, .9, 1.35, 1., .85))):
        dragon_fig((x, 0, .015), c, s=sc_ * 1.1, seed=k, rot=math.radians(-35 + k * 15))
    shoot(s, S + 'dragons.png', elev=8, drop=(3, 10, 8, .4))

def egg(stage):
    def fn():
        s = reset()
        px = 1024; img = np.zeros((px, px, 3), np.uint8); r = 26
        for j in range(-1, px // (r // 2) + 2):
            for i in range(-1, px // r + 2):
                x = i * r + (r // 2 if j % 2 else 0); y = j * r // 2
                cv2.circle(img, (x, y), r // 2 + 2, (60, 120 + (i * 7 + j * 13) % 40, 30), -1, cv2.LINE_AA); cv2.circle(img, (x, y), r // 2 + 2, (20, 50, 10), 2, cv2.LINE_AA)
        if stage in (1, 2):
            rng = np.random.default_rng(stage)
            for c in range(stage * 2):
                x, y = int(px * rng.uniform(.3, .7)), int(px * rng.uniform(.3, .6))
                for k in range(6):
                    nx, ny = x + int(rng.uniform(-60, 60)), y + int(rng.uniform(20, 70)); cv2.line(img, (x, y), (nx, ny), (5, 10, 5), 7, cv2.LINE_AA); x, y = nx, ny
        m = imgmatc('eggs%d' % stage, img, rough=.25)
        m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .6
        nest = mat('nest', (.18, .1, .05), rough=.9, tex=TX['wood'], scale=6, amt=.4, bump=.3)
        sph(.09, (0, 0, .0), nest, scale=(1.05, 1.05, .32))
        if stage < 3:
            e = sph(.1, (0, 0, .12), m, scale=(.78, .78, 1.08))
            bpy.context.view_layer.objects.active = e; e.select_set(True)
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.sphere_project(); bpy.ops.object.mode_set(mode='OBJECT')
            bm = bmesh.new(); bm.from_mesh(e.data)
            for v in bm.verts:
                if v.co.z > 0: v.co.z *= 1.15
            bm.to_mesh(e.data)
            if stage == 2: dragon_fig((0, -.02, .2), (.1, .45, .2), s=.0001)
        else:
            sh = sph(.1, (0, 0, .07), m, scale=(.8, .8, .6))
            bm = bmesh.new(); bm.from_mesh(sh.data)
            for v in [v for v in bm.verts if v.co.z > .02]: bm.verts.remove(v)
            bm.to_mesh(sh.data); sh.modifiers.new('s', 'SOLIDIFY').thickness = .006
            dragon_fig((0, 0, .06), (.2, .55, .28), s=1.25, seed=9, rot=math.radians(-20))
        floor_shadow(); shoot(s, S + 'egg-%d.png' % stage, elev=10)
    return fn

def drawer():
    # the open drawer seen from above: a dovetailed wooden box lined with green baize, its brass pull at the bottom edge
    s = reset(); w = woodm((.18, .09, .045), 'dw'); baize = cloth((.05, .14, .09), 'baize', sheen=.5); br = brass()
    W, D = 1.0, .6
    box((W - .04, D - .04, .01), (0, 0, 0), baize)
    for (sx, sy, x, y) in ((.02, D, -W / 2 + .01, 0), (.02, D, W / 2 - .01, 0), (W, .02, 0, D / 2 - .01)):
        box((sx, sy, .1), (x, y, .05), w, bevel=.004)
    box((W + .02, .03, .14), (0, -D / 2 - .01, .05), woodm((.12, .06, .03), 'df'), bevel=.006)
    cyl(.012, .22, (0, -D / 2 - .04, .06), br, rot=(0, math.pi / 2, 0), verts=16)
    for x in (-.12, .12): sph(.018, (x, -D / 2 - .03, .06), br)
    shoot(s, S + 'drawer.png', elev=88, anchor='center')

#@@MORE@@
T = {}
for k in ('crazy', 'ivy', 'roses', 'scales', 'star', 'velvet'): T['bed-' + k] = bed(k)
T.update(nightstand=nightstand, desk=desk, dresser=dresser, trunk=trunk, coatstand=coatstand, gramophone=gramophone, ivyplant=ivyplant,
         kettle=kettle, sconce=sconce, smalldoor=smalldoor, stovepipe=stovepipe)
T['lamp-candle'] = lamp_candle; T['lamp-oil'] = lamp_oil; T['lamp-dragonfly'] = lamp_dragonfly
T['stove'] = stove('cold'); T['stove-lit'] = stove('lit'); T['stove-sheet'] = stove('sheet')
T.update(maxdesk=maxdesk, ivywin=ivywin, dragons=dragons, drawer=drawer)
T['c-candelabra'] = candelabra; T['c-roses'] = roses; T['c-studio'] = studio; T['c-tv'] = tv
for k in range(4): T['egg-%d' % k] = egg(k)
T['pantry'] = pantry(False); T['pantry-open'] = pantry(True)
T['g-shelf-bed'] = gshelf('g-shelf-bed', 2.2, (.0, .42), [(0, .8), (1, -.95)], 11)
T['g-shelf-desk'] = gshelf('g-shelf-desk', 1.3, (.0,), [(0, .45)], 21)
T['g-shelf-dresser'] = gshelf('g-shelf-dresser', 1.25, (.0,), [(0, .3), (0, .42)], 31)

def note(name, paper_col, wax_col, label, ink):
    """a pillow note: an envelope, sealed with wax, the guest's name across it"""
    def fn():
        s = reset(); paper = mat('env' + name, paper_col, rough=.8, tex=TX['plaster'], scale=6, amt=.1)
        box((.2, .13, .003), (0, 0, .0015), paper, bevel=.001)
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((-.1, .065, .0032), (.1, .065, .0032), (0, -.0, .0036))]; bm.faces.new(vs)
        me = bpy.data.meshes.new('flap'); bm.to_mesh(me); f = bpy.data.objects.new('flap', me); bpy.context.collection.objects.link(f); f.data.materials.append(paper)
        wax = mat('wax' + name, wax_col, rough=.25, coat=.5)
        cyl(.02, .006, (0, .0, .006), wax, verts=32)
        for k in range(8): a = k * math.pi / 4; sph(.006, (math.cos(a) * .02, math.sin(a) * .02, .006), wax, scale=(1, 1, .5))
        text(label, (-.085, -.045, .0034), (0, 0, 0), .02, mat('ink' + name, ink, rough=.6), extrude=0., align='LEFT')
        floor_shadow(); shoot(s, S + 'note-' + name + '.png', elev=55, yaw=-10, anchor='center')
    return fn

T['note-cassidy'] = note('cassidy', (.03, .03, .035), (.4, .02, .04), 'Cassidy', (.8, .8, .8))
T['note-max'] = note('max', (.88, .84, .74), (.35, .02, .04), 'Max', (.08, .06, .05))
if __name__ == '__main__': run(T)
