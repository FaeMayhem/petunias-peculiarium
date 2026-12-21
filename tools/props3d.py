"""Furniture and objects built in 3D, rendered as the site's sprites (17 Dec 2026).

Marie: "Furniture and all environmental assets as well please" -- every drawn, flat sprite that sits in a room
(the guest-room furniture, the study's chair and table, the shelf objects, the room props) is modelled in Blender
and rendered at the same canvas size, filling the same box on the canvas as the drawing it replaces, so the site's
layout and taps don't move.

  python3 tools/props_guest.py [name ...] [--quick]      (one script per family, using the helpers here)

Each sprite: build(...) makes the objects (metres, floor at z=0, front facing -y), then shoot() fits an orthographic
camera with a small downward tilt so the object fills the old sprite's alpha box, lights it (warm key, cool fill, rim),
renders with a transparent background and a shadow catcher under floor pieces, and writes the PNG in place.
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import room3d as R
from room3d import mat, box, cyl, sph, lathe, text, imgmat, teximg

QUICK = '--quick' in sys.argv
TX = {}

def reset():
    s = R.reset(); s.render.film_transparent = True; s.cycles.film_transparent_glass = True; s.cycles.film_transparent_roughness = .1
    s.cycles.samples = 12 if QUICK else 48
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.32, .28, .25, 1); w.inputs[1].default_value = .35
    if not TX or not os.path.exists(TX.get('wood', '')): TX.update(R.gen_textures())
    return s

BOXES = json.load(open(os.path.join(HERE, 'room3d-art', 'sprite-boxes.json')))
def target_box(path):
    """the drawing's canvas and alpha box, as recorded before it was replaced (sprite-boxes.json)"""
    rel = os.path.relpath(path, ROOT)
    if rel in BOXES: (W, H), bb = BOXES[rel]; return (W, H), tuple(bb)
    im = Image.open(path); W, H = im.size
    a = im.getchannel('A') if im.mode in ('RGBA', 'LA') else None
    bb = a.point(lambda v: 255 if v > 24 else 0).getbbox() if a else None
    return (W, H), (bb or (0, 0, W, H))

def _verts(objs):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT', 'CURVES'): continue
        if o.hide_render or getattr(o, 'is_shadow_catcher', False): continue
        if o.type == 'CURVES':
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; pts += bb; continue
        oe = o.evaluated_get(dg)
        try: me = oe.to_mesh()
        except Exception: continue
        mw = o.matrix_world; pts += [mw @ v.co for v in me.vertices]; oe.to_mesh_clear()
    return pts

def lights(center, size, warm=(1., .8, .58), key=1., spot=None):
    """warm key from the upper left front, cool fill from the right, a rim from behind"""
    for k, (d, e, col, sz) in enumerate((((-1.1, -1.5, 1.3), 130 * key, warm, 1.4), ((1.6, -1.0, .9), 34, (.62, .68, .85), 2.),
                            ((.4, 1.6, 1.2), 60, (1., .86, .7), 1.))):
        ld = bpy.data.lights.new('l', 'AREA'); ld.energy = e * size * size; ld.size = sz * size; ld.color = col
        if k: ld.use_shadow = False      # only the key light throws shadows
        l = bpy.data.objects.new('l', ld); bpy.context.collection.objects.link(l)
        l.location = Vector(center) + Vector(d) * size * 1.8
        l.rotation_euler = (Vector(center) - l.location).to_track_quat('-Z', 'Y').to_euler()

def floor_shadow(z=0., size=20.):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z), rotation=(0, 0, 0))
    p = bpy.context.active_object; p.is_shadow_catcher = True; p.name = 'catcher'; return p
def wall_shadow(y, size=20.):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, y, 0), rotation=(math.pi / 2, 0, 0))
    p = bpy.context.active_object; p.is_shadow_catcher = True; p.name = 'catcher'; return p

