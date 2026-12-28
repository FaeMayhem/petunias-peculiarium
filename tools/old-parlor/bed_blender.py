"""Petunia's bed, built in Blender from script.
Run:  python3 -I bed.py OUTDIR
Writes OUTDIR/bed.glb (for three.js) and OUTDIR/bed-front.png, bed-side.png (toon + ink renders)."""
import bpy, bmesh, math, sys, os, time

OUT = sys.argv[-1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

# ---------- palette (name -> rgb 0..1) ----------
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c)
HEX = {'wood': '#3a1f17', 'woodlight': '#5a3222', 'quilt': '#5e2147', 'quiltdark': '#3a1230',
       'linen': '#e6dcc8', 'brass': '#c0913c', 'bone': '#e2d8bc'}
PAL = {k: lin(v) for k, v in HEX.items()}
MATS = {}
def mat(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*PAL[name], 1)
    b.inputs['Roughness'].default_value = 0.7
    if name == 'brass': b.inputs['Metallic'].default_value = 0.8
    MATS[name] = m
    return m

def finish(o, m, bevel=0.0, sub=0):
    o.data.materials.append(mat(m))
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 2
    if sub:
        md = o.modifiers.new('sub', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    for p in o.data.polygons: p.use_smooth = bool(sub)
    return o

def box(name, size, loc, m, bevel=0.006, sub=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel, sub)

def lathe(name, prof, loc, m, seg=20):
    """prof: list of (radius, z) bottom to top"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((r*math.cos(a), r*math.sin(a), z))
                for a in [2*math.pi*i/seg for i in range(seg)]]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i+1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(mat(m))
    for p in o.data.polygons: p.use_smooth = True
    return o

def ball(name, r, loc, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=12)
    o = bpy.context.object; o.name = name
    o.data.materials.append(mat(m))
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---------- dimensions (metres). Bed runs along Y; head at +Y ----------
W, L = 1.40, 2.00          # inside width / length
HX, HY = W/2, L/2
MT = 0.62                   # mattress top

# posts: turned profile
def post_prof(h):
    return [(0.055,0),(0.055,0.06),(0.045,0.09),(0.04,0.30),(0.05,0.34),(0.038,0.38),
            (0.034,h*0.55),(0.046,h*0.58),(0.05,h*0.62),(0.046,h*0.66),(0.034,h*0.69),
            (0.034,h-0.08),(0.048,h-0.05),(0.048,h-0.02),(0.03,h)]
HEAD_H, FOOT_H = 1.62, 1.02
for sx in (-1, 1):
    x = sx*(HX+0.03)
    lathe(f'post_head_{sx}', post_prof(HEAD_H), (x, HY+0.02, 0), 'wood')
    ball(f'finial_head_{sx}', 0.055, (x, HY+0.02, HEAD_H+0.045), 'brass')
    lathe(f'post_foot_{sx}', post_prof(FOOT_H), (x, -HY-0.02, 0), 'wood')
    ball(f'finial_foot_{sx}', 0.05, (x, -HY-0.02, FOOT_H+0.04), 'brass')

# headboard: frame + two raised panels + arched crest
box('head_lower', (W, 0.05, 0.16), (0, HY+0.02, 0.42), 'wood')
box('head_frame', (W, 0.05, 0.90), (0, HY+0.02, 0.95), 'wood')
for px in (-0.33, 0.33):
    box(f'head_panel_{px}', (0.52, 0.02, 0.66), (px, HY-0.015, 0.97), 'woodlight', bevel=0.012)
box('head_rail', (W+0.02, 0.07, 0.06), (0, HY+0.02, 1.42), 'wood')
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.62, depth=0.05, location=(0, HY+0.02, 1.42),
                                    rotation=(math.pi/2, 0, 0))
crest = bpy.context.object; crest.name = 'head_crest'
crest.scale = (1.0, 0.42, 1.0); bpy.ops.object.transform_apply(scale=True)
# keep only the part above the rail
bm = bmesh.new(); bm.from_mesh(crest.data)
cut = [v for v in bm.verts if v.co.y < 0.37]  # local Y is world Z after rotation? handle by world z below
bm.free()
bpy.ops.object.transform_apply(rotation=True)
bm = bmesh.new(); bm.from_mesh(crest.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0.0),
                       plane_no=(0,0,1), clear_inner=True)
bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
bm.to_mesh(crest.data); bm.free()
finish(crest, 'wood', bevel=0.008)
# small carved moth on the crest (body + wings)
pass
for sx in ():
    w = box(f'moth_wing_{sx}', (0.09, 0.012, 0.06), (sx*0.055, HY-0.01, 1.545), 'bone', bevel=0.02)
    w.rotation_euler = (0, sx*0.35, 0)

# footboard
box('foot_lower', (W, 0.05, 0.16), (0, -HY-0.02, 0.42), 'wood')
box('foot_panel', (W, 0.04, 0.42), (0, -HY-0.02, 0.73), 'woodlight', bevel=0.012)
box('foot_rail', (W+0.02, 0.07, 0.06), (0, -HY-0.02, 0.96), 'wood')
# side rails
for sx in (-1, 1):
    box(f'side_rail_{sx}', (0.05, L, 0.18), (sx*(HX+0.0), 0, 0.40), 'wood')

# mattress, quilt, sheet, pillows, bolster
box('mattress', (W-0.04, L-0.04, 0.22), (0, 0, MT-0.11), 'linen', bevel=0.04)
q = box('quilt', (W+0.06, L-0.42, 0.06), (0, -0.19, MT+0.005), 'quilt', bevel=0.03)
for sx in (-1, 1):   # quilt hanging over the sides
    box(f'quilt_drop_{sx}', (0.03, L-0.42, 0.30), (sx*(HX+0.035), -0.19, MT-0.12), 'quilt', bevel=0.01)
box('quilt_drop_foot', (W+0.06, 0.03, 0.24), (0, -HY+0.03, MT-0.09), 'quilt', bevel=0.01)
# quilt stitching ridges
for i in range(0):
    box(f'stitch_{i}', (W+0.065, 0.012, 0.064), (0, -0.19-(L-0.42)/2 + i*(L-0.42)/6, MT+0.006), 'quiltdark', bevel=0.004)
box('sheet_fold', (W+0.04, 0.16, 0.05), (0, 0.66, MT+0.01), 'linen', bevel=0.02)
for px in (-0.33, 0.33):
    p = box(f'pillow_{px}', (0.58, 0.34, 0.16), (px, HY-0.22, MT+0.09), 'linen', bevel=0, sub=2)
    p.rotation_euler = (-0.35, 0, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.09, depth=W-0.08, location=(0, HY-0.47, MT+0.07),
                                    rotation=(0, math.pi/2, 0))
finish(bpy.context.object, 'quiltdark', bevel=0.02); bpy.context.object.name = 'bolster'
for p in bpy.context.object.data.polygons: p.use_smooth = True

# join everything per material for a light GLB, parent under one empty
bpy.ops.object.select_all(action='DESELECT')
for o in list(S.objects):
    if o.type == 'MESH':
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
groups = {}
for o in S.objects:
    if o.type == 'MESH': groups.setdefault(o.data.materials[0].name, []).append(o)
for name, objs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    objs[0].name = 'bed_' + name

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'bed.glb'), export_format='GLB',
                          export_apply=True, export_yup=True)

# ---------- toon + ink look for the renders ----------
for name, m in MATS.items():
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    t = nt.nodes.new('ShaderNodeBsdfToon')
    t.inputs['Color'].default_value = (*PAL[name], 1)
    t.inputs['Size'].default_value = 0.55; t.inputs['Smooth'].default_value = 0.04
    g = nt.nodes.new('ShaderNodeBsdfToon'); g.component = 'GLOSSY'
    g.inputs['Size'].default_value = 0.2; g.inputs['Smooth'].default_value = 0.05
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.35 if name == 'brass' else 0.06
    nt.links.new(t.outputs[0], mix.inputs[1]); nt.links.new(g.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])

# floor shadow catcher
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
fl = bpy.context.object; fl.is_shadow_catcher = True

# lights: warm key from the lamp side, cool fill from the window side
bpy.ops.object.light_add(type='AREA', location=(-2.2, -1.2, 2.6))
k = bpy.context.object; k.data.energy = 260; k.data.size = 1.2; k.data.color = (1.0, 0.85, 0.65)
k.rotation_euler = (math.radians(50), 0, math.radians(-60))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.42, 0.45, 0.6, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.3

S.view_settings.view_transform = 'Standard'
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 48
S.cycles.use_denoising = False
S.render.film_transparent = True
S.render.resolution_x = 824; S.render.resolution_y = 824
S.render.use_freestyle = True
S.render.line_thickness_mode = 'ABSOLUTE'; S.render.line_thickness = 2.0
vl = S.view_layers[0]; vl.use_freestyle = True
fs = vl.freestyle_settings
ls = fs.linesets[0] if fs.linesets else fs.linesets.new('ink')
ls.linestyle = bpy.data.linestyles.new('ink'); ls.linestyle.color = (0.012, 0.004, 0.008)
ls.select_crease = True; ls.select_border = False; ls.select_silhouette = True
fs.crease_angle = math.radians(140)

bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam
cam.data.lens = 30

def shoot(fname, loc, look):
    cam.location = loc
    d = [look[i]-loc[i] for i in range(3)]
    cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi/2)
    S.render.filepath = os.path.join(OUT, fname)
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    print('rendered', fname, round(time.time()-t0, 1), 's')

# standing eye height ~1.55 m, as from the middle of a room
shoot('bed-front.png', (1.25, -3.6, 1.55), (0, 0.1, 0.75))
shoot('bed-side.png', (3.6, -0.6, 1.55), (0, 0.2, 0.75))
