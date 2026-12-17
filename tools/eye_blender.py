"""The eye in the jar on the study desk, modelled in Blender so it can really turn (16 Dec 2026, Marie: "it doesn't look like the
eyeball is watching it at all, or me, for that matter"). The old picture was a side view, so it could only ever face left.

A sclera with red veins, an iris with radial fibres, a black pupil under a glassy cornea, and the optic nerve with a few
muscle strands trailing behind. Rendered at 11 turns left-to-right x 5 tilts up-and-down into one sprite sheet:
assets/scene/eye-sheet.png (columns: yaw -100..+100 degrees, 0 = looking straight out at you; rows: pitch +40..-40, top row looking up).
assets/scene.js picks the frame that points at the Televisor, or at you.
Run:  python3 tools/eye_blender.py
"""
import bpy, math, os
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'scene', 'eye-sheet.png'); TMP = '/tmp/eye-frames'; os.makedirs(TMP, exist_ok=True)
YAWS = list(range(-100, 101, 20)); PITCHES = [40, 20, 0, -20, -40]; PX = 128

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24; s.cycles.use_denoising = True
s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'
s.render.resolution_x = s.render.resolution_y = PX
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .5

def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']

# the eyeball: one sphere; along its local -Y axis it becomes iris, then pupil
m, nt, b = node_mat('eye'); N = nt.nodes; L = nt.links.new
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep.inputs[0])
ny = N.new('ShaderNodeMath'); ny.operation = 'MULTIPLY'; ny.inputs[1].default_value = -1; L(sep.outputs['Y'], ny.inputs[0])     # 1 at the front
iris_k = N.new('ShaderNodeMapRange'); iris_k.inputs['From Min'].default_value = .84; iris_k.inputs['From Max'].default_value = .855; L(ny.outputs[0], iris_k.inputs['Value'])
pup_k = N.new('ShaderNodeMapRange'); pup_k.inputs['From Min'].default_value = .955; pup_k.inputs['From Max'].default_value = .962; L(ny.outputs[0], pup_k.inputs['Value'])
# sclera: off-white, with red veins (a warped noise, thresholded thin), creeping in from the back
noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 3.5; noise.inputs['Detail'].default_value = 6; noise.inputs['Distortion'].default_value = 1.2
L(tc.outputs['Object'], noise.inputs['Vector'])
vein = N.new('ShaderNodeMapRange'); vein.inputs['From Min'].default_value = .455; vein.inputs['From Max'].default_value = .5; L(noise.outputs['Fac'], vein.inputs['Value'])
vein2 = N.new('ShaderNodeMapRange'); vein2.inputs['From Min'].default_value = .545; vein2.inputs['From Max'].default_value = .5; L(noise.outputs['Fac'], vein2.inputs['Value'])
vmul = N.new('ShaderNodeMath'); vmul.operation = 'MULTIPLY'; L(vein.outputs[0], vmul.inputs[0]); L(vein2.outputs[0], vmul.inputs[1])
back = N.new('ShaderNodeMapRange'); back.inputs['From Min'].default_value = .84; back.inputs['From Max'].default_value = 0; L(ny.outputs[0], back.inputs['Value'])   # more veins toward the back
vamt = N.new('ShaderNodeMath'); vamt.operation = 'MULTIPLY'; L(vmul.outputs[0], vamt.inputs[0]); L(back.outputs[0], vamt.inputs[1])
scl = N.new('ShaderNodeMix'); scl.data_type = 'RGBA'; scl.inputs['A'].default_value = (.86, .82, .74, 1); scl.inputs['B'].default_value = (.55, .05, .04, 1)
L(vamt.outputs[0], scl.inputs['Factor'])
# iris: radial fibres (a wave texture round the axis) in grey-green, darker at the rim
grad = N.new('ShaderNodeTexGradient'); grad.gradient_type = 'RADIAL'
rot = N.new('ShaderNodeMapping'); rot.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); L(tc.outputs['Object'], rot.inputs['Vector']); L(rot.outputs['Vector'], grad.inputs['Vector'])
fib = N.new('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 60; fib.inputs['Detail'].default_value = 3
comb = N.new('ShaderNodeCombineXYZ'); L(grad.outputs['Fac'], comb.inputs['X']); L(fib.inputs['Vector'] if False else comb.outputs[0], fib.inputs['Vector'])
iris = N.new('ShaderNodeMix'); iris.data_type = 'RGBA'; iris.inputs['A'].default_value = (.08, .16, .07, 1); iris.inputs['B'].default_value = (.45, .5, .18, 1)
L(fib.outputs['Fac'], iris.inputs['Factor'])
rim = N.new('ShaderNodeMapRange'); rim.inputs['From Min'].default_value = .845; rim.inputs['From Max'].default_value = .88; rim.inputs['To Min'].default_value = .25; L(ny.outputs[0], rim.inputs['Value'])
irisd = N.new('ShaderNodeMix'); irisd.data_type = 'RGBA'; irisd.blend_type = 'MULTIPLY'; irisd.inputs['Factor'].default_value = 1
L(iris.outputs['Result'], irisd.inputs['A']); cr = N.new('ShaderNodeCombineColor'); [L(rim.outputs[0], cr.inputs[i]) for i in range(3)]; L(cr.outputs[0], irisd.inputs['B'])
m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; L(iris_k.outputs[0], m1.inputs['Factor']); L(scl.outputs['Result'], m1.inputs['A']); L(irisd.outputs['Result'], m1.inputs['B'])
m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L(pup_k.outputs[0], m2.inputs['Factor']); L(m1.outputs['Result'], m2.inputs['A']); m2.inputs['B'].default_value = (.01, .01, .012, 1)
L(m2.outputs['Result'], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = .35; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .05
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32); eye = bpy.context.active_object; eye.data.materials.append(m); bpy.ops.object.shade_smooth()
# the cornea: a glassy cap over the iris
cm, cnt, cb = node_mat('cornea'); cb.inputs['Transmission Weight'].default_value = 1; cb.inputs['Roughness'].default_value = 0; cb.inputs['IOR'].default_value = 1.38
bpy.ops.mesh.primitive_uv_sphere_add(radius=.62, segments=48, ring_count=24, location=(0, -.55, 0)); co = bpy.context.active_object; co.scale = (1, .55, 1)
co.data.materials.append(cm); bpy.ops.object.shade_smooth(); co.parent = eye
# the optic nerve and some muscle strands, trailing out of the back
nm, nnt, nb = node_mat('nerve'); nb.inputs['Base Color'].default_value = (.85, .72, .5, 1); nb.inputs['Roughness'].default_value = .6; nb.inputs['Subsurface Weight'].default_value = .3
mm, mnt, mb = node_mat('muscle'); mb.inputs['Base Color'].default_value = (.5, .08, .07, 1); mb.inputs['Roughness'].default_value = .5
bpy.ops.mesh.primitive_cone_add(radius1=.24, radius2=.16, depth=.9, location=(0, 1.25, 0), rotation=(math.pi / 2, 0, 0), vertices=24)
n = bpy.context.active_object; n.data.materials.append(nm); bpy.ops.object.shade_smooth(); n.parent = eye
for k, a in enumerate((0, 1.3, 2.6, 3.9, 5.2)):
    bpy.ops.mesh.primitive_cone_add(radius1=.07, radius2=.015, depth=.6, location=(.55 * math.cos(a), 1.05, .55 * math.sin(a)), rotation=(math.pi / 2 - .35 * math.sin(a), .35 * math.cos(a), 0), vertices=12)
    t = bpy.context.active_object; t.data.materials.append(mm); bpy.ops.object.shade_smooth(); t.parent = eye

cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 3.6; cam = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(cam)
cam.location = (0, -8, 0); cam.rotation_euler = (math.pi / 2, 0, 0); s.camera = cam
for (loc, e, col) in (((-3, -4, 3.5), 900, (1, .9, .78)), ((4, -3, -1), 180, (.7, .85, 1))):
    ld = bpy.data.lights.new('l', 'AREA'); ld.energy = e; ld.size = 2.5; ld.color = col; l = bpy.data.objects.new('l', ld); bpy.context.collection.objects.link(l)
    l.location = loc; l.rotation_euler = (eye.location - l.location).to_track_quat('-Z', 'Y').to_euler()

sheet = np.zeros((PX * len(PITCHES), PX * len(YAWS), 4), np.uint8)
for r, p in enumerate(PITCHES):
    for c, yw in enumerate(YAWS):
        # yaw turns the gaze toward screen-right for positive angles; pitch tilts it up
        eye.rotation_mode = 'ZXY'; eye.rotation_euler = (math.radians(-p), 0, math.radians(yw))
        s.render.filepath = f'{TMP}/f{r}{c}.png'; bpy.ops.render.render(write_still=True)
        sheet[r * PX:(r + 1) * PX, c * PX:(c + 1) * PX] = cv2.imread(s.render.filepath, cv2.IMREAD_UNCHANGED)
cv2.imwrite(OUT, sheet); print('wrote', OUT)
