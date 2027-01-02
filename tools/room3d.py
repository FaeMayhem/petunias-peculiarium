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
# the seasons outside (17 Dec 2026, Marie: leaves by the season, snow on the ground when Boston has snow). PEC_SEASON=bare|snow|spring|summer|autumn
# renders a variant of an outdoor room to <room>_<season>-<face>.png; the site picks one by date and live snow depth (sky.js PecSky.ground).
SEASON = os.environ.get('PEC_SEASON', '')
SNOW_ONLY = tuple(x for x in os.environ.get('PEC_SNOW_ONLY', '').split(',') if x)   # a room that is mostly indoors names what is outside
SNOW_SKIP = ('mf_', 'sheet', 'glass', 'pane', 'holdout', 'lit', 'lamp', 'flame', 'glow', 'harbour', 'water', 'sea', 'river', 'curtainlit', 'steeplelight', 'moon', 'sky', 'mf_white', 'mf_star')

def snowify():
    """lay snow on every surface that faces up: a white, slightly blue, rough coat where the normal points to the sky, broken at its edges"""
    done = 0
    for m in bpy.data.materials:
        if not m.use_nodes or any(k in m.name.lower() for k in SNOW_SKIP): continue
        if SNOW_ONLY and not any(m.name.lower().startswith(k) for k in SNOW_ONLY): continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].links: continue
        bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bs and bs.inputs['Emission Strength'].default_value > .05 and not bs.inputs['Emission Strength'].links: continue
        src = out.inputs['Surface'].links[0].from_socket
        snow = nt.nodes.new('ShaderNodeBsdfPrincipled'); snow.inputs['Base Color'].default_value = (.82, .85, .9, 1); snow.inputs['Roughness'].default_value = .55
        try: snow.inputs['Subsurface Weight'].default_value = .15; snow.inputs['Sheen Weight'].default_value = .3
        except Exception: pass
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .5; mr.inputs['From Max'].default_value = .82; nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 4
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True
        nmr = nt.nodes.new('ShaderNodeMapRange'); nmr.inputs['From Min'].default_value = .3; nmr.inputs['From Max'].default_value = .5; nmr.inputs['To Min'].default_value = .55; nmr.inputs['To Max'].default_value = 1.15
        nt.links.new(nz.outputs['Fac'], nmr.inputs['Value']); nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(nmr.outputs['Result'], mul.inputs[1])
        mix = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mul.outputs[0], mix.inputs['Fac']); nt.links.new(src, mix.inputs[1]); nt.links.new(snow.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs['Surface']); done += 1
    print('snow on', done, 'materials', flush=True)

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
_TX = {}
def gen_textures():
    """the scanned surfaces, painted once in a run (it took minutes each time it was asked)"""
    if not _TX: _TX.update(_gen_textures())
    return _TX
def _gen_textures():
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
    # real scanned materials where we have them (21 Dec 2026, tools/real_materials.py): the scan's grain as the detail map, plus its own
    # normal and roughness maps; the material keeps its colour. PEC_GENERATED=1 renders with the old generated textures instead
    if not os.environ.get('PEC_GENERATED'):
        rd = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'materials-real')
        for k in list(out):
            dpath = os.path.join(rd, k + '_detail.jpg')
            if os.path.exists(dpath):
                out[k] = dpath; REAL[dpath] = (os.path.join(rd, k + '_nor.jpg'), os.path.join(rd, k + '_rough.jpg'))
    return out
REAL = {}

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
        if metal >= .5 and not os.environ.get('PEC_GENERATED'):
            # patina (21 Dec 2026, Marie: "I highly doubt they would be quite that polished, at least all of them"): age gathers in blotches
            # and hollows, brown-black tarnish on iron and silver, dark tarnish going to verdigris on brass and copper; how much varies by
            # the piece, so a well-handled knob stays bright and a forgotten urn is green
            import zlib
            age = .1 + .45 * ((zlib.crc32(name.encode()) % 100) / 100.)
            if 'polish' in name or 'brass' == name[:5] and 'knob' in name: age *= .3
            warm = col[0] > col[2] * 1.4
            pat = (col[0] * .32 + .02, col[1] * .38 + .05, col[2] * .32 + .04) if warm else (col[0] * .3, col[1] * .28, col[2] * .26)
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.; nz.inputs['Detail'].default_value = 6.; nz.inputs['Roughness'].default_value = .65
            L(mp.outputs['Vector'], nz.inputs['Vector'])
            ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = .66 - age * .3; ramp.color_ramp.elements[1].position = .8 - age * .2
            L(nz.outputs['Fac'], ramp.inputs['Fac'])
            pm = nt.nodes.new('ShaderNodeMix'); pm.data_type = 'RGBA'; pm.blend_type = 'MIX'
            L(ramp.outputs['Color'], pm.inputs['Factor']); L(mx.outputs['Result'], pm.inputs['A']); pm.inputs['B'].default_value = pat + (1,)
            L(pm.outputs['Result'], b.inputs['Base Color'])
            if warm and age > .45:      # the oldest brass goes green at the edges of its tarnish
                vg = nt.nodes.new('ShaderNodeMix'); vg.data_type = 'RGBA'; vg.blend_type = 'MIX'
                r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .74; r2.color_ramp.elements[1].position = .8
                L(nz.outputs['Fac'], r2.inputs['Fac']); L(r2.outputs['Color'], vg.inputs['Factor']); L(pm.outputs['Result'], vg.inputs['A'])
                vg.inputs['B'].default_value = (.16, .3, .24, 1); L(vg.outputs['Result'], b.inputs['Base Color'])
            # tarnish is dull, and not metallic in the same way
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = metal; mr.inputs['To Max'].default_value = metal * .7
            L(ramp.outputs['Color'], mr.inputs['Value']); L(mr.outputs['Result'], b.inputs['Metallic'])
        if tex in REAL:     # a real scan: its own normal map for the surface, its roughness map for where it shines
            npath, rpath = REAL[tex]
            def side(path):
                n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True); n.image.colorspace_settings.name = 'Non-Color'
                n.projection = 'BOX'; n.projection_blend = .25; L(mp.outputs['Vector'], n.inputs['Vector']); return n
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = min(1.5, .4 + bump * 3)
            L(side(npath).outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], b.inputs['Normal'])
            rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rough * .65; rr.inputs['To Max'].default_value = min(1., rough * 1.35 + .05)
            L(side(rpath).outputs['Color'], rr.inputs['Value']); L(rr.outputs['Result'], b.inputs['Roughness'])
        elif bump:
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
def ghost(o):
    """an invisible box: a tap target or an anchor, never rendered"""
    o.hide_render = True; return o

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
    o = bpy.data.objects.new('a', ld); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.visible_camera = False; o.visible_glossy = False; return o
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
    cd = bpy.data.cameras.new('cam-' + face); cd.angle = math.pi / 2; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = .02; cd.clip_end = 3000
    c = bpy.data.objects.new('cam-' + face, cd); bpy.context.collection.objects.link(c)
    c.matrix_world = Matrix(((x.x, y.x, z.x, eye[0]), (x.y, y.y, z.y, eye[1]), (x.z, y.z, z.z, eye[2]), (0, 0, 0, 1)))
    return c

