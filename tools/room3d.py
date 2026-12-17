"""Rooms built in 3D (16 Dec 2026, Marie: "I really am getting disappointed at seeing the flatness of everything").

A room is modelled in Blender at full size (metres), with real materials and real lamps, and the six faces the site shows
are rendered from where the visitor stands: four walls, floor and ceiling, each a 90-degree view (Cycles, then denoised).
So furniture can stand in the middle of the room and be seen from every side, and the light and shadow are real.

  python3 tools/room3d_society.py        (one script per room, using the helpers here)

Writes assets/rooms/<room>-<face>.png (the source; run tools/rooms_finish.py after), and assets/rooms/<room>-hot.json:
the screen box of every tappable thing on every face, so assets/rooms.js can place its taps exactly.
Needs Blender as a Python module: pip install bpy --break-system-packages  (see the project doc "tools and setup").
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
import numpy as np, cv2
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets', 'rooms'); TEX = '/tmp/room3d-tex'; os.makedirs(TEX, exist_ok=True)
sys.path.insert(0, HERE)
import materials as M

FACE = 824
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 64; s.cycles.use_denoising = True
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 8
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = 0
    s.render.resolution_x = s.render.resolution_y = FACE
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .016, .012, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .3
    return s

# ------------------------------------------------------------------------------------------------ texture images
def teximg(name, arr):
    p = os.path.join(TEX, name + '.png'); cv2.imwrite(p, arr); return p
def gen_textures():
    """material images from tools/materials.py, as greyscale detail maps (colour comes from the material)"""
    out = {}
    def g(t): return np.clip((t * .5 + .5) * 255, 0, 255).astype(np.uint8)
    out['wood'] = teximg('wood', g(M.wood(1024, 1024, 3, vertical=False, ring=30)))
    out['woodv'] = teximg('woodv', g(M.wood(1024, 1024, 5, vertical=True, ring=26)))
    out['damask'] = teximg('damask', g(M.damask(1024, 1024, 2, cell=(128, 170))))
    out['plaster'] = teximg('plaster', g(M.plaster(1024, 1024, 4)))
    out['nap'] = teximg('nap', g(M.nap(1024, 1024, 6)))
    out['stone'] = teximg('stone', g(M.stone(1024, 1024, 7)))
    out['marble'] = teximg('marble', g(M.marble(1024, 1024, 8)))
    out['scratch'] = teximg('scratch', g(M.scratches(512, 512, 9)))
    # floorboards: planks of varied tone with dark joints and grain
    rng = np.random.default_rng(11); h = w = 1024; img = np.zeros((h, w), np.float32); gr = M.wood(h, w, 12, vertical=False, ring=22)
    ph = 64
    for r in range(h // ph):
        off = rng.integers(0, w); tone = rng.uniform(-.25, .25); y0 = r * ph
        img[y0:y0 + ph] = tone + gr[y0:y0 + ph] * .35
        for k in range(3):
            x = int((off + k * w / 3 + rng.integers(-60, 60)) % w); img[y0:y0 + ph, max(0, x - 1):x + 1] = -1
        img[y0:y0 + 2] = -1
    out['planks'] = teximg('planks', g(np.clip(img, -1, 1)))
    return out

def mat(name, col, rough=.5, metal=0., tex=None, scale=1., amt=.35, sheen=0., coat=0., bump=.2, emit=None, alpha=None, transmission=0., rot=0.):
    """Principled material; tex is a detail image (greyscale) that darkens/lightens the colour and gives a little bump"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    b.inputs['Base Color'].default_value = tuple(col) + (1,); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .35
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    if transmission: b.inputs['Transmission Weight'].default_value = transmission
    if alpha is not None: b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = tuple(emit[0]) + (1,); b.inputs['Emission Strength'].default_value = emit[1]
    if tex:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
        mp.inputs['Rotation'].default_value = (0, 0, rot)
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex); im.projection = 'BOX'; im.projection_blend = .25
        L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], im.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1
        cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['To Min'].default_value = 1 - amt; cr.inputs['To Max'].default_value = 1 + amt
        L(im.outputs['Color'], cr.inputs['Value'])
        cc = nt.nodes.new('ShaderNodeCombineColor'); [L(cr.outputs['Result'], cc.inputs[i]) for i in range(3)]
        mx.inputs['A'].default_value = tuple(col) + (1,); L(cc.outputs['Color'], mx.inputs['B']); L(mx.outputs['Result'], b.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01
            L(im.outputs['Color'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def imgmat(name, path, rough=.6, emit=0.):
    """a picture (painting, print, label) mapped onto a plane's UVs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    nt.links.new(im.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emit: nt.links.new(im.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m

# ------------------------------------------------------------------------------------------------ mesh helpers
def _fin(o, m, bevel=0., smooth=False, name=None):
    if name: o.name = name
    if m: o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
        o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    if smooth: bpy.ops.object.shade_smooth()
    return o
def box(size, loc, m, bevel=.006, rot=(0, 0, 0), name=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = size
    bpy.ops.object.transform_apply(scale=True); return _fin(o, m, bevel, name=name)
def cyl(r, depth, loc, m, rot=(0, 0, 0), verts=32, bevel=.003, name=None, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; _fin(o, m, bevel, name=name); bpy.ops.object.shade_smooth(); return o
def sph(r, loc, m, scale=(1, 1, 1), name=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16); o = bpy.context.active_object; o.scale = scale
    _fin(o, m, name=name); bpy.ops.object.shade_smooth(); return o
def lathe(profile, loc, m, segs=40, name=None, rot=(0, 0, 0)):
    """a turned shape (table leg, baluster, candlestick, bottle): profile is [(radius, z), ...] from the bottom up"""
    bm = bmesh.new(); rings = []
    for (r, z) in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs): bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    if profile[0][0] > 0: bm.faces.new(list(reversed(rings[0])))
    if profile[-1][0] > 0: bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name or 'lathe'); bm.to_mesh(me); o = bpy.data.objects.new(name or 'lathe', me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def plane_img(path, w, h, loc, rot, name=None, rough=.6, emit=0.):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(imgmat((name or 'pic') + '-m', path, rough, emit))
    if name: o.name = name
    return o
def text(s, loc, rot, size, m, name=None, extrude=.002, align='CENTER'):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.active_object; o.data.body = s; o.data.size = size
    o.data.align_x = align; o.data.align_y = 'CENTER'; o.data.extrude = extrude
    o.data.materials.append(m)
    if name: o.name = name
    return o

# ------------------------------------------------------------------------------------------------ hot spots: things you can tap
HOT = {}
def hot(key, *objs):
    """mark objects as one tappable thing; its screen box is worked out per face after rendering"""
    HOT.setdefault(key, []).extend(objs)
    return objs[0] if objs else None

# ------------------------------------------------------------------------------------------------ lights
def point(loc, energy, col=(1, .72, .42), radius=.03, name='lamp'):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = col; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(o); o.location = loc; return o
def area(loc, energy, size, col=(1, .8, .6), rot=(0, 0, 0)):
    ld = bpy.data.lights.new('a', 'AREA'); ld.energy = energy; ld.size = size; ld.color = col
    o = bpy.data.objects.new('a', ld); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
LAMPS = []   # (kind, world position, strength) for assets/rooms.js LIGHTS
def lamp_at(kind, loc, strength=1.):
    LAMPS.append((kind, tuple(loc), strength))

# ------------------------------------------------------------------------------------------------ the six views
FACES = {   # forward, up
    'front': ((0, 1, 0), (0, 0, 1)), 'right': ((1, 0, 0), (0, 0, 1)), 'back': ((0, -1, 0), (0, 0, 1)), 'left': ((-1, 0, 0), (0, 0, 1)),
    'floor': ((0, 0, -1), (0, 1, 0)), 'ceiling': ((0, 0, 1), (0, -1, 0)),
}
def face_cam(eye, face):
    f, u = Vector(FACES[face][0]), Vector(FACES[face][1]); z = -f; x = u.cross(z); y = z.cross(x)
    cd = bpy.data.cameras.new('cam-' + face); cd.angle = math.pi / 2; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = .02; cd.clip_end = 60
    c = bpy.data.objects.new('cam-' + face, cd); bpy.context.collection.objects.link(c)
    c.matrix_world = Matrix(((x.x, y.x, z.x, eye[0]), (x.y, y.y, z.y, eye[1]), (x.z, y.z, z.z, eye[2]), (0, 0, 0, 1)))
    return c

def screen_boxes(s, cam, face):
    out = {}; Wp = FACE; Hp = 820 if face in ('front', 'right', 'back', 'left') else 824
    bpy.context.view_layer.update()
    for key, objs in HOT.items():
        xs, ys = [], []
        for o in objs:
            dg = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            for c in o.bound_box:
                p = world_to_camera_view(s, cam, o.matrix_world @ Vector(c))
                if p.z <= 0: continue
                xs.append(p.x * Wp); ys.append((1 - p.y) * Hp)
        if not xs: continue
        x0, x1, y0, y1 = max(0, min(xs)), min(Wp, max(xs)), max(0, min(ys)), min(Hp, max(ys))
        if x1 - x0 < 12 or y1 - y0 < 12: continue
        out[key] = [round(x0), round(y0), round(x1), round(y1)]
    return out

def lamp_screen(s, cam, face):
    Hp = 820 if face in ('front', 'right', 'back', 'left') else 824; out = []
    for kind, loc, st in LAMPS:
        p = world_to_camera_view(s, cam, Vector(loc))
        if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1: out.append([face, kind, round(p.x * FACE), round((1 - p.y) * Hp), st])
    return out

def render_room(room, eye, faces=None, samples=64):
    s = bpy.context.scene; s.cycles.samples = samples
    hotj = {'eye': list(eye), 'faces': {}, 'lights': []}
    jp = os.path.join(OUT, room + '-hot.json')
    if faces and os.path.exists(jp): hotj = json.load(open(jp))
    for face in (faces or FACES):
        cam = face_cam(eye, face); s.camera = cam
        p = os.path.join(OUT, f'{room}-{face}.png'); s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        if face in ('front', 'right', 'back', 'left'):           # the walls are 824 x 820 on the site
            im = cv2.imread(p, cv2.IMREAD_UNCHANGED); cv2.imwrite(p, cv2.resize(im, (824, 820), interpolation=cv2.INTER_AREA))
        hotj['faces'][face] = screen_boxes(s, cam, face)
        hotj['lights'] = [l for l in hotj['lights'] if l[0] != face] + lamp_screen(s, cam, face)
        print('rendered', room, face, flush=True)
    json.dump(hotj, open(jp, 'w'), indent=1)

# ------------------------------------------------------------------------------------------------ furniture and fittings
def room_shell(W, D, Hh, wall, wains, floor, ceil, trim, dado=1.0, rail=2.35, wains_panels=True):
    """walls, wainscot with raised panels, skirting, dado rail, picture rail, cornice; floor and ceiling"""
    box((W, D, .1), (0, 0, -.05), floor, 0, name='floor')
    box((W, D, .1), (0, 0, Hh + .05), ceil, 0, name='ceiling')
    for (sx, sy, along) in ((0, D / 2, 'x'), (0, -D / 2, 'x'), (W / 2, 0, 'y'), (-W / 2, 0, 'y')):
        L = W if along == 'x' else D; inward = Vector((-sx, -sy, 0)).normalized()
        def at(t, off, z): return (t, sy + inward.y * off, z) if along == 'x' else (sx + inward.x * off, t, z)
        def sz(l, th, h): return (l, th, h) if along == 'x' else (th, l, h)
        box(sz(L, .1, Hh), at(0, -.05, Hh / 2), wall, 0)                                   # the wall (papered)
        box(sz(L, .03, dado), at(0, .015, dado / 2), wains, .004)                         # wainscot board
        box(sz(L, .05, .18), at(0, .025, .09), trim, .006)                                # skirting
        box(sz(L, .06, .05), at(0, .03, dado), trim, .01)                                 # dado rail
        box(sz(L, .035, .035), at(0, .018, rail), trim, .008)                             # picture rail
        box(sz(L, .16, .12), at(0, .06, Hh - .06), trim, .02)                             # cornice
        box(sz(L, .09, .08), at(0, .03, Hh - .16), trim, .015)
        if wains_panels:
            n = int(L / .62)
            for k in range(n):
                t = -L / 2 + (k + .5) * L / n
                box(sz(L / n - .12, .02, dado - .38), at(t, .035, dado / 2 + .04), wains, .012)   # raised panel
def door(wall_pos, axis, t, w, h, m, frame_m, knob_m, name, plate=None, plate_m=None, txt_m=None):
    """a six-panel door set in a wall: wall_pos is the wall's coordinate, axis 'x' (front/back wall) or 'y' (side wall)"""
    sgn = -1 if wall_pos > 0 else 1
    def P(a, off, z): return (a, wall_pos + sgn * off, z) if axis == 'x' else (wall_pos + sgn * off, a, z)
    def S(a, th, z): return (a, th, z) if axis == 'x' else (th, a, z)
    rot = (0, 0, 0) if axis == 'x' else (0, 0, math.pi / 2)
    parts = [box(S(w + .2, .08, h + .12), P(t, .02, (h + .12) / 2), frame_m, .01)]
    parts.append(box(S(w, .06, h), P(t, .05, h / 2), m, .006))
    for (dz, ph) in ((h * .14, h * .2), (h * .47, h * .34), (h * .82, h * .2)):
        for dx in (-w / 4.4, w / 4.4):
            parts.append(box(S(w / 2.8, .02, ph), P(t + dx, .085, dz), m, .012))
    parts.append(sph(.035, P(t + (w / 2 - .09) * (1 if axis == 'x' else -1) * sgn * (-1 if axis == 'x' else 1), .12, h * .48), knob_m))
    if plate:
        parts.append(box(S(.5, .01, .09), P(t, .07, h + .2), plate_m, .004))
        parts.append(text(plate, P(t, .08, h + .2), (math.pi / 2, 0, (0 if axis == 'x' else math.pi / 2) + (math.pi if sgn < 0 and axis == 'x' else 0) + (math.pi if axis == 'y' and sgn > 0 else 0)), .05, txt_m))
    hot(name, *parts); return parts
def chair(loc, face_ang, wood, uph, name=None):
    """a Victorian dining chair: turned front legs, a padded seat, a tall back with a padded panel and a carved crest rail"""
    x, y, z = loc; parts = []
    R = Matrix.Rotation(face_ang, 3, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, dz)); return (x + v.x, y + v.y, z + v.z)
    for dx in (-.21, .21):
        parts.append(lathe([(.022, 0), (.018, .1), (.026, .2), (.018, .3), (.024, .4), (.024, .44)], P(dx, .2, 0), wood))
        parts.append(box((.04, .04, 1.08), P(dx, -.2, .54), wood, .008, rot=(-.08, 0, face_ang)))
    parts.append(box((.5, .46, .06), P(0, 0, .46), wood, .01, rot=(0, 0, face_ang)))
    parts.append(box((.46, .42, .07), P(0, .01, .52), uph, .03, rot=(0, 0, face_ang)))
    parts.append(box((.36, .05, .44), P(0, -.23, .82), uph, .025, rot=(-.08, 0, face_ang)))
    parts.append(box((.5, .06, .08), P(0, -.25, 1.07), wood, .02, rot=(-.08, 0, face_ang)))
    parts.append(sph(.04, P(0, -.25, 1.13), wood, (1.6, .6, .8)))
    if name: hot(name, *parts)
    return parts
def candelabrum(loc, brass, wax, flame_m, arms=3, name=None):
    x, y, z = loc; parts = [lathe([(.07, 0), (.06, .02), (.02, .05), (.016, .2), (.03, .24), (.014, .3), (.014, .36)], (x, y, z), brass)]
    flames = []
    for k in range(arms):
        dx = (k - (arms - 1) / 2) * .13
        parts.append(box((abs(dx) + .02 if dx else .02, .014, .014), (x + dx / 2, y, z + .36), brass, .004))
        parts.append(cyl(.025, .03, (x + dx, y, z + .375), brass))
        parts.append(cyl(.011, .14, (x + dx, y, z + .46), wax))
        f = sph(.009, (x + dx, y, z + .545), flame_m, (1, 1, 2.2)); flames.append(f); parts.append(f)
        point((x + dx, y, z + .56), 2.2, (1, .6, .28), .01)
    lamp_at('candelabra', (x, y, z + .52), .9)
    if name: hot(name, *parts)
    return parts
def gas_sconce(loc, axis_sgn, brass, glass, name=None):
    """a wall gas lamp: a brass arm and an etched-glass globe, lit"""
    x, y, z = loc; ax, ay = axis_sgn
    parts = [cyl(.04, .02, (x, y, z), brass, rot=(math.pi / 2 if ay else 0, math.pi / 2 if ax else 0, 0))]
    parts.append(box((abs(ax) * .22 + .02, abs(ay) * .22 + .02, .02), (x + ax * .11, y + ay * .11, z), brass, .006))
    parts.append(cyl(.012, .08, (x + ax * .22, y + ay * .22, z + .04), brass))
    g = sph(.075, (x + ax * .22, y + ay * .22, z + .15), glass, (1, 1, 1.15)); parts.append(g)
    point((x + ax * .22, y + ay * .22, z + .15), 18, (1, .78, .5), .06)
    lamp_at('gas', (x + ax * .22, y + ay * .22, z + .15), 1)
    if name: hot(name, *parts)
    return parts
def frame_pic(path, w, h, loc, rot, gilt, depth=.05, name=None, border=.07):
    """a picture in a moulded gilt frame, hung flat on a wall. rot turns a plane (facing +Z) to face into the room."""
    R = Euler(rot).to_matrix(); n = R @ Vector((0, 0, 1))
    def P(off): return tuple(Vector(loc) + n * off)
    parts = [plane_img(path, w, h, P(depth * .6), rot)]
    for (dw, dh, ox, oy) in ((w + border * 2, border, 0, (h + border) / 2), (w + border * 2, border, 0, -(h + border) / 2),
                             (border, h, (w + border) / 2, 0), (border, h, -(w + border) / 2, 0)):
        off = R @ Vector((ox, oy, 0)); o = box((dw, dh, depth), tuple(Vector(loc) + off + n * depth / 2), gilt, .012, rot=rot); parts.append(o)
    if name: hot(name, *parts)
    return parts