def shoot(s, out, elev=10., yaw=0., anchor='bottom', pad=0, key=1., target=None, samples=None, keep_aspect=True, drop=None, fit=None):
    """fit an orthographic camera so the objects fill the old sprite's alpha box, light, render, write"""
    if os.environ.get('PEC_GLB'): return export_glb(out)      # the real-3D rooms (21 Dec 2026): the model itself, not its picture
    path = os.path.join(ROOT, out)
    (W, H), (x0, y0, x1, y1) = target if target else target_box(path)
    x0 += pad; y0 += pad; x1 -= pad; y1 -= pad
    objs = [o for o in bpy.context.scene.objects]
    rot = Euler((math.radians(90 - elev), 0, math.radians(yaw)), 'XYZ')
    Rm = rot.to_matrix(); Rt = Rm.transposed()
    pts = [Rt @ p for p in (fit if fit is not None else _verts(objs))]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    w = max(xs) - min(xs); h = max(ys) - min(ys)
    bw, bh = x1 - x0, y1 - y0
    u = max(w / bw, h / bh)                        # metres per pixel
    cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
    tx = (x0 + x1) / 2
    if anchor == 'bottom': ty = y1 - h / u / 2
    elif anchor == 'top': ty = y0 + h / u / 2
    else: ty = (y0 + y1) / 2
    ccx = cx - (tx - W / 2) * u; ccy = cy + (ty - H / 2) * u
    camz = max(zs) + 20
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = u * max(W, H); cd.clip_end = 200
    c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); s.camera = c
    c.rotation_euler = rot; c.location = Rm @ Vector((ccx, ccy, camz))
    s.render.resolution_x, s.render.resolution_y = W, H
    ctr = Rm @ Vector((cx, cy, (max(zs) + min(zs)) / 2)); size = max(w, h)
    lights(ctr, size, key=key)
    if samples: s.cycles.samples = samples
    s.render.filepath = path; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    bpy.ops.render.render(write_still=True)
    if drop: drop_shadow(path, *drop)
    print('wrote', out, flush=True)

def export_glb(out):
    """write the scene's objects (no lights, camera or shadow catcher) as assets/3d/<name>.glb, metres, floor at z=0"""
    name = os.path.splitext(os.path.basename(out))[0]; path = os.path.join(ROOT, 'assets/3d', name + '.glb')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects: o.select_set(False)
    keep = [o for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and not getattr(o, 'is_shadow_catcher', False)]
    # Blender's textures here are laid on by each object's own box coordinates; a 3D model needs real UVs, or the wood smears into stripes
    for o in [x for x in keep if x.type in ('CURVE', 'FONT')]:
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    keep = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render and not getattr(o, 'is_shadow_catcher', False)]
    for o in keep:
        if o.data.uv_layers: continue
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=.35, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    # Blender tints each detail picture by the material's colour (colour x detail, in a node chain the 3D format can't carry): bake that
    # product into one picture per material, so the wood comes out brown, not grey
    done = set()
    for o in keep:
        for ms in o.material_slots:
            m = ms.material
            if not m or m.name in done or not m.use_nodes: continue
            done.add(m.name); nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
            if not b or not b.inputs['Base Color'].is_linked: continue
            mx = b.inputs['Base Color'].links[0].from_node
            if mx.bl_idname != 'ShaderNodeMix' or mx.blend_type != 'MULTIPLY': continue
            imn = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage' and n.image), None)
            cr = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeMapRange'), None)
            if not imn or not cr: continue
            col = np.array(mx.inputs['A'].default_value[:3]); lo, hi = cr.inputs['To Min'].default_value, cr.inputs['To Max'].default_value
            src = imn.image; w_, h_ = src.size; px = np.array(src.pixels[:]).reshape(h_, w_, -1)[:, :, 0]
            k = max(1, max(w_, h_) // 512); px = px[::k, ::k]
            lin = np.clip(col[None, None, :] * (lo + (hi - lo) * px[:, :, None]), 0, 1)
            srgb = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - .055)
            fp = os.path.join('/tmp', 'bake-' + ''.join(ch for ch in m.name if ch.isalnum()) + '.png')
            Image.fromarray((np.flipud(srgb) * 255).astype(np.uint8)).save(fp)
            ni = nt.nodes.new('ShaderNodeTexImage'); ni.image = bpy.data.images.load(fp)
            nt.links.new(ni.outputs['Color'], b.inputs['Base Color'])
    for o in keep: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_apply=True, export_yup=True,
                              export_image_format='AUTO')
    print('wrote', os.path.relpath(path, ROOT), os.path.getsize(path) // 1024, 'KB', flush=True)

def drop_shadow(path, dx=6, dy=8, blur=9, k=.45):
    """a soft shadow cast on the wall behind a hung piece (2D, under the render)"""
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED); a = im[:, :, 3]
    sh = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (a.shape[1], a.shape[0]))
    sh = cv2.GaussianBlur(sh, (0, 0), blur).astype(np.float32) * k
    fa = a.astype(np.float32) / 255; out_a = fa + (sh / 255) * (1 - fa)
    rgb = im[:, :, :3].astype(np.float32) * fa[..., None] / np.maximum(out_a[..., None], 1e-4)
    im[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8); im[:, :, 3] = np.clip(out_a * 255, 0, 255).astype(np.uint8)
    cv2.imwrite(path, im)

