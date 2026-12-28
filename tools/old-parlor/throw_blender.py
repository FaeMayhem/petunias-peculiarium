"""The leopard throw for the experiment room's chaise (12 Dec 2026).

A flat sheet is dropped over a stand-in of the chaise and left to fall under gravity (Blender cloth simulation),
so it sags over the edge and folds where it bunches. Then the shadow in its folds is baked into a picture
(ambient occlusion), so a phone gets the depth without working it out.

Coordinates are the chaise's own: X along its length (head at -X), Z up, front edge at -Y
(three.js local +z). lush.js places the result with the chaise's group transform.

Run:  python3 tools/experiment/throw_blender.py
Writes assets/experiment/throw.glb and assets/experiment/throw-ao.png (and /tmp/throw-preview.png).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'experiment'))
random.seed(1871)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def box(name, size, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = 0.006; o.collision.cloth_friction = 40
    return o


# the chaise, as lush.js builds it (three local -> blender: x, -z, y)
seat = box('seat', (1.46, 0.56, 0.16), (0, 0, 0.44))
base = box('base', (1.5, 0.6, 0.14), (0, 0, 0.30))
arm = box('arm', (0.16, 0.56, 0.34), (-0.68, 0, 0.50))
back = box('back', (0.8, 0.1, 0.36), (-0.30, 0.25, 0.70), (-0.15, 0, 0))
bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.56, location=(-0.72, 0, 0.60), rotation=(math.pi / 2, 0, 0), vertices=24)
head = bpy.context.object; head.modifiers.new('c', 'COLLISION'); head.collision.thickness_outer = 0.006; head.collision.cloth_friction = 40
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
floor = bpy.context.object; floor.modifiers.new('c', 'COLLISION')

# the throw: a 0.9 x 1.25 m sheet, flung across the foot end on a slant, overhanging the front
bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=72, size=1, location=(0.36, -0.02, 0.6), rotation=(0, 0, math.radians(38)))
th = bpy.context.object; th.name = 'throw'
th.scale = (0.85, 1.05, 1); bpy.ops.object.transform_apply(scale=True)
# a few loose ripples, so it doesn't land like a sheet of tin
for v in th.data.vertices:
    v.co.z += 0.02 * math.sin(v.co.x * 7 + 1.3) * math.cos(v.co.y * 5) 
cl = th.modifiers.new('cloth', 'CLOTH')
s = cl.settings
s.quality = 8; s.mass = 0.25; s.air_damping = 2
s.tension_stiffness = 8; s.compression_stiffness = 8; s.shear_stiffness = 4; s.bending_stiffness = 0.04
cl.collision_settings.distance_min = 0.005; cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = 0.004
cl.point_cache.frame_end = 48
sc.frame_start, sc.frame_end = 1, 48
for f in range(1, 49):
    sc.frame_set(f)

# freeze the fallen shape
dg = bpy.context.evaluated_depsgraph_get()
mesh = bpy.data.meshes.new_from_object(th.evaluated_get(dg))
th.modifiers.clear(); th.data = mesh
th.matrix_world = th.matrix_world  # keep transform
for p in th.data.polygons:
    p.use_smooth = True

# bake the shadow in the folds (ambient occlusion) into a picture laid out on the throw's own pattern
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96
img = bpy.data.images.new('throw-ao', 512, 512)
mat = bpy.data.materials.new('throw'); mat.use_nodes = True
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = img; mat.node_tree.nodes.active = tex
th.data.materials.append(mat)
for o in bpy.context.view_layer.objects: o.select_set(False)
th.select_set(True); bpy.context.view_layer.objects.active = th
sc.world = bpy.data.worlds.new('w'); sc.world.color = (1, 1, 1)
sc.render.bake.margin = 8
bpy.ops.object.bake(type='AO')
img.filepath_raw = os.path.join(OUT, 'throw-ao.png'); img.file_format = 'PNG'; img.save()

# a little thickness, so the edge has a hem and the ink has something to outline
so = th.modifiers.new('hem', 'SOLIDIFY'); so.thickness = 0.007; so.offset = 1
bpy.ops.object.modifier_apply(modifier='hem')

# a quick look, for checking the drape here
bpy.ops.object.camera_add(location=(1.4, -1.6, 1.3)); cam = bpy.context.object
d = Vector((0.1, -0.05, 0.45)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
bpy.ops.object.light_add(type='SUN', rotation=(0.6, 0.2, 0.8)); bpy.context.object.data.energy = 3
sc.render.resolution_x = sc.render.resolution_y = 420; sc.cycles.samples = 24
sc.render.filepath = '/tmp/throw-preview.png'; bpy.ops.render.render(write_still=True)

# save the throw on its own
for o in bpy.context.view_layer.objects: o.select_set(False)
th.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'throw.glb'), export_format='GLB', use_selection=True, export_materials='NONE', export_yup=True, export_apply=True)
print('vertices', len(th.data.vertices), 'faces', len(th.data.polygons))