def screen_boxes(s, cam, face):
    out = {}; Wp = 824; Hp = 820 if face in ('front', 'right', 'back', 'left') else 824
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
        # (Marie, 27 Dec: "lights in the lodger hall are blinding") a lamp's glow on the page shrinks with its distance, as the lamp
        # itself does in the picture: every lamp down the Lodger Wing's long corridor had a glow as big as one beside you, and
        # ten of them piled up over the far end. Within 3.5 m nothing changes
        if p.z > 0 and 0 <= p.x <= 1 and 0 <= p.y <= 1: out.append([face, kind, round(p.x * 824), round((1 - p.y) * Hp), round(st * min(1., 3.5 / max(p.z, .1)), 3)])
    return out

def hot_only(room, eye):
    """work out the tap boxes and lamp spots without rendering (after a change that doesn't alter the pictures)"""
    s = bpy.context.scene; hotj = {'eye': list(eye), 'faces': {}, 'lights': []}
    for face in FACES:
        cam = face_cam(eye, face); s.camera = cam; hotj['faces'][face] = screen_boxes(s, cam, face); hotj['lights'] += lamp_screen(s, cam, face)
    json.dump(hotj, open(os.path.join(OUT, room + '-hot.json'), 'w'), indent=1); print('hot boxes written')
def render_room(room, eye, faces=None, samples=64):
    s = bpy.context.scene; s.cycles.samples = samples
    if SEASON:
        s.cycles.samples = min(samples, int(os.environ.get('PEC_SAMPLES', 24)))   # the seasonal sets: fewer samples, denoised
        if SEASON == 'snow': snowify()
        room = room + '_' + SEASON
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
def coffered(W, D, Hh, ceil_trim, step=1.0, depth=.12, rose_at=None, rose_m=None):
    """a beamed, coffered ceiling with a plaster rose where the light hangs"""
    nx, ny = int(W / step), int(D / step)
    for i in range(1, nx): box((.12, D, depth), (-W / 2 + i * W / nx, 0, Hh - depth / 2), ceil_trim, .02)
    for j in range(1, ny): box((W, .12, depth), (0, -D / 2 + j * D / ny, Hh - depth / 2), ceil_trim, .02)
    if rose_at:
        lathe([(.42, 0), (.4, -.02), (.3, -.04), (.22, -.03), (.12, -.06), (.05, -.08), (.0, -.08)], (rose_at[0], rose_at[1], Hh - .005), rose_m or ceil_trim, segs=48)
def room_shell(W, D, Hh, wall, wains, floor, ceil, trim, dado=1.0, rail=2.35, wains_panels=True, gaps=None, floor_hole=None, ceil_hole=None):
    """walls, wainscot with raised panels, skirting, dado rail, picture rail, cornice; floor and ceiling.
    gaps = {'front'|'back'|'left'|'right': (t0, t1, top)}: an opening in that wall from t0 to t1 (along it), up to height top."""
    gaps = gaps or {}
    def slab(z, m, hole):
        if not hole: box((W, D, .1), (0, 0, z), m, 0); return
        x0, x1, y0, y1 = hole
        for (a0, a1, b0, b1) in ((-W / 2, x0, -D / 2, D / 2), (x1, W / 2, -D / 2, D / 2), (x0, x1, -D / 2, y0), (x0, x1, y1, D / 2)):
            if a1 - a0 > .01 and b1 - b0 > .01: box((a1 - a0, b1 - b0, .1), ((a0 + a1) / 2, (b0 + b1) / 2, z), m, 0)
    slab(-.05, floor, floor_hole); slab(Hh + .05, ceil, ceil_hole)
    for (nm, sx, sy, along) in (('front', 0, D / 2, 'x'), ('back', 0, -D / 2, 'x'), ('right', W / 2, 0, 'y'), ('left', -W / 2, 0, 'y')):
        L = W if along == 'x' else D; inward = Vector((-sx, -sy, 0)).normalized()
        def at(t, off, z): return (t, sy + inward.y * off, z) if along == 'x' else (sx + inward.x * off, t, z)
        def sz(l, th, h): return (l, th, h) if along == 'x' else (th, l, h)
        segs = [(-L / 2, L / 2)]; g = gaps.get(nm)
        if g: segs = [(-L / 2, g[0]), (g[1], L / 2)]
        for (t0, t1) in segs:
            l = t1 - t0; c = (t0 + t1) / 2
            if l <= .01: continue
            box(sz(l, .1, Hh), at(c, -.05, Hh / 2), wall, 0)
            box(sz(l, .03, dado), at(c, .015, dado / 2), wains, .004)
            box(sz(l, .05, .18), at(c, .025, .09), trim, .006)
            box(sz(l, .06, .05), at(c, .03, dado), trim, .01)
            box(sz(l, .035, .035), at(c, .018, rail), trim, .008)
            if wains_panels:
                n = max(1, int(l / .62))
                for k in range(n):
                    t = t0 + (k + .5) * l / n
                    box(sz(l / n - .12, .02, dado - .38), at(t, .035, dado / 2 + .04), wains, .012)
        if g:
            box(sz(g[1] - g[0], .1, Hh - g[2]), at((g[0] + g[1]) / 2, -.05, (Hh + g[2]) / 2), wall, 0)
        box(sz(L, .16, .12), at(0, .06, Hh - .06), trim, .02)
        box(sz(L, .09, .08), at(0, .03, Hh - .16), trim, .015)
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
def horn_brass():
    """smooth lacquered brass for a gramophone horn (the scratched-brass texture smears into green blotches over a big flare)"""
    return bpy.data.materials.get('hornlacquer') or mat('hornlacquer', (.82, .56, .22), metal=1, rough=.32, coat=.4)