def run(table):
    names = [a for a in sys.argv[1:] if not a.startswith('--')]
    for k, fn in table.items():
        if names and k not in names: continue
        fn()

# ------------------------------------------------------------------------------------------------ shared materials
def woodm(col=(.11, .052, .025), name='wood', rough=.42, coat=.35, vertical=False, scale=2.):
    return mat(name, col, rough=rough, tex=TX['woodv' if vertical else 'wood'], scale=scale, amt=.4, coat=coat, bump=.08)
def brass(col=(.78, .52, .22), rough=.28): return mat('brass', col, rough=rough, metal=1., tex=TX['scratch'], scale=3, amt=.12, bump=.02)
def ironm(col=(.035, .033, .032), rough=.45): return mat('iron', col, rough=rough, metal=.7, tex=TX['stone'], scale=4, amt=.25, bump=.05)
def glass(col=(.9, .95, .92), rough=.03, tint=1.):
    m = bpy.data.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(col) + (1,); b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = 1.; b.inputs['IOR'].default_value = 1.45
    return m
def flame():
    return mat('flame', (1, .7, .3), emit=((1., .62, .22), 18.), rough=1.)
def glow(col=(1, .55, .2), k=8.): return mat('glow', col, emit=(col, k), rough=1.)
def cloth(col, name='cloth', sheen=.6, tex='nap', scale=3.): return mat(name, col, rough=.85, sheen=sheen, tex=TX[tex], scale=scale, amt=.25, bump=.1)
def paint(col, name='paint', rough=.5, coat=0.): return mat(name, col, rough=rough, coat=coat)
def imgmatc(name, arr_bgr, rough=.7, emit=0.):
    return imgmat(name, teximg(name, arr_bgr), rough=rough, emit=emit)

def uvbox(o):
    """cube-project UVs so an image material wraps a box"""
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.)
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)

def plane(w, h, loc, rot, m, name='plane'):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); o.name = name; return o

def smooth_mod(o, lvl=2):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = lvl; m.render_levels = lvl
    for p in o.data.polygons: p.use_smooth = True
    return o

def knob(loc, m, r=.018, axis='y'):
    """a turned drawer knob sticking out toward -y"""
    o = lathe([(0.004, 0), (r * .55, .002), (r * .45, r * .5), (r, r * .9), (r * .95, r * 1.4), (r * .4, r * 1.7), (0.001, r * 1.75)], loc, m, segs=24,
              rot=(math.pi / 2, 0, 0))
    return o

def bail_pull(loc, m, w=.09):
    """a brass bail drawer pull: back plate and a hanging loop"""
    box((w, .004, .028), loc, m, bevel=.002)
    bpy.ops.mesh.primitive_torus_add(major_radius=w * .36, minor_radius=.0045, location=(loc[0], loc[1] - .012, loc[2] - .004),
                                     rotation=(math.radians(70), 0, 0))
    t = bpy.context.active_object; t.scale = (1, .55, 1); t.data.materials.append(m); bpy.ops.object.shade_smooth()

def turned_leg(x, y, z0, z1, m, r=.03):
    h = z1 - z0
    p = [(r * .7, 0), (r * .8, .05 * h), (r * .55, .12 * h), (r * .9, .2 * h), (r * .6, .3 * h), (r * .7, .6 * h), (r * 1.0, .78 * h),
         (r * .7, .85 * h), (r * 1.1, .9 * h), (r * 1.1, h)]
    return lathe(p, (x, y, z0), m, segs=24)

def bone_mat(name='bone', col=(.78, .71, .56)):
    """old bone: ivory, darker and browner in the hollows (ambient occlusion), a little pitted"""
    m = mat(name, col, rough=.55, tex=TX['plaster'], scale=7, amt=.25, bump=.25); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .02
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if src: nt.links.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = tuple(col) + (1,)
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.25, .16, .09, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(ao.outputs['AO'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], mx.inputs['B']); mx.inputs['Factor'].default_value = 1
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

def _blob(r, loc_, sc):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc_, segments=32, ring_count=16); o = bpy.context.active_object; o.scale = sc
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def _fuse(parts, voxel=.003, smooth=8):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = parts[0]
    rm = o.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier='rm')
    sm = o.modifiers.new('sm', 'SMOOTH'); sm.iterations = smooth; sm.factor = .7; bpy.ops.object.modifier_apply(modifier='sm')
    return o

def _cut(o, cutters):
    for c in cutters:
        bo = o.modifiers.new('b', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = c; bo.solver = 'EXACT'
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)

