"""The guest rooms (society.js), rebuilt in 3D (16 Dec 2026): every wallpaper (damask, dragon, ivy, lace, moth, stripe) on all four
walls, and every rug. The rooms share the walk-in's cube (3.6 m, eye in the middle), so their drawn layout maps 1:1 onto the walls.
The papers are the drawn ones (kept in tools/room3d-art/guest-src/), hung on the wall as paper with a little tooth, and everything
in front of them is real: wainscot with raised panels, rails and cornice, the window (its glass see-through for the live sky) with
velvet curtains, the two shelves and the name plaque, the door and the oval mirror. The furniture (bed, desk, stove, cupboard...)
stays the site's own pieces, placed by society.js.
Run:  python3 tools/room3d_guest.py [pattern ...] [--floors] [--quick]   then   python3 tools/rooms_finish.py --others
"""
import sys, os, math, random, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import room3d

S = 3.6; HS = S / 2
EYE = (0, 0, HS)
SOC = os.path.join(HERE, '..', 'assets', 'society')
SRC = os.path.join(HERE, 'room3d-art', 'guest-src')
PATTERNS = ['damask', 'dragon', 'ivy', 'lace', 'moth', 'stripe']
RUGS = ['bear', 'ivy', 'moth', 'persian', 'rag']
ROT = {'front': (math.pi / 2, 0, 0), 'back': (math.pi / 2, 0, math.pi), 'left': (math.pi / 2, 0, math.pi / 2), 'right': (math.pi / 2, 0, -math.pi / 2)}
POS = {'front': (0, HS, HS), 'back': (0, -HS, HS), 'left': (-HS, 0, HS), 'right': (HS, 0, HS)}

def keep_sources():
    os.makedirs(SRC, exist_ok=True)
    for p in PATTERNS:
        for f in ('front', 'right', 'back', 'left'):
            n = f'gwall-{p}-{f}.png'
            if not os.path.exists(os.path.join(SRC, n)): shutil.copy(os.path.join(SOC, n), os.path.join(SRC, n))
    for r in RUGS:
        n = f'floor-{r}.png'
        if not os.path.exists(os.path.join(SRC, n)): shutil.copy(os.path.join(SOC, n), os.path.join(SRC, n))