def _globe_mat():
    """etched glass lit from inside: brightest low down by the flame, dimmer at the rim and at grazing angles, so it reads as a
    round shade and not a white disc (25 Dec 2026)"""
    m = bpy.data.materials.get('gasglobe')
    if m: return m
    m = bpy.data.materials.new('gasglobe'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (.02, .015, .01, 1); b.inputs['Roughness'].default_value = .6; b.inputs['Specular IOR Level'].default_value = .15   # nearly all its light is its own: the lamp beside it would bleach it
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = -.02; ramp.inputs['From Max'].default_value = .16
    ramp.inputs['To Min'].default_value = 1.0; ramp.inputs['To Max'].default_value = .28; nt.links.new(sep.outputs['Z'], ramp.inputs['Value'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(ramp.outputs['Result'], mul.inputs[0]); nt.links.new(inv.outputs[0], mul.inputs[1])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = .85; nt.links.new(mul.outputs[0], st.inputs[0])
    b.inputs['Emission Color'].default_value = (1, .6, .25, 1); nt.links.new(st.outputs[0], b.inputs['Emission Strength'])
    return m
def gas_sconce(loc, axis_sgn, brass, glass, name=None):
    """a wall gas lamp: a back plate, a swan-neck arm with a tap, a gallery, and an etched tulip shade with the flame inside.
    (The glass argument is kept for the callers; the shade uses its own lit-glass material.)"""
    x, y, z = loc; ax, ay = axis_sgn; px, py = x + ax * .2, y + ay * .2
    parts = [cyl(.05, .012, (x, y, z), brass, rot=(math.pi / 2 if ay else 0, math.pi / 2 if ax else 0, 0)),
             cyl(.03, .03, (x + ax * .015, y + ay * .015, z), brass, rot=(math.pi / 2 if ay else 0, math.pi / 2 if ax else 0, 0))]
    cu = bpy.data.curves.new('arm', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); n = 14; sp.points.add(n)
    for k in range(n + 1):
        t = k / n; d = .2 * t; h = -.045 * math.sin(math.pi * min(1, t * 1.25)) + .06 * t ** 3
        sp.points[k].co = (x + ax * d, y + ay * d, z + h, 1)
    cu.bevel_depth = .009; cu.bevel_resolution = 3; cu.use_fill_caps = True
    arm = bpy.data.objects.new('arm', cu); bpy.context.collection.objects.link(arm); arm.data.materials.append(brass); parts.append(arm)
    parts.append(box((.012 + abs(ay) * .03, .012 + abs(ax) * .03, .008), (x + ax * .1, y + ay * .1, z - .03), brass, .003))      # the tap
    parts.append(lathe([(.012, 0), (.02, .012), (.045, .02), (.047, .03), (.02, .034)], (px, py, z + .06), brass, segs=24))        # the gallery
    g = lathe([(.03, 0), (.062, .03), (.075, .075), (.068, .12), (.058, .15), (.066, .17)], (px, py, z + .085), _globe_mat(), segs=40)
    g.data.materials.clear(); g.data.materials.append(_globe_mat()); g.modifiers.new('s', 'SOLIDIFY').thickness = .003; parts.append(g)
    fl = sph(.012, (px, py, z + .125), mat('gasflame', (1, .8, .4), emit=((1, .72, .3), 9)), (1, 1, 2.2)); parts.append(fl)
    point((px + ax * .06, py + ay * .06, z + .32), 18, (1, .78, .5), .06)
    lamp_at('gas', (px, py, z + .15), 1)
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

# ------------------------------------------------------------------------------------------------ more furniture (library and after)
SPINES = [(.32, .05, .05), (.08, .14, .22), (.25, .16, .06), (.06, .16, .08), (.2, .08, .18), (.12, .09, .07), (.35, .25, .12), (.03, .03, .04), (.4, .3, .2), (.18, .03, .06)]
def books_mesh(x0, x1, y_wall, z, depth, h_min, h_max, seed, axis='x', facing=1, lean=True):
    """a row of books as one mesh (fast to render), each its own height, width and colour, a few leaning; colours in a colour attribute"""
    rnd = random.Random(seed); bm = bmesh.new(); col = bm.loops.layers.color.new('Col'); x = x0
    while x < x1 - .02:
        w = rnd.uniform(.022, .05); h = rnd.uniform(h_min, h_max); d = depth * rnd.uniform(.8, 1)
        if x + w > x1: break
        if rnd.random() < .04: x += w; continue
        c = rnd.choice(SPINES); c = tuple(min(1, v * rnd.uniform(.7, 1.3)) for v in c) + (1,)
        tilt = rnd.uniform(.1, .3) if (lean and rnd.random() < .05) else 0
        pts = [(0, 0), (w, 0), (w + h * math.sin(tilt), h * math.cos(tilt)), (h * math.sin(tilt), h * math.cos(tilt))]
        vs = []
        for (u, v) in pts:
            for dd in (0, d):
                if axis == 'x': vs.append(bm.verts.new((x + u, y_wall - facing * dd, z + v)))
                else: vs.append(bm.verts.new((y_wall - facing * dd, x + u, z + v)))
        quads = [(0, 2, 4, 6), (1, 7, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)]
        for q in quads:
            try:
                f = bm.faces.new([vs[i] for i in q])
                for lp in f.loops: lp[col] = c
            except ValueError: pass
        # gilt bands on the spine: two thin strips in gold
        x += w + rnd.uniform(0, .004) + (h * math.sin(tilt))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('books'); bm.to_mesh(me); o = bpy.data.objects.new('books', me); bpy.context.collection.objects.link(o)
    m = bpy.data.materials.get('bookmat')
    if not m:
        m = bpy.data.materials.new('bookmat'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .55; b.inputs['Sheen Weight'].default_value = .2
    o.data.materials.append(m); return o
def bookcase(x0, x1, wall, axis, z0, z1, shelves_n, case_m, seed, depth=.34):
    """a built-in bookcase along a wall: carcass, shelves, books on every shelf, a cornice. axis 'x' = along a front/back wall at y=wall."""
    sgn = -1 if wall > 0 else 1; L = x1 - x0; c = (x0 + x1) / 2; parts = []
    def P(t, off, z): return (t, wall + sgn * off, z) if axis == 'x' else (wall + sgn * off, t, z)
    def S(l, th, h): return (l, th, h) if axis == 'x' else (th, l, h)
    parts.append(box(S(L, .02, z1 - z0), P(c, .01, (z0 + z1) / 2), case_m, 0))
    for xx in (x0, x1): parts.append(box(S(.05, depth, z1 - z0), P(xx, depth / 2, (z0 + z1) / 2), case_m, .006))
    n_up = max(1, int(L / .9))
    for k in range(1, n_up): parts.append(box(S(.035, depth, z1 - z0), P(x0 + k * L / n_up, depth / 2, (z0 + z1) / 2), case_m, .004))
    sh = (z1 - z0) / shelves_n
    for k in range(shelves_n + 1):
        parts.append(box(S(L, depth, .03), P(c, depth / 2, z0 + k * sh), case_m, .004))
        if k < shelves_n:
            parts.append(books_mesh(x0 + .03, x1 - .03, wall + sgn * .03 if True else 0, z0 + k * sh + .015, depth - .06, sh * .55, sh * .85, seed + k, axis=axis, facing=-sgn))
    parts.append(box(S(L + .1, depth + .06, .1), P(c, depth / 2 + .02, z1 + .05), case_m, .015))
    return parts
def wing_chair(loc, ang, frame_m, uph):
    x, y, z = loc; R = Matrix.Rotation(ang, 3, 'Z'); parts = []
    def P(dx, dy, dz): v = R @ Vector((dx, dy, dz)); return (x + v.x, y + v.y, z + v.z)
    parts.append(box((.78, .7, .36), P(0, 0, .3), uph, .06, rot=(0, 0, ang)))                 # seat base
    parts.append(box((.62, .6, .14), P(0, .04, .53), uph, .06, rot=(0, 0, ang)))              # cushion
    parts.append(box((.78, .18, .9), P(0, -.3, .85), uph, .08, rot=(-.1, 0, ang)))            # tall back
    for sx in (-1, 1):
        parts.append(box((.12, .62, .32), P(sx * .36, .02, .6), uph, .06, rot=(0, 0, ang)))   # arms
        parts.append(box((.16, .3, .5), P(sx * .37, -.22, 1.0), uph, .07, rot=(0, 0, ang)))   # wings
        for sy in (-.28, .28): parts.append(lathe([(.025, 0), (.035, .06), (.03, .12)], P(sx * .33, sy, 0), frame_m))
    return parts
def floor_lamp(loc, brass, shade_col, height=1.55, name=None):
    x, y, z = loc
    parts = [lathe([(.16, 0), (.14, .03), (.03, .07), (.018, .1), (.018, height - .1), (.03, height - .05)], (x, y, z), brass)]
    sm = mat('shade', shade_col, rough=.8, transmission=.3, emit=(tuple(min(1, c * 1.6) for c in shade_col), 3.5))
    parts.append(lathe([(.28, 0), (.27, .02), (.14, .3), (.13, .32)], (x, y, z + height - .25), sm))
    point((x, y, z + height - .12), 35, (1, .75, .45), .08); lamp_at('lamp', (x, y, z + height - .12), 1.2)
    if name: hot(name, *parts)
    return parts
def window(wall, axis, t, w, h, sill, frame_m, curtain_m=None, name=None):
    """a tall sash window; the panes are holdout (see-through in the render) so the site's live sky shows behind them"""
    sgn = -1 if wall > 0 else 1
    def P(a, off, z): return (a, wall + sgn * off, z) if axis == 'x' else (wall + sgn * off, a, z)
    def S(a, th, z): return (a, th, z) if axis == 'x' else (th, a, z)
    hold = bpy.data.materials.new('holdout'); hold.use_nodes = True; nt = hold.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    ho = nt.nodes.new('ShaderNodeHoldout'); nt.links.new(ho.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    parts = [box(S(w, .12, h), P(t, -.01, sill + h / 2), hold, 0)]       # the opening, cut through the paper with a holdout
    for (dw, dh, ox, oz) in ((w + .16, .08, 0, h + .04), (w + .16, .1, 0, -.05), (.08, h, -(w / 2 + .04), h / 2), (.08, h, (w / 2 + .04), h / 2),
                             (w, .05, 0, h / 2), (.04, h, 0, h / 2), (w, .03, 0, h * .25), (w, .03, 0, h * .75)):
        parts.append(box(S(dw, .14, dh), P(t + ox, .03, sill + oz), frame_m, .006))
    parts.append(box(S(w + .3, .22, .05), P(t, .1, sill - .07), frame_m, .01))
    if curtain_m:
        for sx in (-1, 1):
            c = box(S(.35, .1, h + .5), P(t + sx * (w / 2 + .18), .1, sill + h / 2 + .1), curtain_m, .05)
            parts.append(c)
    if name: hot(name, *parts)
    return parts
def bottle(loc, profile, glass_m, liquid_m=None, level=.6, label=None, label_size=(.06, .05), name=None):
    """a bottle or decanter: a glass lathe, liquid inside up to a level, and a paper label on the front (-y side)"""
    parts = [lathe(profile, loc, glass_m)]
    if liquid_m:
        top = max(z for r, z in profile) * level
        inner = [(max(0, r - .004), z) for r, z in profile if z <= top] + [(0, top)]
        parts.append(lathe([(r, z + .002) for r, z in inner], loc, liquid_m))
    if label:
        zmid = max(z for r, z in profile) * .38; rmax = max(r for r, z in profile if z < zmid + .05)
        parts.append(plane_img(label, label_size[0], label_size[1], (loc[0], loc[1] - rmax - .002, loc[2] + zmid), (math.pi / 2, 0, 0)))
    if name: hot(name, *parts)
    return parts
def label_png(text, sub=None, bg=(232, 220, 190), fg=(70, 30, 20), w=240, h=200, skull=False):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 30); F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 20)
    d.rectangle((4, 4, w - 5, h - 5), outline=fg, width=3)
    lines = text.split('\n'); y = min(30, (h - 36 * len(lines) - (24 if sub else 0)) / 2) if not skull else 20      # a low plate (60 high) has its word in the middle
    if skull:
        d.ellipse((w / 2 - 26, y, w / 2 + 26, y + 44), fill=fg); d.rectangle((w / 2 - 14, y + 38, w / 2 + 14, y + 56), fill=fg)
        d.ellipse((w / 2 - 16, y + 12, w / 2 - 4, y + 26), fill=bg); d.ellipse((w / 2 + 4, y + 12, w / 2 + 16, y + 26), fill=bg); y += 66
    for ln in lines: d.text((w / 2 - d.textlength(ln, font=F) / 2, y), ln, font=F, fill=fg); y += 36
    if sub: d.text((w / 2 - d.textlength(sub, font=F2) / 2, y + 4), sub, font=F2, fill=fg)
    p = os.path.join(TEX, 'label-' + ''.join(ch for ch in text if ch.isalnum())[:20] + '.png'); im.save(p); return p

def hung_coat(loc, col, length=1.1, flare=.24, lining=(.3, .02, .05), sleeves=True, sheen=.3, facing=0., frames=70):
    """a coat hung by its collar loop on a peg, cloth-simulated in the room (the same method as tools/props_blender.py coat())"""
    cm = mat('coat%d' % len(bpy.data.materials), col, rough=.85, sheen=sheen); lm = mat('lin%d' % len(bpy.data.materials), lining, rough=.4, sheen=.3)
    x0, y0, z0 = loc; R = Matrix.Rotation(facing, 3, 'Z'); objs = []
    def P(v): w = R @ Vector(v); return (x0 + w.x, y0 + w.y, z0 + w.z)
    bm = bmesh.new(); NA, NZ = 32, 36; rows = []
    for j in range(NZ + 1):
        t = j / NZ; z = -t * length; r = .035 + (flare - .035) * min(1, t * 3.2); row = []
        for i in range(NA + 1):
            a = -math.pi * .92 + 2 * math.pi * .92 * i / NA
            row.append(bm.verts.new(P((r * math.sin(a), -r * math.cos(a) * .7, z))))
        rows.append(row)
    for j in range(NZ):
        for i in range(NA): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new('coat'); bm.to_mesh(me); c = bpy.data.objects.new('coat', me); bpy.context.collection.objects.link(c)
    vg = c.vertex_groups.new(name='pin'); vg.add(list(range(0, NA + 1)), 1., 'REPLACE')
    cl = c.modifiers.new('cloth', 'CLOTH'); cs = cl.settings; cs.vertex_group_mass = 'pin'; cs.quality = 5; cs.mass = .4
    cs.tension_stiffness = 30; cs.compression_stiffness = 30; cs.bending_stiffness = 1.2; cs.air_damping = 4
    cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = .008; cl.point_cache.frame_end = frames
    sol = c.modifiers.new('solid', 'SOLIDIFY'); sol.thickness = .01; sol.material_offset = 1
    c.modifiers.new('sub', 'SUBSURF').levels = 1
    c.data.materials.append(lm); c.data.materials.append(cm)
    for p in c.data.polygons: p.use_smooth = True
    objs.append(c)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=P((0, .02, -.16))); sh = bpy.context.active_object; sh.scale = (.19, .07, .05); sh.rotation_euler = (0, 0, facing)
    sh.modifiers.new('c', 'COLLISION'); sh.hide_render = True
    if sleeves:
        for side in (-1, 1):
            sb = bmesh.new(); rr = []
            for j in range(20):
                t = j / 19; z = -.15 - t * length * .55
                rr.append([sb.verts.new(P((side * (.17 + .02 * t) + .05 * math.cos(2 * math.pi * i / 12), .05 * math.sin(2 * math.pi * i / 12), z))) for i in range(12)])
            for j in range(19):
                for i in range(12): sb.faces.new((rr[j][i], rr[j][(i + 1) % 12], rr[j + 1][(i + 1) % 12], rr[j + 1][i]))
            sm = bpy.data.meshes.new('sl'); sb.to_mesh(sm); so = bpy.data.objects.new('sleeve', sm); bpy.context.collection.objects.link(so)
            g = so.vertex_groups.new(name='pin'); g.add(list(range(12)), 1., 'REPLACE')
            sc = so.modifiers.new('cloth', 'CLOTH'); sc.settings.vertex_group_mass = 'pin'; sc.settings.quality = 4; sc.settings.bending_stiffness = 1; sc.point_cache.frame_end = frames
            so.modifiers.new('solid', 'SOLIDIFY').thickness = .008; so.modifiers.new('sub', 'SUBSURF').levels = 1
            so.data.materials.append(cm)
            for pp in so.data.polygons: pp.use_smooth = True
            objs.append(so)
    return objs
def settle_cloth(frames=70):
    s = bpy.context.scene; s.frame_start, s.frame_end = 1, frames
    for f in range(1, frames + 1): s.frame_set(f)
def tiles_png(name='encaustic', n=8, px=1024):
    """Victorian encaustic floor tiles: a repeating star-and-square pattern in terracotta, black, buff and blue"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (px, px), (178, 92, 56)); d = ImageDraw.Draw(im); t = px / n
    for i in range(n):
        for j in range(n):
            x, y = i * t, j * t; c = (i + j) % 2
            d.rectangle((x, y, x + t, y + t), fill=(178, 92, 56) if c else (214, 196, 160))
            d.polygon([(x + t / 2, y + 4), (x + t - 4, y + t / 2), (x + t / 2, y + t - 4), (x + 4, y + t / 2)], fill=(26, 24, 26) if c else (50, 66, 96))
            d.ellipse((x + t * .38, y + t * .38, x + t * .62, y + t * .62), fill=(214, 196, 160) if c else (178, 92, 56))
            d.rectangle((x, y, x + t, y + t), outline=(120, 110, 100), width=3)
    p = os.path.join(TEX, name + '.png'); im.save(p); return p
def img_floor_mat(path, scale, rough=.3, coat=.5, bump=0., coat_rough=.1):
    """a floor (or any surface) carrying a picture texture, tiled in object space"""
    m = bpy.data.materials.new('imgfloor'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], im.inputs['Vector']); L(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = coat_rough
    if bump:   # the picture's light and dark as height: stones stand proud of their joints (19 Dec, the street)
        bw = nt.nodes.new('ShaderNodeRGBToBW'); L(im.outputs['Color'], bw.inputs[0])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; L(bw.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
        rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = min(1, rough + .1); rr.inputs['To Max'].default_value = max(0, rough - .12)
        L(bw.outputs[0], rr.inputs['Value']); L(rr.outputs[0], b.inputs['Roughness'])   # the worn tops a little smoother than the grit in the joints
    return m
def brick_png(name='brick', px=1024, wash=True, seed=3):
    """limewashed brick in courses, greyscale-ish colour, for cellar walls (tiled in object space)"""
    from PIL import Image, ImageDraw, ImageFilter
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (60, 56, 50)); d = ImageDraw.Draw(im); bh, bw = px // 16, px // 4
    for r in range(16):
        off = 0 if r % 2 == 0 else -bw // 2
        for c in range(-1, 5):
            x = c * bw + off; col = rnd.choice([(150, 92, 70), (138, 84, 64), (160, 104, 78), (128, 80, 62), (170, 118, 90)])
            d.rectangle((x + 3, r * bh + 3, x + bw - 3, r * bh + bh - 3), fill=col)
    if wash:
        # limewash, as it really wears (23 Dec 2026, Marie: the old wash was big cream blotches that read as camouflage): a thin,
        # fairly even film over every brick, thicker in the mortar joints and the hollows, worn thin on the brick faces in a fine
        # mottle, with the red showing through most at the edges of courses. Tiles seamlessly (the noise wraps).
        import numpy as _np
        g = _np.random.default_rng(seed)
        def wrapnoise(cells):
            n = g.random((cells, cells)).astype(_np.float32); big = _np.tile(n, (3, 3))
            up = _np.array(Image.fromarray((big * 255).astype(_np.uint8)).resize((px * 3, px * 3), Image.BICUBIC), _np.float32) / 255
            return up[px:2 * px, px:2 * px]
        cover = .45 * wrapnoise(6) + .35 * wrapnoise(24) + .2 * wrapnoise(90)            # 0..1, broad to fine
        base = _np.array(im, _np.float32)
        mortar = (base.sum(-1) < 200).astype(_np.float32)                                 # the joints
        mortar = _np.array(Image.fromarray((mortar * 255).astype(_np.uint8)).filter(ImageFilter.GaussianBlur(2)), _np.float32) / 255
        a = _np.clip(.38 + .55 * (cover - .5) * 2.2, .12, .9)                              # how much lime covers each spot
        a = _np.maximum(a, .75 * mortar)
        lime = _np.array([214, 208, 192], _np.float32)
        out = base * (1 - a[..., None]) + lime * a[..., None]
        out *= (.93 + .07 * wrapnoise(160))[..., None]                                     # grime in the grain
        im = Image.fromarray(out.clip(0, 255).astype(_np.uint8))
    p = os.path.join(TEX, name + '.png'); im.save(p); return p
def flag_png(name='flags', px=1024, seed=5):
    from PIL import Image, ImageDraw
    rnd = random.Random(seed); im = Image.new('RGB', (px, px), (40, 38, 36)); d = ImageDraw.Draw(im); n = 4; t = px / n
    for i in range(n):
        for j in range(n):
            g = rnd.randint(82, 112); c = (g, g - 3, g - 8)
            d.polygon([(i * t + rnd.randint(3, 9), j * t + rnd.randint(3, 9)), ((i + 1) * t - rnd.randint(3, 9), j * t + rnd.randint(3, 9)),
                       ((i + 1) * t - rnd.randint(3, 9), (j + 1) * t - rnd.randint(3, 9)), (i * t + rnd.randint(3, 9), (j + 1) * t - rnd.randint(3, 9))], fill=c)
    p = os.path.join(TEX, name + '.png'); im.save(p); return p
def hook_rail(x0, x1, wall, axis, z, wood_m, brass_m):
    sgn = -1 if wall > 0 else 1
    def P(t, off, zz): return (t, wall + sgn * off, zz) if axis == 'x' else (wall + sgn * off, t, zz)
    L = x1 - x0; parts = [box((L, .04, .1) if axis == 'x' else (.04, L, .1), P((x0 + x1) / 2, .02, z), wood_m, .01)]
    return parts, P
def silhouette_png(name, seed, sex='f', label=None):
    """a Victorian cut-paper silhouette portrait: a black profile on cream in an oval, with the sitter's name under it"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rnd = random.Random(seed); S = 3; w, h = 300 * S, 400 * S
    im = Image.new('RGB', (w, h), (226, 214, 186)); d = ImageDraw.Draw(im)
    cx, cy = w * .55, h * .4
    def P(x, y): return (cx + x * S, cy + y * S)
    nose = rnd.uniform(.9, 1.2); chin = rnd.uniform(.9, 1.1); ink = (16, 14, 14)
    d.ellipse([*P(-78, -112), *P(30, 10)], fill=ink)                                                     # the skull
    prof = [P(18, -100), P(30, -80), P(34, -58), P(31, -44), P(34 + 14 * nose, -24), P(33, -15), P(37, -7), P(32, 1), P(35, 8),
            P(27, 18), P(30 + 3 * chin, 30), P(22, 40), P(6, 44), P(4, 72), P(26, 100), P(52, 130), P(66, 175), P(-150, 175),
            P(-130, 120), P(-80, 85), P(-50, 55), P(-48, 20), P(-60, -20)]
    d.polygon(prof, fill=ink)
    if sex == 'f':
        d.ellipse([*P(-60, -132), *P(22, -82)], fill=ink); d.ellipse([*P(-108, -96), *P(-54, -44)], fill=ink)           # piled hair and a bun
        for k in range(3): d.ellipse([*P(-66 + k * 4, -36 + k * 16), *P(-50 + k * 4, -16 + k * 16)], fill=ink)           # ringlets at the nape
        d.line([P(2, 60), P(14, 64), P(8, 70), P(20, 74), P(12, 80), P(26, 86)], fill=(226, 214, 186), width=3 * S)    # the lace collar, cut out
    else:
        style = rnd.choice(['top', 'whisk', 'bald']) if seed % 3 else 'top'
        if style == 'top': d.polygon([P(-70, -100), P(24, -100), P(20, -175), P(-64, -175)], fill=ink); d.rectangle([*P(-88, -108), *P(42, -96)], fill=ink)
        if style != 'bald': d.polygon([P(-22, -14), P(8, 20), P(24, 42), P(4, 58), P(-30, 40)], fill=ink)
        d.polygon([P(4, 70), P(24, 78), P(8, 96)], fill=(226, 214, 186))                                              # a white stock at the throat
    im = im.filter(ImageFilter.GaussianBlur(1)).resize((300, 400), Image.LANCZOS); d = ImageDraw.Draw(im)
    m = Image.new('L', (300, 400), 0); ImageDraw.Draw(m).ellipse((20, 20, 280, 340), fill=255)
    bg = Image.new('RGB', (300, 400), (30, 22, 18)); bg.paste(im, (0, 0), m); d = ImageDraw.Draw(bg)
    d.ellipse((20, 20, 280, 340), outline=(176, 136, 64), width=6)
    if label:
        F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 20)
        d.text((150 - d.textlength(label, font=F) / 2, 352), label, font=F, fill=(214, 190, 140))
    p = os.path.join(TEX, 'sil-' + name + '.png'); bg.save(p); return p

def img_wall_mat(path, scale, rough=.8, coat=0.):
    """a picture laid flat on any wall, courses level: u runs along the wall (x + y, since one of them is constant on a wall), v up it"""
    m = bpy.data.materials.new('imgwall'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; L(sp.outputs['X'], ad.inputs[0]); L(sp.outputs['Y'], ad.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); L(ad.outputs[0], cb.inputs['X']); L(sp.outputs['Z'], cb.inputs['Y'])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L(cb.outputs[0], mp.inputs['Vector'])
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path); L(mp.outputs['Vector'], im.inputs['Vector']); L(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    return m

# ------------------------------------------------------------------------------------------------ rough stone (20 Dec)
# Marie, 19 Dec: the street looked flooded, "far too much glare on the cobbles and bricks". These replace the glossy picture
# materials outdoors: no clear coat, roughness that varies stone by stone, a height map so each stone is domed and the joints
# sink, and fine grain in the bump so the light breaks up instead of mirroring.
def setts_png(name='setts', px=1024, seed=9, n=12, palette=None, grout=(38, 34, 28), dome=True, irregular=.18, ratio=(1.15, 1.4)):
    """granite setts in running courses: colour picture + a height picture (white = stone top, black = joint)"""
    import cv2
    rnd = random.Random(seed); nr = np.random.default_rng(seed)
    col = np.zeros((px, px, 3), np.uint8); col[:] = grout
    mask = np.zeros((px, px), np.uint8); idmap = np.zeros((px, px), np.int32)
    pal = palette or [(96, 94, 92), (84, 84, 88), (108, 102, 94), (74, 72, 72), (118, 112, 104), (90, 86, 80), (70, 74, 80)]
    th = px / n; k = 1
    for j in range(n):
        m = max(1, round(px / (th * sum(ratio) / 2))); ws = [rnd.uniform(.85, 1.15) for _ in range(m)]; t = sum(ws); ws = [w * px / t for w in ws]
        x = rnd.uniform(0, px / m)                                    # rows wrap exactly, so the picture tiles with no overlaps
        for w in ws:
            g = th * irregular
            pts = np.array([[x + rnd.uniform(3, 3 + g), j * th + rnd.uniform(3, 3 + g)], [x + w - rnd.uniform(3, 3 + g), j * th + rnd.uniform(3, 3 + g)],
                            [x + w - rnd.uniform(3, 3 + g), (j + 1) * th - rnd.uniform(3, 3 + g)], [x + rnd.uniform(3, 3 + g), (j + 1) * th - rnd.uniform(3, 3 + g)]], np.int32)
            c = rnd.choice(pal); jit = rnd.randint(-10, 10)
            for dx in (-px, 0):
                p2 = pts + [dx, 0]
                cv2.fillPoly(col, [p2], tuple(int(max(0, min(255, v + jit))) for v in c), cv2.LINE_AA)
                cv2.fillPoly(mask, [p2], 255, cv2.LINE_AA); cv2.fillPoly(idmap, [p2], k)
            k += 1; x += w
    # speckle grain in the stone (feldspar and mica), mud and grit in the joints
    grain = nr.normal(0, 14, (px, px)).astype(np.float32)
    grain = cv2.GaussianBlur(grain, (0, 0), .8) + cv2.GaussianBlur(nr.normal(0, 30, (px, px)).astype(np.float32), (0, 0), 6)
    out = col.astype(np.float32) + grain[..., None] * (mask[..., None] / 255.)
    out = out * (1 - .25 * (1 - mask[..., None] / 255.)) + (1 - mask[..., None] / 255.) * nr.normal(0, 8, (px, px, 1))
    # wear: tops a touch lighter and smoother, edges darker (dirt)
    dist = cv2.distanceTransform((mask > 127).astype(np.uint8), cv2.DIST_L2, 5)
    hmax = th * .35; h = np.clip(dist / hmax, 0, 1)
    if dome: h = np.sqrt(h)
    out = out * (.78 + .26 * h[..., None])
    p = os.path.join(TEX, name + '.png'); cv2.imwrite(p, np.clip(out[..., ::-1], 0, 255).astype(np.uint8))
    hp = os.path.join(TEX, name + '-h.png'); hh = h * 220 + cv2.GaussianBlur(nr.normal(0, 10, (px, px)).astype(np.float32), (0, 0), 1.2) * (h > .05)
    cv2.imwrite(hp, np.clip(hh, 0, 255).astype(np.uint8))
    return p, hp

def rock_mat(paths, scale, rough=(.72, .95), bump=.55, grain=.25, wall=False, name='rock'):
    """a rough stone surface from setts_png (or any picture + height picture): no clear coat, roughness high in the joints and
    varied on the stones, a height bump plus a fine noise grain. wall=True lays it level on a wall (as img_wall_mat)."""
    path, hpath = paths
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if wall:
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; L(sp.outputs['X'], ad.inputs[0]); L(sp.outputs['Y'], ad.inputs[1])
        cb = nt.nodes.new('ShaderNodeCombineXYZ'); L(ad.outputs[0], cb.inputs['X']); L(sp.outputs['Z'], cb.inputs['Y']); vec = cb.outputs[0]
    else: vec = tc.outputs['Object']
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale); L(vec, mp.inputs['Vector'])
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path); L(mp.outputs['Vector'], im.inputs['Vector'])
    L(im.outputs['Color'], b.inputs['Base Color'])
    hm = nt.nodes.new('ShaderNodeTexImage'); hm.image = bpy.data.images.load(hpath); hm.image.colorspace_settings.name = 'Non-Color'
    L(mp.outputs['Vector'], hm.inputs['Vector'])
    # roughness: joints (low height) roughest; stones vary with a noise
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40.; L(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough[1]; mr.inputs['To Max'].default_value = rough[0]
    L(hm.outputs['Color'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = .14
    L(mr.outputs['Result'], mx.inputs[2]); L(mx.outputs[0], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.
    b.inputs['Specular IOR Level'].default_value = .35
    # bump: the height picture, then fine grain on top
    gn = nt.nodes.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 260.; gn.inputs['Detail'].default_value = 6.; L(tc.outputs['Object'], gn.inputs['Vector'])
    b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = bump; b1.inputs['Distance'].default_value = .02; L(hm.outputs['Color'], b1.inputs['Height'])
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = grain; b2.inputs['Distance'].default_value = .004
    L(gn.outputs['Fac'], b2.inputs['Height']); L(b1.outputs['Normal'], b2.inputs['Normal']); L(b2.outputs['Normal'], b.inputs['Normal'])
    return m

def brick_h_png(name='rbrick', px=1024, seed=21):
    """red brick in Flemish-ish courses with recessed mortar, for the outdoor facades: colour + height"""
    pal = [(150, 76, 56), (138, 70, 52), (162, 88, 64), (124, 64, 50), (170, 98, 72), (110, 58, 46), (146, 84, 66)]
    return setts_png(name, px, seed, n=16, palette=pal, grout=(150, 140, 124), dome=False, irregular=.04, ratio=(2.0, 2.15))