def meta(elems, res=.003, thresh=.6, name='meta'):
    """a smooth body from metaball ellipsoids; elems are (centre, (sx, sy, sz) radii, negative?); returned as a mesh"""
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = thresh
    for (c, r, neg) in elems:
        e = mb.elements.new(); e.type = 'ELLIPSOID'; e.co = c; e.radius = 1.; e.size_x, e.size_y, e.size_z = r; e.use_negative = neg; e.stiffness = 2.
    o = bpy.data.objects.new(name, mb); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object
    for p in o.data.polygons: p.use_smooth = True
    return o

def skull_sdf(P, jaw=True):
    import sdf3d as D
    cr = D.ell(P, (0, .028, .045), (.07, .095, .075))                       # cranium
    d = D.U(cr, D.ell(P, (0, -.04, .02), (.06, .05, .05)), .02)             # brow and upper face
    d = D.U(d, D.ell(P, (0, -.058, -.015), (.056, .042, .042)), .015)           # mid face
    d = D.U(d, D.ell(P, (0, -.06, -.05), (.036, .03, .024)), .012)          # maxilla
    for sx in (-1, 1):
        d = D.U(d, D.ell(P, (sx * .056, -.05, -.014), (.022, .03, .016)), .01)        # cheekbones
        d = D.U(d, D.cap(P, (sx * .058, -.04, -.014), (sx * .062, .02, -.016), .008), .008)   # arches
        d = D.U(d, D.ell(P, (sx * .055, .03, -.04), (.01, .012, .016)), .01)           # mastoids
    d = D.U(d, D.ell(P, (0, .06, -.02), (.055, .045, .035)), .02)           # base
    for sx in (-1, 1):
        d = D.S(d, D.ell(P, (sx * .033, -.1, .0), (.022, .034, .02)), .004)        # orbits
        d = D.S(d, D.ell(P, (sx * .067, -.03, -.018), (.012, .02, .014)), .006)        # temporal hollows
    d = D.S(d, D.ell(P, (0, -.1, -.028), (.01, .03, .015)), .003)          # nasal aperture
    d = D.S(d, D.box(P, (0, 0, -.1), (.2, .2, .035)), .004)                 # flat underside behind the teeth
    if jaw:
        j = None
        for k in range(15):
            a = -np.pi / 2 + np.pi * k / 14
            c = (np.sin(a) * .044, -.066 + (1 - np.cos(a)) * .058, -.09 + .006 * abs(np.sin(a)))
            e = D.ell(P, c, (.011, .012, .014)); j = e if j is None else D.U(j, e, .01)
        j = D.U(j, D.ell(P, (0, -.075, -.097), (.018, .011, .012)), .01)     # chin
        for sx in (-1, 1): j = D.U(j, D.cap(P, (sx * .047, -.005, -.088), (sx * .05, .005, -.045), .008), .01)   # rami
        d = np.minimum(d, j)
    return d

def skull(loc, s=1., m=None, rot=(0, 0, 0), name='skull', jaw=True, step=.0022):
    """a human skull at life size (about 0.19 m long), facing -y, origin at the centre of the cranium, sculpted as a signed
    distance field (sdf3d.py): cranium, brow, cheekbones, arches and jaw, with the orbits, nose and temples carved out"""
    import sdf3d as D
    before = set(bpy.context.scene.objects)
    m = m or bone_mat()
    v, f = D.mesh(lambda P: skull_sdf(P, jaw), (-.09, -.12, -.12), (.09, .14, .13), step)
    sk = D.to_blender(v, f, 'skull'); sk.data.materials.append(m)
    dark = mat('socket', (.05, .035, .025), rough=.9)
    for sx in (-1, 1): sph(.019, (sx * .033, -.072, .0), dark, scale=(1, .6, .95))
    sph(.008, (0, -.082, -.028), dark, scale=(.8, .6, 1.4))
    tooth = mat('tooth', (.84, .78, .62), rough=.35)
    for i in range(10):
        a = (i - 4.5) * .17; sph(.0055, (math.sin(a) * .032, -.08 + (1 - math.cos(a)) * .05, -.068), tooth, scale=(.85, .7, 1.5))
        if jaw: sph(.005, (math.sin(a) * .031, -.078 + (1 - math.cos(a)) * .05, -.078), tooth, scale=(.85, .7, 1.4))
    return gather(before, loc, s, rot, name)

def gather(before, loc=(0, 0, 0), s=1., rot=(0, 0, 0), name='grp'):
    """parent everything made since `before` to one empty, then place, scale and turn it"""
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in bpy.context.scene.objects:
        if o not in before and o is not e and o.parent is None: o.parent = e
    e.location = loc; e.scale = (s, s, s) if not isinstance(s, (tuple, list)) else s; e.rotation_euler = rot
    bpy.context.view_layer.update(); return e

