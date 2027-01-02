"""Petunia's burgundy tour gown, on the 3D Petunia (20 Dec 2026).

Marie's own tour costume, from her photos: every garment is its own piece, fitted to the MakeHuman body that carries her face
(face_build.py), so outfits can be swapped and each piece changed on its own.

  chemisette   black velvet front and a high frilled stand collar
  jet_bib      a fringe of jet and garnet beads below the collar
  choker       a fine silver chain round the collar
  bodice       a cropped burgundy jacket: a ruffle straight across the bust with two fabric roses, puffed shoulders, long sleeves
  sleeve_*     each sleeve's flared ruffled cuff, with black lace inside (lace_cuff_*)
  corset       black underbust, a front busk with three clasps, laced up the back
  waist_frill  a copper satin frill under the corset's lower edge
  sash         wine satin ribbon tails and two thin pink ties hanging from the corset front
  skirt        burgundy crepe: fitted over the hips, flaring to the floor, with a ruffled hem
  apron_frill  the gathered ruffle that sweeps diagonally across the front of the skirt
  tiers        wine satin ruffled tiers round the sides and back, over a bustle, into a short train
  bustle_bow   a big burgundy bow at the back of the waist, with a fabric rose and copper satin streamers
  gloves       black lace fingerless gloves
  boots        black lace-up boots

Her photos and face files stay out of this repo (see the private face kit); this script only reads them from the work folder.

  python3 tools/costume_tour.py [--hair] [--quick] [--views front,back,tq,tqb,side] [--only piece,piece]
      -> /home/claude/scratch/gown/tour-<view>.png
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[1:]
sys.argv = [sys.argv[0], 'look'] + [a for a in ARGS if not a.startswith('-') and '/' in a]   # face_build reads its work folder from argv
import numpy as np
import face_build as FB
import bpy, bmesh
from mathutils import Vector, Matrix
from room3d import mat, area, sph, cyl, lathe, TEX
import char_mh as CM
import cloth_sim as CS
import body_fit as BF
import cv2

OUT = '/home/claude/scratch/gown'; os.makedirs(OUT, exist_ok=True)
def opt(name, default=None):
    for a in ARGS:
        if a.startswith('--' + name + '='): return a.split('=', 1)[1]
    return default
QUICK = '--quick' in ARGS

# ------------------------------------------------------------------------------------------------ mesh helpers
def grid(P, name, m, cyclic=False, smooth=True, thick=0., sub=1, parent=None, body=None):
    """a surface from a grid of points P[rows][cols] (numpy, shape r x c x 3); cyclic joins the last column to the first"""
    P = np.asarray(P, float); R, C = P.shape[:2]
    bm = bmesh.new(); V = [[bm.verts.new(tuple(P[i, j])) for j in range(C)] for i in range(R)]
    uvl = bm.loops.layers.uv.new()
    for i in range(R - 1):
        for j in range(C if cyclic else C - 1):
            j2 = (j + 1) % C
            f = bm.faces.new((V[i][j], V[i][j2], V[i + 1][j2], V[i + 1][j]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): lp[uvl].uv = (b / max(1, C - 1), a / max(1, R - 1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    if thick:
        so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = thick; so.offset = 0
    if sub:
        sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = sub
    if parent: CM.bone_parent(o, body, parent)
    return o

def carve(o, planes, kill, snap=None):
    """clean garment edges: slice the mesh along each plane (point, normal), then remove the faces whose centre kill() rejects.
    (A cut along the skin's own vertices leaves a ragged edge; a slice leaves a straight one.)"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no)
    bad = [f for f in bm.faces if kill(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
    # stray scraps (a few faces cut off from the garment, e.g. on a thumb) go
    bm.faces.ensure_lookup_table(); bm.faces.index_update(); seen = set(); islands = []
    for f in bm.faces:
        if f.index in seen: continue
        stack = [f]; isl = []; seen.add(f.index)
        while stack:
            g = stack.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        islands.append(isl)
    if len(islands) > 1:
        big = max(len(i) for i in islands)
        scraps = [f for i in islands if len(i) < big * .05 for f in i]
        bmesh.ops.delete(bm, geom=scraps, context='FACES')
        loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
    if snap:                                                       # a curved edge: its boundary vertices moved onto the curve
        for v in bm.verts:
            if v.is_boundary:
                z = snap(v.co)
                if z is not None: v.co.z = z
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    return o

def join(objs, name):
    objs = [o for o in objs if o]
    if not objs: return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name
    return objs[0]

def frame(t):
    """two unit vectors at right angles to t"""
    t = Vector(t).normalized(); a = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
    u = t.cross(a).normalized(); v = t.cross(u).normalized(); return u, v

def tube_along(pts, radii, m, name, segs=40, wave=None, parent=None, body=None, thick=.0015):
    """a tube (open both ends) along a polyline, radius per point; wave(i, th) multiplies the radius (for ruffled edges)"""
    pts = [Vector(p) for p in pts]; rows = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); u, v = frame(t); row = []
        for k in range(segs):
            th = 2 * math.pi * k / segs; r = radii[i] * (wave(i, th) if wave else 1)
            row.append(tuple(p + (u * math.cos(th) + v * math.sin(th)) * r))
        rows.append(row)
    return grid(np.array(rows), name, m, cyclic=True, thick=thick, parent=parent, body=body)

# ------------------------------------------------------------------------------------------------ materials
def lace_png(name='lace', px=512, seed=4):
    """a black lace: a hexagonal net with little flowers and scalloped bands, as an opacity map (white = thread)"""
    rng = np.random.default_rng(seed); img = np.zeros((px, px), np.uint8)
    step = 14
    for y in range(0, px + step, step):
        for x in range(0, px + step, step):
            ox = (step // 2) if (y // step) % 2 else 0
            cv2.circle(img, (x + ox, y), step // 2, 255, 1, cv2.LINE_AA)
    for k in range(26):
        cx, cy = rng.integers(0, px, 2); r = int(rng.integers(10, 22))
        for a in range(6):
            th = a * math.pi / 3 + rng.random() * .3
            cv2.ellipse(img, (int(cx + math.cos(th) * r * .6), int(cy + math.sin(th) * r * .6)), (r // 2, r // 4), math.degrees(th), 0, 360, 255, -1, cv2.LINE_AA)
        cv2.circle(img, (int(cx), int(cy)), r // 4, 0, -1, cv2.LINE_AA); cv2.circle(img, (int(cx), int(cy)), r // 4, 255, 2, cv2.LINE_AA)
    img = np.maximum(img, np.roll(img, px // 2, 0))     # tiles both ways well enough at this scale
    p = os.path.join(TEX, name + '.png'); cv2.imwrite(p, img); return p

def lace_mat(name='lace', col=(.008, .007, .008), scale=6.):
    m = mat(name, col, rough=.6, sheen=.6)
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    uv = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, 1)
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(lace_png()); im.image.colorspace_settings.name = 'Non-Color'
    L(uv.outputs['UV'], mp.inputs['Vector']); L(mp.outputs['Vector'], im.inputs['Vector']); L(im.outputs['Color'], b.inputs['Alpha'])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m

def bone_ridges_png(name='boning', px=512, n=16):
    """the corset's boning channels: soft vertical ridges, as a height map"""
    x = np.linspace(0, n * 2 * math.pi, px); col = ((np.cos(x) * .5 + .5) ** 6 * 255).astype(np.uint8)
    p = os.path.join(TEX, name + '.png'); cv2.imwrite(p, np.tile(col, (px, 1))); return p

def mats():
    M = {}
    # all of it medium-weight crepe (Marie, 20 Dec: "There is no satin on this dress"; not velvet either): matte, a fine weave
    # crimson for the bodice, front skirt and flounces; the same red deeper for the tiers; a red copper; black for the front
    M['crepe'] = CS.crepe('crepe', (.11, .005, .021))
    M['petticoat'] = CS.crepe('petticoat', (.012, .01, .011), rough=.9, sheen=.1)   # black cotton: unseen but at the vent
    M['tier'] = CS.crepe('tier', (.055, .0028, .0105))
    M['satin'] = M['tier']                                         # (older names, same cloth)
    M['copper'] = CS.crepe('copper', (.085, .013, .012))
    M['velvet'] = CS.crepe('blackcrepe', (.009, .008, .009), sheen=.35)
    # the corset: black cotton twill over the boning, a little smoother than crepe, still not glossy
    M['blacksatin'] = mat('corset', (.009, .008, .009), rough=.55, sheen=.2, tex=bone_ridges_png(), scale=1., amt=.05, bump=.35)
    M['lace'] = lace_mat()
    M['jet'] = mat('jet', (.012, .006, .008), rough=.08, coat=1.)
    M['garnet'] = mat('garnet', (.30, .01, .04), rough=.05, transmission=.6, coat=.6)
    M['silver'] = mat('silver', (.8, .8, .82), rough=.22, metal=1.)
    M['leather'] = mat('leather', (.012, .010, .010), rough=.4, coat=.3)
    M['rose'] = CS.crepe('rose', (.075, .0035, .014))
    M['pink'] = mat('pink', (.55, .03, .12), rough=.3, sheen=.3)
    M['bone'] = mat('bone', (.75, .7, .58), rough=.4)
    return M

# ------------------------------------------------------------------------------------------------ the body's measures
class Measure:
    def __init__(self, body):
        self.b = body; self.P = np.array([v.co[:] for v in body.obj.data.vertices])
        torso = self.P[np.abs(self.P[:, 0]) < .2]; self.torso = torso
    def posed(self):
        """the same measurer, reading her as she now stands (the armature applied), not her rest pose"""
        m = Measure.__new__(Measure); m.b = self.b
        ob = self.b.obj; ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
        m.P = np.array([(ob.matrix_world @ v.co)[:] for v in me.vertices]); ev.to_mesh_clear()
        m.torso = m.P[np.abs(m.P[:, 0]) < .2]; return m
    def ring(self, z, half=.21, dz=.006):
        """the torso's outline at height z (arms left out): centre and half-widths"""
        s = self.P[(np.abs(self.P[:, 2] - z) < dz) & (np.abs(self.P[:, 0]) < half)]
        return s
    def radius_at(self, z, th, cx=0., cy=-.05, half=.21):
        """how far the skin reaches from (cx, cy) in direction th at height z"""
        s = self.ring(z, half)
        if not len(s): return .1
        a = np.arctan2(s[:, 1] - cy, s[:, 0] - cx); d = np.hypot(s[:, 0] - cx, s[:, 1] - cy)
        da = np.abs((a - th + math.pi) % (2 * math.pi) - math.pi); w = np.exp(-(da / .25) ** 2)
        return float((d * w).sum() / w.sum() if w.sum() > 1e-6 else d.max())

# ------------------------------------------------------------------------------------------------ the pieces
def chemisette(body, M, ms):
    """black velvet: the front of a high-necked blouse showing in the bodice's opening, and a stand collar to just under the jaw,
    finished with a black lace frill"""
    nk = body.joint('neck02'); top = nk.z - .012                    # under the jaw, so the face stays clear (Marie, 20 Dec)
    def test(p):
        if p.z > top or p.z < 1.18: return False
        if p.z > 1.36: return abs(p.x) < .075            # the neck: not the shoulders' tops
        return abs(p.x) < .16
    o = CM.cut_from_body(body, 'chemisette', [], M['velvet'], offset=.0022, thick=.0015, smooth=12, test=test)
    # the collar's frill: a gathered lace band standing up and flaring a little at the top, and a second one at its foot
    s = ms.ring(top - .006, half=.09); cx, cy = float(s[:, 0].mean()), float(s[:, 1].mean())
    r0 = float(np.hypot(s[:, 0] - cx, s[:, 1] - cy).mean()) + .003      # close round the neck (Marie, 20 Dec)
    fr = CM.frill(Vector((cx, cy, 0)), r0, r0 + .004, top - .006, top + .006, M['velvet'], n=26, amp=.1, name='collar_frill')
    CM.bone_parent(fr, body, 'neck01')
    return [o, fr]

def jet_bib(body, M, ms):
    """a fringe of jet and garnet beads hanging below the collar, in loops at the front"""
    nk = body.joint('neck02'); z0 = nk.z - .052; rng = random.Random(5); beads = []
    s = ms.ring(z0, half=.09); cx, cy = float(s[:, 0].mean()), float(s[:, 1].mean())
    for k in range(15):
        a = -math.pi / 2 + (k - 7) * .12                    # across the front of the collar
        r = ms.radius_at(z0, a, cx, cy, half=.12) + .014
        x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
        ln = .02 + .05 * math.exp(-((k - 7) / 4.5) ** 2) * (1 + .2 * rng.random())
        nb = max(4, int(ln / .0058))
        for i in range(nb):
            t = i / (nb - 1); z = z0 - t * ln; yy = y0 - .01 * t           # out over the chest's curve
            last = i == nb - 1
            beads.append(sph(.0042 if last else .0026, (x0, yy, z - (.002 if last else 0)), M['garnet' if (last or i % 3 == 1) else 'jet'],
                             (1, 1, 1.5) if last else (1, 1, 1)))
    for o in beads: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    j = join(beads, 'jet_bib'); CM.bone_parent(j, body, 'neck01'); return [j]

def choker(body, M, ms):
    """a fine silver chain round the base of the collar, a little lower at the front"""
    nk = body.joint('neck02'); z = nk.z - .035; s = ms.ring(z, half=.09); cx, cy = float(s[:, 0].mean()), float(s[:, 1].mean())
    r = float(np.hypot(s[:, 0] - cx, s[:, 1] - cy).mean()) + .02; links = []
    n = 70
    for k in range(n):
        th = 2 * math.pi * k / n; drop = .012 * max(0, -math.sin(th)) ** 2
        p = (cx + r * math.cos(th), cy + r * 1.05 * math.sin(th), z - drop)
        bpy.ops.mesh.primitive_torus_add(major_radius=.0022, minor_radius=.0005, major_segments=10, minor_segments=5, location=p)
        t = bpy.context.active_object; t.rotation_euler = (math.pi / 2 * (k % 2), 0, th + math.pi / 2); t.data.materials.append(M['silver']); links.append(t)
    c = join(links, 'choker'); CM.bone_parent(c, body, 'neck01'); return [c]

def bodice(body, M, ms):
    """the cropped jacket: from just under the bust to the shoulders, open in front in a soft U that shows the velvet, with long
    sleeves to below the elbow (the flared cuffs are their own pieces)"""
    nk = body.joint('neck02'); HEM, OPEN, NECK = 1.13, 1.262, nk.z - .052
    W0, W1 = .118, .066                                            # the opening's half-width at the ruffle and at the neck
    def half(z): return W0 + (W1 - W0) * min(1, max(0, (z - OPEN) / (NECK - OPEN)))
    el = {sd: body.joint('lowerarm01.' + sd) for sd in 'LR'}; wr = {sd: body.joint('wrist.' + sd) for sd in 'LR'}
    def along(p):
        sd = 'L' if p.x > 0 else 'R'; e, w = el[sd], wr[sd]; return (p - e).dot(w - e) / (w - e).length_squared
    def arm(p): return abs(p.x) > .17 and p.z < 1.34
    def test(p):                                                   # generous: the slices below make the real edges
        if arm(p): return along(p) < .7
        return p.z > HEM - .03
    o = CM.cut_from_body(body, 'bodice', [], M['crepe'], offset=.008, thick=.003, smooth=24, test=test)
    sl = Vector((W1 - W0, 0, NECK - OPEN)); nrm = Vector((sl.z, 0, -sl.x)).normalized()
    planes = [((0, 0, HEM), (0, 0, 1)), ((0, 0, OPEN), (0, 0, 1)), ((W0, 0, OPEN), tuple(nrm)), ((-W0, 0, OPEN), (-nrm.x, 0, nrm.z)),
              ((0, 0, NECK), (0, 0, 1))]
    for sd in 'LR':
        e, w = el[sd], wr[sd]; planes.append((tuple(e + (w - e) * .6), tuple((w - e).normalized())))
    def kill(c):
        if arm(c): return along(c) > .6
        if c.z < HEM: return True
        if c.z > NECK: return True
        return c.y < -.02 and c.z > OPEN and abs(c.x) < half(c.z)        # the front opening
    carve(o, planes, kill)
    parts = [o]
    if True: return parts                                          # the bust ruffle and its roses: off for now (Marie, 20 Dec)
    # the ruffle straight across the bust: from the opening's edge round to under each arm, standing out and falling over itself
    z = 1.262; row = []; NR = 121
    for k in range(NR):
        a = -math.pi / 2 + (k - 60) / 60 * 1.15
        r = ms.radius_at(z, a, 0, -.04, half=.17) + .012
        row.append((r * math.cos(a), -.04 + r * math.sin(a), z))
    row = [Vector(p) for p in row]
    rows = []
    for i in range(5):
        t = i / 4; rr = []
        for k, p in enumerate(row):
            out = Vector((p.x, p.y + .04, 0)).normalized()
            u = k / (NR - 1); w = (.6 * math.sin(u * 70) + .4 * math.sin(u * 123 + 1)) * .007 * t
            rr.append(tuple(p + out * (.006 + .02 * t + w) + Vector((0, 0, .01 - .04 * t))))
        rows.append(rr)
    rf = grid(np.array(rows), 'bust_ruffle', M['crepe'], thick=.002, parent='spine01', body=body); parts.append(rf)
    # two fabric roses on her right side of the ruffle
    for (k, dz, s) in ((40, .0, 1.0), (30, -.004, .85)):
        p = row[k] + Vector((0, 0, dz)); out = Vector((p.x, p.y + .04, 0)).normalized()
        parts.append(rose(p + out * .03 + Vector((0, 0, -.008)), out, .013 * s, M['rose'], 'rose_bust%d' % k, body, 'spine01'))
    return parts

def rose(c, facing, r, m, name, body, bone):
    """a fabric rose: a spiral of petals, open at the edge, curled at the centre"""
    u, v = frame(facing); rows = []
    for i in range(7):
        t = i / 6; row = []
        for k in range(73):
            a = k / 72 * 5.5 * math.pi; rr = r * (.12 + .88 * a / (5.5 * math.pi))
            lift = (1 - t) * r * .55 * (1 - .5 * a / (5.5 * math.pi))
            wav = 1 + .12 * math.sin(a * 2.5)
            row.append(tuple(c + (u * math.cos(a) + v * math.sin(a)) * rr * wav * (.75 + .25 * t) + Vector(facing).normalized() * (lift - r * .3 * t)))
        rows.append(row)
    return grid(np.array(rows), name, m, thick=.0012, parent=bone, body=body)

def sleeve_cuffs(body, M):
    """each sleeve ends in a flared, ruffled cuff from half way down the forearm, with black lace falling out of it over the hand"""
    out = []
    for sd in 'LR':
        e = body.joint('lowerarm01.' + sd); w = body.joint('wrist.' + sd); d = (w - e)
        pts = [e + d * t for t in (.48, .62, .78, .92, 1.04, 1.12)]
        out.append(tube_along(pts, [.036, .042, .055, .074, .092, .098], M['crepe'], 'sleeve_' + sd, segs=60,
                              wave=lambda i, th: 1 + .09 * math.sin(11 * th) * (i / 5) ** 1.5, parent='lowerarm01.' + sd, body=body, thick=.002))
        pl = [e + d * t for t in (.8, .95, 1.08, 1.2)]
        out.append(tube_along(pl, [.04, .055, .07, .082], M['lace'], 'lace_cuff_' + sd, segs=60,
                              wave=lambda i, th: 1 + .14 * math.sin(15 * th) * (i / 3), parent='lowerarm01.' + sd, body=body, thick=.001))
    return out

def corset(body, M, ms):
    """black underbust corset: from under the bust to over the hips, with a shallow point at the front, cut from the body and
    smoothed (a corset makes one smooth line); three silver clasps down the busk, grommets and black lacing up the back"""
    def test(p):
        if abs(p.x) > .2: return False
        top = 1.165 - .012 * min(1, abs(p.x) / .1) + (.02 if p.y > 0 else 0)     # dips a little at the sides, lower at the back
        bot = .925 + .02 * min(1, abs(p.x) / .08)                                # a shallow point at the front centre
        if p.y > 0: bot = .935
        return bot <= p.z <= top
    o = CM.cut_from_body(body, 'corset', ['spine', 'pelvis', 'breast', 'upperleg01'], M['blacksatin'], offset=.009, thick=.004, smooth=36,
                         test=lambda p: abs(p.x) < .22 and .85 < p.z < 1.2 and not (p.z < .9 and abs(p.x) < .03 and p.y > -.06 and p.y < .04))
    # the top edge dips under each breast and rises between them and at the back, as an underbust's does
    # its top edge follows the line under the bust (Marie, 20 Dec): found from the body, the lowest point of each breast at each
    # distance from the middle, the edge just under it; between them it rises a little; at the sides and back it is level
    bo_ = body.obj; gi = {g.name: g.index for g in bo_.vertex_groups}; bl = {gi.get('breast.L'), gi.get('breast.R')}
    pts = [v.co for v in bo_.data.vertices if v.co.y < -.06 and max((g.weight for g in v.groups if g.group in bl), default=0) > .3]
    crease = {}
    for p in pts:
        k = int(abs(p.x) / .01); crease[k] = min(crease.get(k, 9), p.z)
    ks = sorted(crease); cx = np.array([(k + .5) * .01 for k in ks]); cz = np.array([crease[k] for k in ks])
    def top(c):
        side = 1.165 + .03 * c.y
        if c.y > -.04 or not len(cx): return side
        ax = abs(c.x)
        if ax < cx.min(): u = float(cz[0]) + .012 * (1 - ax / cx.min())        # the gore between them rises a little
        else: u = float(np.interp(ax, cx, cz)) - .004
        k = min(1, max(0, (ax - (cx.max() - .03)) / .05))               # eased round to the level of the sides
        return u * (1 - k) + side * k
    # the lower edge comes down over the hips (Marie, 20 Dec): its curve sets the line into the hips, and it covers where the
    # skirt, the frill and the sash are fastened on. A shallow point at the front, a little higher at the back.
    def bot(c): return .885 - .014 * math.exp(-(c.x / .05) ** 2) * (1 if c.y < -.04 else 0) + (.01 if c.y > .02 else 0)
    carve(o, [], lambda c: c.z > top(c) or c.z < bot(c), snap=lambda c: top(c) if c.z > 1.0 else bot(c))
    # the boning ridges run up and down: map the ridge picture by angle round the waist
    me = o.data; uvl = me.uv_layers.active or me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (math.atan2(co.y + .05, co.x) / (2 * math.pi) + .5, co.z * 2)
    n_ = M['blacksatin'].node_tree.nodes
    for nd in n_:
        if nd.type == 'TEX_COORD':
            for l_ in list(nd.outputs['Object'].links): M['blacksatin'].node_tree.links.remove(l_)
            uvn = n_.new('ShaderNodeUVMap'); M['blacksatin'].node_tree.links.new(uvn.outputs['UV'], [x for x in n_ if x.type == 'MAPPING'][0].inputs['Vector'])
    parts = [o]
    # the busk's clasps: three silver studs and hooks down the centre front
    for k, z in enumerate((1.12, 1.06, 1.0)):
        a = -math.pi / 2; r = ms.radius_at(z, a, 0, -.05, half=.15) + .021
        parts.append(sph(1, (0, -.05 - r, z), M['silver'], (.0075, .004, .0055), name='clasp'))
        parts.append(cyl(.0012, .022, (0, -.05 - r - .001, z), M['silver'], rot=(0, math.pi / 2, 0), bevel=0, name='busk'))
    # a fine silver edge at the top and bottom of the busk opening
    # the back lacing: two rows of grommets and the laces crossing between them
    gl = []
    for k in range(11):
        z = .905 + k * .024; a = math.pi / 2; r = ms.radius_at(z, a, 0, -.05, half=.15) + .02
        for sx in (-1, 1):
            p = Vector((sx * .018, -.05 + r, z))
            bpy.ops.mesh.primitive_torus_add(major_radius=.0035, minor_radius=.0012, location=p); t = bpy.context.active_object
            t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(M['silver']); gl.append(t)
        if k < 10:
            for sx in (-1, 1):
                z2 = z + .024; r2 = ms.radius_at(z2, a, 0, -.05, half=.15) + .021
                gl.append(cyl(.0012, 1, (0, 0, 0), M['jet'], verts=8, bevel=0, name='lace'))
                a_, b_ = Vector((sx * .018, -.05 + r + .002, z)), Vector((-sx * .018, -.05 + r2 + .002, z2))
                c_ = gl[-1]; c_.scale = (1, 1, (b_ - a_).length); c_.location = (a_ + b_) / 2
                c_.rotation_euler = (b_ - a_).to_track_quat('Z', 'Y').to_euler()
    parts += gl
    rest = [p for p in parts[1:]]
    j = join(rest, 'corset_hardware'); CM.bone_parent(j, body, 'spine03')
    return [o, j]

def waist_frill(body, M, ms):
    """copper satin, gathered in a frill just under the corset, standing out over the hips like a little peplum"""
    rows = []; cy = -.02; NA = 240
    for i in range(6):
        t = i / 5; row = []
        for k in range(NA):
            a = 2 * math.pi * k / NA; z = .962 - .06 * t + (.01 if math.sin(a) > 0 else 0) * (1 - t)
            r = (ms.radius_at(.93, a, 0, cy, half=.2) + .02 + .045 * t) * (1 + .09 * t * math.sin(21 * a + .8 * math.sin(5 * a)))
            row.append((r * math.cos(a), cy + r * math.sin(a), z))
        rows.append(row)
    return [grid(np.array(rows), 'waist_frill', M['copper'], cyclic=True, thick=.002, parent='spine05', body=body)]

def sash(body, M, ms):
    """hanging from the corset's lower front: two wide wine satin ribbon tails, crumpled, and two thin pink ties"""
    out = []
    for (x0, ln, w, sw, nm, m) in ((-.012, .24, .03, .03, 'sash_a', M['satin']), (.016, .2, .026, -.025, 'sash_b', M['satin'])):
        rows = []
        for i in range(14):
            t = i / 13; z = .945 - ln * t; a = -math.pi / 2 + x0 * 4
            r = ms.radius_at(min(z, .93), a, 0, -.02, half=.2) + .028 + .062 * min(1, t * 2.5) + .02 * t
            yc = -.02 - r; xc = x0 + sw * t * t; tw = .35 * math.sin(t * 3.4 + x0 * 40)
            rows.append([(xc + s * w / 2 * math.cos(tw), yc + s * w / 2 * math.sin(tw), z) for s in (-1, 0, 1)])
        out.append(grid(np.array(rows), nm, m, thick=.0015, parent='spine05', body=body))
    return out

# the skirt's outline: a bustle-era line, close in front, fuller at the sides, fullest behind
SK_CY = -.025
def skirt_r(z, a, ms):
    """the crepe skirt's radius from (0, SK_CY) at height z, direction a (0 = her left, -pi/2 = front, pi/2 = back)"""
    hip = ms.radius_at(min(max(z, .84), .93), a, 0, SK_CY, half=.2) + .03
    if z >= .86: return hip
    t = (.86 - z) / .86                                             # 0 at the hips, 1 at the floor
    side = math.cos(a) ** 2; back = max(0, math.sin(a)) ** 2
    return hip + (.07 + .05 * side + .13 * back) * t ** 1.25

def gathers(a, t, amp, seed=0):
    """the soft folds of gathered cloth round a hem: a few long waves and many small ones, growing toward the hem (t = 0..1)"""
    return 1 + amp * t * (.6 * math.sin(19 * a + seed) + .25 * math.sin(33 * a + 2 * seed + 1) + .15 * math.sin(7 * a + seed * 3))

def skirt(body, M, ms):
    """the burgundy crepe skirt: smooth over the hips, falling to the floor, a gathered frill at the hem"""
    rows = []; NZ = 44; NA = 180
    for i in range(NZ):
        t = i / (NZ - 1); z = .95 - t * .93
        row = []
        for k in range(NA):
            a = -math.pi / 2 + 2 * math.pi * k / NA
            zb = .02 + .035 * max(0, -math.sin(a)) ** 2; zz = .95 - t * (.95 - zb)
            r = skirt_r(zz, a, ms) * (1 + .025 * t * math.sin(7 * a + 1) + .012 * t * math.sin(17 * a))   # long soft folds
            row.append((r * math.cos(a), SK_CY + r * math.sin(a), zz))
        rows.append(row)
    sk = grid(np.array(rows), 'skirt', M['crepe'], cyclic=True, thick=.003, parent='spine05', body=body)
    hr = []
    for i in range(5):
        t = i / 4; row = []
        for k in range(NA * 2):
            a = -math.pi / 2 + 2 * math.pi * k / (NA * 2)
            zb = .035 * max(0, -math.sin(a)) ** 2
            r = (skirt_r(.13 + zb, a, ms) + .006 + .028 * t) * gathers(a, t, .05)
            row.append((r * math.cos(a), SK_CY + r * math.sin(a), .14 + zb - .13 * t))
        hr.append(row)
    hm = grid(np.array(hr), 'skirt_hem', M['crepe'], cyclic=True, thick=.002, parent='spine05', body=body)
    return [sk, hm]

def apron_frill(body, M, ms):
    """the deep gathered ruffle that sweeps across the front of the skirt: high at her right hip, falling across to her left knee,
    where it turns down her left side"""
    rows = []; N = 120
    for i in range(6):
        t = i / 5; row = []
        for k in range(N):
            u = k / (N - 1)
            a = -math.pi / 2 - .95 + 1.75 * u                                # from her right side across the front to her left
            z = .62 - .24 * u - .06 * max(0, u - .75) / .25
            zz = z - .1 * t
            r = (skirt_r(zz, a, ms) + .006 + .03 * t) * gathers(a, t, .07, 2)
            row.append((r * math.cos(a), SK_CY + r * math.sin(a), zz))
        rows.append(row)
    return [grid(np.array(rows), 'apron_frill', M['crepe'], thick=.002, parent='spine05', body=body)]

def tier_r(z, a, n, t, ms):
    """where tier n's cloth sits: over the skirt, over the bustle (the top tier), out into the train (the lowest ones)"""
    back = max(0, math.sin(a))
    r = skirt_r(max(z, .01), a, ms) + .02 + .008 * n + .035 * t
    r += .09 * back ** 1.5 * math.exp(-((z - .82) / .1) ** 2)          # the bustle pad under the top tiers
    r += .3 * back ** 3 * max(0, (.24 - z) / .24) ** 1.3                 # the train
    return r

def tiers(body, M, ms):
    """wine satin tiers round the sides and back: five gathered flounces stacked from the bustle down, each overlapping the one
    below, open at the front where the crepe skirt shows, and running out behind into a short train"""
    out = []; NA = 260
    a0, a1 = -math.pi / 2 + .7, 3 * math.pi / 2 - .7                 # from her left front, round the back, to her right front
    tops = [.93, .74, .56, .39, .22]
    for n, zt in enumerate(tops):
        depth = .24
        rows = []
        for i in range(7):
            t = i / 6; row = []
            for k in range(NA):
                u = k / (NA - 1); a = a0 + (a1 - a0) * u
                back = max(0, math.sin(a))
                z = zt - depth * t - .03 * back * (n / 4) * t
                if n == 4: z = max(z, .006 + .004 * t)
                r = tier_r(z, a, n, t, ms) * gathers(a, t, .06, n * 1.7)
                edge = min(u, 1 - u) / .05                                   # the tier's front ends turn under
                if edge < 1: r *= .97 + .03 * edge
                row.append((r * math.cos(a), SK_CY + r * math.sin(a), z))
            rows.append(row)
        out.append(grid(np.array(rows), 'tier%d' % (n + 1), M['satin'], thick=.002, parent='spine05', body=body))
    return out

def bustle_bow(body, M, ms):
    """a big burgundy bow at the small of the back, its loops standing out over the bustle, a crepe rose at the knot, and long
    copper satin streamers falling over the tiers"""
    zc = .9; back = math.pi / 2
    c = Vector((0, SK_CY + tier_r(zc, back, 0, 0, ms) + .045, zc)); out = []
    for sx in (-1, 1):                                                 # the two loops: ribbon round a flat ellipse, puffed
        rows = []
        for i in range(7):
            v = i / 6 - .5; row = []
            for k in range(48):
                th = 2 * math.pi * k / 48
                pinch = .35 + .65 * math.sin(th / 2) ** 2                  # narrow where it meets the knot (th = 0)
                x = sx * (.1 - .1 * math.cos(th)) * (1 - .12 * v * v)
                y = .06 * math.sin(th) + .03 * (1 - math.cos(th)) * .5 + .05 * (1 - 4 * v * v) * math.sin(th / 2) ** 2
                z = v * .14 * pinch + .02 * (1 - math.cos(th)) * .5 * sx - .004 * sx
                row.append(tuple(c + Vector((x, y, z))))
            rows.append(row)
        out.append(grid(np.array(rows).transpose(1, 0, 2), 'bow_loop', M['crepe'], cyclic=False, thick=.002))
    out.append(sph(1, tuple(c + Vector((0, .012, 0))), M['crepe'], (.03, .024, .04), name='bow_knot'))
    # the streamers: two copper tails and a burgundy one, falling from under the knot over the tiers, turning as they go
    for (x0, ln, m, w, ph, nm) in ((-.035, .55, M['copper'], .065, 0., 'streamer_a'), (.03, .47, M['copper'], .055, 1.7, 'streamer_b')):
        rows = []
        for i in range(30):
            t = i / 29; z = zc - .03 - ln * t
            a = back + x0 * 2
            yc = SK_CY + max(tier_r(z, a, 0, 1, ms), tier_r(z, a, 2, 1, ms)) + .012 + .02 * (1 - t)
            tw = .7 * math.sin(t * 4.2 + ph); xc = x0 + .02 * math.sin(t * 3 + ph)
            row = [(xc + s_ * w / 2 * math.cos(tw), yc + s_ * w / 2 * abs(math.sin(tw)) * .5 + .006 * math.sin(9 * t + s_ * 2), z) for s_ in (-1, -.5, 0, .5, 1)]
            rows.append(row)
        out.append(grid(np.array(rows), nm, m, thick=.0018))
    out = [o for o in out if o]
    for o in out: CM.bone_parent(o, body, 'spine05')
    ro = rose(c + Vector((0, .035, 0)), Vector((0, 1, .1)), .024, M['rose'], 'bow_rose', body, 'spine05')
    return out + [ro]

def gloves(body, M):
    """black lace fingerless gloves: the hand to the knuckles and a little way up the wrist"""
    gi = {g.index: g.name for g in body.obj.vertex_groups}
    def test(p):
        if abs(p.x) < .3: return False
        sd = 'L' if p.x > 0 else 'R'; w = body.joint('wrist.' + sd); e = body.joint('lowerarm01.' + sd)
        t = (p - e).dot(w - e) / (w - e).length_squared
        if t < .82: return False
        # the fingers: only to the first knuckle
        best = None
        return True
    o = CM.cut_from_body(body, 'gloves', [], M['lace'], offset=.0015, thick=.0008, test=test)
    # trim the fingers: drop the vertices that belong to the finger bones past their first joint
    bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active
    names = {g.index: g.name for g in o.vertex_groups}; kill = []
    for v in bm.verts:
        w = v[dl] if dl else {}
        if not w: continue
        best = names[max(w.items(), key=lambda kv: kv[1])[0]]
        if best.startswith('finger') and not best.endswith(('1-1.L', '1-1.R')) and ('-2.' in best or '-3.' in best): kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    # uv for the lace: by position, so the net is even
    uvl = o.data.uv_layers.active or o.data.uv_layers.new()
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co; uvl.data[li].uv = (co.x * 8 + co.y * 8, co.z * 8)
    return [o]

def boots(body, M):
    """black lace-up boots, ankle-high plus a little, with a low heel; laced up the front"""
    def test(p): return p.z < .2 and abs(p.x) < .3
    o = CM.cut_from_body(body, 'boots', [], M['leather'], offset=.006, thick=.003, smooth=10, test=test)
    parts = []
    for sd, sx in (('L', 1), ('R', -1)):
        f = body.joint('foot.' + sd)
        parts.append(cyl(.026, .03, (f.x, f.y + .03, .016), M['leather'], name='heel'))
        for k in range(6):                                               # the laces crossing up the front of the ankle
            z = .07 + k * .02; y = f.y - .045 - .004 * k * 0
            parts.append(cyl(.0012, .03, (f.x, y - .01, z), M['leather'], rot=(0, math.pi / 2, .5 * (1 if k % 2 else -1)), verts=8, bevel=0, name='bootlace'))
    j = join(parts, 'boot_heels_laces')
    return [o, j]


# ------------------------------------------------------------------------------------------------ cloth (20 Dec, second pass)
def petticoat_r(z, a, ms):
    """the hidden support's radius (Marie, 20 Dec: the inner skirt is tight; the skirt stood out from the corset "like her waist
    is a separate item that goes on top of a table"): it follows her over the waist and hips, falls nearly straight past the
    thighs and knees, flares a little toward the hem, with a bustle pad behind"""
    if PET_SURF is not None: return pet_outer(z, a) + .002          # the real petticoats, once they have settled
    back = max(0, math.sin(a))
    hipr = max(ms.radius_at(zz, a, 0, SK_CY, half=.2) for zz in (.84, .87, .9)) + .012
    if z >= .87: r = ms.radius_at(min(z, 1.0), a, 0, SK_CY, half=.2) + .004
    else:
        t = (.87 - z) / .87
        r = hipr - .012 * min(1, t / .5) + .07 * max(0, (t - .55) / .45) ** 1.6
        if z > .82: r = max(r, ms.radius_at(.87, a, 0, SK_CY, half=.2) + .012)
    t = max(0, (.87 - z) / .87)
    # a rounded bustle (a box-like one read as "a box in there"), and the fullness carried on down behind into a flare
    # the bustle as a rounded shelf (twice it read as a box): it starts at nothing under the corset's lower edge, curves out
    # over 20 cm like a quarter circle, and carries on into a gentle flare to the floor
    q = math.sin(math.pi / 2 * min(1, max(0, (.885 - z) / .2)))
    return r + .1 * back ** 2 * q + .06 * back ** 2 * t ** 1.3

def supports(ms):
    """what the skirts hang on, hidden: a petticoat that gives the bell its line, a bustle pad behind, and the floor"""
    rows = []
    for i in range(40):
        t = i / 39; z = .965 - t * .955; row = []
        for k in range(96):
            a = 2 * math.pi * k / 96; r = petticoat_r(z, a, ms)
            row.append((r * math.cos(a), SK_CY + r * math.sin(a), z))
        rows.append(row)
    pc = CS.mesh_from_grid(np.array(rows), 'petticoat', bpy.data.materials.new('hidden'), cyclic=True)
    fl = CS.mesh_from_grid(np.array([[(-3, -3, 0), (3, -3, 0)], [(-3, 3, 0), (3, 3, 0)]]), 'floorcol', bpy.data.materials.new('hidden2'))
    for o in (pc, fl): CS.collider(o); o.hide_render = True
    return [pc, fl]

# ------------------------------------------------------------------------------------------------ soft petticoats (21 Dec)
# "Why do the skirts look like there's some kind of basket frame underneath that they're sinking into? It's supposed to be soft
# cloth petticoats." It was a frame: one rigid hidden shell, 96 flat panels round by 40 rings, and the skirts settled into the
# dips between its facets. Marie: plan how things hang as textiles on flesh and bones.
# So, dressed in the order she would dress, each layer resting on what is really under it:
#   her hips (flesh, under the corset)            -> a smooth, fine hidden stand-in for her hips and the fall past her legs
#   a bustle pad, tied on at the small of her back -> a stuffed cushion (horsehair), rounded, narrow across the back
#   the under-petticoat, cotton, from the waist    -> cloth, hangs from her hips over the pad
#   a bustle petticoat's ruffles across the back   -> four rows of starched cotton ruffles, sewn to the under-petticoat
#   two hem ruffles round the bottom               -> starched, they hold the hem out a little, more behind
# Then the skirt is laid out over the real outer surface of all that, and hangs on it.

PET_SURF = None                     # once the petticoats have settled: their outer radius, sampled by height and angle
# 2 Jan 2027, Marie: the bottom of the dress still looked "draped over like a laundry basket ... remove that weird framework
# under the dress". The fine stand-in below was still a rigid tube from her hips to the floor, and every layer settled onto it.
# With FREE_HANG the stand-in stops below her seat: under that there is only what is really there, her legs, and the petticoat
# hangs free from her hips as cloth. (Off by default, so the earlier stills build as they did.)
FREE_HANG = False
FREE_FROM = .60                     # the stand-in's lowest ring when FREE_HANG is on (just below her seat)

def pet_r(a, z, default):
    """outer radius of the petticoat layers alone (her bodice, arms and hands are not petticoat)"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, SK_CY, z)); o_ = c + d * 2.5
    for _ in range(30):
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, -d)
        if not hit: return default
        if not ob.name.startswith('pet'): o_ = loc - d * .002; continue
        return (loc - c).length
    return default

FORM_T = None
def form_r(z, a, ms):
    if FORM_T is not None:
        zs, angs, G = FORM_T; a = (a + math.pi) % (2 * math.pi) - math.pi
        iz = np.clip(np.interp(z, zs, np.arange(len(zs))), 0, len(zs) - 1.001); ia = np.interp(a, angs, np.arange(len(angs)))
        z0, a0 = int(iz), min(int(ia), len(angs) - 2); fz, fa = iz - z0, ia - a0
        return float((G[z0, a0] * (1 - fa) + G[z0, a0 + 1] * fa) * (1 - fz) + (G[z0 + 1, a0] * (1 - fa) + G[z0 + 1, a0 + 1] * fa) * fz)
    return form_raw(z, a, ms)

def make_form_table(ms):
    """the stand-in measured all round, then evened out sideways: cloth hanging from her hips bridges the hollow where her
    thighs meet (Marie, 21 Dec: at the front, at the crotch, the fabric dipped in "like there's a gap in a frame"). Each point
    takes the fullest of her within 25 degrees either side, and that is softened over 10 degrees."""
    global FORM_T
    FORM_T = None; LEG_ENV.clear()
    zs = np.linspace(0., .97, 98); angs = np.linspace(-math.pi, math.pi, 145)
    G = np.array([[form_raw(z, a, ms) for a in angs[:-1]] for z in zs])
    n = G.shape[1]; w1 = int(round(25 / 360 * n)); w2 = int(round(10 / 360 * n))
    M_ = np.max([np.roll(G, k, axis=1) for k in range(-w1, w1 + 1)], axis=0)
    for z_i, z in enumerate(zs):
        if z > .87: M_[z_i] = G[z_i]                        # above the hips the corseted shape stays exactly her own
    S = np.mean([np.roll(M_, k, axis=1) for k in range(-w2, w2 + 1)], axis=0)
    S = np.concatenate([S, S[:, :1]], axis=1)
    FORM_T = (zs, angs, S)

def form_raw(z, a, ms):
    """the hidden stand-in for her: hips as they are (corseted), then the fall of cloth from the hips past her legs. Fine and
    smooth, and kept a little inside everything, so nothing drapes on it directly but the petticoat at her hips."""
    hipr = max(ms.radius_at(zz, a, 0, SK_CY, half=.2) for zz in (.84, .87, .9))
    if z >= .87: return ms.radius_at(min(z, 1.0), a, 0, SK_CY, half=.2) + .002
    t = min(1, (.87 - z) / .12)
    if FREE_HANG:
        # 2 Jan, Marie: "boxiness at the front ... like she has a hanger stuck in it". The line below took the fullest reach of
        # her legs from ankle to hip, and that included her feet: the front of the skirt hung from the line of her toes, 5 cm
        # forward of her just under the bodice point and 8 to 15 cm off her thighs and shins. Here the front and sides are her
        # own hips and thighs at each height (held at the thigh's line below it); only the back still falls straight from the hips
        zz = max(z, FREE_FROM + .02); own = max(leg_at(q, a, ms) for q in (zz - .03, zz, zz + .03)) + .006
        back = max(0, math.sin(a)); return own + max(0., (hipr - .01 * t) - own) * back
    # 1880s skirts are tied back: front and sides lie close, drawn back by tapes inside, the fullness all behind (research,
    # 21 Dec). So below her hips the front and sides draw in toward her legs; the back falls straight from the hips.
    legs = leg_envelope(a, ms) + .015
    back = max(0, math.sin(a)); draw = min(1, max(0, (.8 - z) / .35)) ** 1.2 * (1 - back) ** 1.5 * .85
    return max(legs, hipr - .01 * t - (hipr - legs) * draw)

LEG_ENV = {}
def leg_envelope(a, ms):
    """the outside of her legs in this direction, the fullest anywhere from ankle to hip: cloth falling from her hips clears
    them all the way down. (Measured height by height, it followed every slice of her legs and the stand-in came out ribbed
    in rings, like a basket: Marie, 21 Dec)"""
    k = round(a, 2)
    if k in LEG_ENV: return LEG_ENV[k]
    m = max(leg_at(z, a, ms) for z in np.linspace(.08, .62, 15)); LEG_ENV[k] = m; return m      # below the seat

def leg_at(z, a, ms):
    sl = ms.ring(z, .2); legs = 0.
    if len(sl):
        aa = np.arctan2(sl[:, 1] - SK_CY, sl[:, 0]); dd = np.hypot(sl[:, 0], sl[:, 1] - SK_CY)
        near = np.abs((aa - a + math.pi) % (2 * math.pi) - math.pi) < .3
        if near.any(): legs = float(dd[near].max())                    # the outside of her legs, not an average
    return legs

def bustle_pad(ms, M):
    """a stuffed bustle pad tied on at the small of her back, under the bodice's back point (Marie, 21 Dec: below the bow there
    was "a dip and a gap": the first pad started higher and only swelled out lower down). It comes out from her right at the
    bodice hem, is full (6.5 cm) within a hand's width below it, and rounds off underneath; narrow across her back, about 26 cm"""
    rows = []; NA, NZ = 72, 52; ztop = .878
    for i in range(NZ):
        z = ztop - .3 * i / (NZ - 1)
        d = ztop - z
        prof = math.sin(math.pi / 2 * min(1, d / .09)) ** .8 if d < .09 else math.cos(math.pi / 2 * min(1, (d - .09) / .21)) ** 1.4
        row = []
        for k in range(NA):
            a = math.radians(25 + 130 * k / (NA - 1)); w = math.sin(math.pi * k / (NA - 1)) ** 1.3
            r = form_r(z, a, ms) + .002 + .065 * prof * w
            row.append((r * math.cos(a), SK_CY + r * math.sin(a), z))
        rows.append(row)
    o = CS.mesh_from_grid(np.array(rows), 'petticoat_pad', bpy.data.materials.new('hidden3'))
    o.hide_render = True; CS.collider(o, thick=.002); return o

def soft_supports(ms, M):
    global PET_SURF
    PET_SURF = None
    ms = ms.posed()                                     # her legs as she stands now (feet together), not the rest pose
    make_form_table(ms)
    # the stand-in for her, fine: 288 round x 190 down (the old shell was 96 x 40)
    rows = []
    zlow = FREE_FROM if FREE_HANG else .01
    for i in range(190):
        z = .965 - (.965 - zlow) * i / 189; row = []
        for k in range(288):
            a = 2 * math.pi * k / 288; r = form_r(z, a, ms)
            if FREE_HANG: r -= .03 * min(1, max(0, (.72 - z) / .1))       # and its last rings draw in, so no cloth catches on a rim
            row.append((r * math.cos(a), SK_CY + r * math.sin(a), z))
        rows.append(row)
    pc = CS.mesh_from_grid(np.array(rows), 'petticoat', bpy.data.materials.new('hidden'), cyclic=True)
    fl = CS.mesh_from_grid(np.array([[(-3, -3, 0), (3, -3, 0)], [(-3, 3, 0), (3, 3, 0)]]), 'floorcol', bpy.data.materials.new('hidden2'))
    for o in (pc, fl): CS.collider(o, thick=.002); o.hide_render = True
    if FREE_HANG:                                       # her own legs, as she stands: all that is under the petticoat below her seat
        ob = ms.b.obj; dg = bpy.context.evaluated_depsgraph_get(); lm = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); lm.transform(ob.matrix_world)
        bm = bmesh.new(); bm.from_mesh(lm); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > FREE_FROM + .12], context='VERTS'); bm.to_mesh(lm); bm.free()
        legs = bpy.data.objects.new('legs_form', lm); bpy.context.scene.collection.objects.link(legs); legs.hide_render = True; CS.collider(legs, thick=.004)
    pad = bustle_pad(ms, M)
    cotton = dict(mass=.15, tension=15, compression=15, shear=8, bending=.6, air=1.)
    starched = dict(mass=.12, tension=20, compression=20, shear=10, bending=1.4, air=1.)
    pm = M['petticoat']
    # the under-petticoat: from the waist, a little fuller than her hips, to a hand above the floor
    NA, NZ = 180, 46; cols = []
    for k in range(NA):
        a = 2 * math.pi * k / NA; col = []
        for i in range(NZ):
            z = .955 - (.955 - .1) * i / (NZ - 1)
            under = max(form_r(z, a, ms), (form_r(z, a, ms) if not (30 < math.degrees(a) % 360 < 150) else 0))
            r = form_r(z, a, ms) + (.012 if z > .86 else .006) + (.075 * max(0, math.sin(a)) ** 2 * math.sin(math.pi * min(1, max(0, (.885 - z) / .26))) if z > .62 else 0)
            # cut gored, as they were: close over the hips, then each panel widens to the hem, a little in front, more at
            # the sides, most behind. (Cut as a tube it hung straight down like a column: the "basket" Marie saw)
            back = max(0, math.sin(a)); front = max(0, -math.sin(a)); side = 1 - back - front
            u = min(1, max(0, (.8 - z) / .7)) ** 1.4
            r += u * ((.07 if FREE_HANG else .02) * front + (.06 if FREE_HANG else .04) * side + .17 * back) + .006 * min(1, max(0, (.9 - z) / .1))   # darted flat in front
            col.append((r * math.cos(a), SK_CY + r * math.sin(a), z))
        cols.append(col)
    P = np.array(cols).transpose(1, 0, 2)
    up = CS.mesh_from_grid(P, 'pet_under', pm, cyclic=True)
    CS.cloth(up, pin=CS.pin_group(up, [1. if i < 2 else 0. for i in range(NZ) for k in range(NA)]), **cotton)
    CS.settle(40, label='under-petticoat'); CS.freeze(up); CS.finish(up, .0012); CS.collider(up, thick=.002)
    out = [pc, fl, pad, up]
    # ruffles: gathered strips sewn on along their top edge (pinned there), laid just outside what they are sewn to
    def ruffle(name, z_top, depth, a0, a1, gather, NA_, NZ_=9, flare=.5):
        cols = []
        for k in range(NA_):
            a = a0 + (a1 - a0) * k / (NA_ - 1); col = []
            base = pet_r(a, z_top, form_r(z_top, a, ms) + .01) + .003
            for i in range(NZ_):
                t = i / (NZ_ - 1); z = z_top - depth * t * (1 - .25 * flare)
                r = base + depth * .25 * flare * t
                ph = k * gather + 1.3 * math.sin(k * .37) + .8 * math.sin(k * 1.13)      # gathered by hand: uneven folds
                r += (.009 + .005 * math.sin(k * .21)) * math.sin(ph) * t ** .8          # opening toward the free edge
                col.append((r * math.cos(a), SK_CY + r * math.sin(a), z))
            cols.append(col)
        P = np.array(cols).transpose(1, 0, 2)
        o = CS.mesh_from_grid(P, name, pm)
        CS.cloth(o, pin=CS.pin_group(o, [1. if i == 0 else 0. for i in range(NZ_) for k in range(NA_)]), **starched)
        return o
    # the bustle ruffles, top to bottom: each hangs over the one below, so the lowest is made first
    rows_ = [(.862, .12, 35, 145), (.79, .14, 30, 150), (.715, .14, 28, 152), (.64, .13, 30, 150)]
    rf = [ruffle('pet_ruffle_%d' % n, zt, dp, math.radians(a0), math.radians(a1), 2.3, 110)
          for n, (zt, dp, a0, a1) in reversed(list(enumerate(rows_)))]
    CS.settle(40, label='bustle ruffles')
    for o in rf: CS.freeze(o); CS.finish(o, .0012); CS.collider(o, thick=.002)
    out += rf
    # two hem ruffles, all round: deeper and fuller behind
    # (FREE_HANG, 2 Jan: the two starched ruffles stood out from the free-hanging petticoat as a ledge, and the lower tiers
    # bunched up on it in a lumpy ring. One soft flounce at the very hem instead, lying close.)
    hems = () if FREE_HANG else ((1, .28, .13), (0, .17, .12))
    if FREE_HANG: starched = cotton
    hr = [ruffle('pet_hem_%d' % n, zt, dp, -math.pi / 2, 3 * math.pi / 2 - .001, 2.1, 220, NZ_=11, flare=.1 if FREE_HANG else .35)   # flatter: a wide one rolled the bottom tier up
          for n, zt, dp in hems]
    if hr: CS.settle(30, label='hem ruffles')
    for o in hr: CS.freeze(o); CS.finish(o, .0012); CS.collider(o, thick=.002)
    out += hr
    # the petticoats' outer surface, for laying the skirt out over them
    zs = np.linspace(.0, .97, 98); angs = np.linspace(-math.pi, math.pi, 181)
    G = np.array([[pet_r(a, z, form_r(z, a, ms) + .01) for a in angs] for z in zs])
    PET_SURF = (zs, angs, G)
    return out

def pet_outer(z, a):
    zs, angs, G = PET_SURF
    a = (a + math.pi) % (2 * math.pi) - math.pi
    iz = np.clip(np.interp(z, zs, np.arange(len(zs))), 0, len(zs) - 1.001); ia = np.interp(a, angs, np.arange(len(angs)))
    z0, a0 = int(iz), min(int(ia), len(angs) - 2); fz, fa = iz - z0, ia - a0
    return ((G[z0, a0] * (1 - fa) + G[z0, a0 + 1] * fa) * (1 - fz) + (G[z0 + 1, a0] * (1 - fa) + G[z0 + 1, a0 + 1] * fa) * fz)

def draped_rows(top_z, hem_z, a, ms, NZ, extra, gap=.02, train=0., ramp=.15):
    """one column of a skirt-like panel, laid out just outside the petticoat with `extra` more fabric round (so it falls into
    folds), from top_z, cut to the length that hangs to hem_z over the petticoat (Marie: hems at floor length, no spillover);
    points evenly spaced along the cloth"""
    base = []; pts = []
    for i in range(80):
        z = top_z - (top_z - hem_z) * i / 79
        w = min(1, max(0, (top_z - z) / ramp)) if ramp else 1
        b_ = petticoat_r(z, a, ms) + gap * min(1, (top_z - z) / .06); base.append((b_, z)); pts.append((b_ * (1 + extra * w), z))
    B = np.array(base); L = np.hypot(*np.diff(B, axis=0).T).sum()          # the length it needs, hanging on the petticoat
    P = np.array(pts); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    ss = np.linspace(0, min(L, d[-1]), NZ); r = np.interp(ss, d, P[:, 0]); z = np.interp(ss, d, P[:, 1])
    return [(rr * math.cos(a), SK_CY + rr * math.sin(a), zz) for rr, zz in zip(r, z)]

SLIT_TOP = .5
def skirt_cloth(body, M, ms):
    """the inner skirt in crimson crepe: close over the hips, falling nearly straight to the floor, with a little fabric to
    spare for soft folds; a kick vent up the centre front from the hem to the knee, so she can walk in it"""
    NZ, NA = 56, 200; cols = []
    for k in range(NA):                                              # from one side of the vent round the back to the other
        a = -math.pi / 2 + .012 + (2 * math.pi - .024) * k / (NA - 1)
        cols.append(draped_rows(.94, .05, a, ms, NZ, extra=.14))      # the inner skirt stops clear of the floor (it stretches a little as it hangs)     # top well up under the bodice (21 Dec: was .9, and
                                                                         # where the hem rises at her hips the top showed)
    P = np.array(cols).transpose(1, 0, 2)
    pins = [1. if i == 0 else (.5 if i == 1 else 0.) for i in range(NZ) for k in range(NA)]
    o = CS.mesh_from_grid(P, 'skirt', M['crepe'])
    # closed up the front above the vent: the two edges' vertices there are one
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    # the vent's two edges, marked so the ruffles can find them on the settled skirt: 1 on her right, 2 on her left
    vl = bm.verts.layers.float.new('vent')
    # the opening is an upside-down V (Marie, 21 Dec): from a point at the knee its edges part toward the hem, showing the
    # black petticoat beneath, so the two edges never run side by side up a slit
    angs = [-math.pi / 2 + .012 + (2 * math.pi - .024) * k / (NA - 1) for k in range(NA)]
    dfront = [min(a + math.pi / 2, 3 * math.pi / 2 - a) for a in angs]
    cut = []
    for i in range(NZ):
        z = bm.verts[i * NA].co.z
        if z > SLIT_TOP: continue
        # rounded (Marie, 21 Dec): narrow from the point at the knee, then the edges curve out to the sides toward the hem,
        # like a cutaway, not a straight-sided slit
        u = (SLIT_TOP - z) / SLIT_TOP
        half = .012 + .9 * u ** 1.8                                            # radians either side of centre front
        keep = [k for k in range(NA) if dfront[k] >= half]
        if not keep: continue
        kr, kl = keep[0], keep[-1]
        bm.verts[i * NA + kr][vl] = 1.; bm.verts[i * NA + kl][vl] = 2.
        cut += [bm.verts[i * NA + k] for k in range(NA) if dfront[k] < half - 1e-6]
    tm = {bm.verts[i * NA + NA - 1]: bm.verts[i * NA] for i in range(NZ) if bm.verts[i * NA].co.z > SLIT_TOP}
    bmesh.ops.weld_verts(bm, targetmap=tm)
    cut = list({v for v in cut if v.is_valid})
    bmesh.ops.delete(bm, geom=cut, context='VERTS')
    bm.to_mesh(o.data); bm.free()
    g = o.vertex_groups.new(name='pin')
    for v in o.data.vertices:
        if v.co.z > .935: g.add([v.index], 1., 'REPLACE')
    CS.cloth(o, pin='pin'); return o

def vent_ruffles(body, M, ms, sk):
    """a gathered ruffle down each side of the kick vent, sewn to its edge (found on the settled skirt by the 'vent' mark),
    standing out a little toward the opening and falling in soft folds"""
    me = sk.data; at = me.attributes.get('vent'); out = []; mw = sk.matrix_world
    if at is None: return out
    vals = [d.value for d in at.data]
    for mark, side in ((1., -1), (2., 1)):                          # her right edge sits at x < 0
        pts = sorted([mw @ me.vertices[i].co for i, v in enumerate(vals) if abs(v - mark) < .5], key=lambda p: -p.z)
        if len(pts) < 4: continue
        P = np.array([p[:] for p in pts]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        NZ = 32; ss = np.linspace(0, d[-1], NZ); E = np.stack([np.interp(ss, d, P[:, j]) for j in range(3)], 1)
        rows = []
        for i in range(NZ):
            e = Vector(E[i]); row = []
            # tapered to nothing at the top of the vent (Marie, 21 Dec: two full-width ruffles meeting at the top read as
            # labia): each ruffle grows from nothing over its top 30% and the two never meet
            u = min(1, i / (.3 * (NZ - 1))); wv = u * u * (3 - 2 * u)
            for k in range(7):
                t = k / 6; fold = .018 * t * math.sin(i * 1.9) * wv     # gathered: more cloth along the free edge
                row.append(tuple(e + Vector((-side * .03 * t * wv, -.065 * t * wv + fold, 0))))
            rows.append(row)
        o = CS.mesh_from_grid(np.array(rows), 'vent_ruffle', M['crepe'])
        CS.cloth(o, pin=CS.pin_group(o, [1. if k == 0 else 0. for i in range(NZ) for k in range(7)]), mass=.15, bending=.2)
        out.append(o)
    CS.settle(30, label='vent ruffles')
    for o in out: CS.freeze(o); CS.finish(o, .0012)
    return out

def panel(name, m, angles, top, hem, ms, NZ, extra, gap, ramp, train=lambda a: 0., pin_rows=1, cyclic=False, **fabric):
    """a gathered panel as cloth: one column per angle, from top(a) (sewn, pinned) to hem(a), laid out `gap` outside the
    petticoat with `extra` fabric to gather into folds"""
    cols = [draped_rows(top(a), hem(a), a, ms, NZ, extra, gap=gap, train=train(a), ramp=ramp) for a in angles]
    P = np.array(cols).transpose(1, 0, 2); NA = len(angles)
    pins = [1. if i < pin_rows else (.4 if i == pin_rows else 0.) for i in range(NZ) for k in range(NA)]
    o = CS.mesh_from_grid(P, name, m, cyclic=cyclic)
    CS.cloth(o, pin=CS.pin_group(o, pins), **fabric); return o

def run_cloth(o, frames, label, thick=.0012, collide=True):
    CS.settle(frames, label=label); CS.freeze(o); CS.finish(o, thick)
    if collide: CS.collider(o, thick=.002)
    return o

def outer_r(a, z, default):
    """how far out the outermost cloth already hanging reaches, from the skirt's centre line, at angle a and height z"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, SK_CY, z))
    o_ = c + d * 2.5
    for _ in range(6):                                              # look past her hands and arms: only cloth counts
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, -d)
        if not hit: return default
        if ob.name.startswith(('body', 'gloves', 'boots', 'floor')): o_ = loc - d * .002; continue
        return (loc - c).length
    return default

def tiers_cloth(body, M, ms):
    """the overskirt: five gathered tiers round the sides and back, open at the front. Not curtains (Marie, 20 Dec): narrow at
    the sides, close to the inner skirt, each tier's line angling down from the sides toward the back, where they flare out
    behind over the bustle. Each is laid out just outside the cloth already hanging, and they are hung from the bottom up."""
    a0, a1 = -math.pi / 2 + .62, 3 * math.pi / 2 - .62
    NA = 170; angles = [a0 + (a1 - a0) * k / (NA - 1) for k in range(NA)]
    tops = [.935, .7, .535, .375, .215]; out = []; NZ = 28            # the first tier starts under the bodice (was .895)
    for n in reversed(range(5)):
        cols = []
        for a in angles:
            back = max(0, math.sin(a)); side = 1 - back
            zt = tops[n] + (.065 * side if n else 0)                # the tier's line rises toward the sides
            hem = max(.015, (zt if n else .895) - .25 + .02 * side - .03 * back * n / 4)
            extra = .16 + .45 * back ** 1.5                            # little fullness at the sides, more behind
            pts = []
            for i in range(40):
                z = zt - (zt - hem) * i / 39; w = i / 39
                if n == 0 and i < 4: r0_ = petticoat_r(z, a, ms) + .008 + .004 * i      # sewn on under the corset's edge
                else: r0_ = outer_r(a, z, petticoat_r(z, a, ms) + .02) + .006 + .006 * back
                r = r0_ * (1 + extra * w ** 1.5)
                pts.append((r, z))
            P_ = np.array(pts); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]
            ss = np.linspace(0, min(d_[-1], zt - hem + .02), NZ)              # cut to hang to its hem, not past it
            rr = np.interp(ss, d_, P_[:, 0]); zz = np.interp(ss, d_, P_[:, 1])
            cols.append([(r_ * math.cos(a), SK_CY + r_ * math.sin(a), z_) for r_, z_ in zip(rr, zz)])
        P = np.array(cols).transpose(1, 0, 2)
        o = CS.mesh_from_grid(P, 'tier%d' % (n + 1), M['tier'])
        CS.cloth(o, pin=CS.pin_group(o, [1. if i == 0 else 0. for i in range(NZ) for k in range(NA)]))
        out.append(run_cloth(o, 55, 'tier%d' % (n + 1)))
    return out

# ------------------------------------------------------------------------------------------------ sewn tiers (21 Dec)
# Each tier is cut as a long flat strip and gathered onto its sewing line, the way a dressmaker does it: the strip is TIER_GATHER
# times the length of the line, and Blender's sewing springs pull its top edge in onto the line, so the folds form themselves
# (before, they were laid in as even pleats and only dropped). Medium-weight crepe: firm against stretching, gives easily to
# buckling. Marie (21 Dec) chose this ("B") with the folds scaled down about 40%, and the tiers overlapping properly: the
# first two had pulled apart and showed the skirt between them (each was cut to its height drop, not to the longer way over
# the bustle). Now each is cut to reach well over the top of the tier below, measured along what it hangs over.

TIER_GATHER = 1.8; TIER_BEND = .32;   # a little more body (was .2): fewer, rounder folds
_TIER_NOTE = None; TIER_SP = .006; TIER_FRAMES = 160
TIER_TOPS = [.935, .7, .535, .375, .215]

def tier_top(n, a):
    side = 1 - max(0, math.sin(a)); return TIER_TOPS[n] + (.065 * side if n else 0)

def under_cloth_r(a, z, default, skip_names=()):
    dg = bpy.context.evaluated_depsgraph_get(); d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, SK_CY, z)); o_ = c + d * 2.5
    for _ in range(40):
        hit, loc, nrm, idx, o, mx = bpy.context.scene.ray_cast(dg, o_, -d)
        if not hit: return default
        if o.name.startswith(('body', 'gloves', 'boots', 'floor', 'flounce', 'lace', 'sleeve', 'cuirass', 'chemis', 'plastron', 'jet', 'collar') + tuple(skip_names)) \
           or (o.hide_render and not o.name.startswith('pet')):
            o_ = loc - d * .002; continue
        return (loc - c).length
    return default

def sewn_tier(n, ms, M, gather=None, bend=None, sp=None, frames=None):
    gather = gather or TIER_GATHER; bend = TIER_BEND if bend is None else bend; sp = sp or TIER_SP; frames = frames or TIER_FRAMES
    a0, a1 = -math.pi / 2 + .62, 3 * math.pi / 2 - .62
    NS = 360; sa = np.linspace(a0, a1, NS); line = []
    for a in sa:
        zt = tier_top(n, a)
        if n == 0: r = petticoat_r(zt, a, ms) + .008                    # under the bodice's edge
        else: r = under_cloth_r(a, zt, petticoat_r(zt, a, ms) + .02) + .004
        line.append(Vector((r * math.cos(a), SK_CY + r * math.sin(a), zt)))
    seg = np.array([(line[i + 1] - line[i]).length for i in range(NS - 1)])
    full = np.array([gather * (.8 + .4 * max(0, math.sin((sa[i] + sa[i + 1]) / 2)) ** 1.5) for i in range(NS - 1)])
    cum = np.r_[0, np.cumsum(seg * full)]; NC = int(cum[-1] / sp) + 1; li = np.interp(np.linspace(0, cum[-1], NC), cum, np.arange(NS))
    def line_at(f):
        i = min(int(f), NS - 2); u = f - i; return line[i].lerp(line[i + 1], u), sa[i] * (1 - u) + sa[i + 1] * u
    # how long each column must be: along what it hangs over, from its top to well past the next tier's top
    def depth_at(a, zt):
        back = max(0, math.sin(a))
        z_end = max(.025, (tier_top(n + 1, a) - (.045 + .025 * back)) if n < 4 else .06)   # the bottom tier is cut to end above the floor; it drops to it as it hangs    # the bottom tier clears the floor
        zs = np.linspace(zt, z_end, 24); rs = [under_cloth_r(a, z, .3) + .012 for z in zs]
        L = sum(math.hypot(rs[i + 1] - rs[i], zs[i + 1] - zs[i]) for i in range(23))
        # never more than a little over the straight drop: where a probe missed, the path jumped sideways, and the bottom
        # tier was cut 10 cm too long and started below the floor
        return min(L * 1.03 + .008, (zt - z_end) * 1.12 + .005)
    dcache = {}
    rnd = random.Random(5 + n); waves = [(rnd.uniform(.4, 1.6), rnd.uniform(0, 6.3), rnd.uniform(.3, 1)) for _ in range(5)]
    cols = []; depth = []; rout_base = []
    for k in range(NC):
        p, a = line_at(li[k]); key = round(a, 2)
        if key not in dcache: dcache[key] = depth_at(a, p.z)
        depth.append(dcache[key])
        sp_k = 1 + .5 * (gather - 1) / gather
        if FREE_HANG: sp_k = 1.05 + (sp_k - 1.05) * max(0, math.sin(a)) ** 1.1      # front and side gores fit smooth; the fullness is all behind (2 Jan)
        rout = math.hypot(p.x, p.y - SK_CY) * sp_k + .01
        wv = sum(am * math.sin(fr * k * sp * 40 + ph) for fr, ph, am in waves) * .006
        cols.append((a, rout + wv, p.z)); rout_base.append(rout)
    NZ = max(8, int(max(depth) / sp) + 1)
    # each column starts out hanging clear of everything under it (the bustle, the tier below), spread out by the gather
    rcache = {}
    def under_at(a, z):
        key = (round(a, 2), round(z, 2))
        if key not in rcache: rcache[key] = under_cloth_r(a, z, .3)
        return rcache[key]
    spread = 1 + .5 * (gather - 1) / gather
    verts = []
    for k, (a, r, zt) in enumerate(cols):
        for i in range(NZ):
            t = i / (NZ - 1); z = max(.035, zt - depth[k] * t)
            sp_h = spread if not FREE_HANG else 1.05 + (spread - 1.05) * max(0, math.sin(a)) ** 1.1
            rr = max(r, under_at(a, z) * sp_h + (.008 if FREE_HANG else .015) + (r - rout_base[k]))
            rr *= 1 + ((.07 + .07 * max(0, math.sin(a))) if FREE_HANG and n < 4 else .14 if n < 4 else 0.) * t ** 1.3      # cut wider at the hem than at the top, so the folds open out (not the bottom tier: flared, it ballooned out on the floor)
            verts.append((rr * math.cos(a), SK_CY + rr * math.sin(a), z))
    faces = [(k * NZ + i, (k + 1) * NZ + i, (k + 1) * NZ + i + 1, k * NZ + i + 1) for k in range(NC - 1) for i in range(NZ - 1)]
    anc0 = len(verts)
    for k in range(NC): verts.append(tuple(line_at(li[k])[0]))
    edges = [(k * NZ, anc0 + k) for k in range(NC)]
    me = bpy.data.meshes.new('tier%d' % (n + 1)); me.from_pydata(verts, edges, faces); me.update()
    o = bpy.data.objects.new('tier%d' % (n + 1), me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(M['tier'])
    for pg in me.polygons: pg.use_smooth = True
    g = o.vertex_groups.new(name='pin'); g.add(list(range(anc0, anc0 + NC)), 1., 'REPLACE')
    print('  tier%d: strip %.2f m, %d x %d' % (n + 1, cum[-1], NC, NZ), flush=True)
    # (the bottom tier ran through the floor because it was cut too long, not from stretch: tension 60 made it unstable)
    bot = (n == 4)                                       # the bottom tier keeps the softer, lighter settings that hung well (21 Dec)
    md = CS.cloth(o, pin='pin', self_collide=True, thickness=.0018, mass=.22, tension=18 if bot else 25, compression=1.5,
                  shear=4 if bot else 6, bending=.2 if bot else bend, air=1.2)
    md.settings.use_sewing_springs = True; md.settings.sewing_force_max = 6.; md.settings.quality = 8; md.settings.bending_model = 'ANGULAR'
    CS.settle(frames, label='tier%d (sewn)' % (n + 1), every=40); CS.freeze(o)
    # a strip end can tangle and fling out (the bottom tier's end shot out along the floor as a fin): nothing of a tier may
    # stand farther out than its gathers could, over what is under it
    me_ = o.data; mw = o.matrix_world; inv = mw.inverted(); n_ = 0
    for v in me_.vertices:
        w = mw @ v.co; a = math.atan2(w.y - SK_CY, w.x); back = max(0, math.sin(a))
        rv = math.hypot(w.x, w.y - SK_CY); rmax = under_at(a, max(.03, w.z)) + .07 + .05 * back
        if FREE_HANG and PET_SURF is not None: rmax = min(rmax, pet_outer(max(.03, w.z), a) + .10 + .06 * back)   # (a probe that misses answers 30 cm: a strip end flew out as a fin)
        if rv > rmax:
            f = rmax / rv; w.x *= f; w.y = SK_CY + (w.y - SK_CY) * f; v.co = inv @ w; n_ += 1
    me_.update()
    if n_: print('  tier%d: %d points pulled back in' % (n + 1, n_))
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    CS.finish(o, .0012); CS.collider(o, thick=.002)
    return o

def sewn_tiers(ms, M, which=range(5)):
    """the five tiers, bottom up, each gathered onto the cloth already hanging. The first is sewn on at the waist but has to
    go round the bustle at its hem, half as big again, so it is gathered that much more at the top (hidden under the bodice);
    gathered like the others, it came out smooth and stretched over the bustle"""
    return [sewn_tier(n, ms, M, gather=TIER_GATHER * (1.6 if n == 0 else 1.), sp=(.007 if n == 0 else None))
            for n in reversed(list(which))]

def apron_cloth(body, M, ms):
    """the deep gathered ruffle that sweeps across the front of the skirt: high at her right hip, falling to her left knee"""
    NA = 90; angles = [-math.pi / 2 - .95 + 1.75 * k / (NA - 1) for k in range(NA)]
    def top(a):
        u = (a - (-math.pi / 2 - .95)) / 1.75; return .62 - .24 * u - .06 * max(0, u - .75) / .25
    o = panel('apron_frill', M['crepe'], angles, top, lambda a: top(a) - .13, ms, 16, extra=.55, gap=.05, ramp=.03)
    return [run_cloth(o, 40, 'apron')]

def waist_frill_cloth(body, M, ms):
    """the copper frill just under the corset, gathered, falling over the top of the skirt"""
    NA = 200; angles = [2 * math.pi * k / NA for k in range(NA)]
    o = panel('waist_frill', M['copper'], angles, lambda a: .9, lambda a: .855, ms, 9, extra=.45, gap=.018, ramp=.02, cyclic=True)
    return [run_cloth(o, 35, 'waist frill')]

def posed(body, bone, head=True):
    pb = body.arm.pose.bones[bone]; return body.arm.matrix_world @ (pb.head if head else pb.tail)

def flounces_cloth(body, M, sleeve=None):
    """each sleeve ends in a deep crepe bell, sewn to the end of the sleeve, flaring and falling in folds over the hand, with a
    gathered black lace ruffle inside it, showing below its edge. The lace hangs first, so the crepe falls over it."""
    out = []
    for sd in 'LR':
        e = posed(body, 'lowerarm01.' + sd); w = posed(body, 'wrist.' + sd); d = (w - e); ax = d.normalized(); u, v = frame(ax)
        c_end = e + d * .74; r_end = .045
        if sleeve is not None:                                       # the sleeve's own end: how wide it is there
            vs = [sleeve.matrix_world @ x.co for x in sleeve.data.vertices]
            ring = [p for p in vs if abs((p - c_end).dot(ax)) < .012 and (p - c_end).length < .1]
            if ring: r_end = sum(((p - c_end) - ax * (p - c_end).dot(ax)).length for p in ring) / len(ring)
        for (nm, m, t0, rs, ln, ex, NZ, gath) in (('lace_' + sd, M['lace'], .7, .9, .2, .9, 16, .16),
                                                  ('flounce_' + sd, M['crepe'], .72, 1.0, .16, 1.25, 16, .08)):
            NA = 84; rows = []; c0 = e + d * t0; r0 = r_end * rs
            for i in range(NZ):
                s_ = i / (NZ - 1) * ln; row = []
                for k in range(NA):
                    th = 2 * math.pi * k / NA
                    rr = (r0 * (1 + ex * min(1, s_ / .05)) + s_ * .3) * (1 + gath * min(1, s_ / .03) * math.sin(12 * th))
                    row.append(tuple(c0 + ax * (s_ * .5) + (u * math.cos(th) + v * math.sin(th)) * rr))
                rows.append(row)
            o = CS.mesh_from_grid(np.array(rows), nm, m, cyclic=True)
            CS.cloth(o, pin=CS.pin_group(o, [1. if i == 0 else 0. for i in range(NZ) for k in range(NA)]), mass=.15 if 'lace' in nm else .25,
                     self_collide=False)
            out.append(run_cloth(o, 40, nm, thick=.001, collide=True))
    return out

def surface_y(x, z, back=True):
    """where the outermost cloth is, seen from behind (or the front), at (x, z): her body, gloves and boots don't count"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    o_ = Vector((x, 3 if back else -3, z)); d = Vector((0, -1 if back else 1, 0))
    for _ in range(6):
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, d)
        if not hit: return None
        if ob.name.startswith(('body', 'gloves', 'boots', 'floor', 'petticoat')): o_ = loc + d * .002; continue
        return loc.y
    return None

def ribbon(name, m, top, length, width, out_dir, NZ=34, twist=.6):
    """a ribbon hanging from `top`: laid out sloping away from her (out_dir) so it falls onto whatever is below, pinned along
    its top edge"""
    rows = []; out_dir = Vector(out_dir).normalized()
    for i in range(NZ):
        s_ = i / (NZ - 1) * length; c = Vector(top) + out_dir * s_ * .5 + Vector((0, 0, -s_ * .85))
        tw = twist * math.sin(i / NZ * 3.1)
        rows.append([tuple(c + Vector((math.cos(tw), math.sin(tw) * .3, 0)) * (k / 4 - .5) * width) for k in range(5)])
    o = CS.mesh_from_grid(np.array(rows), name, m)
    CS.cloth(o, pin=CS.pin_group(o, [1. if i == 0 else 0. for i in range(NZ) for k in range(5)]), mass=.15, bending=.15)
    return o

def back_ribbons(body, M, ms):
    """the bow's streamers: two copper and one crimson, falling from under the bow over the tiers"""
    z0 = .84; yb = surface_y(0, z0) or .2; out = []
    for (x0, ln, w, m, nm) in ((-.04, .55, .065, M['copper'], 'streamer_a'), (.035, .48, .055, M['copper'], 'streamer_b'),
                               (0., .4, .07, M['crepe'], 'streamer_c')):
        out.append(ribbon(nm, m, (x0, yb + .01, z0), ln, w, (x0 * 2, 1, 0)))
    CS.settle(45, label='streamers')
    for o in out: CS.freeze(o); CS.finish(o, .0012)
    return out

def front_sash(body, M, ms):
    """two crimson ribbon tails hanging from the corset's lower front, over the copper frill"""
    z0 = .878; yf = surface_y(0, z0, back=False) or -.15; out = []
    for (x0, ln, w, nm) in ((-.012, .26, .03, 'sash_a'), (.016, .21, .026, 'sash_b')):
        out.append(ribbon(nm, M['crepe'], (x0, yf + .004, z0), ln, w, (x0 * 3, -1, 0), NZ=24, twist=.4))   # fastened under the corset's point
    CS.settle(40, label='sash')
    for o in out: CS.freeze(o); CS.finish(o, .0012)
    return out

def bow_cloth(body, M, ms):
    """the bow at the back of the waist as cloth (Marie, 20 Dec: "very rigid ... without fabric in the hang"): two loops of
    crepe ribbon, held only where they are tied at the knot, let sag under their own weight onto the tiers; a knot and a rose"""
    zc = .855; yb = surface_y(0, zc) or .2; c = Vector((0, yb + .035, zc)); out = []
    for sx in (-1, 1):
        rows = []; NT = 56
        for i in range(9):
            v = i / 8 - .5; row = []
            for k in range(NT):
                th = 2 * math.pi * k / NT; pinch = .3 + .7 * math.sin(th / 2) ** 2
                x = sx * (.085 - .085 * math.cos(th))
                y = .05 * math.sin(th) + .03 * (1 - math.cos(th)) * .5
                z = v * .11 * pinch
                row.append(tuple(c + Vector((x, y, z))))
            rows.append(row)
        o = CS.mesh_from_grid(np.array(rows), 'bow_loop', M['crepe'], cyclic=True)
        pins = [1. if (min(k, NT - k) <= 3) else 0. for i in range(9) for k in range(NT)]
        CS.cloth(o, pin=CS.pin_group(o, pins), mass=.12, bending=1.2, tension=20)
        out.append(o)
    CS.settle(24, label='bow')
    for o in out: CS.freeze(o); CS.finish(o, .0015)
    out.append(sph(1, tuple(c + Vector((0, .008, 0))), M['crepe'], (.026, .02, .034), name='bow_knot'))
    out.append(rose(c + Vector((0, .03, 0)), Vector((0, 1, .1)), .022, M['rose'], 'bow_rose', None, None))
    return out

STANCE = {'upperarm01.L': (-28, 0, 0), 'upperarm01.R': (28, 0, 0), 'lowerarm01.L': (10, 0, 6), 'lowerarm01.R': (-10, 0, -6),
          # feet together under the skirt, as a woman stands in a long dress; MakeHuman's rest pose has them 32 cm apart,
          # and the skirt draped over her spread legs like a tent: the basket Marie kept seeing (21 Dec)
          'upperleg01.L': (7, 0, 0), 'upperleg01.R': (-7, 0, 0)}

def key_stance(body, f0, f1):
    """the arms go from the rest pose (frame f0) down to her stance (frame f1), keyframed, so cloth on them can follow"""
    sc = bpy.context.scene
    for bn in STANCE:
        pb = body.arm.pose.bones[bn]; pb.rotation_mode = 'XYZ'
        sc.frame_set(f0); pb.rotation_euler = (0, 0, 0); pb.keyframe_insert('rotation_euler', frame=f0)
        pb.rotation_euler = tuple(math.radians(a) for a in STANCE[bn]); pb.keyframe_insert('rotation_euler', frame=f1)
    sc.frame_set(f0)

def bodice_cloth(body, M, ms):
    """the cropped jacket as cloth (Marie, 20 Dec: drape and slack wrinkles as appropriate): cut from the body with a little
    ease through the torso and more down the sleeves; across the front it spans the bust instead of following each breast; it
    is simulated while her arms come down from the rest pose, so it bunches at the elbows and under the arms as cloth does"""
    nk = body.joint('neck02'); HEM, OPEN, NECK = 1.105, 1.262, nk.z - .052          # the hem tucks under the corset's top
    W0, W1 = .118, .066
    def half(z): return W0 + (W1 - W0) * min(1, max(0, (z - OPEN) / (NECK - OPEN)))
    el = {sd: body.joint('lowerarm01.' + sd) for sd in 'LR'}; wr = {sd: body.joint('wrist.' + sd) for sd in 'LR'}
    sh = {sd: body.joint('upperarm01.' + sd) for sd in 'LR'}
    def along(p):
        sd = 'L' if p.x > 0 else 'R'; e, w = el[sd], wr[sd]; return (p - e).dot(w - e) / (w - e).length_squared
    def arm(p): return abs(p.x) > .17 and p.z < 1.34
    def test(p):
        if arm(p): return along(p) < .82
        return p.z > HEM - .03
    o = CM.cut_from_body(body, 'bodice', [], M['crepe'], offset=.006, thick=.003, smooth=10, test=test)
    o.modifiers.clear()
    sl = Vector((W1 - W0, 0, NECK - OPEN)); nrm = Vector((sl.z, 0, -sl.x)).normalized()
    planes = [((0, 0, HEM), (0, 0, 1)), ((0, 0, OPEN), (0, 0, 1)), ((W0, 0, OPEN), tuple(nrm)), ((-W0, 0, OPEN), (-nrm.x, 0, nrm.z)),
              ((0, 0, NECK), (0, 0, 1))]
    for sd in 'LR':
        e, w = el[sd], wr[sd]; planes.append((tuple(e + (w - e) * .74), tuple((w - e).normalized())))
    def kill(c):
        if arm(c): return along(c) > .74
        if c.z < HEM or c.z > NECK: return True
        return c.y < -.02 and c.z > OPEN and abs(c.x) < half(c.z)
    carve(o, planes, kill)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)     # finer, for wrinkles
    bm.normal_update()
    # ease: the sleeves stand off the arm (more toward the elbow and the cuff), the torso a little
    for v in bm.verts:
        if arm(v.co):
            sd = 'L' if v.co.x > 0 else 'R'; d_sh = (v.co - sh[sd]).length
            v.co += v.normal * (.006 + .012 * min(1, d_sh / .12))
        else: v.co += v.normal * .001
    # the bust: the cloth spans most of the way from one breast to the other and falls straight from the fullest point to
    # the corset
    front = [v for v in bm.verts if not arm(v.co) and v.co.y < -.04 and 1.1 < v.co.z < 1.3]
    zs = np.array([v.co.z for v in front]); ys = np.array([v.co.y for v in front])
    apex_i = int(np.argmin(ys)); za = zs[apex_i]; ya = ys[apex_i]
    def ymin_at(z):
        sel = np.abs(zs - z) < .008; return ys[sel].min() if sel.any() else None
    yc = ymin_at(HEM + .012) or ya; xa = .085
    for v in front:
        z = v.co.z
        if abs(v.co.x) > .13: continue
        if za - .025 < z < za + .045:                                  # across the cleavage, half filled: the cloth bridges a little
            yf = ymin_at(z); k = 1 - abs(z - za - .01) / .035
            if yf is not None and abs(v.co.x) < xa and v.co.y > yf and k > 0: v.co.y -= .5 * k * (v.co.y - yf)
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    # where it is held: the torso follows the body (it is fitted), the sleeves hang free but for a light hold at the cuff
    pins = []
    for v in o.data.vertices:
        p = v.co
        if arm(p): w = .35 if along(p) > .64 else 0.
        else:
            w = 1.
            if abs(p.x) > .12 and 1.17 < p.z < 1.33: w = .35                 # under the arm: free to bunch
        pins.append(w)
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = body.arm; o.parent = body.arm
    CS.cloth(o, pin=CS.pin_group(o, pins), self_collide=True, thickness=.002, bending=.3)
    return o

# the bow traced from Marie's straight-on back photo (20 Dec: "look at the images isolating the bow itself, outline it, and
# apply that outline"). Pixel outlines from that photo, with the knot at (700, 1235); its scale from the corset's lower edge,
# 345 px across there. Seen from behind, image right is her right.
BOW_PX = {
    'loop_big': ('crepe', .05, [(650, 1215), (600, 1185), (530, 1170), (462, 1175), (455, 1230), (462, 1300), (490, 1370), (530, 1430),
                                (565, 1462), (600, 1420), (630, 1360), (655, 1290)]),
    'loop_right': ('crepe', .04, [(735, 1225), (780, 1195), (830, 1200), (848, 1230), (845, 1285), (815, 1320), (770, 1300), (740, 1260)]),
    'loop_copper_l': ('copper', .03, [(668, 1228), (630, 1185), (590, 1175), (555, 1185), (575, 1215), (620, 1240)]),
    'loop_copper_r': ('copper', .025, [(725, 1225), (760, 1200), (800, 1205), (790, 1230), (750, 1245)]),
}
BOW_TAILS = [('copper', 70, [(690, 1260), (680, 1350), (700, 1450), (720, 1550), (740, 1620)]),
             ('copper', 50, [(655, 1270), (640, 1380), (620, 1480), (600, 1540)]),
             ('crepe', 60, [(720, 1270), (760, 1380), (770, 1470)])]

def bow_from_photo(body, M, ms):
    """the bow, shaped to her photo's outline from behind: each loop a soft, puffed lobe of crepe over the bustle, gathered
    toward the knot; the tails fall from the knot over the tiers as cloth; a rose at the knot"""
    corner_w = 2 * (ms.radius_at(.885, 0, 0, SK_CY, half=.2) + .013)        # the corset's lower edge, across the back
    S = corner_w / 345.; KZ = .885 - (1235 - 1160) * S                      # metres per pixel; the knot's height
    def to3(px, py): return -(px - 700) * S, KZ - (py - 1235) * S            # seen from behind, image right is her right (-x)
    out = []; order = 0
    for name, (mk, puff, poly) in BOW_PX.items():
        P = np.array([to3(*p) for p in poly]); n = len(P)
        # the outline resampled evenly, then filled ring by ring toward its middle (the lobe's crown)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
        ss = np.linspace(0, d[-1], 72, endpoint=False)
        Q = np.stack([np.interp(ss, d, np.r_[P[:, 0], P[0, 0]]), np.interp(ss, d, np.r_[P[:, 1], P[0, 1]])], 1)
        c = Q.mean(0); knot = np.array(to3(700, 1235)); rows = []
        for i in range(9):
            t = i / 8; row = []
            for j, q in enumerate(Q):
                xz = c + (q - c) * (1 - t)
                base = surface_y(float(xz[0]), float(xz[1])) or .25
                # puffed in the middle, with soft folds running out from the knot
                ang = math.atan2(q[1] - knot[1], q[0] - knot[0])
                h = puff * math.sqrt(max(0, t * (2 - t))) * (1 + .18 * math.sin(7 * ang) * t)
                row.append((float(xz[0]), base + .004 + order * .006 + h, float(xz[1])))
            rows.append(row)
        o = CS.mesh_from_grid(np.array(rows), 'bow_' + name, M[mk], cyclic=True); CS.finish(o, .002)
        out.append(o); order += 1
    kx, kz = to3(700, 1235); ky = (surface_y(kx, kz) or .25) + .045
    out.append(sph(1, (kx, ky, kz), M['crepe'], (.028, .02, .03), name='bow_knot'))
    out.append(rose(Vector((kx, ky + .018, kz)), Vector((0, 1, .1)), .03, M['rose'], 'bow_rose', None, None))
    # the tails: ribbons laid along their paths from the photo, then let fall over the tiers
    tails = []
    for k, (mk, wpx, path) in enumerate(BOW_TAILS):
        top = to3(*path[0]); bot = to3(*path[-1]); ln = math.hypot(top[0] - bot[0], top[1] - bot[1]) * 1.1
        ty = (surface_y(top[0], top[1]) or .25) + .03
        dx = (bot[0] - top[0]) / max(ln, 1e-3)
        tails.append(ribbon('bow_tail%d' % k, M[mk], (top[0], ty, top[1]), ln, wpx * S, (dx * 2, 1, 0), NZ=40, twist=1.4))
    CS.settle(45, label='bow tails')
    for o in tails: CS.freeze(o); CS.finish(o, .0012)
    return out + tails

# ------------------------------------------------------------------------------------------------ the bow, as ribbon (20 Dec)
# Marie: the traced, puffed bow "looks like a blotch". A bow reads as a bow from the ribbon itself: each loop a strip of ribbon
# carried round into an open ring, its two edges showing, pleated narrow where it goes into the knot; a short band wrapped round
# the middle; tails cut on a V. Proportions and colours from her back photo: two large crimson loops, the one on the left (as
# seen from behind) bigger and drooping lower, smaller copper loops lying in front of them, a rose at the knot, tails falling to
# about the third tier.

def ribbon_loop(name, m, K, out, L, W, D, pinch=.3, NT=64, NW=9, sag=.0):
    """one bow loop: a ribbon of width W carried from the knot K out along `out` (a unit vector across her back, tilted to
    droop) for L, round, and back; the ring is D deep (toward the viewer behind her), the ribbon's width runs at right angles to
    both. Narrow and pleated at the knot, full and slightly cupped toward the far end."""
    out = Vector(out).normalized(); Y = Vector((0, 1, 0)); Y = (Y - out * Y.dot(out)).normalized(); Wd = out.cross(Y).normalized()
    rows = []
    for i in range(NT):
        th = 2 * math.pi * i / NT
        # both strands stay in front of what the bow lies on: the ring runs from the knot out and back, D to 2D off it
        open_ = math.sin(th / 2) ** 2
        c = K + Y * D + out * (L / 2) * (1 - math.cos(th)) + Y * D * math.sin(th) + Vector((0, 0, -sag * open_ ** 1.5))
        nrm = (out * math.sin(th) * (L / 2) * -1 + Y * D * math.cos(th) * -1)       # inward toward the ring's middle
        nrm = -(nrm.normalized()) if nrm.length > 1e-6 else Y
        w = W * (pinch + (1 - pinch) * open_ ** .6)
        row = []
        for j in range(NW):
            sv = j / (NW - 1) - .5
            cup = .12 * W * (1 - (2 * sv) ** 2) * open_                    # the ribbon cups a little across its width
            pleat = .006 * math.sin(6 * math.pi * sv) * (1 - open_) ** 2   # gathered into pleats at the knot
            row.append(tuple(c + Wd * sv * w + nrm * (cup + pleat)))
        rows.append(row)
    o = CS.mesh_from_grid(np.array(rows), name, m, cyclic=False)
    # close the ring along its length: the last row meets the first at the knot
    return o

def knot_band(name, m, K, W=.045, R=(.024, .018)):
    """the short band wrapped round the gathered middle of the bow"""
    rows = []
    for i in range(40):
        th = 2 * math.pi * i / 40
        rows.append([tuple(K + Vector((x, R[1] * math.cos(th), R[0] * math.sin(th)))) for x in np.linspace(-W / 2, W / 2, 6)])
    return CS.mesh_from_grid(np.array(rows), name, m, cyclic=False)

def ribbon_tail(name, m, top, length, W, sway, NZ=40, NW=9):
    """a tail: a ribbon hanging from under the knot, with a gentle S and a turn as it falls, the end cut on a V"""
    rows = []
    for i in range(NZ):
        t = i / (NZ - 1); z = -length * t
        x = sway * math.sin(t * 2.4); tw = .5 * math.sin(t * 3.2 + sway * 20)
        row = []
        for j in range(NW):
            sv = j / (NW - 1) - .5
            dz = .45 * W * (1 - abs(2 * sv)) if i == NZ - 1 else 0           # the V cut: the middle of the end runs short
            row.append(tuple(Vector(top) + Vector((x + sv * W * math.cos(tw), .04 * t + sv * W * math.sin(tw) * .4, z + dz))))
        rows.append(row)
    return CS.mesh_from_grid(np.array(rows), name, m)

BOW_VARIANTS = {
    # from the photo: big drooping loop on the left (seen from behind), a smaller one on the right
    'A': dict(L=(.21, .16), W=.1, D=(.04, .032), droop=(-30, -8), copper=(.13, .1), tails=(.42, .36, .3)),
    'B': dict(L=(.24, .19), W=.08, D=(.03, .026), droop=(-26, -6), copper=(.15, .12), tails=(.5, .44, .36)),
    'C': dict(L=(.19, .15), W=.11, D=(.05, .042), droop=(-36, -14), copper=(.12, .095), tails=(.34, .3, .24)),
}

def bow_ribbon(body, M, ms, variant='A', settle=True):
    v = BOW_VARIANTS[variant]
    zc = .815; yb = surface_y(0, zc) or .2; K = Vector((0, yb + .006, zc))
    def tilt(sx, deg):                                     # across her back, tipped down by deg (sx: +1 her left, -1 her right)
        a = math.radians(deg); return Vector((sx * math.cos(a), 0, math.sin(a)))
    loops = []
    # seen from behind, image left is her left (+x)
    loops.append(ribbon_loop('bow_loop_big', M['crepe'], K, tilt(1, v['droop'][0]), v['L'][0], v['W'], v['D'][0], sag=.03))
    loops.append(ribbon_loop('bow_loop_small', M['crepe'], K, tilt(-1, v['droop'][1]), v['L'][1], v['W'] * .9, v['D'][1], sag=.018))
    Kc = K + Vector((0, v['D'][0] * 1.4, .006))                      # the copper loops lie in front of the crimson ones
    loops.append(ribbon_loop('bow_copper_l', M['copper'], Kc, tilt(1, v['droop'][0] + 16), v['copper'][0], v['W'] * .7, v['D'][0] * .6, sag=.012))
    loops.append(ribbon_loop('bow_copper_r', M['copper'], Kc, tilt(-1, v['droop'][1] + 12), v['copper'][1], v['W'] * .65, v['D'][1] * .6, sag=.008))
    ty = v['D'][0] * 1.2
    tails = [ribbon_tail('bow_tail_a', M['copper'], K + Vector((-.012, ty, -.02)), v['tails'][0], .07, -.03),
             ribbon_tail('bow_tail_b', M['copper'], K + Vector((.016, ty, -.02)), v['tails'][1], .055, .035),
             ribbon_tail('bow_tail_c', M['crepe'], K + Vector((.0, ty * .8, -.02)), v['tails'][2], .065, .012)]
    if settle:
        # the loops hold their shape (bow ribbon has body) but sag a little under their weight; the tails fall over the tiers
        for o in tails:
            pins = [1. if i < 2 else 0. for i in range(40) for j in range(9)]
            CS.cloth(o, pin=CS.pin_group(o, pins), mass=.12, bending=.4)
        CS.settle(24, label='bow')
        for o in tails: CS.freeze(o)
    for o in loops + tails: CS.finish(o, .0018)
    kk = K + Vector((0, v['D'][0] * 1.5, 0))
    band = knot_band('bow_knot', M['crepe'], kk, R=(.026, v['D'][0] * 1.1)); CS.finish(band, .0018)
    ro = rose(kk + Vector((0, v['D'][0] * 1.1 + .012, 0)), Vector((0, 1, .1)), .026, M['rose'], 'bow_rose', None, None)
    return loops + tails + [band, ro]

# ------------------------------------------------------------------------------------------------ the tied bow, settled (20 Dec)
# Marie picked bow C, with changes: from the side it read as "stacked Legos, not fabric"; the layers should be pressed down
# against her by their own weight. The top of the bow sits flush at the small of her back, on top of the bustle shelf, not on
# the fullest part of the shelf. The loops much shorter and fatter, the wide ribbon gathered in folds where the knot squeezes
# it. Stiffened ribbon: it holds a loop open, but the loop still sags and settles onto what is under it.
#
# How: each loop is built as a ribbon ring, wrapped onto whatever is already there (a ray from behind finds the outermost
# surface at every point), then simulated as stiff cloth, pinned only where it goes into the knot, so gravity flattens the
# ring and lays it on the shelf. The crimson loops settle first; the copper loops are wrapped onto the settled crimson ones and
# settle onto them; then the tails; the knot band is sized round what it actually gathers.

BOW_TIED = dict(zk=.878, L=(.145, .125), W=(.135, .12), D=(.032, .028), droop=(-24, -12),
                cL=(.088, .075), cW=(.082, .074), cD=(.02, .017), cdroop=(-14, -6), tails=(.36, .31, .26),
                bending=15., cbending=15., tbending=1.2, mass=.06, frames=(20, 16), tframes=40, pins=7, flat=.3)
# bending 15: stiffened ribbon. At 2 the loops slumped into crumpled flaps; at 15 they hold a rounded loop but still sag and
# lie down on the shelf. The tails are softer (1.2) so they hang and turn like ribbon.

def back_surface(x, z, skip=('floor', 'floorcol', 'gloves', 'boots')):
    """y of the outermost surface seen from behind at (x, z): cloth, the hidden supports, or her back; None if nothing"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    o_ = Vector((x, 3, z)); d = Vector((0, -1, 0))
    for _ in range(60):                                    # many layers of bow at the knot: look through all of them
        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, d)
        if not hit: return None
        if ob.name.startswith(skip) or ob.hide_render and not ob.name.startswith('petticoat'): o_ = loc + d * .002; continue
        return loc.y
    return None

def wrap_along(P, y0, gap, d=(0, -1, -.6)):
    """like wrap_on_back, but each point is dropped onto what is under it along d (from behind and above), so a piece lying on
    the bustle shelf lies on the shelf's top instead of bridging from her back out to the shelf's edge (Marie, 21 Dec: from
    the side the bow stood up "like the door on a trunk of a car")"""
    d = Vector(d).normalized(); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    skip = ('floor', 'floorcol', 'gloves', 'boots', 'body', 'petticoat')
    Q = np.array(P, float)
    for i in range(Q.shape[0]):
        for j in range(Q.shape[1]):
            x, y, z = Q[i, j]; h = y - y0
            o_ = Vector((x, y0, z)) - d * .5
            hit_ = None
            for _ in range(60):
                hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, d)
                if not hit: break
                if ob.name.startswith(skip) or ob.hide_render: o_ = loc + d * .002; continue
                hit_ = loc; break
            if hit_ is None: Q[i, j, 1] = y + gap; continue
            Q[i, j] = tuple(hit_ - d * (max(h, 0) + gap))
    return Q

def wrap_on_back(P, y0, gap, smooth=True):
    """P: rows of points laid out against the flat plane y = y0. Each point is moved in y by how far the real surface behind
    it stands out from y0, so the piece lies on the curve of her back and the shelf instead of cutting into it"""
    cache = {}
    def surf(x, z):
        k = (round(x, 3), round(z, 3))
        if k not in cache:
            v = back_surface(x, z); cache[k] = y0 if v is None else v
        return cache[k]
    Q = np.array(P, float)
    D = np.array([[surf(x, z) - y0 for x, y, z in row] for row in Q])
    # the surface under a second layer is the crumpled first layer: smooth it, never letting it dip (a 3x3 max, then a mean),
    # so the new piece starts as a smooth ribbon lying just outside the bumps instead of copying them
    for _ in range(3 if smooth else 0):
        Pd = np.pad(D, 1, mode='edge')
        D = np.max([Pd[a:a + D.shape[0], b:b + D.shape[1]] for a in range(3) for b in range(3)], axis=0)
        Pd = np.pad(D, 1, mode='edge')
        D = np.mean([Pd[a:a + D.shape[0], b:b + D.shape[1]] for a in range(3) for b in range(3)], axis=0)
    Q[:, :, 1] += D + gap
    return Q

def loop_rows(K, out, L, W, D, NT=60, NW=11, pinch=.2, folds=5):
    """one bow loop as rows of points against the plane through K (y = K.y): out from the knot along `out`, round the far end
    and back. The ring is D deep. Gathered: near the knot the full width is squeezed to `pinch` of itself, folded into
    `folds` accordion pleats that open out over the first quarter of the loop."""
    out = Vector(out).normalized(); Y = Vector((0, 1, 0)); Wd = out.cross(Y).normalized()
    if Wd.z < 0: Wd = -Wd
    rows = []
    for i in range(NT):
        th = 2 * math.pi * i / (NT - 1)
        open_ = math.sin(th / 2) ** 2                       # 0 at the knot, 1 at the far end
        c = K + Y * D + out * (L / 2) * (1 - math.cos(th)) + Y * D * math.sin(th)
        nrm = Y * (1 if math.sin(th) >= 0 else -1)
        gat = max(0, 1 - open_ / .28) ** 1.5               # how gathered this part is
        w = W * (pinch + (1 - pinch) * min(1, open_ / .35) ** .7)
        row = []
        for j in range(NW):
            sv = j / (NW - 1) - .5
            fold = .5 * W / folds * .35 * math.sin(2 * math.pi * folds * sv) * gat    # the folds, deep where squeezed
            cup = .05 * W * (1 - (2 * sv) ** 2) * (1 - gat)
            row.append(tuple(c + Wd * sv * w + nrm * (fold + cup)))
        rows.append(row)
    return rows

def tail_rows(top, length, W, sway, NZ=40, NW=9):
    rows = []
    for i in range(NZ):
        t = i / (NZ - 1); z = -length * t
        x = sway * math.sin(t * 2.4); tw = .2 * math.sin(t * 2.6 + sway * 20)
        row = []
        for j in range(NW):
            sv = j / (NW - 1) - .5
            dz = .45 * W * (1 - abs(2 * sv)) if i == NZ - 1 else 0
            gat = max(0, 1 - t / .12)                                         # gathered into the knot at the top
            ww = W * (1 - .55 * gat)
            row.append(tuple(Vector(top) + Vector((x + sv * ww * math.cos(tw), sv * ww * math.sin(tw) * .3, z + dz))))
        rows.append(row)
    return rows

def settle_pieces(pieces, frames, label, pin_rows, **fabric):
    """simulate the given ribbon pieces together (each pinned along its first/last rows), then freeze them and make them
    something the next layer rests on"""
    for o, NT, NW in pieces:
        w = [1. if (i < pin_rows or i >= NT - pin_rows) else 0. for i in range(NT) for j in range(NW)]
        CS.cloth(o, pin=CS.pin_group(o, w), self_collide=True, thickness=.0016, **fabric)
    CS.settle(frames, label=label)
    for o, NT, NW in pieces: CS.freeze(o); CS.collider(o, thick=.0015)

def bow_tied(body, M, ms, v=BOW_TIED):
    zk = v['zk']; yk = back_surface(0, zk + .01) or .1
    K = Vector((0, yk, zk))
    def tilt(sx, deg):
        a = math.radians(deg); return Vector((sx * math.cos(a), 0, math.sin(a)))
    fab = dict(mass=v['mass'], bending=v['bending'], tension=40, compression=40, shear=20)
    # the crimson loops (seen from behind, image left is her left, +x): the left one larger and drooping lower
    big = loop_rows(K, tilt(1, v['droop'][0]), v['L'][0], v['W'][0], v['D'][0])
    small = loop_rows(K, tilt(-1, v['droop'][1]), v['L'][1], v['W'][1], v['D'][1])
    crim = []
    for nm, R in (('bow_loop_big', big), ('bow_loop_small', small)):
        Q = wrap_on_back(R, yk, .004); crim.append((CS.mesh_from_grid(Q, nm, M['crepe']), Q.shape[0], Q.shape[1]))
    settle_pieces(crim, v['frames'][0], 'bow loops', v['pins'], **fab)
    # the copper loops, wrapped onto the settled crimson ones (they lie on top of them) and settled there
    yk2 = back_surface(0, zk) or yk + .03
    Kc = Vector((0, yk2, zk + .004))
    cop = []
    for nm, sx, i in (('bow_copper_l', 1, 0), ('bow_copper_r', -1, 1)):
        R = loop_rows(Kc, tilt(sx, v['cdroop'][i]), v['cL'][i], v['cW'][i], v['cD'][i], NT=48, NW=9)
        Q = wrap_on_back(R, yk2, .003); cop.append((CS.mesh_from_grid(Q, nm, M['copper']), Q.shape[0], Q.shape[1]))
    settle_pieces(cop, v['frames'][1], 'copper loops', v['pins'], **dict(fab, bending=v.get('cbending', v['bending'])))
    # the tails, from under the knot, over the shelf and down the tiers
    ytop = back_surface(0, zk - .02) or yk2
    tails = []
    for nm, m_, dx, L_, W_, sw in (('bow_tail_a', M['copper'], -.014, v['tails'][0], .07, -.03),
                                     ('bow_tail_b', M['copper'], .018, v['tails'][1], .058, .035),
                                     ('bow_tail_c', M['crepe'], .002, v['tails'][2], .068, .012)):
        R = tail_rows(Vector((dx, ytop, zk - .012)), L_, W_, sw)
        Q = wrap_on_back(R, ytop, .004); tails.append(CS.mesh_from_grid(Q, nm, m_))
    for o in tails:
        CS.cloth(o, pin=CS.pin_group(o, [1. if i < 2 else 0. for i in range(40) for j in range(9)]), mass=.1, bending=v.get('tbending', 1.2))
    CS.settle(v.get('tframes', 40), label='bow tails')
    for o in tails: CS.freeze(o)
    loops = [o for o, _, _ in crim + cop]
    for o in loops + tails: CS.uncollide(o); CS.finish(o, .0016)
    # the knot band: wraps the gathered middle, from her back to just over the copper folds
    yf = back_surface(0, zk + .002) or yk2 + .02
    yb = yk - .002
    kk = Vector((0, (yb + yf) / 2 + .002, zk + .002))
    band = knot_band('bow_knot', M['crepe'], kk, W=.05, R=(.022, (yf - yb) / 2 + .005)); CS.finish(band, .0018)
    ro = rose(Vector((0, yf + .016, zk + .004)), Vector((0, 1, .15)), .03, M['rose'], 'bow_rose', None, None)
    pieces = loops + tails + [band, ro]
    flatten_bow(pieces, v.get('flat', 1.))
    return pieces

def flatten_bow(pieces, k, floor=.003):
    """Marie, 20 Dec: "Flatten it, flatten it, flatten it." Everything of the bow is pressed toward what it lies on: at every
    point, its height off the dress underneath (found with the bow itself ignored) is multiplied by k. The layering and the
    folds stay; the depth goes."""
    if k >= 1: return
    cache = {}
    def base(x, z):
        key = (round(x, 3), round(z, 3))
        if key not in cache: cache[key] = back_surface(x, z, skip=('floor', 'floorcol', 'gloves', 'boots', 'bow'))
        return cache[key]
    for o in pieces:
        mw = o.matrix_world; inv = mw.inverted()
        if o.name.startswith('bow_rose'):
            # the rose moves in as a whole (squashing it point by point would flatten it to a disc); only a little shallower
            W = [mw @ vt.co for vt in o.data.vertices]; hs = [w.y - (base(w.x, w.z) or w.y) for w in W]
            lo = min(hs); mid = sum(hs) / len(hs); shift = mid - mid * k
            for vt, w, h in zip(o.data.vertices, W, hs):
                w.y = w.y - shift - (h - lo) * .3; vt.co = inv @ w
            o.data.update(); continue
        for vt in o.data.vertices:
            w = mw @ vt.co; b = base(w.x, w.z)
            if b is None: continue
            h = w.y - b
            if h > 0: w.y = b + max(min(h, floor), h * k)
            vt.co = inv @ w
        o.data.update()

# ------------------------------------------------------------------------------------------------ the waist seam (21 Dec)
# "The top edge where skirt meets bodice is still a hot mess." The tiers are gathered onto the hidden petticoat at a fixed
# height, but the bodice hem rises toward the sides and the back, so there the gathered top of the first tier stood out past
# the hem as a lumpy lip. On the real gown the skirt tops are hidden under the bodice. So after everything has settled, any
# skirt cloth that the bodice covers is pressed in to just inside it; below the hem the skirt carries on as it fell, coming
# out from under the bodice.

def tuck_under(objs, bo, gap=.007, only=None):
    import bmesh
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    ev = bo.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(bo.matrix_world); tree = BVHTree.FromBMesh(bm); bm.free(); ev.to_mesh_clear()
    C = np.array([bo.matrix_world @ v.co for v in bo.data.vertices]); cx, cy = C[:, 0].mean(), C[:, 1].mean()
    moved = 0
    for o in objs:
        mw = o.matrix_world; inv = mw.inverted()
        for vt in o.data.vertices:
            w = mw @ vt.co
            if only and not only(w): continue
            d = Vector((w.x - cx, w.y - cy, 0))
            if d.length < 1e-4: continue
            d.normalize()
            hit, nrm, idx, dist = tree.ray_cast(w + d * .3, -d, .6)       # the bodice, coming in from outside at this height
            if hit is None: continue
            r_b = (Vector((hit.x - cx, hit.y - cy, 0))).length
            r_v = (Vector((w.x - cx, w.y - cy, 0))).length
            if r_v > r_b - gap:                                              # covered by the bodice, and poking out of it
                t = (r_b - gap) / r_v
                w.x = cx + (w.x - cx) * t; w.y = cy + (w.y - cy) * t
                vt.co = inv @ w; moved += 1
        o.data.update()
    print('  tucked %d points of skirt under the bodice' % moved)

def bodice_hem(bo, zmax=1.0):
    """the bodice's lower edge, as ordered chains of world points (its open boundary below the waist)"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(bo.data); bm.transform(bo.matrix_world)
    def flat_(e):
        a, b = (v.co for v in e.verts); return abs(a.z - b.z) < 1.2 * math.hypot(a.x - b.x, a.y - b.y)
    edges = [e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts) < zmax and flat_(e)]   # the hem, not the front edges
    nb = {}
    for e in edges:
        a, b = e.verts; nb.setdefault(a.index, []).append(b.index); nb.setdefault(b.index, []).append(a.index)
    co = {v.index: v.co.copy() for v in bm.verts}; bm.free()
    seen = set(); chains = []
    for st in nb:
        if st in seen: continue
        ends = [k for k in nb if len(nb[k]) == 1]
        cur = st
        # walk to one end first (open chain) or stay (closed loop)
        prev = None; guard = 0
        while len(nb[cur]) == 2 and guard < 5000:
            nxt = nb[cur][0] if nb[cur][0] != prev else nb[cur][1]; prev, cur = cur, nxt; guard += 1
            if cur == st: break
        chain = [cur]; seen.add(cur); prev = None
        while True:
            nx = [k for k in nb[chain[-1]] if k not in seen]
            if not nx: break
            chain.append(nx[0]); seen.add(nx[0])
        chains.append([co[k] for k in chain])
    return [c for c in chains if len(c) > 8]

def seam_finish(bo, skirts, M, flare=.004, band=.07):
    """Marie, 21 Dec: the seam between bodice and skirt "looks sloppy". Three things make it read as a made edge:
    the bodice hem turns very slightly out over the skirt (as a faced, boned hem does), it gets a narrow piped edge, and the
    skirt cloth just below it is smoothed, so it comes out from under the hem cleanly instead of in crumples"""
    import bmesh
    from mathutils.kdtree import KDTree
    chains = bodice_hem(bo)
    # only the lowest edge all round is the hem: drop short edges higher up (darts, the front opening)
    allp = [p for c in chains for p in c]
    def low_at(p):
        a = math.atan2(p.y, p.x)
        return min(q.z for q in allp if abs((math.atan2(q.y, q.x) - a + math.pi) % (2 * math.pi) - math.pi) < .12)
    chains = [c for c in chains if np.median([p.z - low_at(p) for p in c]) < .012]
    H = [p for c in chains for p in c]
    C = np.array([bo.matrix_world @ v.co for v in bo.data.vertices]); cx, cy = C[:, 0].mean(), C[:, 1].mean()
    kd = KDTree(len(H))
    for i, p in enumerate(H): kd.insert(p, i)
    kd.balance()
    # hem height round the body, by angle
    angs = np.array([math.atan2(p.y - cy, p.x - cx) for p in H]); hz = np.array([p.z for p in H])
    order = np.argsort(angs); angs, hz = angs[order], hz[order]
    def hem_z(x, y):
        a = math.atan2(y - cy, x - cx)
        return float(np.interp(a, angs, hz, period=2 * math.pi))
    # 1. the hem turns out a little
    mw = bo.matrix_world; inv = mw.inverted()
    for vt in bo.data.vertices:
        w = mw @ vt.co; p, i, d = kd.find(w)
        if d < .02 and w.z < 1.0:
            f = (1 - d / .02) ** 2; r = Vector((w.x - cx, w.y - cy, 0))
            if r.length > 1e-4: w += r.normalized() * flare * f; vt.co = inv @ w
    bo.data.update()
    # 2. the skirt round the hem is rebuilt as a clean surface: under the bodice it lies just inside the hem line, at the hem it
    # comes out from under it at the hem's own radius, and over `band` below it blends back into the drape as it fell.
    # (The tucked cloth was crumpled and in places pushed in past her body, which showed through as holes.)
    rh = np.array([math.hypot(p.x - cx, p.y - cy) for p in H])[order]
    def hem_r(x, y):
        a = math.atan2(y - cy, x - cx)
        return float(np.interp(a, angs, rh, period=2 * math.pi))
    # her body (as posed and corseted) under it all: nothing may be laid inside it
    from mathutils.bvhtree import BVHTree
    bod = bpy.data.objects.get('body'); btree = None
    if bod:
        dg = bpy.context.evaluated_depsgraph_get(); ev = bod.evaluated_get(dg); me = ev.to_mesh()
        bmb = bmesh.new(); bmb.from_mesh(me); bmb.transform(bod.matrix_world); btree = BVHTree.FromBMesh(bmb); bmb.free(); ev.to_mesh_clear()
    def body_r(x, y, z):
        if btree is None: return 0.
        d = Vector((x - cx, y - cy, 0))
        if d.length < 1e-4: return 0.
        d.normalize(); hit = btree.ray_cast(Vector((cx, cy, z)) + d * .02, d, .5)[0]     # from inside out: her hips, not her hands
        return 0. if hit is None else math.hypot(hit.x - cx, hit.y - cy)
    for o in skirts:
        mwo = o.matrix_world; invo = mwo.inverted(); n = 0
        layer = 0. if o.name.startswith('tier') else (.013 if o.name.startswith('pet') else .007)   # tier / skirt / petticoat
        for vt in o.data.vertices:
            w = mwo @ vt.co; dz = w.z - hem_z(w.x, w.y)
            if dz < -band or dz > .06: continue
            rv = math.hypot(w.x - cx, w.y - cy)
            if rv < 1e-4: continue
            r0 = hem_r(w.x, w.y) - .003 - layer         # just inside the hem edge; the inner skirt a layer further in
            if dz >= 0: rt = min(rv, r0 - .004 * min(1, dz / .02))   # under the bodice: never out past where it was tucked
            else:
                t = (-dz / band) ** 1.3                  # 0 at the hem, 1 at the bottom of the band
                t = t * t * (3 - 2 * t)
                rt = r0 * (1 - t) + max(rv, r0) * t
            rt = max(rt, body_r(w.x, w.y, w.z) + {0.: .011, .007: .006}.get(layer, .002))   # outside her; tier, skirt, petticoat in order
            f = rt / rv; w.x = cx + (w.x - cx) * f; w.y = cy + (w.y - cy) * f
            vt.co = invo @ w; n += 1
        o.data.update()
    # 2b. under the first tier, the inner skirt stays under it (in places it came through as bright patches)
    tiers = [o for o in skirts if o.name.startswith('tier')]
    if tiers:
        bmt = bmesh.new()
        for t_ in tiers:
            ev = t_.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
            tmp = bmesh.new(); tmp.from_mesh(me); tmp.transform(t_.matrix_world); me2 = bpy.data.meshes.new('_t'); tmp.to_mesh(me2); tmp.free()
            bmt.from_mesh(me2); bpy.data.meshes.remove(me2); ev.to_mesh_clear()
        ttree = BVHTree.FromBMesh(bmt); bmt.free()
        for o in skirts:
            if o in tiers: continue
            mwo = o.matrix_world; invo = mwo.inverted()
            for vt in o.data.vertices:
                w = mwo @ vt.co; dz = w.z - hem_z(w.x, w.y)
                if dz < -.2 or dz > .06: continue
                d = Vector((w.x - cx, w.y - cy, 0))
                if d.length < 1e-4: continue
                d.normalize(); hit = ttree.ray_cast(Vector((cx, cy, w.z)) + d * .6, -d, .6)[0]
                if hit is None: continue
                rt_ = math.hypot(hit.x - cx, hit.y - cy); rv = math.hypot(w.x - cx, w.y - cy)
                lay_ = .011 if o.name.startswith('pet') else .005
                if rv > rt_ - lay_ + .001:
                    rn = max(rt_ - lay_, body_r(w.x, w.y, w.z) + .002); f = rn / rv
                    w.x = cx + (w.x - cx) * f; w.y = cy + (w.y - cy) * f; vt.co = invo @ w
            o.data.update()
    tuck_under(skirts, bo, only=lambda w: w.z > hem_z(w.x, w.y) + .008)   # once more above the hem: no tips showing through
    # 3. the piping along the hem
    out = []
    for k, c in enumerate(chains):
        cd = bpy.data.curves.new('hem_piping_%d' % k, 'CURVE'); cd.dimensions = '3D'
        cd.bevel_depth = .0028; cd.bevel_resolution = 3; cd.use_fill_caps = True
        sp = cd.splines.new('POLY'); sp.points.add(len(c) - 1)
        for i, p in enumerate(c):
            r = Vector((p.x - cx, p.y - cy, 0)); q = p + (r.normalized() * (flare + .0012) if r.length > 1e-4 else Vector())
            sp.points[i].co = (q.x, q.y, q.z - .001, 1)
        ob = bpy.data.objects.new('hem_piping_%d' % k, cd); bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(M['crepe']); out.append(ob)
    print('  hem: %d edge chains, %d points' % (len(chains), len(H)))
    return out

# ------------------------------------------------------------------------------------------------ the flat bow (21 Dec)
# Flattened, the simulated bow lost its shape: "now no longer looks like a bow. It looks like random tattered scraps." The cloth
# solver crumpled the loops, and pressing the crumples flat left scraps. So the bow is built as clean ribbon again, shallow
# from the start, and laid onto the shelf instead of dropped onto it:
#   - each loop is a flattened ring (about 1 cm open) with a rounded fold at its end and a soft cup across its width, so it
#     still catches light like a loop; it sags a little toward its end, by its own weight
#   - two crimson loops, two smaller copper loops lying on them, angled a little higher so both colours show
#   - a wrapped knot band, the rose on it
#   - the tails come from under the knot and part in a V, so they don't hide the loops; cut ends notched
# Every piece is wrapped onto what is already under it (her back, the shelf, the crimson loops), so nothing stands off.
# Whole bow: about 5 to 6 cm deep, the rose included.

BOW_FLAT = dict(zk=.88, L=(.15, .13), W=(.125, .11), D=(.007, .006), ang=(-20, -12), sag=(.022, .016),
                cL=(.092, .08), cW=(.078, .07), cD=(.005, .0045), cang=(-2, 6), csag=(.01, .008),
                tails=((-.02, .34, .066, -17, 'copper'), (.018, .3, .058, 13, 'copper'), (.0, .24, .062, 2, 'crepe')),
                rose=.027)

def flat_loop(K, sx, ang, L, W, D, sag, NT=64, NW=13, pinch=.24, folds=4):
    """rows of a flattened bow loop against the plane y = K.y: out from the knot (side sx = +1 / -1) at angle `ang`, round a
    soft fold at the far end and back underneath. Gathered into `folds` pleats at the knot."""
    a = math.radians(ang); out = Vector((sx * math.cos(a), 0, math.sin(a)))
    Y = Vector((0, 1, 0)); Wd = Vector((-out.z * sx, 0, out.x * sx)).normalized()
    if Wd.z < 0: Wd = -Wd
    rows = []
    for i in range(NT):
        th = 2 * math.pi * i / (NT - 1)
        u = (1 - math.cos(th)) / 2                         # 0 at the knot, 1 at the far end
        front = math.sin(th) >= 0
        # along the loop: out to L, the fold is a half-round of radius D at the end
        c = K + out * (L * u) + Y * (D + D * math.sin(th))
        c.z -= sag * u ** 2                                # the loop's own weight
        gat = max(0, 1 - u / .22) ** 1.6
        w = W * (pinch + (1 - pinch) * min(1, u / .3) ** .6)
        row = []
        for j in range(NW):
            sv = j / (NW - 1) - .5
            fold = (W / folds) * .22 * math.sin(2 * math.pi * folds * sv) * gat
            cup = W * .09 * (1 - (2 * sv) ** 2) * (1 - gat) * (1 if front else -.4) * min(1, 4 * u * (1 - u) + .3)
            row.append(tuple(c + Wd * sv * w + Y * (fold + cup)))
        rows.append(row)
    return rows

def flat_tail(top, length, W, ang, NZ=36, NW=9):
    a = math.radians(ang); d = Vector((math.sin(a), 0, -math.cos(a)))
    side = Vector((math.cos(a), 0, math.sin(a)))
    rows = []
    for i in range(NZ):
        t = i / (NZ - 1)
        c = Vector(top) + d * (length * t)
        tw = .22 * math.sin(t * 3.0 + ang * .1)              # a slow turn of the ribbon
        ww = W * (1 - .6 * max(0, 1 - t / .1))               # gathered where it comes out of the knot
        row = []
        for j in range(NW):
            sv = j / (NW - 1) - .5
            notch = .5 * W * (1 - abs(2 * sv)) if i == NZ - 1 else 0     # the cut end, notched
            row.append(tuple(c + side * (sv * ww * math.cos(tw)) + Vector((0, sv * ww * math.sin(tw) * .25, notch))))
        rows.append(row)
    return rows

def bow_flat(body, M, ms, v=BOW_FLAT):
    zk = v['zk']; y0 = back_surface(0, zk) or .12
    out = []
    def lay(name, rows, mat, y_ref, gap, thick, hang=False):
        # loops dropped onto the shelf from behind and above; tails, which hang, laid on from straight behind
        Q = wrap_on_back(rows, y_ref, gap, smooth=True) if hang else wrap_along(rows, y_ref, gap); o = CS.mesh_from_grid(Q, name, mat); CS.finish(o, thick); out.append(o); return o
    K = Vector((0, y0, zk))
    for nm, sx, i in (('bow_loop_big', 1, 0), ('bow_loop_small', -1, 1)):
        lay(nm, flat_loop(K, sx, v['ang'][i], v['L'][i], v['W'][i], v['D'][i], v['sag'][i]), M['crepe'], y0, .003, .0016)
    y1 = back_surface(0, zk) or y0 + .015                  # now the crimson loops are there
    K1 = Vector((0, y1, zk + .004))
    for nm, sx, i in (('bow_copper_l', 1, 0), ('bow_copper_r', -1, 1)):
        lay(nm, flat_loop(K1, sx, v['cang'][i], v['cL'][i], v['cW'][i], v['cD'][i], v['csag'][i], NT=52, NW=11, pinch=.28),
            M['copper'], y1, .002, .0014)
    y2 = back_surface(0, zk) or y1 + .012
    # tails: from under the knot, over what is below it
    for k, (dx, L_, W_, ang, mat) in enumerate(v['tails']):
        top = Vector((dx, y0, zk - .014))
        lay('bow_tail_%d' % k, flat_tail(top, L_, W_, ang), M[mat], y0, .003 + .0025 * (k == 2), .0015, hang=True)
    y3 = back_surface(0, zk + .002) or y2
    band = knot_band('bow_knot', M['crepe'], Vector((0, (y0 + y3) / 2 + .001, zk + .002)), W=.042,
                     R=(.019, (y3 - y0) / 2 + .004)); CS.finish(band, .0018); out.append(band)
    ro = rose(Vector((0, y3 + .011, zk + .003)), Vector((0, 1, .2)), v['rose'], M['rose'], 'bow_rose', None, None)
    out.append(ro)
    return out

# ------------------------------------------------------------------------------------------------ the cuirass bodice (20 Dec)
# Marie took the research's suggestion: the underbust corset (a modern piece) becomes a cuirass bodice, the long, boned bodice of
# the late 1870s and 1880s that fits like a corset down over the hips and ends in a point at the front and back. It replaces both
# the corset and the cropped jacket. A black plastron (front panel) from the collar to the front point keeps the black line down
# her front; jet in even, matched rows (Marie: "It would have to be even and matched").

def cuirass_hem(c):
    """the bodice's lower edge: a point at the centre front, rising over the hips, a shallower point at the centre back"""
    ax = abs(c.x)
    if c.y < -.02: return .835 + .06 * min(1, ax / .13) ** 1.2
    if c.y > .03: return .868 - .022 * math.exp(-(ax / .05) ** 2)
    return .895

def plastron_half(z, nz, za):
    """the black front panel's half-width at height z: narrow at the collar, widest across the bust, narrowing to the point"""
    if z > za: return .04 + (.068 - .04) * (nz - z) / max(1e-3, nz - za)
    t = min(1., max(0., (za - z) / max(1e-3, za - .835))); return .068 * (1 - t) ** 1.25 + .004 * (1 - t)

def cuirass_cloth(body, M, ms):
    """the cuirass as cloth, cut from her corseted body: boned and fitted through the body (held to it), with ease over the hips
    so the skirts can tuck under its point; the bell sleeves as before, simulated while her arms come down"""
    nk = body.joint('neck02'); NECK = nk.z - .045
    el = {sd: body.joint('lowerarm01.' + sd) for sd in 'LR'}; wr = {sd: body.joint('wrist.' + sd) for sd in 'LR'}
    sh = {sd: body.joint('upperarm01.' + sd) for sd in 'LR'}
    def along(p):
        sd = 'L' if p.x > 0 else 'R'; e, w = el[sd], wr[sd]; return (p - e).dot(w - e) / (w - e).length_squared
    def arm(p): return abs(p.x) > .17 and p.z < 1.34
    def test(p):
        if arm(p): return along(p) < .82
        return .8 < p.z
    o = CM.cut_from_body(body, 'cuirass', [], M['crepe'], offset=.006, thick=.003, smooth=10, test=test)
    o.modifiers.clear()
    planes = [((0, 0, NECK), (0, 0, 1))]
    for sd in 'LR':
        e, w = el[sd], wr[sd]; planes.append((tuple(e + (w - e) * .74), tuple((w - e).normalized())))
    def kill(c):
        if arm(c): return along(c) > .74
        return c.z > NECK or c.z < cuirass_hem(c)
    carve(o, planes, kill, snap=lambda c: cuirass_hem(c) if c.z < 1.0 else None)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bm.normal_update()
    for v in bm.verts:
        if arm(v.co):
            d_sh = (v.co - sh['L' if v.co.x > 0 else 'R']).length; v.co += v.normal * (.006 + .012 * min(1, d_sh / .12))
        else:                                                     # over the hips it stands off a little, over what's tucked under
            v.co += v.normal * (.001 + .014 * min(1, max(0, (.96 - v.co.z) / .07)))
    # a boned bodice bridges the bust: the hollow between the breasts mostly filled, no flat drop below
    front = [v for v in bm.verts if not arm(v.co) and v.co.y < -.04 and 1.1 < v.co.z < 1.32]
    zs = np.array([v.co.z for v in front]); ys = np.array([v.co.y for v in front])
    za = float(zs[int(np.argmin(ys))])
    def ymin_at(z):
        sel = np.abs(zs - z) < .008; return ys[sel].min() if sel.any() else None
    for v in front:
        z = v.co.z
        if abs(v.co.x) > .085 or not (za - .03 < z < za + .05): continue
        yf = ymin_at(z); k = 1 - abs(z - za - .01) / .04
        if yf is not None and v.co.y > yf and k > 0: v.co.y -= .75 * k * (v.co.y - yf)
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    pins = []
    for v in o.data.vertices:
        p = v.co
        if arm(p): w = .35 if along(p) > .64 else 0.
        else: w = .35 if (abs(p.x) > .12 and 1.17 < p.z < 1.33) else 1.
        pins.append(w)
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = body.arm; o.parent = body.arm
    CS.cloth(o, pin=CS.pin_group(o, pins), self_collide=True, thickness=.002, bending=.3)
    o['bust_z'] = za; o['neck_z'] = NECK
    return o

def plastron_and_jet(body, M, cu):
    """the black plastron, taken from the settled bodice itself (so it lies exactly on it) with its edges cut clean, and the jet:
    a row of matched buttons down its middle, a matched row of beads along each edge (the same spacing, mirrored), and a row
    round the top of the collar"""
    za = float(cu['bust_z']); nz = float(cu['neck_z'])
    me = cu.data.copy(); o = bpy.data.objects.new('plastron', me); bpy.context.collection.objects.link(o)
    o.matrix_world = cu.matrix_world.copy(); o.modifiers.clear()
    def half(z): return plastron_half(z, nz, za)
    bm = bmesh.new(); bm.from_mesh(me)
    bad = [f for f in bm.faces if not (f.calc_center_median().y < -.02 and abs(f.calc_center_median().x) < half(f.calc_center_median().z) + .006)]
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.normal_update()
    for v in bm.verts:
        if v.is_boundary and v.co.z < nz - .004 and v.co.z > .84 and abs(v.co.x) > .01:
            v.co.x = math.copysign(half(v.co.z), v.co.x)
        v.co += v.normal * .0012
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(M['velvet'])
    for p in me.polygons: p.use_smooth = True
    CS.finish(o, .0012, sub=1)
    # the jet, all of one bead each kind; found on the surface by casting toward her from the front
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); beads = []
    def on_front(x, z):
        hit, loc, nrm, *_ = sc.ray_cast(dg, Vector((x, -1, z)), Vector((0, 1, 0)))
        return (loc, nrm) if hit else (None, None)
    zs = np.arange(.87, nz - .02, .028)                          # the buttons: evenly spaced down the middle
    for z in zs:
        loc, nrm = on_front(0, float(z))
        if loc is not None: beads.append(sph(1, tuple(loc + nrm * .003), M['jet'], (.0045, .0045, .0045), name='jet_button'))
    edge_z = np.arange(.86, nz - .01, .015)                       # the edge rows: one set of heights, mirrored side to side
    for z in edge_z:
        hw = half(float(z))
        if hw < .008: continue
        for sx in (-1, 1):
            loc, nrm = on_front(sx * hw, float(z))
            if loc is not None: beads.append(sph(1, tuple(loc + nrm * .0025), M['jet'], (.0025, .0025, .0025), name='jet_bead'))
    j = join(beads, 'jet'); return [o, j]

def collar_jet(body, M, ms):
    """a matched row of small jet beads round the top of the collar"""
    nk = body.joint('neck02'); top = nk.z - .012; s_ = ms.ring(top - .006, half=.09)
    cx, cy = float(s_[:, 0].mean()), float(s_[:, 1].mean()); r = float(np.hypot(s_[:, 0] - cx, s_[:, 1] - cy).mean()) + .006
    beads = [sph(1, (cx + r * math.cos(2 * math.pi * k / 48), cy + r * math.sin(2 * math.pi * k / 48), top - .008), M['jet'], (.0022, .0022, .0022), name='jet_collar')
             for k in range(48)]
    j = join(beads, 'collar_jet'); CM.bone_parent(j, body, 'neck01'); return [j]

# ------------------------------------------------------------------------------------------------ her shape under the gown
def shape_body(body):
    """what the corset does (Marie, 20 Dec: "pull in the waist"): the waist drawn in under it, so every garment cut from the
    body after this follows the corseted line. (The bust's fullness now comes from her body fit, body_fit.py: an earlier push of
    each breast toward a ball read as "water balloons ... very far apart".)"""
    o = body.obj; me = o.data; gi = {g.name: g.index for g in o.vertex_groups}
    # the bust lifted (Marie, 20 Dec: smaller, it sat low: "there's hang and then there's drooping"; up by about half again)
    bl = [gi[k] for k in ('breast.L', 'breast.R') if k in gi]
    for v in me.vertices:
        w = max((g.weight for g in v.groups if g.group in bl), default=0)
        if w > .01: v.co.z += .024 * w; v.co.y -= .004 * w
    for v in me.vertices:                                            # the waist: drawn in toward the middle, most at the natural waist
        p = v.co
        if abs(p.x) > .19 or not (.88 < p.z < 1.22): continue
        # drawn in hard at the waist (Marie: "I want the corset to do a corset thing"), and the flesh it moves swells a little
        # just above and below its edges
        f = 1 - .15 * math.exp(-((p.z - 1.055) / .065) ** 2)        # (a swell below its lower edge made a ledge under the skirt)
        v.co = Vector((p.x * f, -.05 + (p.y + .05) * f, p.z))
    me.update()

# ------------------------------------------------------------------------------------------------ putting her together
def her_targets():
    """her face fit and her body fit, both from the private face kit"""
    t = FB.fitted_targets()
    for k, w in BF.body_targets(FB.WD).items(): t[k] = t.get(k, 0) + w
    return t

def dressed(only=None):
    """her body, face and hair; the fitted pieces; then the cloth, each piece hung in turn so it falls onto the ones before"""
    s, body = FB.blender_body(her_targets())
    md = body.obj.modifiers.new('arm', 'ARMATURE'); md.object = body.arm      # face_build strips this for fitting; she moves here
    CM.corset(body, n=3)                                            # only the nipples' detail smoothed away (more flattened the bust)
    shape_body(body)
    FB.dress_head(s, body, hair='chignon' if '--hair' in ARGS else None)   # the chignon (Marie, 20 Dec), not the Gibson updo
    ms = Measure(body); M = mats(); got = {}
    got['chemisette'] = chemisette(body, M, ms); got['collar_jet'] = collar_jet(body, M, ms)
    got['gloves'] = gloves(body, M); got['boots'] = boots(body, M)
    CS.collider(body.obj, thick=.003)
    CS.collider(got['chemisette'][0], thick=.002)
    bpy.context.scene.frame_set(1); key_stance(body, 1, 22)
    bo = cuirass_cloth(body, M, ms); CS.settle(45, label='cuirass'); CS.freeze(bo); CS.finish(bo, .002); CS.collider(bo, thick=.002)
    body.arm.animation_data_clear(); stance(body)                    # from here on she stands still, and each piece starts at frame 1
    got['cuirass'] = [bo] + plastron_and_jet(body, M, bo)
    # the skirts rest on the hidden petticoat only: not on her arms and hands, and not on the corset, which their waistbands
    # pass under (a collision there tore the first full run's skirt)
    for o_ in [body.obj, bo] + got['chemisette'][:1]: CS.uncollide(o_)
    got['supports'] = soft_supports(ms, M)
    sk = skirt_cloth(body, M, ms); got['skirt'] = [run_cloth(sk, 60, 'skirt', .0015)]
    got['tiers'] = sewn_tiers(ms, M)
    got['vent_ruffles'] = vent_ruffles(body, M, ms, got['skirt'][0])
    CS.collider(body.obj, thick=.003)                               # the cuffs fall over her hands
    got['flounces'] = flounces_cloth(body, M, bo)
    CS.uncollide(body.obj)
    if os.environ.get('PEC_SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['PEC_SAVE'])   # for quick seam tests
    pets = [o for o in got['supports'] if o.name.startswith('pet_')]
    tuck_under(pets, bo, gap=.014); tuck_under(got['skirt'] + got['tiers'] + got['vent_ruffles'], bo)
    got['seam'] = seam_finish(bo, got['skirt'] + got['tiers'] + got['vent_ruffles'] + pets, M)
    CS.collider(bo, thick=.002)                                     # the bow rests against the bodice's back point
    got['bow'] = bow_flat(body, M, ms)
    CS.uncollide(bo)
    # each garment in its own collection, named, so it can be shown, hidden or swapped
    root = bpy.data.collections.new('tour_gown'); bpy.context.scene.collection.children.link(root)
    for p, objs in got.items():
        col = bpy.data.collections.new('gown_' + p); root.children.link(col)
        for o in objs:
            if o is None: continue
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
    return s, body, got

def stance(body):
    """standing easy: arms down at her sides, a little bend at the elbows, hands near the skirt"""
    CM.MB.pose(body, STANCE)

def render(s, body, views):
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.30, .29, .29, 1); w.inputs[1].default_value = .7
    area((-1.6, -2.2, 2.4), 300, 1.6, (1, .95, .88), rot=(.9, 0, -.6)); area((2.0, -1.4, 1.6), 90, 1.6, (.9, .94, 1), rot=(1.2, 0, .95))
    area((0, 2.4, 2.2), 160, 1.6, (1, .96, .9), rot=(-1.0, 0, 0))
    fl = grid(np.array([[(-3, -3, 0), (3, -3, 0)], [(-3, 3, 0), (3, 3, 0)]]), 'floor', mat('floor', (.25, .24, .23), rough=.8), sub=0)
    s.render.resolution_x, s.render.resolution_y = (420, 720) if QUICK else (720, 1240); s.cycles.samples = 12 if QUICK else 48
    tgt = Vector((0, 0, .84))
    CLOSE = {'upper': (Vector((0, -.05, 1.2)), Vector((-.35, -1, .1)), 1.3), 'bow': (Vector((0, .1, .8)), Vector((.4, 1, .25)), 1.5),
             'arm': (Vector((.25, -.1, 1.0)), Vector((.3, -1, .1)), .9)}
    V = {'front': Vector((0, -1, .06)), 'back': Vector((0, 1, .06)), 'tq': Vector((-.65, -.76, .08)), 'tqb': Vector((.7, .7, .08)),
         'side': Vector((1, -.05, .06))}
    outs = []
    for name in views:
        tg, dd, dist = CLOSE.get(name, (tgt, V.get(name), 4.0))
        d = dd.normalized(); cd = bpy.data.cameras.new(name); cd.lens = 60; c = bpy.data.objects.new(name, cd); bpy.context.collection.objects.link(c)
        c.location = tg + d * dist; c.rotation_euler = (tg - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        s.render.resolution_x, s.render.resolution_y = ((560, 560) if QUICK else (1000, 1000)) if name in CLOSE else ((420, 720) if QUICK else (720, 1240))
        p = os.path.join(OUT, 'tour-%s.png' % name); s.render.filepath = p; bpy.ops.render.render(write_still=True); outs.append(p)
    return outs

if __name__ == '__main__':
    only = opt('only'); only = only.split(',') if only else None
    s, body, got = dressed(only)
    if opt('save'):                                     # the dressed figure, for placing in the house; it carries her face, so
        bpy.ops.wm.save_as_mainfile(filepath=opt('save'))   # save it to the private work folder, never into this repo
    print(render(s, body, opt('views', 'front,back,tq').split(',')))