def paper_mat(name, path, rough=.8, coat=0.):
    """the drawn paper on the wall's UVs, with a fine paper-tooth bump"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path); im.interpolation = 'Cubic'
    L(im.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 6
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .18; bm.inputs['Distance'].default_value = .002
    L(nz.outputs['Fac'], bm.inputs['Height']); L(bm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = .2
    return m

def px_t(px, d=HS): return (px - 412) / 412 * d
def px_z(py, d=HS): return HS + (410 - py) / 410 * d

def build(pattern, rug=None):
    s = reset(); T = gen_textures()
    wood = mat('wains', (.13, .065, .04), rough=.4, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    trim = mat('trim', (.11, .055, .033), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.6)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    velvet = mat('velvet', (.32, .03, .05), rough=.9, sheen=1, tex=T['nap'], scale=3, amt=.3)
    floor = mat('floor', (.15, .09, .055), rough=.4, tex=T['planks'], scale=.32, amt=.55, coat=.45, bump=.15)
    # the papered walls, each a full face
    for f in ('front', 'right', 'back', 'left'):
        bpy.ops.mesh.primitive_plane_add(size=S, location=POS[f], rotation=ROT[f]); o = bpy.context.active_object
        o.data.materials.append(paper_mat('paper-' + f, os.path.join(SRC, f'gwall-{pattern}-{f}.png')))
    box((S, S, .1), (0, 0, -.05), floor, 0)
    if rug:
        bpy.ops.mesh.primitive_plane_add(size=S, location=(0, 0, .004), rotation=(0, 0, 0)); o = bpy.context.active_object
        o.data.materials.append(paper_mat('rug', os.path.join(SRC, f'floor-{rug}.png'), rough=.95))
    box((S, S, .1), (0, 0, S + .05), mat('ceil', (.1, .09, .1), rough=.9, tex=T['plaster'], scale=1, amt=.3), 0)
    coffered(S, S, S, trim, step=.9)
    # wainscot, rails, skirting and cornice on every wall, in front of the paper
    dado = px_z(597)
    for (nm, sx, sy, along) in (('front', 0, HS, 'x'), ('back', 0, -HS, 'x'), ('right', HS, 0, 'y'), ('left', -HS, 0, 'y')):
        inward = Vector((-sx, -sy, 0)).normalized()
        def at(t, off, z): return (t, sy + inward.y * off, z) if along == 'x' else (sx + inward.x * off, t, z)
        def sz(l, th, h): return (l, th, h) if along == 'x' else (th, l, h)
        segs = [(-HS, HS)]
        if nm == 'back': segs = [(-HS, -.64), (.64, HS)]     # the door (image 266-558) breaks the wainscot
        for (t0, t1) in segs:
            l = t1 - t0; c = (t0 + t1) / 2
            box(sz(l, .03, dado), at(c, .015, dado / 2), wood, .004)
            box(sz(l, .05, .18), at(c, .025, .09), trim, .006)
            box(sz(l, .06, .05), at(c, .03, dado), trim, .01)
            n = max(1, int(l / .62))
            for k in range(n): box(sz(l / n - .12, .02, dado - .38), at(t0 + (k + .5) * l / n, .035, dado / 2 + .04), wood, .012)
        box(sz(S, .035, .035), at(0, .018, px_z(50)), trim, .008)
        box(sz(S, .16, .12), at(0, .06, S - .06), trim, .02)
    # ---------------------------------------------------------------- right: the window, curtains, shelves, plaque (image right = -y)
    RX = HS
    def Y(px, d=HS): return -px_t(px, d)
    hold = bpy.data.materials.new('holdout'); hold.use_nodes = True; nt = hold.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    wy0, wy1, wz0, wz1 = Y(66), Y(304), px_z(444), px_z(116)
    box((.04, wy0 - wy1, wz1 - wz0), (RX + .001, (wy0 + wy1) / 2, (wz0 + wz1) / 2), hold, 0)
    sash = mat('sash', (.12, .07, .04), rough=.4, coat=.5)
    for (dy, dz, w, h) in ((0, wz1 + .03, wy0 - wy1 + .14, .07), (0, wz0 - .03, wy0 - wy1 + .14, .07), (wy0 - (wy0 + wy1) / 2 + .03, None, .07, wz1 - wz0), (wy1 - (wy0 + wy1) / 2 - .03, None, .07, wz1 - wz0)):
        box((.12, w, h), (RX - .05, (wy0 + wy1) / 2 + (dy if dz else dy), dz if dz else (wz0 + wz1) / 2), sash, .006)
    box((.1, wy0 - wy1, .04), (RX - .05, (wy0 + wy1) / 2, (wz0 + wz1) / 2), sash, .004)
    box((.1, .03, wz1 - wz0), (RX - .05, (wy0 + wy1) / 2, (wz0 + wz1) / 2), sash, .004)
    box((.22, wy0 - wy1 + .3, .05), (RX - .1, (wy0 + wy1) / 2, wz0 - .08), sash, .01)
    for sgn, y in ((1, wy0 + .02), (-1, wy1 - .02)):                                          # velvet curtains, gathered in folds
        for k in range(5):
            box((.09, .07, wz1 - wz0 + .35), (RX - .14 - .02 * (k % 2), y + sgn * (.02 + .045 * k), (wz0 + wz1) / 2 + .05), velvet, .03)
    cyl(.018, wy0 - wy1 + .5, (RX - .12, (wy0 + wy1) / 2, wz1 + .2), brass, rot=(math.pi / 2, 0, 0))
    for y in (wy0 + .25, wy1 - .25): sph(.04, (RX - .12, y, wz1 + .2), brass)
    for pz in (240, 362):                                                                     # the two shelves (the jars are the site's)
        z = px_z(pz, HS - .12)
        box((.22, Y(432) - Y(800), .03), (RX - .11, (Y(432) + Y(800)) / 2, z), trim, .006)
        for y in (Y(470), Y(760)): box((.03, .03, .16), (RX - .02, y, z - .08), trim, .004); box((.16, .03, .03), (RX - .09, y, z - .1), trim, .004, rot=(.0, -.6, 0))
    pl = label_png('', None, bg=(232, 220, 190), w=480, h=70); box((.02, Y(504) - Y(738), px_z(114) - px_z(146) + .02), (RX - .01, (Y(504) + Y(738)) / 2, (px_z(114) + px_z(146)) / 2), gilt, .004)
    plane_img(pl, Y(504) - Y(738) - .04, px_z(114) - px_z(146) - .02, (RX - .025, (Y(504) + Y(738)) / 2, (px_z(114) + px_z(146)) / 2), ROT['right'])
    # ---------------------------------------------------------------- back: the door and the oval mirror (image right = -x)
    BY = -HS
    door(BY, 'x', 0, px_t(528) - px_t(296), px_z(178), mat('door', (.13, .065, .04), rough=.55, tex=T['woodv'], scale=1, amt=.4, coat=.15), trim, brass, 'door')
    mx, mz = -px_t(684), px_z(290)
    bpy.ops.mesh.primitive_torus_add(major_radius=.4, minor_radius=.035, major_segments=56, location=(mx, BY + .04, mz))
    t = bpy.context.active_object; t.scale = (.6, 1, 1); t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(gilt)
    m = cyl(.4, .01, (mx, BY + .03, mz), mat('mirror', (.75, .77, .8), metal=1, rough=.05), rot=(math.pi / 2, 0, 0), verts=56); m.scale = (.6, 1, 1)
    sph(.05, (mx, BY + .05, mz + .45), gilt, (1, .6, 1.4))
    # light
    area((0, 0, S - .1), 150, 2.6, (1, .86, .72))
    area((0, 0, 1.0), 40, 1.5, (1, .85, .7), rot=(math.pi, 0, 0))
    point((0, 0, S - .7), 30, (1, .75, .45), .1)
    point((HS - .9, 1.2, 1.0), 12, (1, .7, .4), .2)
    return s

if __name__ == '__main__':
    keep_sources()
    quick = '--quick' in sys.argv
    tmp = '/home/claude/scratch/guest'; os.makedirs(tmp, exist_ok=True); room3d.OUT = tmp
    pats = [a for a in sys.argv[1:] if a in PATTERNS] or (PATTERNS if '--floors' not in sys.argv else [])
    for p in pats:
        room3d.HOT.clear(); del room3d.LAMPS[:]
        s = build(p)
        if quick: room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
        render_room('g-' + p, EYE, ['front', 'right', 'back', 'left'], samples=16 if quick else 40)
        if not quick:
            for f in ('front', 'right', 'back', 'left'): shutil.copy(os.path.join(tmp, f'g-{p}-{f}.png'), os.path.join(SOC, f'gwall-{p}-{f}.png'))
    if '--floors' in sys.argv or not [a for a in sys.argv[1:] if a in PATTERNS]:
        for r in RUGS:
            room3d.HOT.clear(); del room3d.LAMPS[:]
            s = build('damask', rug=r)
            if quick: room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
            render_room('f-' + r, EYE, ['floor'], samples=16 if quick else 40)
            if not quick: shutil.copy(os.path.join(tmp, f'f-{r}-floor.png'), os.path.join(SOC, f'floor-{r}.png'))
    print('guest rooms written')
