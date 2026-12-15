# Look test, 15 Dec: the same moment in a real 3D set (Blender, Cycles on the CPU).
# The ghosts stay Marie's flat stickers, standing in the set like cut-outs on a stage.
# usage: python3 look_3d.py toy|real out.png
import bpy, sys, math, os
mode, out = sys.argv[-2], sys.argv[-1]
G = '/home/claude/g/'; L = '/home/claude/vid/looks/'
REAL = mode == 'real'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96 if REAL else 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX' if REAL else 'Standard'
sc.cycles.max_bounces = 6 if REAL else 2

def mat(name, color=(1, 1, 1), rough=.6, img=None, emit=0, emit_col=None, alpha_img=False, metal=0, scale=(1, 1), sheen=0, transmission=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if transmission: b.inputs['Transmission Weight'].default_value = transmission
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img)
        if scale != (1, 1):
            tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale[0], scale[1], 1)
            nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha_img:
            nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
            if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    if emit:
        if emit_col: b.inputs['Emission Color'].default_value = (*emit_col, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

def plane(name, size, loc, rot, m, sx=1, sy=1):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, 1); o.data.materials.append(m); return o
def box(name, dims, loc, m, bevel=0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (dims[0] / 2, dims[1] / 2, dims[2] / 2); o.data.materials.append(m)
    if bevel: mod = o.modifiers.new('b', 'BEVEL'); mod.width = bevel; mod.segments = 3
    return o
def cyl(name, r, d, loc, m, verts=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, vertices=verts, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

# ---- the room: floor, back wall, left wall, right wall
if REAL:
    wall = mat('wall', img=L + 'tex_wall.png', rough=.8, scale=(2, 4.5))
    wains = mat('wains', img=L + 'tex_wainscot.png', rough=.5)
    fm = bpy.data.materials.new('floor'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 9; br.inputs['Mortar Size'].default_value = .006
    br.inputs['Color1'].default_value = (.20, .11, .06, 1); br.inputs['Color2'].default_value = (.15, .08, .04, 1); br.inputs['Mortar'].default_value = (.05, .03, .02, 1)
    br.offset = .5; br.squash = 6; br.squash_frequency = 1
    nz = nt.nodes.new('ShaderNodeTexWave'); nz.inputs['Scale'].default_value = 6; nz.inputs['Distortion'].default_value = 8
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = .35
    nt.links.new(br.outputs['Color'], mix.inputs[1]); nt.links.new(nz.outputs['Color'], mix.inputs[2]); nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .35
    floor = fm
else:
    wall = mat('wall', (.24, .09, .10), .9); wains = mat('wains', (.18, .10, .06), .9); floor = mat('floor', (.22, .13, .08), .9)
plane('floor', 1, (0, 0, 0), (0, 0, 0), floor, 6, 8)
plane('back', 1, (0, 2.6, 1.6), (math.pi / 2, 0, 0), wall, 6, 3.2)
plane('left', 1, (-2.4, 0, 1.6), (math.pi / 2, 0, math.pi / 2), wall, 8, 3.2)
plane('right', 1, (2.4, 0, 1.6), (math.pi / 2, 0, -math.pi / 2), wall, 8, 3.2)
plane('ceiling', 1, (0, 0, 3.2), (math.pi, 0, 0), mat('ceil', (.12, .08, .07), .9), 6, 8)
box('wainscot', (4.8, .04, .9), (0, 2.58, .45), wains)
box('rail', (4.8, .06, .06), (0, 2.57, 2.3), mat('railm', (.35, .22, .1), .4))

# ---- the portrait in a gilt frame
gold = mat('gold', (.83, .62, .26), .28, metal=1) if REAL else mat('gold', (.7, .55, .25), .7)
box('frame', (1.0, .06, 1.25), (0, 2.55, 2.0), gold, bevel=.03 if REAL else 0)
plane('portrait', 1, (0, 2.515, 2.0), (math.pi / 2, 0, 0), mat('pt', img=L + 'tex_portrait.png', rough=.6) if REAL else mat('pt', (.15, .12, .1), .9), .82, 1.05)

# ---- sconces with real candle light
for sx in (-1.5, 1.5):
    box('sconce', (.12, .08, .3), (sx, 2.54, 1.75), gold)
    cyl('candle', .03, .22, (sx, 2.47, 2.0), mat('wax', (.95, .92, .85), .5, transmission=.0) if REAL else mat('wax', (.9, .88, .8), .9))
    fl = bpy.data.materials.new('flame'); fl.use_nodes = True; e = fl.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = (1, .55, .2, 1); e.inputs['Emission Strength'].default_value = 40
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.022, location=(sx, 2.47, 2.14)); o = bpy.context.object; o.scale = (1, 1, 1.9); o.data.materials.append(fl)
    ld = bpy.data.lights.new('candle', 'POINT'); ld.energy = 60 if REAL else 0; ld.color = (1, .62, .3); ld.shadow_soft_size = .05
    lo = bpy.data.objects.new('candle', ld); lo.location = (sx, 2.35, 2.2); sc.collection.objects.link(lo)

# ---- a velvet drape on the right and a moonlit window glow from the left
velvet = mat('velvet', (.32, .02, .04), .7, sheen=1.0 if REAL else 0)
bpy.ops.mesh.primitive_plane_add(size=1, location=(2.0, 2.3, 1.6), rotation=(math.pi / 2, 0, -.5))
dr = bpy.context.object; dr.scale = (.9, 3.2, 1); dr.data.materials.append(velvet)
if REAL:
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.object.mode_set(mode='OBJECT')
    tex = bpy.data.textures.new('folds', 'WOOD'); tex.wood_type = 'BANDNOISE'; tex.noise_scale = .25
    d = dr.modifiers.new('folds', 'DISPLACE'); d.texture = tex; d.strength = .12; d.direction = 'Z'
    bpy.ops.object.shade_smooth()

# ---- rug, side table and specimen jar
cyl('rug', 1.35, .01, (0, .25, .005), mat('rug', img=L + 'tex_rug.png', rough=.95) if REAL else mat('rug', (.35, .05, .06), .95), verts=96).scale = (1, .55, 1)
wood = mat('wood', (.25, .13, .06), .35) if REAL else mat('wood', (.25, .13, .06), .9)
box('table', (.6, .45, .05), (-1.75, 1.9, .78), wood); box('leg', (.05, .05, .76), (-1.98, 1.72, .38), wood); box('leg2', (.05, .05, .76), (-1.52, 1.72, .38), wood)
glass = mat('glass', (.85, .95, .9), .05, transmission=1.0) if REAL else mat('glass', (.6, .75, .7), .4)
cyl('jar', .13, .32, (-1.75, 1.9, .97), glass)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=(-1.75, 1.9, .95)); bpy.context.object.data.materials.append(mat('organ', (.55, .15, .14), .5))

# ---- Gerald
gerald = mat('gerald', (.04, .04, .05), .25 if REAL else .8)
cyl('gerald', .26, .08, (-.45, -.35, .05), gerald, verts=64)
cyl('bumper', .265, .025, (-.45, -.35, .045), mat('silver', (.7, .72, .75), .2, metal=1 if REAL else 0), verts=64)
cyl('led', .02, .01, (-.45, -.35, .095), mat('led', (0, 0, 0), emit=8, emit_col=(.3, 1, .4)), verts=16)

# ---- the ghosts: Marie's stickers as cut-outs, glowing faintly
def ghost(png, x, y, z, h, flip=False):
    from PIL import Image
    im = Image.open(G + png); w, hh = im.size
    m = mat('g_' + png, img=G + png, alpha_img=True, rough=.9, emit=1.1 if REAL else .6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z + h / 2), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.scale = (h * w / hh * (-1 if flip else 1), h, 1); o.data.materials.append(m)
    o.visible_shadow = True
    return o
ghost('ghost-atticus-cross.png', -.62, 0, .55, 1.15)
ghost('ghost-petunia-happy.png', .62, .1, .12, 1.35, flip=True)

# ---- lighting
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.01, .01, .015, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1
if REAL:
    moon = bpy.data.lights.new('moon', 'AREA'); moon.energy = 120; moon.color = (.6, .72, 1); moon.size = 1.2
    mo = bpy.data.objects.new('moon', moon); mo.location = (-2.3, .2, 2.6); mo.rotation_euler = (0, -1.0, 0); sc.collection.objects.link(mo)
    fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 35; fill.color = (1, .8, .6); fill.size = 2.5
    fo = bpy.data.objects.new('fill', fill); fo.location = (0, -3, 2.4); fo.rotation_euler = (1.2, 0, 0); sc.collection.objects.link(fo)
else:
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; sun.angle = .3
    so = bpy.data.objects.new('sun', sun); so.rotation_euler = (.9, .2, .3); sc.collection.objects.link(so)

# ---- camera
cam = bpy.data.cameras.new('cam'); cam.lens = 34; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
if REAL: cam.dof.use_dof = True; cam.dof.focus_distance = 5.0; cam.dof.aperture_fstop = 2.8
co = bpy.data.objects.new('cam', cam); co.location = (0, -5.0, 1.15); co.rotation_euler = (math.radians(87), 0, 0); sc.collection.objects.link(co); sc.camera = co

sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('done', out)
