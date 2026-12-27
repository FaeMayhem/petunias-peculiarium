"""Petunia's face from Marie's own photos: a fresh build (18 Dec 2026).

Marie asked to start again from scratch with three clean cut-out photos (front, her left side, her right side) after the earlier
attempts went wrong. What went wrong before, and what this build does instead:
  * the photos were matched through a perspective camera whose guessed settings shrank everything; here every view is treated as
    a straight-on (orthographic) picture, which a phone at arm's length or more nearly is, so a view is just a turn, a scale and a shift;
  * the front was matched through a dozen hand-placed points; here MediaPipe's face mesh finds 468 points on her photo and the same
    468 on the plain head, so the head's shape is fitted to all of them at once;
  * the side views used a few points, and her profile was then pushed on afterwards; here the profile edge read straight from each
    cut-out is part of the same fit, and each side view is pinned by two points that aren't part of the outline (the tragus and the
    outer corner of the eye), so a tilt of her head can't be mistaken for a change of shape.

Workdir (default /home/claude/scratch/face-fresh) holds photos/front.png, left.png, right.png (cut-outs with transparency). Her
photos and everything made from them stay there, never in the repo.

  python3 tools/face_build.py clay     (Blender) the plain head, straight-on from the front and both sides, for finding its points
  python3 tools/face_build.py marks    face mesh on her front photo and on the plain head; the profile edges from the cut-outs
  python3 tools/face_build.py fit      MakeHuman's face sliders and each photo's pose, by least squares; check pictures
  python3 tools/face_build.py bake     (Blender) the fitted head: where every texel of the face map sits
  python3 tools/face_build.py project  her photos into the face map
  python3 tools/face_build.py look     (Blender) the fitted head with her face map, front, three-quarter and profile
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
WD = ([a for a in sys.argv[2:] if not a.startswith('-')] or ['/home/claude/scratch/face-fresh'])[0]
MHD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mh-assets')
MP_MODEL = os.environ.get('PEC_MP_MODEL', '/home/claude/dl/models/face_landmark.tflite')
TEX = 2048
CLAY_RES = 1024; CLAY_SCALE = .30          # the straight-on renders: 1024 px across 0.30 m
IDENT = {'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': 1,
         'female-young-averagemuscle-averageweight-idealproportions': .6, 'female-young-averagemuscle-averageweight-maxcup-averagefirmness': .25}
# the sliders the fit may move: (group, stem, plus, minus, sided)
SLIDERS = [('nose', 'nose-scale-vert', 'incr', 'decr', 0), ('nose', 'nose-scale-horiz', 'incr', 'decr', 0), ('nose', 'nose-scale-depth', 'incr', 'decr', 0),
           ('nose', 'nose-trans', 'up', 'down', 0), ('nose', 'nose-trans', 'forward', 'backward', 0), ('nose', 'nose-point-width', 'incr', 'decr', 0),
           ('nose', 'nose-nostrils-width', 'incr', 'decr', 0), ('nose', 'nose-base', 'up', 'down', 0), ('nose', 'nose-flaring', 'incr', 'decr', 0),
           ('nose', 'nose-point', 'up', 'down', 0), ('nose', 'nose-curve', 'convex', 'concave', 0), ('nose', 'nose-hump', 'incr', 'decr', 0),
           ('nose', 'nose-width1', 'incr', 'decr', 0), ('nose', 'nose-width2', 'incr', 'decr', 0), ('nose', 'nose-width3', 'incr', 'decr', 0),
           ('nose', 'nose-septumangle', 'incr', 'decr', 0), ('nose', 'nose-nostrils-angle', 'up', 'down', 0),
           ('mouth', 'mouth-scale-horiz', 'incr', 'decr', 0), ('mouth', 'mouth-scale-vert', 'incr', 'decr', 0), ('mouth', 'mouth-trans', 'up', 'down', 0),
           ('mouth', 'mouth-trans', 'forward', 'backward', 0), ('mouth', 'mouth-upperlip-height', 'incr', 'decr', 0), ('mouth', 'mouth-lowerlip-height', 'incr', 'decr', 0),
           ('mouth', 'mouth-angles', 'up', 'down', 0), ('mouth', 'mouth-upperlip-volume', 'incr', 'decr', 0), ('mouth', 'mouth-lowerlip-volume', 'incr', 'decr', 0),
           ('mouth', 'mouth-philtrum-volume', 'incr', 'decr', 0), ('mouth', 'mouth-upperlip-width', 'incr', 'decr', 0), ('mouth', 'mouth-lowerlip-width', 'incr', 'decr', 0),
           ('chin', 'chin-height', 'incr', 'decr', 0), ('chin', 'chin-width', 'incr', 'decr', 0), ('chin', 'chin-prominent', 'incr', 'decr', 0),
           ('chin', 'chin-prognathism', 'incr', 'decr', 0), ('chin', 'chin-bones', 'incr', 'decr', 0), ('chin', 'chin-jaw-drop', 'incr', 'decr', 0),
           ('cheek', 'cheek-bones', 'incr', 'decr', 1), ('cheek', 'cheek-volume', 'incr', 'decr', 1), ('cheek', 'cheek-inner', 'incr', 'decr', 1),
           ('cheek', 'cheek-trans', 'up', 'down', 1),
           ('eyes', 'eye-trans', 'up', 'down', 1), ('eyes', 'eye-trans', 'in', 'out', 1), ('eyes', 'eye-scale', 'incr', 'decr', 1),
           ('eyes', 'eye-height2', 'incr', 'decr', 1), ('eyes', 'eye-corner1', 'up', 'down', 1), ('eyes', 'eye-bag', 'incr', 'decr', 1),
           ('eyebrows', 'eyebrows-trans', 'up', 'down', 0), ('eyebrows', 'eyebrows-trans', 'forward', 'backward', 0), ('eyebrows', 'eyebrows-angle', 'up', 'down', 0),
           ('forehead', 'forehead-scale-vert', 'incr', 'decr', 0), ('forehead', 'forehead-trans', 'forward', 'backward', 0), ('forehead', 'forehead-nubian', 'incr', 'decr', 0),
           ('head', 'head-scale-horiz', 'incr', 'decr', 0), ('head', 'head-scale-vert', 'incr', 'decr', 0), ('head', 'head-scale-depth', 'incr', 'decr', 0),
           ('head', 'head-fat', 'incr', 'decr', 0), ('head', 'head-age', 'incr', 'decr', 0), ('head', 'head-oval', '', '', 0), ('head', 'head-round', '', '', 0),
           ('head', 'head-square', '', '', 0), ('head', 'head-trans', 'forward', 'backward', 0), ('head', 'head-trans', 'up', 'down', 0),
           ('ears', 'ear-trans', 'up', 'down', 1), ('ears', 'ear-trans', 'forward', 'backward', 1), ('ears', 'ear-scale', 'incr', 'decr', 1),
           ('neck', 'neck-scale-horiz', 'incr', 'decr', 0), ('neck', 'neck-double', 'incr', 'decr', 0), ('neck', 'neck-scale-depth', 'incr', 'decr', 0)]
# MediaPipe's outline-of-the-face points: they sit on the silhouette, which isn't one fixed spot on the skin, so the fit leaves them out
FACE_OVAL = {10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
             172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109}

# --------------------------------------------------------------------------------------------- MakeHuman shapes, in numpy
def tpath(name):
    return name if name.startswith('/') else os.path.join(MHD, 'targets', name)

def names(sl, sign):
    g, stem, p, m, sided = sl
    if not p: return ['face/%s/%s' % (g, stem)] if sign > 0 else []        # one-way sliders (head shapes): only a plus
    suf = p if sign > 0 else m
    return ['face/%s/%s-%s-%s' % (g, side, stem, suf) for side in ('l', 'r')] if sided else ['face/%s/%s-%s' % (g, stem, suf)]

def load_target(name):
    out = []
    p = tpath(name) + '.target'
    if not os.path.exists(p): return out
    for ln in open(p):
        if ln.startswith('#') or not ln.strip(): continue
        a = ln.split(); out.append((int(a[0]), float(a[1]), float(a[2]), float(a[3])))
    return out

def conv(V):   # MakeHuman decimetres, y up -> metres, z up, facing -y (as mh_body._conv)
    return np.stack([V[:, 0] * .1, -V[:, 2] * .1, V[:, 1] * .1], 1)

def obj_info():
    V = []; body = set(); g = None
    for ln in open(os.path.join(MHD, 'base.obj')):
        if ln.startswith('v '): V.append(list(map(float, ln.split()[1:4])))
        elif ln.startswith('g '): g = ln.split()[1]
        elif ln.startswith('f ') and g == 'body': body.update(int(p.split('/')[0]) - 1 for p in ln.split()[1:])
    return np.array(V, np.float64), np.array(sorted(body))

def base_shape():
    V, body = obj_info()
    for t, w in IDENT.items():
        for (i, dx, dy, dz) in load_target(t): V[i] += w * np.array((dx, dy, dz))
    return V, body

def floor_of(V, body):
    """mh_body.build_body stands the body on the ground: the lowest vertex of all (helpers included) goes to z = 0"""
    return conv(V)[:, 2].min()

def deltas(nv):
    D = []
    for sl in SLIDERS:
        pair = []
        for sign in (1, -1):
            d = np.zeros((nv, 3))
            for n in names(sl, sign):
                for (i, dx, dy, dz) in load_target(n): d[i] += (dx, dy, dz)
            pair.append(d)
        D.append(pair)
    return D

def shape(V0, D, w):
    V = V0.copy()
    for (dp, dm), x in zip(D, w): V += (dp * x if x > 0 else dm * -x)
    return V

def fitted_targets():
    t = dict(IDENT); fp = os.path.join(WD, 'fit.json')
    if os.path.exists(fp) and '--plain' not in sys.argv:
        for k, w in json.load(open(fp))['targets'].items(): t[k] = t.get(k, 0) + w
        rp = os.path.join(WD, 'refine')
        if os.path.exists(rp + '.target'): t[rp] = 1.
    return t

def rot(yaw, pitch, roll):
    """yaw about z (turning the head), pitch about x (nodding), roll about y (tilting toward a shoulder)"""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    return Rz @ Rx @ Ry

# the three views, straight on: which head axis runs across the picture (to the right) and which way is "toward the camera"
#   front: the camera looks along +y; right of picture = +x (her left)
#   left:  her left side, nose to the image left: the camera sits at +x looking -x; right of picture = +y (toward the back of her head)
#   right: her right side, nose to the image right: the camera sits at -x looking +x; right of picture = -y
VIEW_AXES = {'front': (np.array((1., 0, 0)), np.array((0, -1., 0))),
             'left': (np.array((0, 1., 0)), np.array((1., 0, 0))),
             'right': (np.array((0, -1., 0)), np.array((-1., 0, 0)))}

def ortho(P, view):
    """head coordinates -> (across, up, toward-camera) for a straight-on view"""
    ax, tw = VIEW_AXES[view]
    return np.stack([P @ ax, P[:, 2], P @ tw], 1)

# --------------------------------------------------------------------------------------------- the face mesh (MediaPipe)
_mp = None
def face_mesh(img, centre, size):
    """468 points on a face in img (BGR), starting from a rough box; refined a few times as MediaPipe's tracker does"""
    global _mp
    import cv2
    from ai_edge_litert.interpreter import Interpreter
    if _mp is None:
        _mp = Interpreter(MP_MODEL); _mp.allocate_tensors()
    it = _mp; I = it.get_input_details()[0]; O = it.get_output_details()
    c = np.array(centre, float); ang = 0.
    for _ in range(5):
        M = cv2.getRotationMatrix2D(tuple(map(float, c)), math.degrees(ang), 192 / size); M[:, 2] += 96 - c
        crop = cv2.warpAffine(img, M, (192, 192), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
        it.set_tensor(I['index'], cv2.cvtColor(crop, cv2.COLOR_BGR2RGB).astype(np.float32)[None] / 255.); it.invoke()
        out = {o['name']: it.get_tensor(o['index']) for o in O}
        lm = out['conv2d_21'].reshape(468, 3); score = 1 / (1 + math.exp(-float(out['conv2d_31'].ravel()[0])))
        Mi = cv2.invertAffineTransform(M); pts = lm[:, :2] @ Mi[:, :2].T + Mi[:, 2]
        le, re = pts[33], pts[263]; ang = math.atan2(re[1] - le[1], re[0] - le[0])
        lo, hi = pts.min(0), pts.max(0); c = (lo + hi) / 2; size = max(hi - lo) * 1.5
    return pts, score

def flatten(path):
    """a cut-out photo on white, plus its mask"""
    import cv2
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3: return im, np.full(im.shape[:2], 255, np.uint8)
    a = im[..., 3:].astype(np.float32) / 255.
    return (im[..., :3] * a + 255 * (1 - a)).astype(np.uint8), im[..., 3]

# --------------------------------------------------------------------------------------------- Blender: the plain head, straight on
def blender_body(targets):
    from room3d import reset
    import mh_body as MB
    s = reset(); body = MB.build_body(targets); body.obj.modifiers.clear()
    return s, body

def ortho_cam(name, view, centre):
    import bpy
    from mathutils import Vector
    ax, tw = VIEW_AXES[view]
    cd = bpy.data.cameras.new(name); cd.type = 'ORTHO'; cd.ortho_scale = CLAY_SCALE
    c = bpy.data.objects.new(name, cd); bpy.context.collection.objects.link(c)
    c.location = Vector(centre) + Vector(tuple(tw)) * 1.0
    c.rotation_euler = (Vector(tuple(-tw))).to_track_quat('-Z', 'Y').to_euler()
    return c

def clay():
    import bpy
    from room3d import mat, area
    s, body = blender_body(dict(IDENT))
    o = body.obj
    P = np.array([v.co[:] for v in o.data.vertices])
    eye_z = P[:, 2].max() - .12; head = P[P[:, 2] > P[:, 2].max() - .25]
    centre = (0., float((head[:, 1].min() + head[:, 1].max()) / 2), float(eye_z - .02))
    o.data.materials.clear(); o.data.materials.append(mat('clay', (.62, .56, .5), rough=.6))
    s.render.resolution_x = s.render.resolution_y = CLAY_RES; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'Standard'; s.cycles.samples = 24
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.35, .35, .37, 1); w.inputs[1].default_value = 1
    info = {'centre': centre, 'scale': CLAY_SCALE, 'res': CLAY_RES}
    for view in ('front', 'left', 'right'):
        c = ortho_cam('cam-' + view, view, centre); s.camera = c
        for ob in [x for x in bpy.data.objects if x.type == 'LIGHT']: bpy.data.objects.remove(ob)
        ax, tw = VIEW_AXES[view]
        key = np.array(centre) + tw * 2 + np.array((0, 0, 1.2)) + ax * .6
        area(tuple(key), 70, 1.2, (1, 1, 1)); area(tuple(np.array(centre) + tw * 2 - ax * 1.0), 25, 1.2, (1, 1, 1))
        for ob in [x for x in bpy.data.objects if x.type == 'LIGHT']: ob.visible_camera = False
        s.render.filepath = os.path.join(WD, 'clay-%s.png' % view); bpy.ops.render.render(write_still=True)
    json.dump(info, open(os.path.join(WD, 'clay.json'), 'w'))
    print('clay done')

def clay_px(Q, view, info):
    """head points (already floor-shifted, as in Blender) -> clay render pixels"""
    o = ortho(Q, view); cen = ortho(np.array([info['centre']]), view)[0]; k = info['res'] / info['scale']
    return np.stack([info['res'] / 2 + (o[:, 0] - cen[0]) * k, info['res'] / 2 - (o[:, 1] - cen[1]) * k], 1), o[:, 2]

# --------------------------------------------------------------------------------------------- marks
def marks():
    import cv2
    info = json.load(open(os.path.join(WD, 'clay.json')))
    V0, body = base_shape(); fl = floor_of(V0, body); P0 = conv(V0); P0[:, 2] -= fl
    out = {}
    # her front photo
    ph, mask = flatten(os.path.join(WD, 'photos', 'front.png'))
    ys, xs = np.nonzero(mask > 128); top = ys.min(); hgt = ys.max() - top
    cen = (xs.mean(), top + hgt * .4)
    pts, sc = face_mesh(ph, cen, hgt * .55); print('front photo mesh score', round(sc, 3))
    out['front_photo'] = pts.tolist()
    # the plain head's front
    cl = cv2.imread(os.path.join(WD, 'clay-front.png'))
    cpts, csc = face_mesh(cl, (CLAY_RES / 2, CLAY_RES / 2 + 40), CLAY_RES * .7); print('clay mesh score', round(csc, 3))
    # each clay point onto the skin vertex it sits on: the frontmost skin vertex under that pixel
    px, depth = clay_px(P0[body], 'front', info)
    vid = []
    for (u, v) in cpts:
        # the skin surface seen there: among vertices within ~3 mm of the pixel, only those at the front (inside an eye socket
        # there are deeper ones), then the nearest of those
        d = np.hypot(px[:, 0] - u, px[:, 1] - v); near = np.nonzero(d < 12)[0]
        if not len(near): near = np.nonzero(d < d.min() + 3)[0]
        front = near[depth[near] > depth[near].max() - .006]; best = front[np.argmin(d[front])]
        vid.append(int(body[best]))
    out['mesh_verts'] = vid
    # check pictures
    d1 = ph.copy()
    for p in pts: cv2.circle(d1, tuple(int(a) for a in p), 2, (0, 255, 0), -1)
    d2 = cl.copy()
    for p in cpts: cv2.circle(d2, tuple(int(a) for a in p), 2, (0, 255, 0), -1)
    bx = (pts.min(0) - 60).astype(int), (pts.max(0) + 60).astype(int)
    a = cv2.resize(d1[max(0, bx[0][1]):bx[1][1], max(0, bx[0][0]):bx[1][0]], (600, 700))
    bx2 = (cpts.min(0) - 40).astype(int), (cpts.max(0) + 40).astype(int)
    b = cv2.resize(d2[bx2[0][1]:bx2[1][1], bx2[0][0]:bx2[1][0]], (600, 700))
    cv2.imwrite(os.path.join(WD, 'check-marks-front.jpg'), cv2.hconcat([a, b]))
    # her front: the left and right edge of the cut-out, row by row (her cheeks and jaw, where there's no hair at the sides)
    on = mask > 128; fe = []
    for y in range(mask.shape[0]):
        xs_ = np.nonzero(on[y])[0]
        if len(xs_): fe.append((int(xs_[0]), int(xs_[-1]), y))
    out['front_edge'] = fe
    # her profiles: the front edge of the cut-out, row by row (face to the left in 'left', to the right in 'right')
    for view in ('left', 'right'):
        _, m = flatten(os.path.join(WD, 'photos', view + '.png')); on = m > 128; edge = []
        for y in range(m.shape[0]):
            xs_ = np.nonzero(on[y])[0]
            if len(xs_): edge.append((int(xs_[0]) if view == 'left' else int(xs_[-1]), y))
        out[view + '_edge'] = edge
    json.dump(out, open(os.path.join(WD, 'marks.json'), 'w'))
    print('marks done')

# --------------------------------------------------------------------------------------------- the fit
# her profile photos: two points that aren't on the outline, marked by hand on gridded close-ups (photo pixels). The ear point is
# the notch at the bottom front of the ear opening (just under the tragus), which shows clearly in both cut-outs.
PROFILE_PTS = {'left': {'eye corner': (362, 472), 'ear notch': (679, 629)},
               'right': {'eye corner': (893, 461), 'ear notch': (605, 622)}}
# the corner of the mouth as seen from each side (Marie, 18 Dec: "the mouth line from the profile is still significantly
# misaligned"; the head's corner sat about 5 mm high and back), marked on close-ups of the cut-outs
PROFILE_MOUTH = {'left': (297, 752), 'right': (961, 726)}
# her ears in each side photo (top of the rim, back of the rim, bottom of the lobe), marked on close-ups
PROFILE_EAR = {'left': {'top': (795, 480), 'back': (855, 550), 'lobe': (680, 742)},
               'right': {'top': (480, 472), 'back': (428, 555), 'lobe': (596, 732)}}
CLAY_EAR_NOTCH_LEFT = (535, 505)     # the same notch on the plain head's left-side render

def midline_chain(V, body):
    """the skin vertices on the face's centre line, in order from the top of the head down the face and under the chin"""
    P = conv(V); mid = set(int(i) for i in body[np.abs(P[body, 0]) < 1e-5])
    nb = {i: set() for i in mid}
    for ln in open(os.path.join(MHD, 'base.obj')):
        if ln.startswith('f '):
            f = [int(q.split('/')[0]) - 1 for q in ln.split()[1:]]
            for a, b in zip(f, f[1:] + f[:1]):
                if a in mid and b in mid: nb[a].add(b); nb[b].add(a)
    start = max(mid, key=lambda i: P[i, 2]); chain = [start]; seen = {start}
    while True:
        nxt = [j for j in nb[chain[-1]] if j not in seen]
        if not nxt: break
        j = min(nxt, key=lambda j: np.linalg.norm(P[j] - P[chain[-1]])); chain.append(j); seen.add(j)
    return np.array(chain)

def seg_dist(pts, poly):
    """distance from each point to a polyline"""
    a = poly[:-1]; b = poly[1:]; ab = b - a; L2 = (ab ** 2).sum(1) + 1e-12
    t = np.clip(((pts[:, None, :] - a[None]) * ab[None]).sum(2) / L2[None], 0, 1)
    q = a[None] + t[..., None] * ab[None]; return np.sqrt(((pts[:, None, :] - q) ** 2).sum(2)).min(1)

PROFILE_NAMES = ['nose tip', 'under nose', 'upper lip', 'lips meet', 'lower lip', 'under lip', 'chin point']