# ------------------------------------------------------------------------------------------------ plants
def leaf_mesh(kind='ivy', name='leaf'):
    """one flat leaf, slightly cupped, its base at the origin pointing +z; kind ivy (five-lobed) or blade (long, aloe-like)"""
    bm = bmesh.new()
    if kind == 'ivy':
        pts = [(0, 0), (.35, .15), (.55, .45), (.3, .5), (.42, .8), (.12, .78), (0, 1.0)]
        pts = pts + [(-x, y) for (x, y) in reversed(pts[1:-1])]
    else:
        pts = [(0, 0), (.09, .1), (.08, .5), (.03, .9), (0, 1.0), (-.03, .9), (-.08, .5), (-.09, .1)]
    c = bm.verts.new((0, 0, .4)); ring = [bm.verts.new((x, -.12 * x * x * 4, y)) for (x, y) in pts]
    for i in range(len(ring)): bm.faces.new((c, ring[i], ring[(i + 1) % len(ring)]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); return me

def vine(start, steps, seed, m_leaf, m_stem, leaf_size=.04, gravity=.6, drift=(0, 0), kind='ivy', step=.03, spread=.5):
    """a random-walk vine from `start`, drooping by `gravity`, with leaves along it; returns the stem object"""
    rng = random.Random(seed); p = Vector(start); d = Vector((rng.uniform(-1, 1) * spread + drift[0], -.3 + drift[1], .2)).normalized(); pts = [p.copy()]
    me = leaf_mesh(kind)
    for i in range(steps):
        d = (d + Vector((rng.uniform(-.5, .5), rng.uniform(-.3, .3), -gravity * .4))).normalized()
        p = p + d * step; pts.append(p.copy())
        if i % 2 == 0:
            o = bpy.data.objects.new('leaf', me); bpy.context.collection.objects.link(o); o.data.materials.append(m_leaf) if not o.data.materials else None
            sz = leaf_size * rng.uniform(.7, 1.25); o.scale = (sz, sz, sz); o.location = p
            o.rotation_euler = (rng.uniform(-.6, .9), rng.uniform(-.6, .6), rng.uniform(-math.pi, math.pi))
    cu = bpy.data.curves.new('stem', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts): sp.points[i].co = (q.x, q.y, q.z, 1)
    cu.bevel_depth = .0025; ob = bpy.data.objects.new('stem', cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(m_stem)
    return ob

def leafmat(col=(.08, .2, .06), name='leafm'):
    m = mat(name, col, rough=.45, coat=.2, tex=TX['nap'], scale=8, amt=.25)
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .15
    return m

def lamp_glow(loc, energy=1.5, col=(1, .7, .4), r=.01):
    ld = bpy.data.lights.new('pl', 'POINT'); ld.energy = energy; ld.color = col; ld.shadow_soft_size = r
    l = bpy.data.objects.new('pl', ld); bpy.context.collection.objects.link(l); l.location = loc; return l

def guided_vine(path, n, seed, m_leaf, m_stem, leaf_size=.05, jitter=.04):
    """a vine that follows a polyline (up a window frame, along a rail), wandering a little, leafy all the way"""
    rng = random.Random(seed); me = leaf_mesh('ivy'); pts = []
    segs = [(a, b) for a, b in zip(path, path[1:])]; L = sum((b - a).length for a, b in segs)
    for i in range(n + 1):
        d = L * i / n
        for a, b in segs:
            l = (b - a).length
            if d <= l: p = a + (b - a) * (d / l); break
            d -= l
        p = p + Vector((math.sin(i * .3 + seed) * jitter, rng.uniform(-.01, .01), math.cos(i * .23 + seed) * jitter))
        pts.append(p)
        if rng.random() < .55:
            o = bpy.data.objects.new('leaf', me); bpy.context.collection.objects.link(o)
            if not o.data.materials: o.data.materials.append(m_leaf)
            sz = leaf_size * rng.uniform(.6, 1.3); o.scale = (sz, sz, sz); o.location = p + Vector((rng.uniform(-.02, .02), -.01, rng.uniform(-.02, .02)))
            o.rotation_euler = (rng.uniform(-.4, .6), rng.uniform(-.5, .5), rng.uniform(-math.pi, math.pi) * .3)
    cu = bpy.data.curves.new('stem', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts): sp.points[i].co = (q.x, q.y, q.z, 1)
    cu.bevel_depth = .003; ob = bpy.data.objects.new('stem', cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(m_stem)
    return ob