def profile_landmarks(curve, fwd, eye_v, s):
    """nose tip = most forward below the eye; then, going down, the alternating dips and bumps: under the nose (dip), upper lip
    (bump), where the lips meet (dip), lower lip (bump), under the lip (dip), chin point (bump)"""
    c = curve[np.argsort(curve[:, 1])]; mm = s / 1000
    # one value per 0.5 mm of height, smoothed a little
    vv = np.arange(c[0, 1], c[-1, 1], .5 * mm); ff = np.interp(vv, c[:, 1], c[:, 0] * fwd)
    k = max(1, int(1.0 / .5)); ff = np.convolve(np.pad(ff, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), mode='valid')
    win = (vv > eye_v + 15 * mm) & (vv < eye_v + 60 * mm); i0 = np.nonzero(win)[0][np.argmax(ff[win])]
    ext = [(i0, 'max')]; i = i0; want = 'min'
    while i < len(vv) - 2 and len(ext) < 7:
        j = i + 1; best = j
        while j < len(vv) - 1:
            if (want == 'min' and ff[j] < ff[best]) or (want == 'max' and ff[j] > ff[best]): best = j
            if abs(ff[j] - ff[best]) > .6 * mm: break                     # turned by more than 0.6 mm: that was the extreme
            j += 1
        ext.append((best, want)); i = best; want = 'max' if want == 'min' else 'min'
    names = ['nose tip', 'under nose', 'upper lip', 'lips meet', 'lower lip', 'under lip', 'chin point']
    return {n: np.array((ff[k_] * fwd, vv[k_])) for n, (k_, _) in zip(names, ext)}

def fit():
    import cv2
    from scipy.optimize import least_squares
    M = json.load(open(os.path.join(WD, 'marks.json'))); info = json.load(open(os.path.join(WD, 'clay.json')))
    V0, body = base_shape(); fl = floor_of(V0, body); P0 = conv(V0); P0[:, 2] -= fl
    keep = [i for i in range(468) if i not in FACE_OVAL]
    fv = np.array(M['mesh_verts'])[keep]; fph = np.array(M['front_photo'])[keep]
    eyeL, eyeR = M['mesh_verts'][263], M['mesh_verts'][33]                       # outer eye corners: her left, her right
    # the ear notch on the head: the outermost skin vertex under that pixel of the left render, and its mirror for the right
    px, depth = clay_px(P0[body], 'left', info); d = np.hypot(px[:, 0] - CLAY_EAR_NOTCH_LEFT[0], px[:, 1] - CLAY_EAR_NOTCH_LEFT[1])
    cand = np.nonzero(d < d.min() + 4)[0]; earL = int(body[cand[np.argmax(depth[cand])]])
    earR = int(body[np.argmin(np.linalg.norm(P0[body] - P0[earL] * np.array((-1, 1, 1)), axis=1))])
    chain = midline_chain(V0, body)
    # the closed lips aren't joined, so the centre line runs into the mouth and back out: drop the part inside the lips
    # (after the nose, the line leaves the lip going backward into the mouth and comes back to the lower lip: that stretch goes)
    lipy = min(P0[M['mesh_verts'][13], 1], P0[M['mesh_verts'][14], 1]); ktip = int(np.argmin(P0[chain, 1]))
    yy = P0[chain, 1]; kd = ktip + int(np.argmax(yy[ktip:] > lipy + .02))          # well inside the mouth
    k1 = kd
    while k1 > ktip and yy[k1 - 1] > lipy + .003: k1 -= 1
    k2 = kd
    while k2 < len(chain) - 1 and yy[k2] > lipy + .003: k2 += 1
    chain = np.concatenate([chain[:k1], chain[k2:]])
    # and keep only the face side (the front half of the head)
    chain = chain[P0[chain, 1] < P0[earL, 1]]
    # the front outline of the face: skin vertices on the front half, from the eyes down to the chin, toward the sides
    eyez0 = P0[eyeL, 2]; chinz0 = P0[M['mesh_verts'][152], 2]
    sil = body[(P0[body, 1] < P0[earL, 1] - .005) & (P0[body, 2] < eyez0 + .005) & (P0[body, 2] > chinz0 - .005) & (np.abs(P0[body, 0]) > .025)]
    mcL, mcR = M['mesh_verts'][291], M['mesh_verts'][61]                      # mouth corners: her left, her right
    used = np.unique(np.concatenate([fv, chain, sil, [eyeL, eyeR, earL, earR, mcL, mcR]])); ix = {int(v): k for k, v in enumerate(used)}
    sil_ix = np.array([ix[int(v)] for v in sil])
    Vu = V0[used]; D = deltas(len(V0)); Du = [(dp[used], dm[used]) for dp, dm in D]
    ns = len(SLIDERS)
    def P_of(w):
        V = Vu.copy()
        for (dp, dm), x in zip(Du, w): V += (dp * x if x > 0 else dm * -x)
        P = conv(V); P[:, 2] -= fl; return P
    piv = P0[used].mean(0) + np.array((0, .05, 0))
    def view_px(P, view, pose):
        yaw, pitch, roll, ls, tx, ty = pose
        Q = (P - piv) @ rot(yaw, pitch, roll).T; o = ortho(Q, view); s_ = math.exp(ls)   # about the pivot, so tx, ty is where it lands
        return np.stack([o[:, 0] * s_ + tx, -o[:, 1] * s_ + ty], 1), s_
    # the profile edges: from the forehead (4.5 cm above the eye corner) to under the chin (12 cm below it), every 4th row
    edges = {}
    for view in ('left', 'right'):
        e = np.array(M[view + '_edge'], float); ey = PROFILE_PTS[view]['eye corner'][1]
        e = e[::4]; edges[view] = e
    # starting poses: scale from the eye corners (front) and eye-to-ear (sides), then shifted to land the points
    def init_pose(view, P):
        if view == 'front':
            a, b = P[ix[eyeL]], P[ix[eyeR]]; pa, pb = fph[keep.index(263)], fph[keep.index(33)]
            s_ = np.linalg.norm(pa - pb) / abs(a[0] - b[0]); o = ortho(P[[ix[eyeL]]] - piv, view)[0]
            return [0, 0, 0, math.log(s_), pa[0] - o[0] * s_, pa[1] + o[1] * s_]
        e_, n_ = (eyeL, earL) if view == 'left' else (eyeR, earR); pe = np.array(PROFILE_PTS[view]['eye corner']); pn = np.array(PROFILE_PTS[view]['ear notch'])
        oe, on = ortho(P[[ix[e_], ix[n_]]] - piv, view)[:, :2]; s_ = np.linalg.norm(pe - pn) / np.linalg.norm(oe - on)
        return [0, 0, 0, math.log(s_), pe[0] - oe[0] * s_, pe[1] + oe[1] * s_]
    P_init = P_of(np.zeros(ns)); poses0 = sum([init_pose(v, P_init) for v in ('front', 'left', 'right')], [])
    # her profile landmarks, found on each cut-out's edge (nose tip, then the dips and bumps of nose, lips and chin; Marie, 18 Dec:
    # the lip points, the chin point and the lower-lip-to-chin length were a little off)
    plm = {}
    for k_, view in enumerate(('left', 'right')):
        e_all = np.array(M[view + '_edge'], float); fwd = -1 if view == 'left' else 1; ey = PROFILE_PTS[view]['eye corner'][1]
        s0 = math.exp(poses0[6 * (k_ + 1) + 3]); e_all = e_all[(e_all[:, 1] > ey - .06 * s0) & (e_all[:, 1] < ey + .14 * s0)]
        plm[view] = profile_landmarks(e_all, fwd, ey, s0)
    # the front edge rows: from the eye corners down to just above the chin's lowest point (photo rows), every 6th
    fe = np.array(M['front_edge'], float); fy0 = fph[keep.index(263), 1]; fy1 = np.array(M['front_photo'])[152, 1]
    fe = fe[(fe[:, 2] > fy0) & (fe[:, 2] < fy1 - .25 * (fy1 - fy0))][::6]
    for k, view in enumerate(('left', 'right')):   # the rows the outline is compared on are fixed from the starting scale
        s0 = math.exp(poses0[6 * (k + 1) + 3]); ey = PROFILE_PTS[view]['eye corner'][1]; ep = edges[view]
        edges[view] = ep[(ep[:, 1] > ey - .045 * s0) & (ep[:, 1] < ey + .12 * s0)]
    lam = float(os.environ.get('PEC_LAM', '2.5'))
    lo = [-1.] * ns + [-.5, -.5, -.5, -5, -1e5, -1e5] * 3; hi = [1.] * ns + [.5, .5, .5, 15, 1e5, 1e5] * 3
    x0 = [0.] * ns + poses0
    for i, sl in enumerate(SLIDERS):
        if not sl[2]: lo[i] = 0.                                                   # one-way head shapes
    def resid(x, detail=False):
        w = x[:ns]; P = P_of(w); out = []; parts = {}
        pf, sf = view_px(P[[ix[v] for v in fv]], 'front', x[ns:ns + 6])
        r = ((pf - fph) / sf * 1000).ravel(); out.append(r); parts['front mm'] = np.sqrt((r ** 2).mean())
        # the face's width, row by row: the head's outermost vertex near each edge row against her outline
        ps, _ = view_px(P[sil_ix], 'front', x[ns:ns + 6]); rw = []
        for (xl, xr, yy) in fe:
            band = np.abs(ps[:, 1] - yy) < 10
            if band.sum() < 2: rw += [0., 0.]; continue
            rw += [(ps[band, 0].min() - xl) / sf * 1000 * .7, (ps[band, 0].max() - xr) / sf * 1000 * .7]
        rw = np.array(rw); out.append(rw); parts['front width mm'] = np.sqrt(((rw / .7) ** 2).mean())
        for k, view in enumerate(('left', 'right')):
            pose = x[ns + 6 * (k + 1): ns + 6 * (k + 2)]
            e_, n_ = (eyeL, earL) if view == 'left' else (eyeR, earR)
            pa, s_ = view_px(P[[ix[e_], ix[n_]]], view, pose)
            ra = ((pa - np.array([PROFILE_PTS[view]['eye corner'], PROFILE_PTS[view]['ear notch']])) / s_ * 1000) * np.array([[2.], [1.]])
            pmc, _ = view_px(P[[ix[mcL if view == 'left' else mcR]]], view, pose)
            ra = np.concatenate([ra.ravel(), ((pmc[0] - np.array(PROFILE_MOUTH[view])) / s_ * 1000) * 1.5])
            pc, _ = view_px(P[[ix[c] for c in chain]], view, pose)
            rs = seg_dist(edges[view], pc) / s_ * 1000 * .6
            fwd = -1 if view == 'left' else 1; ey = PROFILE_PTS[view]['eye corner'][1]
            hc = pc[(pc[:, 1] > ey - .06 * s_) & (pc[:, 1] < ey + .14 * s_)]
            try:
                hl = profile_landmarks(hc, fwd, ey, s_); rl = np.concatenate([(hl[n] - plm[view][n]) / s_ * 1000 * 1.5 for n in PROFILE_NAMES])
            except Exception:
                rl = np.full(14, 30.)
            out += [ra.ravel(), rs, rl, [pose[1] * 20, pose[0] * 10]]                  # her head was level: a gentle pull toward no nod or turn
            parts[view + ' landmarks mm'] = np.sqrt(((rl / 1.5) ** 2).mean())
            parts[view + ' points mm'] = np.sqrt((ra ** 2).mean()); parts[view + ' outline mm'] = np.sqrt(((rs / .6) ** 2).mean())
        out.append(np.array(w) * lam)
        return (np.concatenate(out), parts) if detail else np.concatenate(out)
    print('start', {k: round(float(v), 2) for k, v in resid(np.array(x0), True)[1].items()}, flush=True)
    xs = [.3] * ns + [.03, .03, .03, .01, 3., 3.] * 3
    res = least_squares(resid, x0, bounds=(lo, hi), x_scale=xs, max_nfev=int(os.environ.get('PEC_NFEV', '200')), diff_step=1e-4)
    print(res.message, res.nfev, res.cost); x = res.x; print('fitted', {k: round(float(v), 2) for k, v in resid(x, True)[1].items()}, flush=True)
    w = x[:ns]; targets = {}
    for sl, val in zip(SLIDERS, w):
        if abs(val) < .01: continue
        for n in names(sl, 1 if val > 0 else -1): targets[n] = round(float(abs(val)), 4)
    poses = {v: [float(a) for a in x[ns + 6 * k: ns + 6 * (k + 1)]] for k, v in enumerate(('front', 'left', 'right'))}
    json.dump({'targets': targets, 'poses': poses, 'pivot': piv.tolist(), 'floor': fl, 'mesh_verts': M['mesh_verts'],
               'anchors': {'left': [eyeL, earL], 'right': [eyeR, earR]}, 'chain': chain.tolist()}, open(os.path.join(WD, 'fit.json'), 'w'), indent=1)
    top = sorted(targets.items(), key=lambda t: -t[1])[:14]; print('largest sliders', [(k.split('/')[-1], v) for k, v in top])
    # check pictures: the fitted head's points (green) over her photos (red)
    P = P_of(w); ims = []
    ph, _ = flatten(os.path.join(WD, 'photos', 'front.png')); pf, _ = view_px(P[[ix[v] for v in fv]], 'front', poses['front'])
    for a, b in zip(fph, pf): cv2.circle(ph, tuple(int(t) for t in a), 3, (0, 0, 255), -1); cv2.circle(ph, tuple(int(t) for t in b), 3, (0, 200, 0), -1)
    lo_ = fph.min(0).astype(int) - 60; hi_ = fph.max(0).astype(int) + 60; ims.append(cv2.resize(ph[lo_[1]:hi_[1], lo_[0]:hi_[0]], (500, 600)))
    for view in ('left', 'right'):
        ph, _ = flatten(os.path.join(WD, 'photos', view + '.png')); pc, s_ = view_px(P[[ix[c] for c in chain]], view, poses[view])
        for a in edges[view]: cv2.circle(ph, tuple(int(t) for t in a), 2, (0, 0, 255), -1)
        cv2.polylines(ph, [pc.astype(np.int32)], False, (0, 200, 0), 2)
        e_, n_ = (eyeL, earL) if view == 'left' else (eyeR, earR); pa, _ = view_px(P[[ix[e_], ix[n_]]], view, poses[view])
        for q in PROFILE_PTS[view].values(): cv2.circle(ph, q, 6, (0, 0, 255), 2)
        for q in pa: cv2.circle(ph, tuple(int(t) for t in q), 5, (0, 200, 0), -1)
        ey = PROFILE_PTS[view]['eye corner']; c0 = (ey[0] - int(.09 * s_) if view == 'left' else ey[0] - int(.2 * s_), ey[1] - int(.09 * s_))
        crop = ph[max(0, c0[1]): c0[1] + int(.26 * s_), max(0, c0[0]): c0[0] + int(.29 * s_)]
        ims.append(cv2.resize(crop, (500, 600)))
    # the front outline check: her edge rows (red) and the head's outermost points per row (green)
    ph, _ = flatten(os.path.join(WD, 'photos', 'front.png')); ps, _ = view_px(P[sil_ix], 'front', poses['front'])
    for (xl, xr, yy) in fe:
        cv2.circle(ph, (int(xl), int(yy)), 3, (0, 0, 255), -1); cv2.circle(ph, (int(xr), int(yy)), 3, (0, 0, 255), -1)
        band = np.abs(ps[:, 1] - yy) < 10
        if band.sum() >= 2:
            cv2.circle(ph, (int(ps[band, 0].min()), int(yy)), 3, (0, 200, 0), -1); cv2.circle(ph, (int(ps[band, 0].max()), int(yy)), 3, (0, 200, 0), -1)
    for q in ps: cv2.circle(ph, (int(q[0]), int(q[1])), 1, (255, 120, 0), -1)
    cv2.imwrite(os.path.join(WD, 'check-width.jpg'), cv2.resize(ph, None, fx=.6, fy=.6))
    cv2.imwrite(os.path.join(WD, 'check-fit.jpg'), cv2.hconcat(ims)); print('fit done')

# --------------------------------------------------------------------------------------------- the face map's layout, and the bake
def face_uv(body, fresh=False):
    """a second UV map, 'faceuv', for the head and neck: Blender's own unwrap (no overlaps), saved so the photos and every later
    render use the very same layout"""
    import bpy
    from mathutils import Vector
    o = body.obj; me = o.data; saved = os.path.join(WD, 'faceuv.npy')
    if 'faceuv' in me.uv_layers: return 'faceuv'
    if os.path.exists(saved) and not fresh:
        a = np.load(saved)
        if len(a) == len(me.loops):
            uvl = me.uv_layers.new(name='faceuv'); uvl.data.foreach_set('uv', a.ravel()); return 'faceuv'
    le = sum(body.helper('l-eye'), Vector()) / len(body.helper('l-eye')); re = sum(body.helper('r-eye'), Vector()) / len(body.helper('r-eye'))
    z0 = (le + re).z / 2 - .26
    keep = [all(me.vertices[vi].co.z >= z0 for vi in poly.vertices) for poly in me.polygons]
    prev = me.uv_layers.active.name; uvl = me.uv_layers.new(name='faceuv'); me.uv_layers.active = uvl
    for li in range(len(me.loops)): uvl.data[li].uv = (.0005, .0005)
    for poly, k in zip(me.polygons, keep): poly.select = k
    for v in me.vertices: v.select = False
    for e in me.edges: e.select = False
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
    bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.004, area_weight=0., correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    me = o.data; uvl = me.uv_layers['faceuv']
    a = np.zeros(len(me.loops) * 2, np.float32); uvl.data.foreach_get('uv', a); np.save(saved, a.reshape(-1, 2))
    me.uv_layers.active = me.uv_layers[prev]
    return 'faceuv'

def bake():
    import bpy
    s, body = blender_body(fitted_targets()); o = body.obj
    uvn = face_uv(body, fresh=True); o.data.uv_layers.active = o.data.uv_layers[uvn]
    for kind, socket in (('pos', 'Position'), ('nrm', 'Normal')):
        m = bpy.data.materials.new('bake_' + kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        g = nt.nodes.new('ShaderNodeNewGeometry'); em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(g.outputs[socket], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
        o.data.materials.clear(); o.data.materials.append(m)
        img = bpy.data.images.new(kind, TEX, TEX, alpha=True, float_buffer=True); img.generated_color = (0, 0, 0, 0)
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; nt.nodes.active = tn
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        s.cycles.samples = 1; s.render.bake.margin = 4; bpy.ops.object.bake(type='EMIT')
        a = np.array(img.pixels[:], np.float32).reshape(TEX, TEX, 4)[::-1]; np.save(os.path.join(WD, kind + '.npy'), a); print('baked', kind, flush=True)
    print('bake done')

# --------------------------------------------------------------------------------------------- her photos into the face map
def fitted_points(ids=None):
    F_ = json.load(open(os.path.join(WD, 'fit.json'))); V0, body = base_shape(); D = deltas(len(V0))
    w = np.zeros(len(SLIDERS))
    for k, sl in enumerate(SLIDERS):
        p_ = names(sl, 1); m_ = names(sl, -1)
        if p_ and p_[0] in F_['targets']: w[k] = F_['targets'][p_[0]]
        if m_ and m_[0] in F_['targets']: w[k] = -F_['targets'][m_[0]]
    V = shape(V0, D, w)
    for (i, dx, dy, dz) in load_target(os.path.join(WD, 'refine')): V[i] += (dx, dy, dz)
    P = conv(V); P[:, 2] -= F_['floor']
    return F_, P

def sample(img, x, y):
    import cv2
    out = np.zeros((len(x),) + img.shape[2:], np.float32)
    for i in range(0, len(x), 1024 * 30):
        xs = x[i:i + 1024 * 30].astype(np.float32).reshape(-1, 1); ys = y[i:i + 1024 * 30].astype(np.float32).reshape(-1, 1)
        r = cv2.remap(img, xs, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out[i:i + len(xs)] = r.reshape((len(xs),) + img.shape[2:])
    return out

STUDS = {'front': [(641, 750, 11)], 'left': [(282, 696, 11)], 'right': [(978, 670, 11)]}

def project():
    import cv2
    from scipy.interpolate import RBFInterpolator
    F_, P = fitted_points(); M = json.load(open(os.path.join(WD, 'marks.json')))
    pos = np.load(os.path.join(WD, 'pos.npy')); nrm = np.load(os.path.join(WD, 'nrm.npy'))
    valid = pos[..., 3] > .5; idx = np.nonzero(valid); Pv = pos[..., :3][idx].astype(np.float64); Nv = nrm[..., :3][idx].astype(np.float64)
    Nv /= np.maximum(np.linalg.norm(Nv, axis=1, keepdims=True), 1e-6)
    piv = np.array(F_['pivot']); mv = np.array(M['mesh_verts'])
    acc = np.zeros((len(Pv), 3)); wsum = np.zeros(len(Pv))
    eye_z = (P[mv[33], 2] + P[mv[263], 2]) / 2; chin_z = P[mv[152], 2]; ear_y = P[F_['anchors']['left'][1], 1]
    def view_px(Q, view):
        yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; R = rot(yaw, pitch, roll)
        Qr = (Q - piv) @ R.T; o = ortho(Qr, view); s_ = math.exp(ls)
        return np.stack([o[:, 0] * s_ + tx, -o[:, 1] * s_ + ty], 1), o[:, 2], R, s_
    for view in ('front', 'left', 'right'):
        ph, mask = flatten(os.path.join(WD, 'photos', view + '.png'))
        H, W = mask.shape
        if view == 'front' and not os.environ.get('PEC_KEEP_PHOTO_EYES'):
            # (Marie, 26 Dec: a brown second line over the inner lid, then "blotchy, weird texture" on the lid) the photo's own eye
            # (its white, iris, lash line, the dark of the lid's edge) must never be painted onto the model's lid skin, and it
            # was wherever the model's lid edge sat even a millimetre from the photo's. Before the photo is used, each eye opening
            # in it, with a margin, is filled in from the lid skin round it. The model has its own eyes.
            fpp = np.array(M['front_photo'], float); em = np.zeros((H, W), np.uint8); ph = ph.copy()
            for rg in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]):
                cv2.fillPoly(em, [np.round(fpp[rg]).astype(np.int32)], 255)
            for sd in ('R', 'L'):
                op_ = os.path.join(WD, 'lidoutline_%s.npy' % sd)
                if os.path.exists(op_):
                    oo = np.load(op_); cv2.fillPoly(em, [np.round(np.concatenate([oo[:, [0, 1]], oo[::-1][:, [0, 2]]])).astype(np.int32)], 255)
            em = cv2.dilate(em, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))       # about 2 mm all round: lashes and lid rim too
            ph = cv2.inpaint(np.ascontiguousarray(ph[..., :3]), em, 9, cv2.INPAINT_TELEA) if ph.shape[2] == 3 else np.dstack([cv2.inpaint(np.ascontiguousarray(ph[..., :3]), em, 9, cv2.INPAINT_TELEA), ph[..., 3:]])
        pp, depth, R, s_ = view_px(Pv, view)
        ax, tw = VIEW_AXES[view]; facing = np.clip((Nv @ R.T) @ tw, 0, 1)
        # what the camera sees: a depth buffer over the texels themselves, at 3 px cells
        cell = 3; gx = np.clip((pp[:, 0] / cell).astype(int), 0, W // cell); gy = np.clip((pp[:, 1] / cell).astype(int), 0, H // cell)
        zb = np.full((H // cell + 1, W // cell + 1), -9.); np.maximum.at(zb, (gy, gx), depth)
        zb = cv2.dilate(zb.astype(np.float32), np.ones((3, 3), np.uint8))
        vis = depth > zb[gy, gx] - .004
        if view == 'front':
            # her front photo, pinned to the fitted head at the 468 face-mesh points (thin-plate spline in photo space)
            # the face-mesh points along a hooded fold are unreliable (they land on the crease in one place and the hood in the next)
            # and pinning to them bent her fold into waves (Marie, 19 Dec): the lid between lash line and brow is left to the spline
            CREASE = {247, 30, 29, 27, 28, 56, 190, 113, 225, 224, 223, 222, 221, 189,
                      467, 260, 259, 257, 258, 286, 414, 342, 445, 444, 443, 442, 441, 413}
            keep = [i for i in range(468) if i not in FACE_OVAL and i not in CREASE]
            lp, _, _, _ = view_px(P[mv[keep]], view); res = np.array(M['front_photo'])[keep] - lp
            tps = RBFInterpolator(lp, res, kernel='thin_plate_spline', smoothing=float(os.environ.get('PEC_TPS', '20')))
            pp = pp + np.concatenate([tps(pp[i:i + 200000]) for i in range(0, len(pp), 200000)])
            # her eyes stay off the skin: the openings are filled with the skin round them (the eyeballs carry their own iris)
            pm = np.zeros((H, W), np.uint8); fp = np.array(M['front_photo'])
            for ring in ([33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]):
                cv2.fillPoly(pm, [fp[ring].round().astype(np.int32)], 255)
            pm = cv2.dilate(pm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        else:
            pm = np.zeros((H, W), np.uint8)
        # the lip stud, marked by hand (photo pixels, radius), and any other small grey metal on the skin
        for (sx, sy, sr) in STUDS.get(view, []): cv2.circle(pm, (sx, sy), sr, 255, -1)
        hsv = cv2.cvtColor(ph, cv2.COLOR_BGR2HSV); metal = ((hsv[..., 1] < 45) & (hsv[..., 2] > 60) & (mask > 128)).astype(np.uint8) * 255
        metal = cv2.morphologyEx(metal, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(metal)
        for k in range(1, n):
            if st[k, 4] < 900: pm[lab == k] = 255
        pm = cv2.dilate(pm, np.ones((5, 5), np.uint8))
        if pm.any(): ph = cv2.inpaint(ph, pm, 7, cv2.INPAINT_TELEA)
        if view == 'front':
            # the upper lid band, between the lash line and the brow: softened, so her fold reads as one smooth arc once it's laid
            # on the head (pinned only at the lid and the brow, it came out wavy; Marie, 19 Dec)
            fp_ = np.array(M['front_photo']); band = np.zeros((H, W), np.uint8)
            for lid, brow in (([246, 161, 160, 159, 158, 157, 173], [70, 63, 105, 66, 107]), ([466, 388, 387, 386, 385, 384, 398], [300, 293, 334, 296, 336])):
                poly = np.vstack([fp_[lid] - (0, 3), fp_[brow][::-1] + (0, 6)]); cv2.fillPoly(band, [poly.round().astype(np.int32)], 255)
            bw = cv2.GaussianBlur(band.astype(np.float32) / 255, (0, 0), 3)[..., None]
            # her right eye's fold came out fainter than hers once softened (Marie, 19 Dec): that side keeps more of the crease
            bw = bw * np.where(np.arange(W)[None, :, None] < fp_[168, 0], .45, 1.)
            ph = (ph.astype(np.float32) * (1 - bw) + cv2.GaussianBlur(ph.astype(np.float32), (0, 0), 2.5) * bw).astype(np.uint8)
        # even out the light in the photo itself (a broad blur of the skin's brightness), before it is cut up
        skin = cv2.erode(mask, np.ones((9, 9), np.uint8)).astype(np.float32) / 255
        lum = cv2.cvtColor(ph, cv2.COLOR_BGR2GRAY).astype(np.float32); sk = skin * (lum > .55 * np.median(lum[skin > .5]))
        bl = cv2.GaussianBlur(lum * sk, (0, 0), 25) / np.maximum(cv2.GaussianBlur(sk, (0, 0), 25), 1e-4); mean = (lum * sk).sum() / sk.sum()
        ph = np.clip(ph.astype(np.float32) * np.clip((mean / np.maximum(bl, 1)) ** .5, .8, 1.25)[..., None], 0, 255)
        col = sample(ph, pp[:, 0], pp[:, 1]); inside = sample(skin, pp[:, 0], pp[:, 1])
        if view == 'front':   # the fine shading (each spot against its surroundings), for the fold mirror below
            lum2 = cv2.cvtColor(np.clip(ph, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
            detf = sample(lum2 / np.maximum(cv2.GaussianBlur(lum2, (0, 0), 10), 1), pp[:, 0], pp[:, 1])
        w = facing ** (2. if view == 'front' else 3.) * vis * inside
        if view != 'front':
            w *= .8 * np.clip((np.abs(Pv[:, 0]) - .03 - .018 * (Pv[:, 2] < P[mv[14], 2] - .005)) / .035, 0, 1)   # wider, gentler start on the chin (a seam showed there, 19 Dec)                   # the sides only: the front photo has the middle
            w *= np.clip(1 - (Pv[:, 2] - (eye_z - .012)) / .01, 0, 1)                 # cheeks and jaw only: above that it's hair
            w *= np.clip((ear_y - Pv[:, 1]) / .012, 0, 1)                               # and nothing behind the ear
        # hair: above the brows and at the sides, anything well darker or redder than her cheeks is hair, not skin
        ref = col[(w > .3) & (np.abs(Pv[:, 2] - (eye_z - .035)) < .015)]
        if len(ref) > 100:
            mu = np.median(ref, 0); hairzone = (Pv[:, 2] > eye_z + .012) | (np.abs(Pv[:, 0]) > .06)
            dark = col.mean(1) < .86 * mu.mean(); red = (col[:, 2] - col[:, 1]) > (mu[2] - mu[1]) * 1.35 + 10
            w *= np.where(hairzone & (dark | red), 0., 1.)
        # the sideburns: just in front of the ear, from the cheekbone up, is her hair in every photo
        w *= 1 - np.clip(1 - (ear_y - Pv[:, 1] - .035) / .01, 0, 1) * np.clip((Pv[:, 2] - (eye_z - .05)) / .01, 0, 1) * (np.abs(Pv[:, 0]) > .05)
        # the ears are left plain: the head's ears are a stand-in shape, and her ear photos would print on them twice
        ear = np.abs(Pv[:, 0]) > .075
        w *= ~ear
        if view == 'front': w *= np.clip(1 - (Pv[:, 2] - (eye_z + .05)) / .02, 0, 1)   # her forehead fades out before the hairline
        # below the jaw the photo fades out into the plain body tone
        w *= np.clip((Pv[:, 2] - (chin_z - .03)) / .03, 0, 1)
        # 25 Dec 2026 (the yellow blotches at her temples and jaw): the side photos were taken a moment apart and came out a different
        # colour. Each is now matched to the front photo where both see the same skin, before the two are blended.
        if view == 'front': front_col = col.copy(); front_w = w.copy()
        else:
            ov = (w > .12) & (front_w > .12)
            if ov.sum() > 2000:
                gain = np.clip(np.median(front_col[ov], 0) / np.maximum(np.median(col[ov], 0), 1), .75, 1.3)
                col = np.clip(col * gain, 0, 255); print(view, 'matched to the front photo, gain (b, g, r)', gain.round(3), flush=True)
        acc += col * w[:, None]; wsum += w
        print(view, 'texels used', int((w > .05).sum()), flush=True)
    m = wsum > 1e-3; colr = np.zeros_like(acc); colr[m] = acc[m] / wsum[m, None]
    # her left nose-to-mouth fold: the light washed it out on that side (Marie, 18 Dec), so its fine shading is copied across from
    # the right side's, mirror for mirror, between the nostril and the corner of the mouth
    from scipy.spatial import cKDTree
    al = P[mv[[98, 327]]]; mc = P[mv[[61, 291]]]; ax_ = np.abs(al[:, 0]).mean(); mx_ = np.abs(mc[:, 0]).mean()
    zt, zb = al[:, 2].mean() - .003, mc[:, 2].mean() - .012   # starts just below the nostril, not in it
    X = Pv[:, 0]; Z = Pv[:, 2]; front_ = Pv[:, 1] < np.percentile(Pv[:, 1], 45)
    reg = (X > ax_ * .75) & (X < mx_ + .02) & (Z < zt) & (Z > zb) & front_ & m
    fe = np.clip(np.minimum.reduce([(X - ax_ * .75) / .006, (mx_ + .02 - X) / .008, (zt - Z) / .004, (Z - zb) / .008]), 0, 1)
    src = np.nonzero((X < 0) & front_ & m)[0]; tree = cKDTree(Pv[src] * np.array((-1, 1, 1)))
    tg = np.nonzero(reg)[0]; _, j = tree.query(Pv[tg])
    ratio = np.clip(np.clip(detf[src[j]], .7, 1.3) / np.clip(detf[tg], .7, 1.3), .75, 1.08)   # a fold is a shadow: mostly darkening
    colr[tg] *= (1 + (ratio - 1) * fe[tg])[:, None]
    print('fold mirrored onto', len(tg), 'texels')
    # the plain tone for skin the photos don't reach (neck, body, the top of the forehead): the middle value of her whole face as
    # the front photo saw it, cheeks, forehead and chin together (25 Dec: it had been taken from a band of cheek only, which ran
    # pinker than the rest and left a join at the jaw and a pale patch at the hairline)
    tone = np.median(colr[m & (front_w > .5) & (Pv[:, 2] > chin_z + .015) & (Pv[:, 2] < eye_z + .045)], 0)
    out = np.zeros((TEX, TEX, 3), np.float32); cov = np.zeros((TEX, TEX), np.float32)
    out[idx] = np.where(m[:, None], colr, tone); cov[idx] = np.clip(wsum * 1.6, 0, 1) ** 1.5
    # 25 Dec 2026 (yellow under her eyes and at the temples, pink elsewhere, read as blotches once on the head): even the broad
    # drifts of hue across the face. Only the slow change of colour (not brightness, not any fine detail) is pulled most of the
    # way toward her face's middle colour, so freckles, lips, veins and shading all stay.
    lab = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); cm = (cov > .3).astype(np.float32)
    lipz = np.zeros((TEX, TEX), np.float32); lz = (np.abs(Pv[:, 2] - P[mv[14], 2]) < .014) & (np.abs(Pv[:, 0]) < .032); lipz[idx] = lz   # the lips keep their own colour
    keepc = 1 - np.clip(cv2.GaussianBlur(lipz, (0, 0), 6) * 1.5, 0, 1)
    for ch in (1, 2):
        low = cv2.GaussianBlur(lab[..., ch] * cm, (0, 0), 28) / np.maximum(cv2.GaussianBlur(cm, (0, 0), 28), 1e-3)
        med = np.median(lab[..., ch][cm > .5]); lab[..., ch] -= float(os.environ.get('PEC_EVEN', '.55')) * (low - med) * cm * keepc
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    tone = np.median(out[(cov > .8)], 0)
    # fill the gutters between pieces of the map with the nearest colour, so filtering at the seams doesn't pull in black
    # grow colour outward ring by ring as the average of the covered neighbours (a max-filter here picked the brightest, leaving
    # pale specks under the nostrils)
    fill = out.copy(); have = (cov > .05).astype(np.float32); k3 = np.ones((3, 3), np.float32)
    for _ in range(14):
        sm = cv2.filter2D(fill * have[..., None], -1, k3); cnt = cv2.filter2D(have, -1, k3)
        nw = (cnt > 0) & (have == 0); fill[nw] = sm[nw] / cnt[nw, None]; have[nw] = 1
    # small gaps the photos didn't reach (under a nostril, in a crease) take the colour grown in from around them, not the body tone
    cov = np.maximum(cov, cv2.morphologyEx(cov, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))))
    alpha = np.where(valid, cov, cv2.dilate(cov, np.ones((9, 9), np.uint8)))
    rgba = np.dstack([np.clip(fill, 0, 255), alpha * 255]).astype(np.uint8)
    cv2.imwrite(os.path.join(WD, 'face-albedo.png'), rgba)
    # 26 Dec 2026: her own fine relief. The photos were taken in soft, even light, so what is left when the broad colour is
    # taken out of them is mostly the shading of real creases: the folds of her upper lids, the lines of her forehead, the
    # corners of her eyes and mouth. Kept as a small grey map (mid-grey = level) for the skin to use as relief.
    g_ = cv2.cvtColor(np.clip(fill, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    det = cv2.GaussianBlur(g_, (0, 0), 1.0) - cv2.GaussianBlur(g_, (0, 0), 7.0)
    det *= cv2.erode((cov > .6).astype(np.float32), np.ones((25, 25), np.uint8))          # none at the edge of what the photos cover
    cv2.imwrite(os.path.join(WD, 'face-detail.png'), np.clip(det / 14. * 127 + 128, 0, 255).astype(np.uint8))
    # 25 Dec 2026: where her lips, upper lip, cheek apples and under-eyes are in the face map, for the skin to tint (a Victorian
    # rosiness when she is well; bluer lips and mauve under the eyes when she is not). Found on her front photo, carried to the map.
    pf, _, Rf, _ = view_px(Pv, 'front'); pf = pf + np.concatenate([tps(pf[i:i + 200000]) for i in range(0, len(pf), 200000)])
    ffront = np.clip(((Nv @ Rf.T) @ VIEW_AXES['front'][1] - .15) / .25, 0, 1)
    fp = np.array(M['front_photo']); Hf, Wf = flatten(os.path.join(WD, 'photos', 'front.png'))[1].shape; fw_ = float(np.linalg.norm(fp[234] - fp[454]))
    def poly(rings):
        c_ = np.zeros((Hf, Wf), np.uint8)
        for r_ in rings: cv2.fillPoly(c_, [fp[r_].round().astype(np.int32)], 255)
        return c_.astype(np.float32) / 255
    up = poly([[61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191, 78]])
    lo = poly([[61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95, 78]])
    lips = cv2.GaussianBlur(np.maximum(up, lo), (0, 0), fw_ * .006); up = cv2.GaussianBlur(up, (0, 0), fw_ * .006)
    yy, xx = np.mgrid[0:Hf, 0:Wf].astype(np.float32); cheeks = np.zeros((Hf, Wf), np.float32)
    for a_, b_ in ((50, 205), (280, 425)):
        c_ = (fp[a_] + fp[b_]) / 2; cheeks += np.exp(-(((xx - c_[0]) / (fw_ * .1)) ** 2 + ((yy - c_[1]) / (fw_ * .085)) ** 2))
    ue = np.zeros((Hf, Wf), np.uint8)
    for ring in ([33, 7, 163, 144, 145, 153, 154, 155, 133], [263, 249, 390, 373, 374, 380, 381, 382, 362]):
        top = fp[ring] + (0, fw_ * .012); bot = (fp[ring] + (0, fw_ * .085))[::-1]; cv2.fillPoly(ue, [np.vstack([top, bot]).round().astype(np.int32)], 255)
    ue = cv2.GaussianBlur(ue.astype(np.float32) / 255, (0, 0), fw_ * .018)
    # (Marie, 25 Dec, the last phase) the whole orbit of each eye, not only under it, and the hollow under each cheekbone
    orbit = np.zeros((Hf, Wf), np.float32); hollow = np.zeros((Hf, Wf), np.float32); opening = np.zeros((Hf, Wf), np.uint8)
    for ring in ([33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]):
        c_ = fp[ring].mean(0); w_ = float(np.ptp(fp[ring][:, 0]))
        orbit += np.clip(1.25 - np.hypot((xx - c_[0]) / (w_ * .82), (yy - c_[1] - w_ * .04) / (w_ * .6)), 0, 1)
        cv2.fillPoly(opening, [fp[ring].round().astype(np.int32)], 255)
    orbit = np.clip(orbit * 1.6, 0, 1) * (1 - cv2.GaussianBlur(cv2.dilate(opening, np.ones((7, 7), np.uint8)).astype(np.float32) / 255, (0, 0), 2))
    orbit = cv2.GaussianBlur(orbit, (0, 0), fw_ * .012)
    for a_, b_ in ((147, 207), (376, 427)):
        c_ = (fp[a_] + fp[b_]) / 2; hollow += np.exp(-(((xx - c_[0]) / (fw_ * .06)) ** 2 + ((yy - c_[1]) / (fw_ * .1)) ** 2))
    for nm, chans in (('face-zones-a.png', (lips, up, cheeks)), ('face-zones-b.png', (ue, orbit, hollow))):
        z_ = np.zeros((TEX, TEX, 3), np.float32)
        for k_, c_ in enumerate(chans): z_[..., k_][idx] = sample(c_[..., None].repeat(3, 2) * 255, pf[:, 0], pf[:, 1])[:, 0] * ffront
        z_ = np.maximum(z_, cv2.dilate(z_, np.ones((5, 5), np.uint8)) * (~valid)[..., None])
        cv2.imwrite(os.path.join(WD, nm), np.clip(z_, 0, 255).astype(np.uint8))
    print('zones written', flush=True)
    json.dump({'tone_bgr': tone.tolist()}, open(os.path.join(WD, 'face-tone.json'), 'w'))
    print('project done; tone', tone.round(1))

# --------------------------------------------------------------------------------------------- a look at it
def eye_place(P, mv, fp, F_):
    """her iris centre in each eye opening, from the front photo: (dx, dz) in metres from the lid middle, per side (19 Dec: the
    eyeballs had stayed at the base head's side-to-side position while the openings moved, leaving one lid standing off)"""
    import cv2
    ph, _ = flatten(os.path.join(WD, 'photos', 'front.png')); lum = cv2.cvtColor(ph, cv2.COLOR_BGR2GRAY).astype(float)
    s_ = math.exp(F_['poses']['front'][3]); out = {}
    xs = np.sign((fp[263, 0] - fp[33, 0]) / (P[mv[263], 0] - P[mv[33], 0]))        # photo x to head x
    for side, ring, up, lo, a, b in (('L', [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466], 386, 374, 263, 362),
                                     ('R', [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], 159, 145, 33, 133)):
        m = np.zeros(lum.shape, np.uint8); cv2.fillPoly(m, [fp[ring].round().astype(np.int32)], 255); ins = m > 0
        t = np.percentile(lum[ins], 35); yy, xx = np.nonzero(ins & (lum < t)); ic = np.array((xx.mean(), yy.mean()))
        mx = (fp[a, 0] + fp[b, 0]) / 2; my = (fp[up, 1] + fp[lo, 1]) / 2
        out[side] = ((ic[0] - mx) / s_ * xs, (my - ic[1]) / s_, (P[mv[a], 0] + P[mv[b], 0]) / 2)
    return out

def eye_settings(body):
    """her eyes from the front photo (an audit on 18 Dec found the eyeballs sitting 0.4-1.6 mm proud of the lids, which gave the
    staring look, and the irises too pale): each eyeball is set back so its front sits 0.8 mm behind the lid line and raised or
    lowered so the iris sits where hers does in the opening; the iris takes her own colours, centre to rim. Saved to eyes.json."""
    import cv2
    from mathutils import Vector
    F_, P = fitted_points(); M = json.load(open(os.path.join(WD, 'marks.json'))); mv = np.array(M['mesh_verts']); fp = np.array(M['front_photo'])
    ph, _ = flatten(os.path.join(WD, 'photos', 'front.png')); lum = cv2.cvtColor(ph, cv2.COLOR_BGR2GRAY).astype(float); s_ = math.exp(F_['poses']['front'][3])
    offsets = {}; iris_px = []
    for side, hp, ring, up, lo in (('L', 'l-eye', [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466], 386, 374),
                                   ('R', 'r-eye', [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], 159, 145)):
        pts = body.helper(hp); c = sum(pts, Vector()) / len(pts); r = max((p - c).length for p in pts) * .945
        mid = (P[mv[up]] + P[mv[lo]]) / 2
        m = np.zeros(lum.shape, np.uint8); cv2.fillPoly(m, [fp[ring].round().astype(np.int32)], 255); ins = m > 0
        t = np.percentile(lum[ins], 35); yy, xx = np.nonzero(ins & (lum < t)); ic = np.array((xx.mean(), yy.mean()))
        her_up = ((fp[up, 1] + fp[lo, 1]) / 2 - ic[1]) / s_                      # her iris centre above her lid middle (m)
        dz = (mid[2] + her_up) - c.z; dy = (mid[1] + float(os.environ.get('PEC_EYE_DEPTH', '.0010'))) - (c.y - r)
        ep = eye_place(P, mv, fp, F_)[side]; dx = (ep[2] + ep[0]) - c.x               # centred where her iris sits, side to side
        offsets[side] = (float(dx), float(dy), float(dz))
        # her iris, centre to rim, in 12 rings (the brightest tenth, the window's reflection, left out)
        R_ = .215 * np.ptp(fp[ring][:, 0]); yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
        d = np.hypot(xx - ic[0], yy - ic[1]) / R_
        sel = ins & (d > .35) & (d < .85); px_ = ph[sel].astype(float); l_ = px_.mean(1)
        iris_px.extend(px_[(l_ > np.percentile(l_, 50)) & (l_ < np.percentile(l_, 92))])
    # (laying measured rings out as the iris picked up lid shadow, lashes and the pupil's edge; the iris body is its lighter
    # half, between the pupil and the dark rim, minus the window's glint)
    body_c = np.median(np.array(iris_px), 0)[::-1]
    # the photo's warm light greys the iris down, so its lightness is kept and her blue-grey hue (read off the clearest iris
    # pixels, about red 1 : green 1.06 : blue 1.16) put back
    body_c = body_c.mean() * 1.05 * np.array((.93, .99, 1.08))
    iris = tuple(float(x) for x in (np.clip(body_c, 0, 255) / 255) ** 2.2)
    # the caruncle, the small pink mound that fills each inner corner (19 Dec: opening the inner corners left a dark pocket where the
    # eyeball doesn't reach): just inside each corner, a little behind the lid edge
    car = {}
    for side, ic, oc in (('L', 362, 263), ('R', 133, 33)):
        q = P[mv[ic]]; o_ = P[mv[oc]]; toward = (o_ - q) / np.linalg.norm(o_ - q)
        car[side] = [float(v) for v in (q + toward * .0022 + np.array([0, .0009, -.0001]))]      # (Marie, 26 Dec: "surprisingly deep tear ducts") nearer the surface and fuller, so the corner is a small pink mound, not a hole
    json.dump({'offsets': offsets, 'iris': iris, 'caruncle': car}, open(os.path.join(WD, 'eyes.json'), 'w'))
    print('eyes:', {k: tuple(round(a * 1000, 1) for a in v) for k, v in offsets.items()}, 'mm; iris rgb', body_c.round(), flush=True)
    return {'offsets': offsets, 'iris': iris, 'caruncle': car}

def look():
    from room3d import area
    import bpy
    from mathutils import Vector
    s, body = blender_body(fitted_targets())
    dress_head(s, body)
    finish_look(s, body)

def dress_head(s, body, hair=None):
    """her skin with the face map, her eyes, and (PEC_HAIR2 / PEC_HAIR, or hair='gibson') her hair, on a fitted body; shared by
    look() and the costume builds (costume_tour.py)"""
    import bpy, char_mh as CM
    o = body.obj; uvn = face_uv(body)
    if hair in ('gibson', 'chignon'): os.environ['PEC_HAIR2'] = '1'; os.environ['PEC_HAIRSTYLE'] = hair
    tone = json.load(open(os.path.join(WD, 'face-tone.json')))['tone_bgr']; tl = tuple((c / 255) ** 2.2 for c in (tone[2], tone[1], tone[0]))
    m = bpy.data.materials.new('skin'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    ft = N.new('ShaderNodeTexImage'); ft.image = bpy.data.images.load(os.environ.get('PEC_FACEMAP', os.path.join(WD, 'face-albedo.png'))); ft.interpolation = 'Cubic'; ft.extension = 'EXTEND'
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = uvn; L(uv.outputs['UV'], ft.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = tl + (1,)
    L(ft.outputs['Alpha'], mx.inputs['Factor']); L(ft.outputs['Color'], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    import makeup_map as MM                                          # Marie's hand-painted makeup (makeup_map.py), on the skin
    tint = MM.makeup_tint(WD)
    if tint:
        pu = N.new('ShaderNodeUVMap'); pu.uv_map = MM.paint_uv(body)
        mt = N.new('ShaderNodeTexImage'); mt.image = bpy.data.images.load(tint); mt.image.colorspace_settings.name = 'Non-Color'
        mt.interpolation = 'Cubic'; mt.extension = 'EXTEND'; L(pu.outputs['UV'], mt.inputs['Vector'])
        x4 = N.new('ShaderNodeVectorMath'); x4.operation = 'SCALE'; x4.inputs['Scale'].default_value = 4.
        L(mt.outputs['Color'], x4.inputs[0])
        mm = N.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1.
        L(mx.outputs[2], mm.inputs[6]); L(x4.outputs['Vector'], mm.inputs[7])
        L(mm.outputs[2], b.inputs['Base Color'])
    # 25 Dec 2026 (Marie: improve the skin; it read as wax, and the body as one flat colour against the photographed face):
    # skin that light goes into, that isn't one colour, and that has a surface.
    src = b.inputs['Base Color'].links[0].from_socket
    geo = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord')
    def noise(scale, detail=2., rough=.5):
        n_ = N.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = scale; n_.inputs['Detail'].default_value = detail; n_.inputs['Roughness'].default_value = rough
        L(tc.outputs['Object'], n_.inputs['Vector']); return n_
    def ramp(sock, lo, hi, a, b_):
        r_ = N.new('ShaderNodeMapRange'); r_.inputs['From Min'].default_value = lo; r_.inputs['From Max'].default_value = hi
        r_.inputs['To Min'].default_value = a; r_.inputs['To Max'].default_value = b_; L(sock, r_.inputs['Value']); return r_.outputs['Result']
    def mixc(kind, fac, c1, c2):
        x_ = N.new('ShaderNodeMix'); x_.data_type = 'RGBA'; x_.blend_type = kind
        if isinstance(fac, (int, float)): x_.inputs['Factor'].default_value = fac
        else: L(fac, x_.inputs['Factor'])
        for sock, v in ((x_.inputs[6], c1), (x_.inputs[7], c2)):
            if isinstance(v, tuple): sock.default_value = v
            else: L(v, sock)
        return x_.outputs[2]
    notface = N.new('ShaderNodeMath'); notface.operation = 'SUBTRACT'; notface.inputs[0].default_value = 1.; L(ft.outputs['Alpha'], notface.inputs[1])
    # 1. off the photographed face the skin was one flat colour: broad, soft mottling (blood nearer the surface here, less there)
    mot = ramp(noise(9., 3., .6).outputs['Fac'], .3, .7, 0., 1.)
    mfac = N.new('ShaderNodeMath'); mfac.operation = 'MULTIPLY'; L(notface.outputs[0], mfac.inputs[0]); mfac.inputs[1].default_value = .5
    col = mixc('MIX', mfac.outputs[0], src, mixc('MIX', mot, (tl[0] * 1.06, tl[1] * .9, tl[2] * .86, 1), (tl[0] * .97, tl[1] * 1.03, tl[2] * 1.02, 1)))
    # 2. freckles across the shoulders, chest and arms, as she has: small soft specks, thinning out, none on the photographed face
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 420.; L(tc.outputs['Object'], vor.inputs['Vector'])
    speck = ramp(vor.outputs['Distance'], .0, .32, 1., 0.)
    patch = ramp(noise(14., 2., .5).outputs['Fac'], .45, .7, 0., 1.)
    sepz = N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], sepz.inputs[0])
    ffac = N.new('ShaderNodeMath'); ffac.operation = 'MULTIPLY'; L(speck, ffac.inputs[0]); L(patch, ffac.inputs[1])
    ff2 = N.new('ShaderNodeMath'); ff2.operation = 'MULTIPLY'; L(ffac.outputs[0], ff2.inputs[0]); L(notface.outputs[0], ff2.inputs[1])
    ff3 = N.new('ShaderNodeMath'); ff3.operation = 'MULTIPLY'; L(ff2.outputs[0], ff3.inputs[0]); ff3.inputs[1].default_value = float(os.environ.get('PEC_FRECKLES', '.45'))
    col = mixc('MIX', ff3.outputs[0], col, (tl[0] * .62, tl[1] * .5, tl[2] * .42, 1))
    # 2b. (Marie, 25 Dec) her lips, cheeks and under-eyes, and her two states. PEC_SKIN=unwell is Petunia when she has let her
    # potions lapse: not strikingly undead, the first hints of it.
    unwell = os.environ.get('PEC_SKIN', '') == 'unwell'
    uk = float(os.environ.get('PEC_UNWELL', '1.7')) if unwell else 1.        # how far gone she is: 1 is barely there, 1.7 is noticeable, 2.4 is plain to anyone (still not a corpse)
    def zone(fname, ch):
        zp = os.path.join(WD, fname)
        if not os.path.exists(zp): return None
        zt = N.new('ShaderNodeTexImage'); zt.image = bpy.data.images.load(zp, check_existing=True); zt.image.colorspace_settings.name = 'Non-Color'
        zt.interpolation = 'Cubic'; zt.extension = 'EXTEND'; L(uv.outputs['UV'], zt.inputs['Vector'])
        sp = N.new('ShaderNodeSeparateColor'); L(zt.outputs['Color'], sp.inputs[0]); return sp.outputs[ch]       # the PNG is written B, G, R
    def times(sock, k):
        t_ = N.new('ShaderNodeMath'); t_.operation = 'MULTIPLY'; L(sock, t_.inputs[0])
        if isinstance(k, (int, float)): t_.inputs[1].default_value = k
        else: L(k, t_.inputs[1])
        return t_.outputs[0]
    def pallor(col):
        hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = float(os.environ.get('PEC_PALLOR_SAT', str(.8 - .07 * (uk - 1)) if unwell else '.94')); hs.inputs['Value'].default_value = 1.02
        L(col, hs.inputs['Color']); return mixc('MIX', (.09 + .04 * (uk - 1)) if unwell else .035, hs.outputs['Color'], (.74, .78, .88, 1))
    if unwell: col = pallor(col)
    z_lips, z_up, z_cheek, z_ue = zone('face-zones-a.png', 'Blue'), zone('face-zones-a.png', 'Green'), zone('face-zones-a.png', 'Red'), zone('face-zones-b.png', 'Blue')
    z_orbit, z_hollow = zone('face-zones-b.png', 'Green'), zone('face-zones-b.png', 'Red')
    if z_lips is not None:
        if not unwell:
            col = mixc('MIX', times(z_lips, .3), col, (.56, .16, .19, 1))            # a Victorian rosiness to the lips
            col = mixc('MIX', times(z_up, .34), col, (.36, .09, .13, 1))                 # the upper lip a shade deeper, so it shows
            col = mixc('MIX', times(z_cheek, .17), col, (.8, .34, .36, 1))              # a pinch of bloom on the apples of the cheeks
        else:
            col = mixc('MIX', times(z_lips, min(.9, .42 * uk)), col, (.33, .25, .5, 1))              # her lips go a little blue
            col = mixc('MIX', times(z_up, min(.6, .16 * uk)), col, (.22, .14, .3, 1))
            col = mixc('MIX', times(z_ue, min(.85, .34 * uk)), col, (.4, .27, .5, 1))                # the shadows under her eyes turn mauve
    if unwell:
        ez = sum((v.z for v in body.helper('l-eye')), 0.) / len(body.helper('l-eye'))
        def vedge(scale, warp):
            wn = noise(scale * .35, 2., .5); wv = N.new('ShaderNodeMix'); wv.data_type = 'VECTOR'; wv.inputs['Factor'].default_value = warp
            L(tc.outputs['Object'], wv.inputs[4]); L(wn.outputs['Color'], wv.inputs[5])
            v_ = N.new('ShaderNodeTexVoronoi'); v_.feature = 'DISTANCE_TO_EDGE'; v_.inputs['Scale'].default_value = scale; L(wv.outputs[1], v_.inputs['Vector']); return v_.outputs['Distance']
        upz = ramp(sepz.outputs['Z'], ez - .22, ez - .16, 0., 1.)                        # the face and neck, down to the collarbones
        lowz = N.new('ShaderNodeMath'); lowz.operation = 'SUBTRACT'; lowz.inputs[0].default_value = 1.; L(upz, lowz.inputs[1])
        # faint blue veining beginning to show on the face and neck: a branching net, most of it hidden, a few stretches showing
        # winding lines without junctions (the level lines of a soft noise), not a net of cells: a net read as cracked china
        def wind(scale, width):
            ab = N.new('ShaderNodeMath'); ab.operation = 'SUBTRACT'; L(noise(scale, 1.5, .4).outputs['Fac'], ab.inputs[0]); ab.inputs[1].default_value = .5
            ab2 = N.new('ShaderNodeMath'); ab2.operation = 'ABSOLUTE'; L(ab.outputs[0], ab2.inputs[0]); return ramp(ab2.outputs[0], .0, width, 1., 0.)
        vmax = N.new('ShaderNodeMath'); vmax.operation = 'MAXIMUM'; L(wind(13., .012), vmax.inputs[0]); L(times(wind(31., .014), .7), vmax.inputs[1]); vein = vmax.outputs[0]
        vshow = ramp(noise(8., 2., .5).outputs['Fac'], .44, .58, 0., 1.)
        # (Marie, 25 Dec) the veining carries on down the body where veins show naturally: the inner arms and inner thighs
        # (skin that faces in toward the body's middle), and more lightly across the chest and the front of the torso
        sepn = N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sepn.inputs[0])
        sgn = N.new('ShaderNodeMath'); sgn.operation = 'SIGN'; L(sepz.outputs['X'], sgn.inputs[0])
        absx = N.new('ShaderNodeMath'); absx.operation = 'ABSOLUTE'; L(sepz.outputs['X'], absx.inputs[0])
        medial = times(ramp(times(sepn.outputs['X'], sgn.outputs[0]), -.15, -.75, 0., 1.), ramp(absx.outputs[0], .06, .14, 0., 1.))
        front = ramp(sepn.outputs['Y'], -.3, -.9, 0., .5)
        bm_ = N.new('ShaderNodeMath'); bm_.operation = 'MAXIMUM'; L(times(medial, .95), bm_.inputs[0]); L(front, bm_.inputs[1])
        vz = N.new('ShaderNodeMath'); vz.operation = 'ADD'; vz.use_clamp = True; L(upz, vz.inputs[0]); L(times(bm_.outputs[0], lowz.outputs[0]), vz.inputs[1])
        vf = times(times(times(vein, vshow), vz.outputs[0]), min(.95, float(os.environ.get('PEC_VEINS', '.5')) * uk))
        if z_lips is not None:
            nl = N.new('ShaderNodeMath'); nl.operation = 'SUBTRACT'; nl.inputs[0].default_value = 1.; L(z_lips, nl.inputs[1]); vf = times(vf, nl.outputs[0])
        col = mixc('MIX', vf, col, (.14, .27, .58, 1))
        # livor: a very faint purplish mottling on the large surfaces (chest, arms, back, thighs), in soft patches with a marbled edge
        blot = ramp(noise(6.5, 4., .6).outputs['Fac'], .4, .58, 0., 1.)        # soft, uneven patches are the body of it
        marb = times(ramp(vedge(11., .3), .0, .35, 1., .72), ramp(noise(20., 2., .5).outputs['Fac'], .3, .7, .78, 1.))   # a broken, lacy darkening inside them (a clean net of lines read as a giraffe's hide)
        # plainer than before (Marie: still very faint to the naked eye), and a touch of it on the face and neck too, so they match
        lz = N.new('ShaderNodeMath'); lz.operation = 'ADD'; L(lowz.outputs[0], lz.inputs[0]); L(times(upz, .32), lz.inputs[1])
        lf = times(times(times(blot, marb), lz.outputs[0]), min(.95, float(os.environ.get('PEC_LIVOR', '.56')) * uk))
        # (Marie, 25 Dec: heavy near one armpit) the thick patches come down by about half, the light mottling goes up by 8%:
        # below about a third it is simply a little stronger; above that it rises only a quarter as fast
        soft = N.new('ShaderNodeMath'); soft.operation = 'MULTIPLY_ADD'; L(lf, soft.inputs[0]); soft.inputs[1].default_value = .45; soft.inputs[2].default_value = max(.1, .2 + .09 * (uk - 1.7))      # the in-between: thick patches down by about a third at the usual level, heavier as she gets worse
        lmin = N.new('ShaderNodeMath'); lmin.operation = 'MINIMUM'; L(times(lf, 1.08), lmin.inputs[0]); L(soft.outputs[0], lmin.inputs[1]); lf = lmin.outputs[0]
        if z_lips is not None: lf = times(lf, nl.outputs[0])
        col = mixc('MIX', lf, col, (.3, .11, .36, 1))
    if unwell and uk > 1.75:
        print('clavicle joints', [tuple(round(c, 3) for c in body.joint(j)) for j in ('clavicle.L', 'shoulder01.L')], 'eye z', round(sum((v.z for v in body.helper('l-eye')), 0.) / len(body.helper('l-eye')), 3), flush=True)
        # (Marie, 25 Dec) in the last phase the mauve takes the whole orbit of each eye, and a touch of it settles in the hollows
        # under the cheekbones and along the collarbones. It comes in between the usual level (1.7, none) and 2.4 (all of it).
        late = min(1., (uk - 1.7) / .7)
        if z_orbit is not None:
            col = mixc('MIX', times(z_orbit, .5 * late), col, (.36, .22, .46, 1))
            col = mixc('MIX', times(z_hollow, .26 * late), col, (.36, .2, .44, 1))
        def near_line(A, B, lo, hi):          # how near a point of skin is to the line A-B, seen from the front (x and z only)
            ax, az = A; bx, bz = B[0] - A[0], B[1] - A[1]; l2 = bx * bx + bz * bz
            def m(op, a, b_=None, c=None):
                n_ = N.new('ShaderNodeMath'); n_.operation = op
                for k_, v in enumerate((a, b_, c)):
                    if v is None: continue
                    if isinstance(v, (int, float)): n_.inputs[k_].default_value = v
                    else: L(v, n_.inputs[k_])
                return n_.outputs[0]
            px, pz = m('SUBTRACT', sepz.outputs['X'], ax), m('SUBTRACT', sepz.outputs['Z'], az)
            t_ = m('DIVIDE', m('ADD', m('MULTIPLY', px, bx), m('MULTIPLY', pz, bz)), l2); tn = N.new('ShaderNodeClamp'); L(t_, tn.inputs['Value']); t_ = tn.outputs[0]
            dx, dz = m('SUBTRACT', px, m('MULTIPLY', t_, bx)), m('SUBTRACT', pz, m('MULTIPLY', t_, bz))
            return ramp(m('SQRT', m('ADD', m('MULTIPLY', dx, dx), m('MULTIPLY', dz, dz))), lo, hi, 1., 0.)
        clav = None
        for sd in ('L', 'R'):
            a_, b_ = body.joint('clavicle.' + sd), body.joint('shoulder01.' + sd)
            b_ = a_ + (b_ - a_) * 2.1                                                  # the joint pair spans only the inner third; the bone runs on out to the shoulder
            nl_ = near_line((a_.x, a_.z + .014), (b_.x, b_.z + .014), .006, .035)      # the hollow lies just above the bone
            if clav is None: clav = nl_
            else:
                mxn = N.new('ShaderNodeMath'); mxn.operation = 'MAXIMUM'; L(clav, mxn.inputs[0]); L(nl_, mxn.inputs[1]); clav = mxn.outputs[0]
        sn_ = N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sn_.inputs[0])
        col = mixc('MIX', times(times(clav, ramp(sn_.outputs['Y'], -.2, -.7, 0., 1.)), .55 * late), col, (.36, .2, .44, 1))
    # 3. a faint pallor (the character brief): a little colour taken out, a touch cooler, everywhere alike so face and body agree.
    # When she is unwell it goes on first (below), so the blues and purples laid over it keep their colour.
    if not unwell: col = pallor(col)
    L(col, b.inputs['Base Color'])
    # 4. light goes into skin and comes back redder: more of it than before, at skin's own depths
    b.inputs['Subsurface Weight'].default_value = .32; b.inputs['Subsurface Radius'].default_value = (.012, .0055, .0035)
    try: b.inputs['Subsurface Scale'].default_value = .6
    except Exception: pass
    # 5. a surface: pores and fine creases as a bump, and a sheen that varies (a little oilier in places), not one even gloss
    pores = noise(2600., 2., .6); wr = noise(700., 3., .7)
    hmix = N.new('ShaderNodeMath'); hmix.operation = 'ADD'; L(pores.outputs['Fac'], hmix.inputs[0]); L(wr.outputs['Fac'], hmix.inputs[1])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .22; bump.inputs['Distance'].default_value = .0004
    L(hmix.outputs[0], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    dp = os.path.join(WD, 'face-detail.png'); dk = float(os.environ.get('PEC_DETAIL', '1'))
    if os.path.exists(dp) and dk > 0:
        # her own creases, from her photos (see project): dark in the photo = a little deeper
        dt = N.new('ShaderNodeTexImage'); dt.image = bpy.data.images.load(dp, check_existing=True); dt.image.colorspace_settings.name = 'Non-Color'
        dt.interpolation = 'Cubic'; dt.extension = 'EXTEND'; L(uv.outputs['UV'], dt.inputs['Vector'])
        b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = min(1., .55 * dk); b2.inputs['Distance'].default_value = .0011 * dk
        L(dt.outputs['Color'], b2.inputs['Height']); L(bump.outputs['Normal'], b2.inputs['Normal']); L(b2.outputs['Normal'], b.inputs['Normal'])
    L(ramp(noise(40., 2., .5).outputs['Fac'], .3, .7, .42, .58), b.inputs['Roughness'])
    try: b.inputs['Specular IOR Level'].default_value = .42
    except Exception: pass
    if os.environ.get('PEC_UVPASS'):   # checking: each pixel shows which texel it sees (red, green = u, v), unlit, as EXR
        for l_ in list(b.inputs['Base Color'].links): nt.links.remove(l_)
        sep = N.new('ShaderNodeSeparateXYZ'); L(uv.outputs['UV'], sep.inputs[0]); cmb = N.new('ShaderNodeCombineColor')
        L(sep.outputs['X'], cmb.inputs[0]); L(sep.outputs['Y'], cmb.inputs[1]); em_ = N.new('ShaderNodeEmission'); L(cmb.outputs[0], em_.inputs[0])
        L(em_.outputs[0], N['Material Output'].inputs['Surface']); s.view_settings.view_transform = 'Standard'
        s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.render.filter_size = .01
    o.data.materials.clear(); o.data.materials.append(m)
    CM.PUPIL = .125                                                             # her pupils are small in daylight
    es = eye_settings(body)
    # (Marie, 25 Dec, second thought: "reverse the eye colours") the pale iris reads cold and the deep one warm, so each goes with
    # the complexion it suits: well, her eyes are a deeper blue-grey with a slightly wider pupil; unwell, they pale to an icy
    # grey-blue round a small hard pupil, which is where the feral look comes from now.
    if unwell:
        pk = min(1.45, 1 + .16 * uk); es['iris'] = (es['iris'][0] * pk * .9, es['iris'][1] * pk, es['iris'][2] * pk * 1.08); CM.PUPIL = .112
        drawn_face(body, uk)
    else:
        es['iris'] = tuple(c * .58 for c in es['iris']); CM.PUPIL = .13          # (26 Dec) nearer her own small daylight pupils
    CM.eyes(body, **es)
    if not os.environ.get('PEC_NO_FACEHAIR'):                      # her lashes and brows as real hairs (face_hair.py, 25 Dec 2026)
        import face_hair as FH
        if os.environ.get('PEC_DUMP'):
            for o_ in bpy.data.objects:
                if o_.type == 'MESH':
                    for sd_ in ('L', 'R'):
                        e_ = bpy.data.objects.get('eye' + sd_)
                        if e_ is None: continue
                        c_ = e_.matrix_world.translation; n_ = sum(1 for v in o_.data.vertices if (o_.matrix_world @ v.co - c_).length < .013)
                        print('DUMP', o_.name, 'verts within 13 mm of eye', sd_, ':', n_, 'of', len(o_.data.vertices), 'hidden' if o_.hide_render else 'shown')
        FH.lashes(body, WD, es, rot); FH.brows(body, WD, rot)
    if os.environ.get('PEC_HAIR2'):
        # the new hair (19 Dec): a Gibson girl updo groomed with Blender's own procedural hair tools (hair_gibson.py), and lashes
        import hair_gibson as HG
        HG.gibson(body, style=os.environ.get('PEC_HAIRSTYLE', 'gibson'))
    if os.environ.get('PEC_HAIR'):
        # Petunia's hair and lashes from the character code, for trying the face with them (19 Dec); her own brows are in the skin
        # from the photo, so the strand brows are left out unless PEC_BROWS is set
        browm = CM.hair_mat('brow', .45, .95, .35); lashm = CM.hair_mat('lash', .95, .2, .3)
        br_, la_ = CM.brows_lashes(body, browm, lashm)
        if br_ and not os.environ.get('PEC_BROWS'): bpy.data.objects.remove(br_)
        hm_ = CM.hair_mat('copper', .36, 1.0, .26, tint=(1, .9, .85), rnd_col=.18)
        CM.curls(body, hm_, hm_)

def drawn_face(body, k=1.7):
    """(Marie, 25 Dec) when Petunia is unwell her skin draws in: it hugs the bone a touch more under the cheekbones, at the
    temples and round the eye sockets. The skin is moved in along its own direction by a millimetre or three, in soft-edged
    areas found from her own face points, and nowhere near the lid edges or the lips. k is how unwell (1.7 is the usual)."""
    from mathutils import Vector
    import face_hair as FH
    M = json.load(open(os.path.join(WD, 'marks.json'))); fp = np.array(M['front_photo']); skin = FH.skin_from_photo(body, WD, rot)
    L_ = lambda i: skin(*fp[i])[0]          # each face point found on her skin through her front photo (a few of the points' own vertices are mismatched)
    spots = []                                                        # (centre, reach in metres, depth in metres at k = 1.7)
    for a, b_, tm, tr, lat in ((147, 207, 21, 119, 226), (376, 427, 251, 348, 446)):
        spots += [((L_(a) + L_(b_)) / 2, .04, .0038), (L_(tm), .03, .0017), (L_(tr), .018, .0012), (L_(lat) + np.array((0, .004, -.004)), .015, .0010)]
    me = body.obj.data; co = np.array([v.co[:] for v in me.vertices]); nr = np.array([v.normal[:] for v in me.vertices]); move = np.zeros(len(co))
    for c, R, dep in spots:
        d = np.linalg.norm(co - c, axis=1); move += np.where(d < R, (1 - (d / R) ** 2) ** 2, 0.) * dep * (k / 1.7)
    new = co - nr * move[:, None]
    keys = me.shape_keys.key_blocks if me.shape_keys else None
    for i in np.nonzero(move > 1e-6)[0]:
        me.vertices[i].co = Vector(new[i])
        if keys:
            for kb in keys: kb.data[i].co = kb.data[i].co + Vector(new[i] - co[i])
    me.update(); print('drawn face: moved', int((move > 1e-6).sum()), 'points, at most %.1f mm' % (move.max() * 1000), flush=True)

def finish_look(s, body):
    import bpy
    from room3d import area
    from mathutils import Vector
    le = sum(body.helper('l-eye'), Vector()) / len(body.helper('l-eye')); re = sum(body.helper('r-eye'), Vector()) / len(body.helper('r-eye'))
    mid = (le + re) / 2; tgt = Vector((0, mid.y + .03, mid.z - .04))
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.32, .32, .34, 1); w.inputs[1].default_value = .9
    key = area((-.6, -1.2, mid.z + .5), 30, 1.2, (1, .96, .92), rot=(.9, 0, -.45)); area((.9, -.8, mid.z + .1), 12, 1.2, (.95, .97, 1), rot=(1.3, 0, .9))
    rim = area((0, 1.2, mid.z + .3), 8, 1.2, (1, 1, 1), rot=(-1.2, 0, 0))
    if not os.environ.get('PEC_OLD_LIGHT'):
        # 26 Dec 2026, found while chasing a "second outline" on her irises (Marie): the room lamps are made invisible to shiny
        # surfaces (right for the rooms), so here nothing shiny was lit by the lamps at all. Her eyes mirrored only the flat grey
        # backdrop, a milky veil over the iris broken where her own nose and lids were reflected (the second outline), with no
        # catchlight; her hair, which is all sheen, was lit by the backdrop alone and looked like felt; her skin had no highlight.
        # Now the key and the rim light do light shiny things: a catchlight, a sheen on the hair, a highlight on the skin. The key
        # is a smaller box so the catchlight is a window, not a veil, and the backdrop is dimmed in reflections only.
        key.visible_glossy = True; key.data.size = .55; rim.visible_glossy = True
        # the backdrop is seen at full strength by the camera and by matt surfaces, and at a tenth of it in reflections: mirrored
        # at full strength it lay as a grey veil over each iris, broken where her own nose was mirrored instead (a dark crescent)
        nt_ = s.world.node_tree; lp = nt_.nodes.new('ShaderNodeLightPath'); mm_ = nt_.nodes.new('ShaderNodeMath'); mm_.operation = 'MULTIPLY_ADD'
        nt_.links.new(lp.outputs['Is Glossy Ray'], mm_.inputs[0]); mm_.inputs[1].default_value = -.82; mm_.inputs[2].default_value = .9      # .9 - .82 * glossy
        nt_.links.new(mm_.outputs[0], w.inputs[1])
    s.render.resolution_x, s.render.resolution_y = 700, 860; s.cycles.samples = int(os.environ.get('PEC_SAMPLES', '48'))      # PEC_SAMPLES: more for a final picture
    if os.environ.get('PEC_BUST'): tgt = tgt + Vector((0, 0, -.05))          # PEC_BUST: aim lower and stand further back, so the chest and shoulders show
    for name, d in ([] if os.environ.get('PEC_ONLY') else [v_ for v_ in [('front', Vector((0, -1, 0))), ('three-quarter', Vector((-.7, -.72, 0))), ('ref-angle', Vector((-.55, -.82, .2))), ('left', Vector((1, -.02, 0))), ('right', Vector((-1, -.02, 0)))] if not os.environ.get('PEC_VIEWS') or v_[0] in os.environ['PEC_VIEWS'].split(',')]):
        cd = bpy.data.cameras.new(name); cd.lens = 70; c = bpy.data.objects.new(name, cd); bpy.context.collection.objects.link(c)
        if os.environ.get('PEC_EYESCAM'):                                    # PEC_EYESCAM: both eyes and brows only, large enough to judge single lashes
            cd.lens = 215; tgt = Vector((0, mid.y, mid.z + .008)); s.render.resolution_x, s.render.resolution_y = 1400, 600
        c.location = tgt + d.normalized() * (1.0 if os.environ.get('PEC_BUST') else .75) + Vector((0, 0, 0 if os.environ.get('PEC_EYESCAM') else .02)); c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        s.render.filepath = os.path.join(WD, 'look-%s.png' % name); bpy.ops.render.render(write_still=True)
    if os.environ.get('PEC_HEADCAM'):
        # head-only close-ups for judging hair (19 Dec): front, three-quarter and back three-quarter, at a size where curls show
        hk_ = float(os.environ.get('PEC_HEADCAM_PX', 1.)); s.render.resolution_x, s.render.resolution_y = int(1000 * hk_), int(1100 * hk_)      # PEC_HEADCAM_PX=1.4 for the sharp finals
        hc_ = Vector((0, mid.y + .05, mid.z + .035))
        for nm, d in [v_ for v_ in (('front', Vector((0, -1, .08))), ('tq', Vector((-.62, -.78, .12))), ('back', Vector((.6, .75, .25))), ('side', Vector((-1, -.03, .05))))
                      if v_[0] in os.environ.get('PEC_HEADCAM_VIEWS', 'front,tq,back').split(',')]:
            cd = bpy.data.cameras.new('headcam'); cd.lens = 85; cd.clip_start = .01; c = bpy.data.objects.new('headcam', cd); bpy.context.collection.objects.link(c)
            hv_ = hc_ + Vector((0, .035, 0)) if nm == 'side' else hc_           # the side view centred further back, so the bun is in the picture
            c.location = hv_ + d.normalized() * (.72 if nm == 'side' else .62); c.rotation_euler = (hv_ - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
            s.render.filepath = os.path.join(WD, 'headcam-%s.png' % nm); bpy.ops.render.render(write_still=True)
        s.render.resolution_x, s.render.resolution_y = 700, 860
    if os.environ.get('PEC_EYECAM'):
        # close-ups of each eye from the front and from 35 degrees toward its outer side, for checking how the lids sit on the eyes
        s.render.resolution_x, s.render.resolution_y = 900, 600
        for side, ob in [v_ for v_ in (('right', 'eyeR'), ('left', 'eyeL')) if os.environ['PEC_EYECAM'] in ('1', v_[0])]:       # PEC_EYECAM=right or left: that eye only
            eo = bpy.data.objects[ob]; e_ = eo.matrix_world @ Vector((0, -.008, 0))      # just behind the front of the eyeball
            out_ = 1 if eo.matrix_world.translation.x > 0 else -1
            for nm, d in [v_ for v_ in (('front', Vector((0, -1, 0))), ('angle', Vector((out_ * .57, -.82, .05))), ('side', Vector((out_, -.08, 0)))) if not os.environ.get('PEC_EYEVIEWS') or v_[0] in os.environ['PEC_EYEVIEWS'].split(',')]:
                cd = bpy.data.cameras.new('eye'); cd.lens = 70; cd.clip_start = .005; c = bpy.data.objects.new('eye', cd); bpy.context.collection.objects.link(c)
                c.location = e_ + d.normalized() * .09; c.rotation_euler = (e_ - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
                s.render.filepath = os.path.join(WD, 'eyecam-%s-%s.png' % (side, nm)); bpy.ops.render.render(write_still=True)
        s.render.resolution_x, s.render.resolution_y = 700, 860
    # and each photo's own view: straight-on, the head turned and scaled as the fit found her in that photo, at the photo's size,
    # so the render can be laid beside the photo (or over it) one to one
    from mathutils import Matrix
    F_ = json.load(open(os.path.join(WD, 'fit.json'))); piv = np.array(F_['pivot'])
    for view in ([] if os.environ.get('PEC_PERSP_ONLY') else os.environ.get('PEC_ONLY', 'front,left,right').split(',')):
        _, mask = flatten(os.path.join(WD, 'photos', view + '.png')); H, W = mask.shape
        yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; s_ = math.exp(ls); R = rot(yaw, pitch, roll)
        Mw = np.eye(4); Mw[:3, :3] = R; Mw[:3, 3] = piv - R @ piv
        if view == 'front':   # every top-level object but cameras and lights (the skin hangs from the armature, so it's moved through that)
            orig = {ob.name: ob.matrix_world.copy() for ob in bpy.data.objects if ob.type not in ('CAMERA', 'LIGHT') and ob.parent is None}
        for ob in bpy.data.objects:
            if ob.name in orig: ob.matrix_world = Matrix(Mw.tolist()) @ orig[ob.name]
        ax, tw = VIEW_AXES[view]
        centre = piv + ax * ((W / 2 - tx) / s_) + np.array((0, 0, 1.)) * ((ty - H / 2) / s_)
        cd = bpy.data.cameras.new('o-' + view); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H) / s_
        c = bpy.data.objects.new('o-' + view, cd); bpy.context.collection.objects.link(c)
        c.location = Vector(tuple(centre + tw * 1.0)); c.rotation_euler = Vector(tuple(-tw)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        s.render.resolution_x, s.render.resolution_y = W, H
        s.render.filepath = os.path.join(WD, os.environ.get('PEC_OUT', 'look-o-%s.png') % view); bpy.ops.render.render(write_still=True)
    print('look done')

# --------------------------------------------------------------------------------------------- careful local corrections
def refine():
    """small, local corrections the sliders can't make, measured on her two profiles and averaged (Marie, 18 Dec: "very carefully
    and incrementally"): the chin a little lower (her lower lip to chin point is longer), and the slight outward arc of her nose
    bridge. Each is applied at PEC_REFINE (default 70%) of the measured difference, and written as refine.target"""
    import cv2
    amt = float(os.environ.get('PEC_REFINE', '.7'))
    rp = os.path.join(WD, 'refine.target')
    if os.path.exists(rp): os.remove(rp)                                      # measured against the fit alone
    F_, P = fitted_points(); M = json.load(open(os.path.join(WD, 'marks.json'))); piv = np.array(F_['pivot']); ch = np.array(F_['chain'])
    V0, body = base_shape(); Pb = P[body]
    meas = {}
    for view in ('left', 'right'):
        yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; R = rot(yaw, pitch, roll); s_ = math.exp(ls); fwd = -1 if view == 'left' else 1
        ey = PROFILE_PTS[view]['eye corner'][1]
        o = ortho((P[ch] - piv) @ R.T, view); hc = np.stack([o[:, 0] * s_ + tx, -o[:, 1] * s_ + ty], 1)
        e = np.array(M[view + '_edge'], float); win = lambda c: c[(c[:, 1] > ey - .06 * s_) & (c[:, 1] < ey + .14 * s_)]
        Lp = profile_landmarks(win(e), fwd, ey, s_); Lh = profile_landmarks(win(hc), fwd, ey, s_)
        chin = ((Lp['chin point'][1] - Lp['lower lip'][1]) - (Lh['chin point'][1] - Lh['lower lip'][1])) / s_
        # the bridge: her edge and the head's, as depth ahead of the line from the eye-level dip to the nose tip, at 10 steps
        def arc(curve, tip):
            c = curve[(curve[:, 1] > ey - 5) & (curve[:, 1] < tip[1])]; c = c[np.argsort(c[:, 1])]
            top = c[c[:, 1] < ey + .01 * s_]; nas = top[np.argmin(top[:, 0] * fwd)]; seg = c[c[:, 1] >= nas[1]]
            ab = tip - nas; n = np.array((-ab[1], ab[0])) / np.linalg.norm(ab); n = n if n[0] * fwd > 0 else -n
            t = ((seg - nas) @ ab) / (ab @ ab); dev = (seg - nas) @ n
            return np.interp(np.linspace(.1, .9, 9), t, dev) / s_
        meas[view] = (chin, arc(e, Lp['nose tip']) - arc(hc, Lh['nose tip']), (Lh['lips meet'][1] - Lp['lips meet'][1]) / s_)
    chin = np.mean([m[0] for m in meas.values()]) * amt; bridge = np.mean([m[1] for m in meas.values()], 0) * amt
    lipsup = np.mean([m[2] for m in meas.values()]) * amt * float(os.environ.get('PEC_LIPS', '.75'))
    print('lips meet higher by %.1f mm' % (lipsup * 1000))
    print('chin lower by %.1f mm; bridge forward by %s mm' % (chin * 1000, np.round(bridge * 1000, 1)))
    mv = np.array(M['mesh_verts']); ear_y = P[F_['anchors']['left'][1], 1]
    z_lips = (P[mv[13], 2] + P[mv[14], 2]) / 2; z_chin = P[mv[152], 2]
    delta = np.zeros_like(P); front = (Pb[:, 1] < ear_y) & (np.abs(Pb[:, 0]) < .08)
    # the chin: everything below the lips slides down, from nothing at the lips to the full amount at the chin's lowest point,
    # then back to nothing down the neck
    z = Pb[:, 2]; ramp = np.clip((z_lips - z) / max(z_lips - z_chin, 1e-3), 0, 1) * np.clip(1 - (z_chin - .01 - z) / .03, 0, 1)
    delta[body, 2] -= chin * ramp * front
    # the bridge: forward along the nose from the eye-level dip to the tip, the centre line fully, the sides less
    nas_z = P[mv[168], 2]; tip = P[mv[1]]
    t = np.clip((nas_z - z) / max(nas_z - tip[2], 1e-3), 0, 1); on = (z < nas_z + .004) & (z > tip[2] - .002) & (Pb[:, 1] < tip[1] + .03)
    fwd_amt = np.interp(t, np.linspace(.1, .9, 9), bridge) * np.exp(-(Pb[:, 0] / .009) ** 2) * on
    delta[body, 1] -= fwd_amt
    # where the lips meet: up, fully at the lip line, fading to nothing under the nose and under the lower lip
    z_sn = P[mv[2], 2]; z_sl = (z_lips + z_chin) / 2; mxw = np.abs(P[mv[[61, 291]], 0]).max() + .012
    lip = np.where(z >= z_lips, np.clip((z_sn - z) / max(z_sn - z_lips, 1e-3), 0, 1), np.clip((z - z_sl) / max(z_lips - z_sl, 1e-3), 0, 1))
    delta[body, 2] += lipsup * lip * np.clip(1 - (np.abs(Pb[:, 0]) - mxw) / .01, 0, 1) * front
    # Marie (18 Dec): her nose is "a tiny bit smaller and a tiny bit more curved down with a narrow tip" from the side: the nose,
    # from the eye-level dip to under it, shrinks toward its root by PEC_NOSE_SCALE and tips down by PEC_NOSE_TILT degrees there
    ns_ = float(os.environ.get('PEC_NOSE_SCALE', '.96')); tilt = math.radians(float(os.environ.get('PEC_NOSE_TILT', '2.5')))
    root = P[mv[168]]; nose = (z < root[2] + .003) & (z > z_sn - .004) & (np.abs(Pb[:, 0]) < .022) & (Pb[:, 1] < root[1] + .012)
    wN = np.clip(1 - (np.abs(Pb[:, 0]) - .012) / .01, 0, 1) * np.clip((z - (z_sn - .004)) / .004, 0, 1) * nose
    rel = (Pb + delta[body]) - root
    yz = rel[:, 1:] * ns_; ca, sa = math.cos(tilt), math.sin(tilt)                 # tip down: forward (-y) turns toward -z
    yz = np.stack([yz[:, 0] * ca - yz[:, 1] * sa * 0, yz[:, 1] * ca + yz[:, 0] * sa], 1)
    newp = rel.copy(); newp[:, 1:] = yz
    delta[body] += (newp - rel) * wN[:, None] * np.array((1, 1, 1))
    # Marie (18 Dec, pass 3) from the side: her nostril is shorter, rounder at the front, and runs straight back from the tip
    # rather than sloping down toward the face. The sides of the nose base (the wings, not the middle) are drawn forward toward
    # the tip by PEC_ALA_SHORT, and their back part lifted by up to PEC_ALA_LIFT mm, so the rim runs level
    a_short = float(os.environ.get('PEC_ALA_SHORT', '.18')); a_lift = float(os.environ.get('PEC_ALA_LIFT', '1.5')) / 1000
    Pc = Pb + delta[body]; tipc = P[mv[1]] + delta[mv[1]]; al_z = P[mv[[98, 327]], 2].mean()
    wing = (np.abs(Pc[:, 0]) > .004) & (np.abs(Pc[:, 0]) < .024) & (Pc[:, 2] > z_sn - .006) & (Pc[:, 2] < al_z + .009) & (Pc[:, 1] > tipc[1]) & (Pc[:, 1] < tipc[1] + .03)
    back = np.clip((Pc[:, 1] - tipc[1]) / .022, 0, 1)
    wW = wing * np.clip(np.minimum((np.abs(Pc[:, 0]) - .004) / .004, (.024 - np.abs(Pc[:, 0])) / .005), 0, 1) * np.clip(np.minimum((Pc[:, 2] - (z_sn - .006)) / .003, (al_z + .009 - Pc[:, 2]) / .004), 0, 1)
    delta[body, 1] -= (Pc[:, 1] - tipc[1]) * a_short * wW
    delta[body, 2] += a_lift * back * wW
    # the lips from the side: hers close softly, and the line where they meet runs back and slightly up; the head's lips were
    # parted along a long line sloping down and back. Skin within 2.5 mm of the lip line is drawn onto the line (closing the
    # gap), and the corners lifted by up to PEC_CORNER_LIFT mm
    c_lift = float(os.environ.get('PEC_CORNER_LIFT', '1.2')) / 1000
    Pc = Pb + delta[body]; inner = mv[[78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]]
    lx = P[inner, 0] + delta[inner, 0]; lz = P[inner, 2] + delta[inner, 2]; o_ = np.argsort(lx)
    zl = np.interp(Pc[:, 0], lx[o_], lz[o_]); cx = np.abs(lx).max()
    near_ = (np.abs(Pc[:, 0]) < cx + .004) & (np.abs(Pc[:, 2] - zl) < .0035) & (Pc[:, 1] < tipc[1] + .05)
    delta[body, 2] += (zl - Pc[:, 2]) * .9 * np.clip(1 - np.abs(Pc[:, 2] - zl) / .0035, 0, 1) ** .5 * near_
    for ci in (61, 291):
        cp = P[mv[ci]] + delta[mv[ci]]; d_ = np.linalg.norm(Pc - cp, axis=1)
        delta[body, 2] += c_lift * np.exp(-(d_ / .009) ** 2) * (Pc[:, 1] < tipc[1] + .05)
    # the brows and the eye openings, from the front photo's face-mesh points (an audit on 18 Dec found the brows ~1.8 mm low and the
    # upper lids ~0.5 mm too open): each brow band lifts by its measured offset; each upper lid comes down by the opening's excess
    yawf, pitchf, rollf, lsf, txf, tyf = F_['poses']['front']; Rf = rot(yawf, pitchf, rollf); sf = math.exp(lsf)
    def front_px(Q): o = ortho((Q - piv) @ Rf.T, 'front'); return np.stack([o[:, 0] * sf + txf, -o[:, 1] * sf + tyf], 1)
    fph = np.array(M['front_photo']); Pc = Pb + delta[body]
    for brow in ([70, 63, 105, 66, 107, 55, 65, 52, 53, 46], [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]):
        cur = P[mv[brow]] + delta[mv[brow]]; dz = ((front_px(cur) - fph[brow])[:, 1].mean()) / sf      # photo y runs down: head lower than her = positive = lift
        cen = cur.mean(0); d_ = np.hypot((Pc[:, 0] - cen[0]) / .028, (Pc[:, 2] - cen[2]) / .012)
        delta[body, 2] += dz * amt * np.clip(1 - d_, 0, 1) ** .7 * (Pc[:, 1] < cen[1] + .02)
        print('brow lifted %.1f mm' % (dz * 1000 * amt))
    Pc = Pb + delta[body]
    for up, lo, ring in ((159, 145, [246, 161, 160, 159, 158, 157, 173]), (386, 374, [466, 388, 387, 386, 385, 384, 398])):
        cu = P[mv[[up, lo]]] + delta[mv[[up, lo]]]; ph_ = front_px(cu)
        excess = (abs(ph_[0, 1] - ph_[1, 1]) - abs(fph[up, 1] - fph[lo, 1])) / sf
        if excess <= 0: continue
        rv = P[mv[ring]] + delta[mv[ring]]
        # one smooth falloff from the lid edge as a whole (a dense line through the ring points), tapering to nothing at the
        # corners: a bump per point left a scalloped edge, a lump past the iris (Marie, 19 Dec)
        tt = np.linspace(0, len(rv) - 1, 120); line = np.stack([np.interp(tt, np.arange(len(rv)), rv[:, k]) for k in range(3)], 1)
        taper = np.sin(np.pi * np.clip(tt / (len(rv) - 1), 0, 1)) ** .6
        from scipy.spatial import cKDTree
        dd, jj = cKDTree(line).query(Pc); delta[body, 2] -= excess * amt * np.exp(-(dd / .0035) ** 2) * taper[jj]
        print('upper lid lowered %.1f mm' % (excess * 1000 * amt))
    # her left upper lid (Marie, 19 Dec: "slopes down a bit too much... droopy"; the high point of her lid is above the inner edge of
    # the iris): the face-mesh points sit below her real lid edge there, so her edge is traced in the photo, column by column, from
    # the lid skin's redness against the white and iris (lidedge_L.npy, made in the work folder), and the lid is fitted to it
    Pc = Pb + delta[body]; ring = [466, 388, 387, 386, 385, 384, 398]
    ed = np.load(os.path.join(WD, 'lidedge_L.npy')); from scipy.signal import medfilt
    ey = medfilt(ed[:, 1].astype(float), 9); ey = np.convolve(np.pad(ey, 4, mode='edge'), np.ones(9) / 9, 'valid')
    cur = np.vstack([P[mv[ring]] + delta[mv[ring]], P[mv[[362]]] + delta[mv[[362]]]])
    tt = np.linspace(0, len(cur) - 1, 160); line = np.stack([np.interp(tt, np.arange(len(cur)), cur[:, k]) for k in range(3)], 1)
    lp = front_px(line); dzl = (lp[:, 1] - np.interp(lp[:, 0], ed[:, 0], ey)) / sf     # along the whole edge: + = head lower = lift
    dzl = np.convolve(np.pad(dzl, 10, mode='edge'), np.ones(21) / 21, 'valid')          # smooth along the edge, no zigzag
    dzl *= np.sin(np.pi * tt / (len(cur) - 1)) ** .5 * float(os.environ.get('PEC_LLID', '1'))   # nothing at either corner
    from scipy.spatial import cKDTree
    dd, jj = cKDTree(line).query(Pc); up_ = np.clip((Pc[:, 2] - line[jj, 2]) / .0015 + 1, 0, 1)
    delta[body, 2] += dzl[jj] * amt * np.exp(-(dd / .0035) ** 2) * up_
    dzs = dzl[::20]
    print('left upper lid fitted to her traced edge (mm, outer to inner):', np.round(dzs * 1000 * amt, 2))
    # the front of each eye forward (Marie, 19 Dec: from the side, her eye's visible wedge is ~3 mm longer; on the head the lids and eye
    # sat too far back, the eye looked squashed): the lids and the skin round the opening come forward, most at the iris, fading to
    # nothing at the outer corner and before the brow; the eyeballs follow, since they are set from the lid line
    fwd_ = float(os.environ.get('PEC_EYE_FWD', '.0065'))
    for up, lo, oc_ in ((159, 145, 33), (386, 374, 263)):
        cen = (P[mv[up]] + delta[mv[up]] + P[mv[lo]] + delta[mv[lo]]) / 2; oc = P[mv[oc_]] + delta[mv[oc_]]
        rad = np.hypot(oc[0] - cen[0], oc[2] - cen[2]) * 1.05
        d_ = np.hypot(Pc[:, 0] - cen[0], (Pc[:, 2] - cen[2]) * .9) / rad
        delta[body, 1] -= fwd_ * amt * np.clip(1 - d_, 0, 1) ** 1.6 * (np.abs(Pc[:, 1] - cen[1]) < .02)
    print('front of the eyes brought forward %.1f mm' % (fwd_ * 1000 * amt))
    # the inner corners (19 Dec): her eye openings run ~2.5 mm further toward the nose than the head's (to the pink corner tissue
    # in the photo); each inner corner and the lid edges near it slide toward the nose, fading out 6 mm along the lids
    inn = float(os.environ.get('PEC_INNER_PX', '9')) / sf
    for ic in (133, 362):
        q = P[mv[ic]] + delta[mv[ic]]; d_ = np.linalg.norm(Pc - q, axis=1); sgn = -np.sign(q[0])
        delta[body, 0] += sgn * inn * amt * np.exp(-(d_ / .006) ** 2)
    print('inner eye corners moved %.1f mm toward the nose' % (inn * 1000 * amt))
    # the stretch crumpled the lid skin there (19 Dec close-ups): a light smoothing round each corner, inner and outer
    if 'nbc' not in dir():
        nbc = {}
        for ln in open(os.path.join(MHD, 'base.obj')):
            if ln.startswith('f '):
                f_ = [int(q.split('/')[0]) - 1 for q in ln.split()[1:]]
                for a1, b1 in zip(f_, f_[1:] + f_[:1]): nbc.setdefault(a1, set()).add(b1); nbc.setdefault(b1, set()).add(a1)
    for ic in (133, 362, 33, 263):
        Pc2 = P + delta; q = Pc2[mv[ic]]; dq = np.linalg.norm(Pc2[body] - q, axis=1); cand = body[dq < .006]
        wv = np.clip(1 - dq[dq < .006] / .006, 0, 1) ** .5; X = Pc2.copy()
        for it in range(10):
            lam = .5 if it % 2 == 0 else -.53
            avg = np.array([X[list(nbc[v])].mean(0) for v in cand]); X[cand] += lam * wv[:, None] * (avg - X[cand])
        delta[cand] += X[cand] - Pc2[cand]
    # the upper lid curves forward over the eye (Marie, 19 Dec: on her the lid extends slightly beyond the iris in profile; on the
    # head it looked pulled back): the lid edge and the skin just above it come forward, tapering to nothing at the corners
    Pc = Pb + delta[body]; push = float(os.environ.get('PEC_LID_FWD', '.0006'))
    from scipy.spatial import cKDTree
    for ring in ([33, 246, 161, 160, 159, 158, 157, 173, 133], [263, 466, 388, 387, 386, 385, 384, 398, 362]):
        # her left upper lid kept a slight lip side-on at 0.6 mm (19 Dec): that side gets a third of the push
        push_ = push * (.33 if ring[0] == 263 else 1)
        rv = P[mv[ring]] + delta[mv[ring]]
        tt = np.linspace(0, len(rv) - 1, 160); line = np.stack([np.interp(tt, np.arange(len(rv)), rv[:, k]) for k in range(3)], 1)
        taper = np.sin(np.pi * tt / (len(rv) - 1)) ** .8
        dd, jj = cKDTree(line).query(Pc); up_ = np.clip((Pc[:, 2] - line[jj, 2]) / .0015 + 1, 0, 1)    # the lid and above, not the eye
        delta[body, 1] -= push_ * amt * np.exp(-(dd / .005) ** 2) * taper[jj] * up_
    print('upper lids brought forward %.1f mm' % (push * 1000 * amt))
    # each mouth corner's depth, from its own side's photo: moved forward or back to where that photo shows it
    Pc = Pb + delta[body]
    for view, ci in (('left', 291), ('right', 61)):
        yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; R = rot(yaw, pitch, roll); s_ = math.exp(ls)
        cp = P[mv[ci]] + delta[mv[ci]]; o = ortho(((cp - piv) @ R.T)[None], view)[0]
        off = (o[0] * s_ + tx - PROFILE_MOUTH[view][0]) / s_          # along the picture's across axis
        ax_, _ = VIEW_AXES[view]; dy = -off * ax_[1]                     # into head y
        d_ = np.linalg.norm(Pc - cp, axis=1)
        delta[body, 1] += dy * amt * np.exp(-(d_ / .011) ** 2)
        print('%s mouth corner moved %.1f mm %s' % (view, abs(dy) * 1000 * amt, 'forward' if dy < 0 else 'back'))
    # --- ears (Marie, 19 Dec: fix the ears): each ear is moved, turned and scaled in its side view so its rim top, rim back,
    # lobe and the notch land on hers; full on the ear, nothing at its root
    for view in ('left', 'right'):
        yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; R = rot(yaw, pitch, roll); s_ = math.exp(ls); sg = 1 if view == 'left' else -1
        notch = P[F_['anchors'][view][1]] + delta[F_['anchors'][view][1]]; Pc = Pb + delta[body]
        ear = (Pc[:, 0] * sg > abs(notch[0]) - .004) & (np.abs(Pc[:, 2] - notch[2]) < .045) & (Pc[:, 1] > notch[1] - .006) & (Pc[:, 1] < notch[1] + .045)
        ev = np.nonzero(ear)[0]; E = Pc[ev]
        pick = {'top': ev[np.argmax(E[:, 2])], 'back': ev[np.argmax(E[:, 1])], 'lobe': ev[np.argmin(E[:, 2])]}
        def px(Q): o = ortho((Q - piv) @ R.T, view); return np.stack([o[:, 0] * s_ + tx, -o[:, 1] * s_ + ty], 1)
        src = px(np.array([Pc[pick[k]] for k in ('top', 'back', 'lobe')] + [notch]))
        dst = np.array([PROFILE_EAR[view][k] for k in ('top', 'back', 'lobe')] + [PROFILE_PTS[view]['ear notch']], float)
        A = np.array([[a[0], -a[1], 1, 0] for a in src] + [[a[1], a[0], 0, 1] for a in src]); b_ = np.concatenate([dst[:, 0], dst[:, 1]])
        a_, b2, c_, d_ = np.linalg.lstsq(A, b_, rcond=None)[0]
        # move each ear vertex: its picture position through the similarity, back into the head (depth along the view kept)
        ax_, tw_ = VIEW_AXES[view]; Q = Pc[ev]; q2 = px(Q); n2 = np.stack([a_ * q2[:, 0] - b2 * q2[:, 1] + c_, b2 * q2[:, 0] + a_ * q2[:, 1] + d_], 1)
        dpx = n2 - q2; dacross = dpx[:, 0] / s_; dup = -dpx[:, 1] / s_
        dW = np.outer(dacross, R.T @ ax_) + np.outer(dup, R.T @ np.array((0, 0, 1.)))
        root = np.clip((Q[:, 0] * sg - (abs(notch[0]) - .004)) / .008, 0, 1)
        delta[body[ev]] += dW * root[:, None]
        print('%s ear: scale %.2f, turned %.1f deg' % (view, math.hypot(a_, b2), math.degrees(math.atan2(b2, a_))))
    # --- the ears set closer to the head (Marie, 19 Dec: "the ears stick out quite a bit... pared back"): how far each ear stands out
    # from the side of the head is cut by PEC_EAR_PIN (40%), most at the rim, nothing at the root; their shape seen from the side holds
    pin = float(os.environ.get('PEC_EAR_PIN', '.4'))
    for view in ('left', 'right'):
        sg = 1 if view == 'left' else -1
        notch = P[F_['anchors'][view][1]] + delta[F_['anchors'][view][1]]; Pc = Pb + delta[body]
        ear = (Pc[:, 0] * sg > abs(notch[0]) - .004) & (np.abs(Pc[:, 2] - notch[2]) < .045) & (Pc[:, 1] > notch[1] - .006) & (Pc[:, 1] < notch[1] + .045)
        ev = np.nonzero(ear)[0]; out_ = Pc[ev, 0] * sg - (abs(notch[0]) - .002)
        o_ = np.clip(out_, 0, None); delta[body[ev], 0] -= sg * o_ * pin * amt
        print('%s ear set closer to the head: up to %.1f mm' % (view, o_.max() * pin * amt * 1000 if len(o_) else 0))
    # --- under the jaw: the centre line from the chin point back to the neck is drawn onto her outline (both sides averaged),
    # and the skin either side follows broadly
    Pc = Pb + delta[body]; chain_ = np.array(F_['chain']); zc = P[mv[152], 2] + delta[mv[152], 2]
    yc = (P[mv[152], 1] + delta[mv[152], 1])
    under = [c for c in chain_ if (P[c, 2] + delta[c, 2]) < zc + .004 and (P[c, 1] + delta[c, 1]) > yc - .01 and (P[c, 1] + delta[c, 1]) < yc + .07]
    mvd = np.zeros((len(under), 3))
    for view in ('left', 'right'):
        yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; R = rot(yaw, pitch, roll); s_ = math.exp(ls); ax_, tw_ = VIEW_AXES[view]
        e = np.array(M[view + '_edge'], float)
        Q = P[under] + delta[under]; o = ortho((Q - piv) @ R.T, view); q2 = np.stack([o[:, 0] * s_ + tx, -o[:, 1] * s_ + ty], 1)
        for k, qq in enumerate(q2):
            dist = np.hypot(e[:, 0] - qq[0], e[:, 1] - qq[1]); j = np.argmin(dist)
            if dist[j] > .008 * s_: continue                                  # no edge point near: leave it (the edge there is hair or shirt)
            dd = e[j] - qq
            mvd[k] += (np.outer([dd[0] / s_], R.T @ ax_) + np.outer([-dd[1] / s_], R.T @ np.array((0, 0, 1.))))[0] / 2
    mvd[:, 0] = 0
    if len(under):
        UQ = P[under] + delta[under]
        for i in np.nonzero((Pc[:, 2] < zc + .01) & (Pc[:, 1] > yc - .015) & (Pc[:, 1] < yc + .08) & (np.abs(Pc[:, 0]) < .07))[0]:
            dd = np.hypot(UQ[:, 1] - Pc[i, 1], UQ[:, 2] - Pc[i, 2]); j = np.argsort(dd)[:3]; wj = 1 / (dd[j] + 1e-4); wj /= wj.sum()
            fz = np.clip((zc + .01 - Pc[i, 2]) / .01, 0, 1)
            delta[body[i]] += (mvd[j] * wj[:, None]).sum(0) * amt * np.exp(-(Pc[i, 0] / .04) ** 2) * fz * np.clip(1 - dd.min() / .02, 0, 1)
        print('under the jaw: moved up to %.1f mm' % (np.abs(mvd).max() * 1000 * amt))
    # --- the nose tip alone (19 Dec): its most forward point measured ~2.6 mm high on both profiles; the tip is lowered in a small
    # round region, leaving the bridge (which Marie approved) alone
    tdrop = float(os.environ.get('PEC_TIP_DROP', '0'))
    if tdrop:
        Pc = P + delta; tipv = np.asarray(body)[np.argmin(Pc[body, 1] + 9 * (np.abs(Pc[body, 0]) > .004))]; tq = Pc[tipv]
        d_ = np.linalg.norm(Pc[body] - tq, axis=1)
        delta[body, 2] -= tdrop * amt * np.exp(-(d_ / .007) ** 2) * (Pc[body, 2] < tq[2] + .006)
        print('nose tip lowered %.1f mm' % (tdrop * 1000 * amt))
    for chin_pass in range(int(os.environ.get('PEC_CHIN_PASSES', '2'))):   # a second pass takes up what the smoothing left
        # --- the chin's outline seen from the front (Marie, 19 Dec: "like a shelf, flat on the bottom"; hers comes to a narrow, rounded
        # end): the head's lower jaw edge, column by column, is moved up or down onto her face-mesh outline in the front photo
        fcs = []
        for ln in open(os.path.join(MHD, 'base.obj')):
            if ln.startswith('f '): fcs.append([int(q.split('/')[0]) - 1 for q in ln.split()[1:]])
        Pc = P + delta; vn = np.zeros_like(Pc)
        for f_ in fcs:
            if len(f_) < 3: continue
            n_ = np.cross(Pc[f_[1]] - Pc[f_[0]], Pc[f_[2]] - Pc[f_[0]]); vn[f_] += n_
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        PcB = Pc[body]; pxB = front_px(PcB); mouth_z = (P[mv[13], 2] + P[mv[14], 2]) / 2 + delta[mv[13], 2]
        chz = Pc[mv[152], 2]; head = (PcB[:, 2] > chz - .03) & (PcB[:, 2] < mouth_z)
        tip_y = PcB[head, 1].min()
        seen = head & (vn[body, 1] < -.15) & (PcB[:, 2] < mouth_z - .008) & (PcB[:, 1] < tip_y + .06)       # facing the camera (-y), below the mouth
        # the visible edge: skin that turns away from the camera there (facing sideways to it, and downward), front-most only
        ncam = vn[body] @ Rf.T; dcam = ((PcB - piv) @ Rf.T)[:, 1]
        under = head & (np.abs(ncam[:, 1]) < .22) & (ncam[:, 2] < -.3) & (PcB[:, 1] < tip_y + .07)
        ov = [58, 172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288]
        ox, oy = fph[ov, 0], fph[ov, 1]; o_ = np.argsort(ox); ox, oy = ox[o_], oy[o_]
        cols = np.linspace(ox[1], ox[-2], 25); shift = []
        for cx_ in cols:
            ty_ = np.interp(cx_, ox, oy)
            sel = under & (np.abs(pxB[:, 0] - cx_) < 6) & (np.abs(pxB[:, 1] - ty_) < .012 * sf)     # only near her outline
            if not sel.any(): shift.append(np.nan); continue
            fr = sel & (dcam < np.percentile(dcam[sel], 40)); edge = np.median(pxB[fr, 1])            # where the face turns under: the highest of the downward-facing skin in this column, photo px
            shift.append((np.interp(cx_, ox, oy) - edge) / sf)                  # + = hers is lower = move down
        print('chin column shifts (mm, + = down):', np.round(np.array(shift) * 1000, 1)); shift = np.array(shift); ok_ = ~np.isnan(shift); shift = np.interp(np.arange(len(shift)), np.nonzero(ok_)[0], shift[ok_]); shift = np.convolve(np.pad(shift, 2, mode='edge'), np.ones(5) / 5, 'valid')
        dz_ = np.interp(pxB[:, 0], cols, shift)
        ez_ = np.array([PcB[m_, 2].max() if m_.any() else 0 for m_ in [under & (np.abs(pxB[:, 0] - c_) < 6) & (np.abs(pxB[:, 1] - np.interp(c_, ox, oy)) < .012 * sf) for c_ in cols]], float)
        ez_[ez_ == 0] = np.nan; ok_ = ~np.isnan(ez_); ez_ = np.interp(np.arange(len(ez_)), np.nonzero(ok_)[0], ez_[ok_])
        ez_ = np.convolve(np.pad(ez_, 4, mode='edge'), np.ones(9) / 9, 'valid')       # the edge line itself smoothed, so no step is left
        edgez = np.interp(pxB[:, 0], cols, ez_)
        wz = np.clip(1 - (PcB[:, 2] - edgez) / .022, 0, 1) ** 1.5 * (PcB[:, 2] < mouth_z - .004)          # fades out 22 mm above the edge
        wy = np.clip(1 - (PcB[:, 1] - (tip_y + .02)) / .05, 0, 1)                                       # and toward the neck
        wx = (pxB[:, 0] > ox[0]) & (pxB[:, 0] < ox[-1]) & head
        delta[body, 2] -= dz_ * amt * wz * wy * wx
        # a light smoothing where the chin moved, so no kink is left in its edge
        if 'nb_' not in dir():
            nb_ = {}
            for f_ in fcs:
                for a1, b1 in zip(f_, f_[1:] + f_[:1]): nb_.setdefault(a1, set()).add(b1); nb_.setdefault(b1, set()).add(a1)
        mvd_ = np.abs(dz_ * amt * wz * wy * wx); cand = np.asarray(body)[mvd_ > .0002]
        if len(cand):
            Pc2 = P + delta; X = Pc2.copy()
            for it in range(10):
                lam = .5 if it % 2 == 0 else -.53
                avg = np.array([X[list(nb_[v])].mean(0) for v in cand]); X[cand] += lam * (avg - X[cand])
            delta[cand] += X[cand] - Pc2[cand]
        print('chin outline from the front: moved %.1f to %.1f mm' % (-shift.max() * 1000 * amt, -shift.min() * 1000 * amt))
    # --- the lower face's width (Marie, 19 Dec: "very oval; mine is a little wider oval... widen the outer edges of the jaw, without a
    # square jaw"): at each face-outline point from the cheekbone down to beside the chin, the head's widest point in that row is
    # compared with her outline in the front photo, and the side of the face is eased outward to it, smoothly from row to row
    jw = float(os.environ.get('PEC_JAW_W', '0'))   # off: measured, her lower face's outline already matched within 1-2 mm (19 Dec)
    if jw:
        Pc = P + delta; PcB = Pc[body]; pxB = front_px(PcB)
        tipy = PcB[(PcB[:, 2] > Pc[mv[152], 2]) & (PcB[:, 2] < Pc[mv[10], 2]), 1].min()
        frontish = PcB[:, 1] < tipy + .105                                   # in front of the ears
        for side_pts, sgn in (([234, 93, 132, 58, 172, 136, 150], -1), ([454, 323, 361, 288, 397, 365, 379], 1)):
            sh = []
            for k in side_pts:
                band = frontish & (np.abs(pxB[:, 1] - fph[k, 1]) < 5)
                if not band.any(): sh.append(0); continue
                ex = pxB[band, 0].min() if fph[k, 0] < fph[1, 0] else pxB[band, 0].max()
                sh.append((fph[k, 0] - ex) * (1 if fph[k, 0] > fph[1, 0] else -1) / sf)   # + = hers is wider = ease outward
            print('  raw (mm):', np.round(np.array(sh) * 1000, 1)); sh = np.array(sh); sh[:2] *= 0                                   # cheekbones held as they are
            sh[-1] *= .5; sh = np.clip(sh, 0, .004)                          # beside the chin, only half: no square corner; at most 4 mm
            print('face width, %s side, outward (mm) from cheekbone to chin:' % ('her right' if sgn < 0 else 'her left'), np.round(sh * 1000, 1))
            zs = np.array([np.interp(0, [0], [0]) for _ in side_pts])
            zk = np.array([Pc[mv[k], 2] for k in side_pts]); o_ = np.argsort(zk)
            side = (PcB[:, 0] * sgn * np.sign(Pc[mv[side_pts[3]], 0] * sgn) > 0)
            sideB = np.sign(PcB[:, 0]) == np.sign(Pc[mv[side_pts[3]], 0])
            amt_z = np.interp(PcB[:, 2], zk[o_], sh[o_], left=0, right=0)
            xedge = np.abs(Pc[mv[side_pts[3]], 0])
            wxy = np.clip((np.abs(PcB[:, 0]) - xedge * .45) / (xedge * .55), 0, 1) ** 1.5           # strongest at the side of the face
            wyb = np.clip(1 - (PcB[:, 1] - (tipy + .06)) / .04, 0, 1)                                # fading out behind, toward the ear
            dxv = amt_z * wxy * wyb * sideB * jw * amt
            delta[body, 0] += np.sign(Pc[mv[side_pts[3]], 0]) * dxv

    # --- a touch more roundness at the full point of each cheek beside the mouth (Marie, 19 Dec, against her three-quarter photo): the
    # skin there eased out along its own surface direction, most at the centre of the fullness and fading smoothly all round
    cf = float(os.environ.get('PEC_CHEEK_FULL', '.0045'))
    if cf:
        Pc = P + delta; vn3 = np.zeros_like(Pc)
        for f_ in fcs:
            if len(f_) >= 3: vn3[f_] += np.cross(Pc[f_[1]] - Pc[f_[0]], Pc[f_[2]] - Pc[f_[0]])
        vn3 /= np.maximum(np.linalg.norm(vn3, axis=1, keepdims=True), 1e-9)
        # Marie, 19 Dec: 1.3 mm was "barely perceptible": the cheek's outline from three-quarter still read narrow. Two centres per
        # side now: the full point beside the mouth, and the round of the cheek above it, wider and stronger
        # Marie, 19 Dec (corrected): not under the eyes beside the nose, but the round of the lower cheek to each side of the mouth,
        # just above the jaw, over the teeth between the canine and the molars. Its centre: out from each mouth corner by 24 mm and a
        # little lower, on the skin's surface there (the front-most skin at that spot), the push along the skin's own direction
        for mc in (61, 291):
            # (then, against her neutral three-quarter photo: the whole lower cheek is full from the mouth back toward the ear, where the
            # head dipped under the cheekbone; one larger area, centred further back over that hollow)
            q0 = Pc[mv[mc]]; sx = np.sign(q0[0]); tx, tz = q0[0] + sx * .015, q0[2] - .006
            near_ = body[(np.abs(Pc[body, 0] - tx) < .004) & (np.abs(Pc[body, 2] - tz) < .004) & (Pc[body, 1] < Pc[mv[1], 1] + .05)]
            cq = Pc[near_[np.argmin(Pc[near_, 1])]]
            d_ = np.linalg.norm((Pc[body] - cq) * np.array([1, .9, 1.1]), axis=1)
            w_ = np.exp(-(d_ / .023) ** 2); n_ = vn3[body]
            n_ = n_ * np.sign((n_ * (Pc[body] - Pc[mv[1]])).sum(1, keepdims=True) + 1e-9)   # facing outward
            fw = np.clip(-n_[:, 1] * 1.4, .25, 1)                              # mostly where the skin faces forward: the front outline holds
            # kept off the lips and their corners, which it dragged into a sulk (19 Dec): nothing within 5 mm of the mouth corner or the
            # lip line, full strength from 14 mm out
            lips_ = np.vstack([Pc[mv[k]] for k in (61, 291, 0, 17, 13, 14, 37, 267, 84, 314, 40, 270, 91, 321)])
            from scipy.spatial import cKDTree as _KD
            dl_, _ = _KD(lips_).query(Pc[body]); fw = fw * np.clip((dl_ - .005) / .009, 0, 1) ** 1.3
            delta[body] += n_ * (cf * amt * w_ * fw)[:, None]
        print('cheek fullness beside the mouth: %.1f mm at the fullest' % (cf * 1000 * amt))

    # --- the upper lid folds (Marie, 19 Dec: "wavy, wrinkled... not a smooth arc like my hooded lids"): the skin between the lid
    # edge and the brow is smoothed (Taubin smoothing, which doesn't shrink), fading out toward the edges of that band
    nb = {}
    for ln in open(os.path.join(MHD, 'base.obj')):
        if ln.startswith('f '):
            f_ = [int(q.split('/')[0]) - 1 for q in ln.split()[1:]]
            for a1, b1 in zip(f_, f_[1:] + f_[:1]): nb.setdefault(a1, set()).add(b1); nb.setdefault(b1, set()).add(a1)
    for ring, brow in (([246, 161, 160, 159, 158, 157, 173, 33, 133], [70, 63, 105, 66, 107]), ([466, 388, 387, 386, 385, 384, 398, 263, 362], [300, 293, 334, 296, 336])):
        Pc = P + delta; R_ = Pc[mv[ring]]; B_ = Pc[mv[brow]]
        x0_, x1_ = R_[:, 0].min() - .003, R_[:, 0].max() + .003; zlo = R_[:, 2].min() - .0005; zhi = B_[:, 2].mean() - .002
        cand = [v for v in body if x0_ < Pc[v, 0] < x1_ and zlo < Pc[v, 2] < zhi and Pc[v, 1] < R_[:, 1].max() + .012]
        if not cand: continue
        cand = np.array(cand); wv = np.clip(np.minimum.reduce([(Pc[cand, 0] - x0_) / .004, (x1_ - Pc[cand, 0]) / .004, (Pc[cand, 2] - zlo) / .002, (zhi - Pc[cand, 2]) / .002]), 0, 1)
        X = Pc.copy()
        for it in range(12):
            lam = .5 if it % 2 == 0 else -.53
            avg = np.array([X[list(nb[v])].mean(0) for v in cand]); X[cand] += lam * wv[:, None] * (avg - X[cand])
        delta[cand] += (X[cand] - Pc[cand]) * float(os.environ.get('PEC_LID_SMOOTH', '1'))
        print('lid fold smoothed over %d vertices' % len(cand))
    # --- the face's length (Marie, 19 Dec: "slightly too elongated... squash it down, very moderate"): measured on the front photo,
    # forehead top to chin was 142.3 mm on the head against her 138.2, eye line to chin 95.8 against 94.0, widths already matching. The
    # head is shortened 2% top to bottom about the eye line, fading out into the neck below the chin
    vk = float(os.environ.get('PEC_FACE_VSCALE', '.98'))
    if vk != 1:
        Pc = P + delta; ez = (Pc[mv[159], 2] + Pc[mv[386], 2]) / 2; cz = Pc[mv[152], 2]
        wv = np.clip((Pc[body, 2] - (cz - .045)) / .035, 0, 1)
        delta[body, 2] += (ez + (Pc[body, 2] - ez) * vk - Pc[body, 2]) * wv
        print('face shortened top to bottom by %.0f%% (chin up %.1f mm, forehead top down %.1f mm)' % ((1 - vk) * 100, (ez - cz) * (1 - vk) * 1000, (Pc[mv[10], 2] - ez) * (1 - vk) * 1000))

    # --- the lids wrap the eyeballs (19 Dec): with the front of the eyes brought forward, the eyeball (set from the lid line, as in
    # eye_settings) poked through the lids near the outer corners. Any lid skin inside the eyeball, cornea included, is pushed out
    # over it (plus 0.4 mm), then the pushed skin is lightly smoothed
    hel = {}; g_ = None
    for ln in open(os.path.join(MHD, 'base.obj')):
        if ln.startswith('g '): g_ = ln.split()[1]
        elif ln.startswith('f ') and g_ in ('helper-l-eye', 'helper-r-eye'):
            hel.setdefault(g_, set()).update(int(q.split('/')[0]) - 1 for q in ln.split()[1:])
    depth_ = float(os.environ.get('PEC_EYE_DEPTH', '.0010')); pushed = []
    for hg, up, lo in (('helper-l-eye', 386, 374), ('helper-r-eye', 159, 145)):
        Pc = P + delta; hv = np.array(sorted(hel[hg])); c = Pc[hv].mean(0); r = np.linalg.norm(Pc[hv] - c, axis=1).max() * .945
        mid = (Pc[mv[up]] + Pc[mv[lo]]) / 2; ep = eye_place(Pc, mv, fph, F_)['L' if 'l-eye' in hg else 'R']
        C = np.array([ep[2] + ep[0], mid[1] + depth_ + r, mid[2] + ep[1]])
        h, rc = r * .18, r * .62; cy = -(r + h - rc)
        V_ = Pc[body] - C; dist = np.linalg.norm(V_, axis=1); dn = V_ / np.maximum(dist, 1e-9)[:, None]
        dc = dn[:, 1] * cy; t = dc + np.sqrt(np.maximum(dc * dc - cy * cy + rc * rc, 0)); k = .0009
        need = .5 * (r + t + np.sqrt((t - r) ** 2 + k * k)) + .0004
        vn2 = np.zeros_like(Pc)
        for f_ in fcs:
            if len(f_) >= 3: vn2[f_] += np.cross(Pc[f_[1]] - Pc[f_[0]], Pc[f_[2]] - Pc[f_[0]])
        vn2 /= np.maximum(np.linalg.norm(vn2, axis=1, keepdims=True), 1e-9)
        outward = (vn2[body] * dn).sum(1) > .25                       # the outer skin only, not the lid's inner lining
        sel = (dist < need) & (V_[:, 1] < r * .3) & (dist > r * .5) & outward
        # pushed straight forward, not out from the eye's centre: outward pushes lifted the lid edge over the cornea into a nick
        delta[body[sel], 1] -= (need[sel] - dist[sel]) / np.maximum(-dn[sel, 1], .35)
        # and the other way: a lid edge standing off the eyeball (a gap, a pouch; Marie, 19 Dec, on her right eye) settles back onto
        # it, so both lids fit the same. Only skin within 2.5 mm of the opening's edge, and no more than 2.5 mm out
        rl = []
        for rg in ([33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7, 33] if 'r-eye' in hg else
                   [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249, 263],):
            q_ = Pc[mv[rg]]; tt_ = np.linspace(0, len(q_) - 1, 240); rl = np.stack([np.interp(tt_, np.arange(len(q_)), q_[:, k]) for k in range(3)], 1)
        from scipy.spatial import cKDTree
        dm, _ = cKDTree(rl).query(Pc[body]); gap = dist - need
        # the outer skin, and the lid edge itself (its rim faces the eye, so the outward test would leave it standing off)
        hug = (gap > .0002) & (gap < .004) & (dm < .003) & (V_[:, 1] < 0) & (outward | (dm < .0018)) & ~sel
        wgt = np.clip(1 - dm[hug] / .003, 0, 1) ** .7
        # pulled in toward the eye's centre, not only straight back: the upper lid stood above the front of the eye as a shelf with a
        # wedge of space under it (Marie, 19 Dec, side-on); pulling inward brings its edge down onto the eye as well as back
        delta[body[hug], 1] += (gap[hug] - .0002) * wgt / np.maximum(-dn[hug, 1], .35)   # straight back (pulling toward the centre tore the corner)
        print('%s: lid edge settled back onto the eyeball at %d vertices (up to %.1f mm)' % (hg, hug.sum(), (gap[hug].max() if hug.any() else 0) * 1000))
        pushed += list(body[hug])
        pushed += list(body[sel]); print('%s: lid skin pushed out over the eyeball at %d vertices (up to %.1f mm)' % (hg, sel.sum(), ((need - dist)[sel].max() if sel.any() else 0) * 1000))
    if pushed:
        ring_ = set(pushed)
        for v in pushed: ring_.update(nb.get(v, ()))
        cand = np.array(sorted(ring_)); Pc = P + delta; X = Pc.copy()
        for it in range(6):
            lam = .4 if it % 2 == 0 else -.42
            avg = np.array([X[list(nb[v])].mean(0) for v in cand]); X[cand] += lam * (avg - X[cand])
        delta[cand] += X[cand] - Pc[cand]
    with open(rp, 'w') as f:
        f.write('# small local corrections from her profiles (face_build.py refine)\n')
        for i in np.nonzero(np.abs(delta).sum(1) > 1e-6)[0]:
            d = delta[i]; f.write('%d %.5f %.5f %.5f\n' % (i, d[0] * 10, d[2] * 10, -d[1] * 10))
    print('refine done')

def profilefit():
    """(Marie, 26 Dec: "refit my proper nose and make sure the contours of my face still match my own") The centre line of the
    face, from the forehead to the chin point, is laid against her own outline in her two side photos, each seen as that photo
    saw her, and moved onto it: the gentle dip of her bridge, the fuller tip that sits lower, whatever else has drifted. The
    move is shared out sideways over about a centimetre and fades to nothing beyond, so the cheeks, eyes and mouth corners keep
    their places. It is added to refine.target as it stands (refine itself is NOT re-run: that would re-measure everything)."""
    from scipy.spatial import cKDTree
    import shutil
    gain = float(os.environ.get('PEC_PROFILE', '.85')); sx = float(os.environ.get('PEC_PROFILE_SIDE', '.009'))
    F_, P = fitted_points(); M = json.load(open(os.path.join(WD, 'marks.json'))); piv = np.array(F_['pivot']); ch = np.array(F_['chain'])
    V0, body = base_shape(); mv = np.array(M['mesh_verts']); total = np.zeros_like(P)
    z_top = P[mv[168], 2] + .05; z_chin = P[mv[152], 2]
    def measure(Pn, show=False):
        corr = np.zeros((len(ch), 3)); n_ = np.zeros(len(ch)); devs = {}
        for view in ('left', 'right'):
            yaw, pitch, roll, ls, tx, ty = F_['poses'][view]; R = rot(yaw, pitch, roll); s_ = math.exp(ls); fwd = -1 if view == 'left' else 1
            ey = PROFILE_PTS[view]['eye corner'][1]
            o = ortho((Pn[ch] - piv) @ R.T, view); hc = np.stack([o[:, 0] * s_ + tx, -o[:, 1] * s_ + ty], 1)
            e = np.array(M[view + '_edge'], float); e = e[(e[:, 1] > ey - .08 * s_) & (e[:, 1] < ey + .13 * s_)]
            e = e[e[:, 0] * fwd > (e[:, 0] * fwd).max() - .07 * s_]
            d, j = cKDTree(e).query(hc); vec = (e[j] - hc) / s_
            f_ = hc[:, 0] * fwd; inward = np.zeros(len(ch), bool)
            inward[1:-1] = (f_[1:-1] < f_[:-2] - .002 * s_) & (f_[1:-1] < f_[2:] - .002 * s_)          # the point inside the mouth
            ok = (d / s_ < .006) & ~inward & (Pn[ch, 2] < z_top) & (Pn[ch, 2] > z_chin - .004)
            ax_, tw_ = VIEW_AXES[view]
            d3 = np.outer(vec[:, 0], R.T @ ax_) + np.outer(-vec[:, 1], R.T @ np.array((0, 0, 1.)))
            corr[ok] += d3[ok]; n_[ok] += 1; devs[view] = (d / s_ * 1000)[ok]
        corr /= np.maximum(n_, 1)[:, None]; corr[:, 0] = 0
        return corr, n_ > 0, devs
    for it in range(4):
        Pn = P + total; corr, ok, devs = measure(Pn)
        print('pass %d: centre line off her outline by, mm: ' % it + ', '.join('%s mean %.2f max %.2f' % (v, d.mean(), d.max()) for v, d in devs.items()))
        if it == 3: break
        C = Pn[ch]; zc = C[:, 2]
        w_ = ok * np.clip((z_top - zc) / .015, 0, 1) * np.clip((zc - (z_chin - .004)) / .006, 0, 1)
        corr = corr * w_[:, None]
        sm = corr.copy(); sm[1:-1] = (corr[:-2] + 2 * corr[1:-1] + corr[2:]) / 4; corr = sm                   # no kinks from one point to the next
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C[:, 1:], axis=0), axis=1))]); tt = np.linspace(0, arc[-1], 900)
        line = np.stack([np.interp(tt, arc, C[:, k]) for k in (1, 2)], 1); cl = np.stack([np.interp(tt, arc, corr[:, k]) for k in range(3)], 1)
        Pb = Pn[body]; dd, jj = cKDTree(line).query(Pb[:, 1:])
        w = np.exp(-(Pb[:, 0] / sx) ** 2) * np.clip(1 - dd / .013, 0, 1) ** .8
        total[body] += cl[jj] * w[:, None] * gain
    rp = os.path.join(WD, 'refine.target'); shutil.copy(rp, rp + '.before-profilefit')
    cur = {}; head_ = [ln for ln in open(rp) if ln.startswith('#')]
    for ln in open(rp):
        a = ln.split()
        if len(a) == 4 and not ln.startswith('#'): cur[int(a[0])] = np.array(a[1:], float)
    for i in np.nonzero(np.abs(total).sum(1) > 1e-6)[0]:
        d = total[i]; cur[int(i)] = cur.get(int(i), np.zeros(3)) + np.array((d[0] * 10, d[2] * 10, -d[1] * 10))
    with open(rp, 'w') as f:
        f.writelines(head_); f.write('# + centre line laid onto her side-photo outline (face_build.py profilefit)\n')
        for i in sorted(cur): f.write('%d %.5f %.5f %.5f\n' % (i, *cur[i]))
    mvd = np.linalg.norm(total, axis=1) * 1000
    print('profilefit: %d vertices moved, most %.1f mm; nose tip %.1f mm; saved (the shape before is kept as refine.target.before-profilefit)' % ((mvd > .05).sum(), mvd.max(), mvd[mv[1]]))

def seat_lids(Pc, body, mv, fph, F_):
    """the lids wrap the eyeballs: lid skin inside the eyeball (cornea included) is pushed forward over it, and a lid edge standing
    off it settles back onto it; then the moved skin is lightly smoothed. The same rule as at the end of refine(), kept here so
    that any later change to the lids (eyefit) can seat them again: moved up or down without it, a lid either cuts into the
    eyeball in ragged teeth or stands off it with a dark gap (Marie, 26 Dec, both seen). Returns the move for every vertex."""
    from scipy.spatial import cKDTree
    body = np.asarray(body); d_out = np.zeros_like(Pc); hel = {}; g_ = None; fcs = []
    for ln in open(os.path.join(MHD, 'base.obj')):
        if ln.startswith('g '): g_ = ln.split()[1]
        elif ln.startswith('f '):
            f_ = [int(q.split('/')[0]) - 1 for q in ln.split()[1:]]; fcs.append(f_)
            if g_ in ('helper-l-eye', 'helper-r-eye'): hel.setdefault(g_, set()).update(f_)
    nb = {}
    for f_ in fcs:
        for a1, b1 in zip(f_, f_[1:] + f_[:1]): nb.setdefault(a1, set()).add(b1); nb.setdefault(b1, set()).add(a1)
    depth_ = float(os.environ.get('PEC_EYE_DEPTH', '.0010')); moved = []
    vn2 = np.zeros_like(Pc)
    for f_ in fcs:
        if len(f_) >= 3: vn2[f_] += np.cross(Pc[f_[1]] - Pc[f_[0]], Pc[f_[2]] - Pc[f_[0]])
    vn2 /= np.maximum(np.linalg.norm(vn2, axis=1, keepdims=True), 1e-9)
    for hg, up, lo in (('helper-l-eye', 386, 374), ('helper-r-eye', 159, 145)):
        hv = np.array(sorted(hel[hg])); c = Pc[hv].mean(0); r = np.linalg.norm(Pc[hv] - c, axis=1).max() * .945
        mid = (Pc[mv[up]] + Pc[mv[lo]]) / 2; ep = eye_place(Pc, mv, fph, F_)['L' if 'l-eye' in hg else 'R']
        C = np.array([ep[2] + ep[0], mid[1] + depth_ + r, mid[2] + ep[1]])
        h, rc = r * .18, r * .62; cy = -(r + h - rc)
        V_ = Pc[body] - C; dist = np.linalg.norm(V_, axis=1); dn = V_ / np.maximum(dist, 1e-9)[:, None]
        dc = dn[:, 1] * cy; t = dc + np.sqrt(np.maximum(dc * dc - cy * cy + rc * rc, 0)); k = .0009
        need = .5 * (r + t + np.sqrt((t - r) ** 2 + k * k)) + .0004
        outward = (vn2[body] * dn).sum(1) > .25
        sel = (dist < need) & (V_[:, 1] < r * .3) & (dist > r * .5) & outward
        d_out[body[sel], 1] -= (need[sel] - dist[sel]) / np.maximum(-dn[sel, 1], .35)
        rg = [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7, 33] if 'r-eye' in hg else [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249, 263]
        q_ = Pc[mv[rg]]; tt_ = np.linspace(0, len(q_) - 1, 240); rl = np.stack([np.interp(tt_, np.arange(len(q_)), q_[:, k]) for k in range(3)], 1)
        dm, _ = cKDTree(rl).query(Pc[body]); gap = dist - need
        hug = (gap > .0002) & (gap < .004) & (dm < .003) & (V_[:, 1] < 0) & (outward | (dm < .0018)) & ~sel
        wgt = np.clip(1 - dm[hug] / .003, 0, 1) ** .7
        d_out[body[hug], 1] += (gap[hug] - .0002) * wgt / np.maximum(-dn[hug, 1], .35)
        # (Marie, 26 Dec: "excess lower eyelid" where eye should show) the LOWER lid's rim and the lining just behind it stood off
        # the eyeball as a wide pink shelf between the white and the lid. Below the eye's middle, everything within 4 mm of
        # the opening's edge, whichever way it faces, now lies close on the eyeball, so the white runs down to the lid's edge
        low = (gap > .0002) & (gap < .005) & (dm < .004) & (V_[:, 1] < 0) & (V_[:, 2] < -.001) & ~sel & ~hug
        low &= np.linalg.norm(Pc[body] - q_[8], axis=1) > .0045            # not at the inner corner: by the tear duct the lid leaves the eyeball, and pulled onto it there it tore
        d_out[body[low], 1] += (gap[low] - .0002) * np.clip(1 - dm[low] / .004, 0, 1) ** .5 / np.maximum(-dn[low, 1], .35)
        hug = hug | low
        moved += list(body[hug]) + list(body[sel])
        print('%s: lids seated: %d vertices pushed out over the eyeball (up to %.1f mm), %d settled back onto it (up to %.1f mm)' % (hg, sel.sum(), ((need - dist)[sel].max() if sel.any() else 0) * 1000, hug.sum(), (gap[hug].max() if hug.any() else 0) * 1000))
    if moved:
        ring_ = set(moved)
        for v in moved: ring_.update(nb.get(v, ()))
        cand = np.array(sorted(ring_)); X = Pc + d_out; X0 = X.copy()
        for it in range(6):
            lam = .4 if it % 2 == 0 else -.42
            avg = np.array([X[list(nb[v])].mean(0) for v in cand]); X[cand] += lam * (avg - X[cand])
        d_out[cand] += X[cand] - X0[cand]
    return d_out

def eyefit():
    """(Marie, 26 Dec: "my eyes don't seem to have the hooded lids, nor a slight downward tilt at the outer corners") Two things,
    added to refine.target as it stands (the shape before is kept as refine.target.before-eyefit):
    1. each upper lid's edge is brought down onto her own, traced from her front photo (lidedge_R/L.npy): on the head it sat up
       to 2.7 mm too high over the outer half, leaving a round, wide-open eye where hers narrows toward the outer corner;
    2. the hood: the skin between her lid and brow hangs in a soft fold that comes down and forward over the lid, deepest over
       the outer half and running on down past the outer corner, which is what gives her eyes their downward cast there."""
    from scipy.spatial import cKDTree
    import shutil
    gain = float(os.environ.get('PEC_EYEFIT', '.85')); hood = float(os.environ.get('PEC_HOOD', '1'))
    F_, P = fitted_points(); M = json.load(open(os.path.join(WD, 'marks.json'))); piv = np.array(F_['pivot']); mv = np.array(M['mesh_verts'])
    V0, body = base_shape(); total = np.zeros_like(P); folded = []
    yawf, pitchf, rollf, lsf, txf, tyf = F_['poses']['front']; Rf = rot(yawf, pitchf, rollf); sf = math.exp(lsf)
    def front_px(Q): o = ortho((Q - piv) @ Rf.T, 'front'); return np.stack([o[:, 0] * sf + txf, -o[:, 1] * sf + tyf], 1)
    def lid_line(Pn, ring):
        cur = Pn[mv[ring]]; tt = np.linspace(0, len(cur) - 1, 200)
        return tt / (len(cur) - 1), np.stack([np.interp(tt, np.arange(len(cur)), cur[:, k]) for k in range(3)], 1)
    for side, ring in (('R', [33, 246, 161, 160, 159, 158, 157, 173, 133]), ('L', [263, 466, 388, 387, 386, 385, 384, 398, 362])):   # outer corner first
        # (Marie, 26 Dec: "the right eye looks slightly more closed than it should be") her right lid does sit lower in the
        # photo, but brought the whole way down, under the hood, it read as half shut: that side comes down less, with a lighter fold
        gs = gain * (.6 if side == 'R' else 1.); hs_ = hood * (.8 if side == 'R' else 1.)
        # (Marie, 26 Dec) HER OWN OUTLINE of the eye opening, drawn by her on her front photo (lidoutline_<side>.npy: x, upper y,
        # lower y, in photo pixels), wherever she has given one, replaces my traced edge for that eye and is followed all but
        # exactly, right into the corners. My traced edge stopped short of the inner corner and ran high there, so the photo's own
        # lid shading landed on the skin above the model's lid: the brown second line she saw.
        op = os.path.join(WD, 'lidoutline_%s.npy' % side); own = np.load(op) if os.path.exists(op) else None
        if own is not None: ed = np.stack([own[:, 0], own[:, 1], own[:, 1]], 1); ey = own[:, 1].copy(); gs = .95 if side == 'R' else .85      # her right from her photo; her left drawn roughly on a render
        ed = np.load(os.path.join(WD, 'lidedge_%s.npy' % side)); ey = np.convolve(np.pad(ed[:, 2].astype(float), 4, mode='edge'), np.ones(9) / 9, 'valid')
        for it in range(3):
            Pn = P + total; u, line = lid_line(Pn, ring); lp = front_px(line)
            dzl = (lp[:, 1] - np.interp(lp[:, 0], ed[:, 0], ey)) / sf                     # + = the head's edge lower than hers
            dzl[(lp[:, 0] < ed[:, 0].min() - (8 if own is not None else 0)) | (lp[:, 0] > ed[:, 0].max() + (8 if own is not None else 0))] = 0
            dzl = np.convolve(np.pad(dzl, 12, mode='edge'), np.ones(25) / 25, 'valid') * np.sin(np.pi * u) ** (.15 if own is not None else .5)
            if it == 0: print('%s upper lid edge against her traced edge, mm (+ = head lower), outer to inner: %s' % (side, np.round(dzl[::25] * 1000, 1)))
            Pb = Pn[body]; dd, jj = cKDTree(line).query(Pb); up_ = np.clip((Pb[:, 2] - line[jj, 2]) / .0015 + 1, 0, 1)
            total[body, 2] += dzl[jj] * gs * np.exp(-(dd / .0045) ** 2) * up_ * (Pb[:, 1] < line[:, 1].max() + .012)
        fo = os.path.join(WD, 'lidfold_%s.npy' % side)
        if os.path.exists(fo):
            # (Marie, 26 Dec) HER OWN FOLD. She has a double fold of loose lid skin and drew both lines on her photo
            # (lidfold_<side>.npy: x, lower fold y, upper fold y); "the best solution would simply be to make it one wider kind
            # of shaded fold". So: one soft crease along the middle of her two lines, a little wider where they stand further
            # apart, with the skin above it rolling gently forward and down over it. It sits where hers does, 6 to 8 mm above
            # the lid edge and running out past the outer corner, not low on the lashes as my guessed hood did.
            fl = np.load(fo); Pn = P + total; u, line = lid_line(Pn, ring); Pb = Pn[body]; pb = front_px(Pb)
            ym = np.interp(pb[:, 0], fl[:, 0], (fl[:, 1] + fl[:, 2]) / 2); hw = np.interp(pb[:, 0], fl[:, 0], np.abs(fl[:, 1] - fl[:, 2]) / 2) / sf
            d = (ym - pb[:, 1]) / sf                                                  # metres above the crease
            endw = np.clip((pb[:, 0] - fl[0, 0]) / (.006 * sf), 0, 1) ** 1.5 * np.clip((fl[-1, 0] - pb[:, 0]) / (.006 * sf), 0, 1) ** 1.5      # dying away gently at both ends: ending abruptly, the crease pinched the lid by the inner corner
            near = (Pb[:, 1] < line[:, 1].max() + .016) * endw
            cr = np.exp(-(d / (.0016 + hw * .5)) ** 2); roll = np.exp(-((d - (hw + .0028)) / .0027) ** 2); fk = float(os.environ.get('PEC_FOLD', '1'))
            total[body, 1] += .0008 * fk * cr * near; total[body, 1] -= .0013 * fk * roll * near; total[body, 2] -= .0007 * fk * roll * near
            folded += list(np.asarray(body)[(np.maximum(cr, roll) * near) > .04])
            continue
        # the hood (my own guess, used only for an eye she has not drawn)
        Pn = P + total; u, line = lid_line(Pn, ring); Pb = Pn[body]; sg = 1 if line[0, 0] > 0 else -1
        d2, jj = cKDTree(line[:, [0, 2]]).query(Pb[:, [0, 2]]); h = Pb[:, 2] - line[jj, 2]; uu = u[jj]
        near = (Pb[:, 1] < line[:, 1].max() + .014) & (np.abs(Pb[:, 0] - line[:, 0].mean()) < .03)
        wl = np.interp(uu, [0, .45, .85, 1], [1, 1, .3, .12])                           # deepest over the outer half, little by the nose
        g = np.sin(np.pi * np.clip((h - .0012) / .0082, 0, 1) ** .8) ** 1.2 * (d2 < .0125)   # a fold whose fullest part hangs low, about 3 to 4 mm above the lash line
        total[body, 2] -= .0034 * hs_ * wl * g * near; total[body, 1] -= .0027 * hs_ * wl * g * near
        # and on past the outer corner: the fold runs down and outward, a little lower than the corner itself
        oc = line[0]; lat = (Pb[:, 0] - oc[0]) * sg; hz = Pb[:, 2] - oc[2]
        w2 = np.exp(-((lat - .004) / .006) ** 2 - ((hz - .003) / .006) ** 2) * near          # soft-edged: cut off sharply, it stood out as a ledge beside the eye
        total[body, 2] -= .0012 * hs_ * w2; total[body, 1] -= .0005 * hs_ * w2
    # 3. the lower lids, onto the face points of her front photo: with the upper lid lower, the eye sits a little lower in its
    #    opening, as hers does, and the head's lower lid (0.3 to 1 mm high) then cut across the bottom of the eyeball
    fph = np.array(M['front_photo'], float)
    for side, ring in (('R', [33, 7, 163, 144, 145, 153, 154, 155, 133]), ('L', [263, 249, 390, 373, 374, 380, 381, 382, 362])):
        op = os.path.join(WD, 'lidoutline_%s.npy' % side); own = np.load(op) if os.path.exists(op) else None
        for it in range(3 if own is not None else 2):
            Pn = P + total; u, line = lid_line(Pn, ring); hp_ = front_px(Pn[mv[ring]])
            tgt_ = np.interp(hp_[:, 0], own[:, 0], own[:, 2]) if own is not None else fph[ring][:, 1]
            dz = (hp_[:, 1] - tgt_) / sf; dzl = np.interp(u, np.linspace(0, 1, len(ring)), dz) * np.sin(np.pi * u) ** (.15 if own is not None else .5)
            dzl = np.convolve(np.pad(dzl, 12, mode='edge'), np.ones(25) / 25, 'valid')
            if it == 0: print('lower lid against her photo, mm (+ = head lower), outer to inner: %s' % np.round(dz * 1000, 1))
            Pb = Pn[body]; dd, jj = cKDTree(line).query(Pb); dn_ = np.clip((line[jj, 2] - Pb[:, 2]) / .0015 + 1, 0, 1)
            total[body, 2] += dzl[jj] * gain * np.exp(-(dd / .0045) ** 2) * dn_ * (Pb[:, 1] < line[:, 1].max() + .012)
    # (Marie, 26 Dec: "the inner 2/3 of the right eye still makes a straight cutoff line... it looks like she is squinching her eye";
    # the whole bottom of the iris should show, as on her left) Fitting the lid's EDGE POINTS to her outline was not enough: a
    # lid has thickness, and its rim, the strip between the lash line and the eyeball, still stood inside her outline and cut
    # straight across the iris. So now nothing of the lid may lie inside the outline she drew: every bit of lid skin that does,
    # rim and lining included, is moved out to the outline's nearer edge (and a hair beyond), and is seated on the eyeball after.
    from scipy.spatial import cKDTree as _KD
    for side, rgs in (('R', ([33, 246, 161, 160, 159, 158, 157, 173, 133], [33, 7, 163, 144, 145, 153, 154, 155, 133])), ('L', ([263, 466, 388, 387, 386, 385, 384, 398, 362], [263, 249, 390, 373, 374, 380, 381, 382, 362]))):
        op = os.path.join(WD, 'lidoutline_%s.npy' % side)
        if not os.path.exists(op): continue
        own = np.load(op)
        for it in range(2):
            Pn = P + total; Pb = Pn[body]; pb = front_px(Pb)
            ln_ = np.concatenate([lid_line(Pn, rg)[1] for rg in rgs]); dd, _ = _KD(ln_).query(Pb)
            yU = np.interp(pb[:, 0], own[:, 0], own[:, 1]); yL = np.interp(pb[:, 0], own[:, 0], own[:, 2]); mg = .00025 * sf
            inx = (pb[:, 0] > own[0, 0] + .0015 * sf) & (pb[:, 0] < own[-1, 0] - .0015 * sf)
            ins = inx & (dd < .006) & (pb[:, 1] > yU - mg) & (pb[:, 1] < yL + mg) & (Pb[:, 1] < ln_[:, 1].max() + .004)
            up_ = (pb[:, 1] - yU) < (yL - pb[:, 1])
            dz = np.where(up_, (pb[:, 1] - (yU - mg)), -((yL + mg) - pb[:, 1])) / sf          # + = up
            total[body[ins], 2] += dz[ins]
            if it == 0: print('%s: %d bits of lid stood inside her outline; moved out by up to %.1f mm' % (side, ins.sum(), np.abs(dz[ins]).max() * 1000 if ins.any() else 0))
    if folded:
        # the fold is laid on a coarse mesh: left as it falls, its upper edge stood up as a ragged ledge. The skin it moved is smoothed
        nb_ = {}
        for ln in open(os.path.join(MHD, 'base.obj')):
            if ln.startswith('f '):
                f_ = [int(q.split('/')[0]) - 1 for q in ln.split()[1:]]
                for a1, b1 in zip(f_, f_[1:] + f_[:1]): nb_.setdefault(a1, set()).add(b1); nb_.setdefault(b1, set()).add(a1)
        cand = np.array(sorted(set(folded))); X = P + total; X0 = X.copy()
        for it in range(18):
            lam = .5 if it % 2 == 0 else -.5
            avg = np.array([X[list(nb_[v])].mean(0) for v in cand]); X[cand] += lam * (avg - X[cand])
        total[cand] += X[cand] - X0[cand]
    for _ in range(2): total += seat_lids(P + total, body, mv, fph, F_)
    rp = os.path.join(WD, 'refine.target'); shutil.copy(rp, rp + '.before-eyefit')
    cur = {}; head_ = [ln for ln in open(rp) if ln.startswith('#')]
    for ln in open(rp):
        a = ln.split()
        if len(a) == 4 and not ln.startswith('#'): cur[int(a[0])] = np.array(a[1:], float)
    for i in np.nonzero(np.abs(total).sum(1) > 1e-6)[0]:
        d = total[i]; cur[int(i)] = cur.get(int(i), np.zeros(3)) + np.array((d[0] * 10, d[2] * 10, -d[1] * 10))
    with open(rp, 'w') as f:
        f.writelines(head_); f.write('# + upper lids onto her traced edges, and the hooded fold (face_build.py eyefit)\n')
        for i in sorted(cur): f.write('%d %.5f %.5f %.5f\n' % (i, *cur[i]))
    mvd = np.linalg.norm(total, axis=1) * 1000
    print('eyefit: %d vertices moved, most %.1f mm (the shape before is kept as refine.target.before-eyefit)' % ((mvd > .05).sum(), mvd.max()))

def neckfit():
    """(Marie, 26 Dec: "I like my face to look like me"; the lower face to be wider and softer) Measured in her front photo's own
    view, the face's outline already lay within about 1 mm of hers from the ears to the chin. What made the jaw read narrow and
    egg-shaped was the NECK under it: the stock neck, some 12 mm a side narrower than hers. This adds MakeHuman's own neck shapes
    to refine.target (wider, a little fuller round, a little soft fullness under the jaw); the shape before is kept as
    refine.target.before-neckfit. PEC_NECK scales all three."""
    import shutil
    k = float(os.environ.get('PEC_NECK', '1'))
    rp = os.path.join(WD, 'refine.target'); shutil.copy(rp, rp + '.before-neckfit')
    cur = {}; head_ = [ln for ln in open(rp) if ln.startswith('#')]
    for ln in open(rp):
        a = ln.split()
        if len(a) == 4 and not ln.startswith('#'): cur[int(a[0])] = np.array(a[1:], float)
    n_ = 0
    for name, w in (('neck-scale-horiz-incr', .85), ('measure-neck-circ-incr', .5), ('neck-double-incr', .3)):
        for ln in open(os.path.join(MHD, 'targets', 'body', name + '.target')):
            a = ln.split()
            if len(a) == 4 and not ln.startswith('#'): i = int(a[0]); cur[i] = cur.get(i, np.zeros(3)) + np.array(a[1:], float) * w * k; n_ += 1
    with open(rp, 'w') as f:
        f.writelines(head_); f.write('# + her neck: wider, fuller, a little soft under the jaw (face_build.py neckfit)\n')
        for i in sorted(cur): f.write('%d %.5f %.5f %.5f\n' % (i, *cur[i]))
    print('neckfit: %d vertex moves added (the shape before is kept as refine.target.before-neckfit)' % n_)

def wingfit():
    """(Marie, 26 Dec: the nose wings as well, "I like my face to look like me") Across the outside of the wings her nose measures
    about 2 mm wider in her front photo than the head's did (31.6 against 29.7 mm at the face points). Each wing is eased outward
    by what its own side lacks, and a touch fuller, fading out over about 7 mm; the tip, bridge and nostril line are not moved.
    Added to refine.target (the shape before is kept as refine.target.before-wingfit)."""
    import shutil
    F_, P = fitted_points(); M = json.load(open(os.path.join(WD, 'marks.json'))); piv = np.array(F_['pivot']); mv = np.array(M['mesh_verts'])
    fph = np.array(M['front_photo'], float); V0, body = base_shape(); total = np.zeros_like(P)
    yawf, pitchf, rollf, lsf, txf, tyf = F_['poses']['front']; Rf = rot(yawf, pitchf, rollf); sf = math.exp(lsf)
    def front_px(Q): o = ortho((Q - piv) @ Rf.T, 'front'); return np.stack([o[:, 0] * sf + txf, -o[:, 1] * sf + tyf], 1)
    hp = front_px(P[mv]); cxp, cxh = fph[1, 0], hp[1, 0]; Pb = P[body]
    for k in (129, 358):
        lack = (abs(fph[k, 0] - cxp) - abs(hp[k, 0] - cxh)) / sf; lack = float(np.clip(lack, 0, .0025)) * float(os.environ.get('PEC_WING', '.9'))
        c = P[mv[k]]; w = np.exp(-(np.linalg.norm(Pb - c, axis=1) / .0065) ** 2) * (np.sign(Pb[:, 0]) == np.sign(c[0]))
        total[body, 0] += np.sign(c[0]) * lack * w; total[body, 1] -= .25 * lack * w
        print('nose wing on the %s: eased out %.1f mm' % ('+x side' if c[0] > 0 else '-x side', lack * 1000))
    rp = os.path.join(WD, 'refine.target'); shutil.copy(rp, rp + '.before-wingfit')
    cur = {}; head_ = [ln for ln in open(rp) if ln.startswith('#')]
    for ln in open(rp):
        a = ln.split()
        if len(a) == 4 and not ln.startswith('#'): cur[int(a[0])] = np.array(a[1:], float)
    for i in np.nonzero(np.abs(total).sum(1) > 1e-6)[0]:
        d = total[i]; cur[int(i)] = cur.get(int(i), np.zeros(3)) + np.array((d[0] * 10, d[2] * 10, -d[1] * 10))
    with open(rp, 'w') as f:
        f.writelines(head_); f.write('# + nose wings eased out to her width (face_build.py wingfit)\n')
        for i in sorted(cur): f.write('%d %.5f %.5f %.5f\n' % (i, *cur[i]))

if __name__ == '__main__':
    cmd = sys.argv[1]
    {'clay': clay, 'marks': marks, 'fit': fit, 'bake': bake, 'project': project, 'look': look, 'refine': refine, 'profilefit': profilefit, 'eyefit': eyefit, 'neckfit': neckfit, 'wingfit': wingfit}[cmd]()
