"""Iron things and cloth for the house, modelled and lit in Blender (16 Dec 2026, Marie).

  shackles and bolts (Petunia's rooms, the cellar lab, the Society room): an iron ring bolted to the wall with a short chain and an
  open shackle; the same with a velvet-lined cuff (the foot of the four-poster); a ring let into the floor with its chain lying loose.
  coats on hooks (the hall, Penelope's room): a sheet dropped over a coat-shaped stand-in and left to hang (cloth simulation),
  so the folds are real.

Each is rendered with a transparent background in the house's light (warm, from the top left) and composited into the room
faces by tools/rooms_art18.py, before tools/rooms_finish.py.
Needs Blender as a Python module:  pip install bpy --break-system-packages
Run:  python3 tools/props_blender.py [name ...]   ->  assets/rooms/props/*.png
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'rooms', 'props'); os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 40; s.cycles.use_denoising = True
    s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.05, .04, .035, 1); bg.inputs[1].default_value = .6
    return s

def mat(name, col, metal=0., rough=.5, sheen=0., bump=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col + (1,); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4
    if bump:   # pitted iron, nap on cloth
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 60; tex.inputs['Detail'].default_value = 8
        bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = bump
        nt.links.new(tex.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        mix.inputs['A'].default_value = col + (1,); mix.inputs['B'].default_value = tuple(c * .55 for c in col) + (1,)
        nt.links.new(tex.outputs['Fac'], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m

def iron(): return mat('iron', (.04, .036, .034), metal=.8, rough=.5, bump=.35)
def rust(): return mat('rust', (.22, .09, .04), metal=.3, rough=.8, bump=.5)

def link(obj_mat, loc, rot, R=.03, r=.0075, stretch=1.55):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=28, minor_segments=10, location=loc)
    o = bpy.context.active_object; o.scale = (1, stretch, 1); o.rotation_euler = rot
    bpy.ops.object.shade_smooth(); o.data.materials.append(obj_mat); return o

def chain(m, pts, R=.03, r=.0075):
    """links along a list of points, each turned 90 degrees from the last, pointing along the path"""
    step = R * 1.55 * 2 - r * 2.6
    path = [Vector(p) for p in pts]; L = [0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + (b - a).length)
    n = int(L[-1] / step)
    for k in range(n + 1):
        s = k * step; i = max(0, min(len(L) - 2, next((j for j in range(len(L) - 1) if L[j + 1] >= s), len(L) - 2)))
        t = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); p = path[i].lerp(path[i + 1], t); d = (path[i + 1] - path[i]).normalized()
        q = Vector((0, 1, 0)).rotation_difference(d)
        e = (q @ Matrix.Rotation(math.pi / 2 * (k % 2), 4, 'Y').to_quaternion()).to_euler()
        link(m, p, e, R, r)

def wall_plate(m, loc, size=.07):
    bpy.ops.mesh.primitive_cylinder_add(radius=size, depth=.015, vertices=40, location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(m)
    bev = o.modifiers.new('b', 'BEVEL'); bev.width = .004; bev.segments = 3; bpy.ops.object.shade_smooth()
    for a in range(4):
        x = loc[0] + math.cos(a * math.pi / 2 + math.pi / 4) * size * .7; z = loc[2] + math.sin(a * math.pi / 2 + math.pi / 4) * size * .7
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.011, location=(x, loc[1] - .008, z), segments=16, ring_count=8)
        b = bpy.context.active_object; b.scale = (1, .5, 1); b.data.materials.append(m); bpy.ops.object.shade_smooth()
    # the eye the ring passes through
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.008, location=(loc[0], loc[1] - .025, loc[2]), rotation=(0, math.pi / 2, 0))
    e = bpy.context.active_object; e.data.materials.append(m); bpy.ops.object.shade_smooth()

def ring(m, loc, R=.06, r=.011, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=12, location=loc, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def shackle_open(m, loc, rot, R=.05, band=.022, lining=None, open_ang=55):
    """an open manacle: two half-bands hinged at one side; the second swung open. band is the cuff's width."""
    parts = []
    for half, ang in ((0, 0), (1, open_ang)):
        bm = bmesh.new()
        segs = 20; th = .006
        verts = []
        for i in range(segs + 1):
            a = math.pi * i / segs + (math.pi if half else 0)
            for (rr, y) in ((R, -band / 2), (R, band / 2), (R + th, band / 2), (R + th, -band / 2)):
                verts.append(bm.verts.new((rr * math.cos(a), y, rr * math.sin(a))))
        for i in range(segs):
            for j in range(4):
                a, b = verts[i * 4 + j], verts[i * 4 + (j + 1) % 4]; c, d = verts[(i + 1) * 4 + (j + 1) % 4], verts[(i + 1) * 4 + j]
                bm.faces.new((a, b, c, d))
        me = bpy.data.meshes.new('cuff'); bm.to_mesh(me); o = bpy.data.objects.new('cuff', me); bpy.context.collection.objects.link(o)
        o.data.materials.append(m)
        if lining:   # velvet inside: a slightly smaller band
            bm2 = bmesh.new(); vv = []
            for i in range(segs + 1):
                a = math.pi * i / segs + (math.pi if half else 0)
                for (rr, y) in ((R - .007, -band / 2 + .002), (R - .007, band / 2 - .002), (R - .0005, band / 2 - .002), (R - .0005, -band / 2 + .002)):
                    vv.append(bm2.verts.new((rr * math.cos(a), y, rr * math.sin(a))))
            for i in range(segs):
                for j in range(4):
                    a, b = vv[i * 4 + j], vv[i * 4 + (j + 1) % 4]; c, d = vv[(i + 1) * 4 + (j + 1) % 4], vv[(i + 1) * 4 + j]
                    bm2.faces.new((a, b, c, d))
            me2 = bpy.data.meshes.new('lin'); bm2.to_mesh(me2); l = bpy.data.objects.new('lin', me2); bpy.context.collection.objects.link(l)
            l.data.materials.append(lining); l.parent = o
            if half: me2.transform(Matrix.Translation((-R, 0, 0)))
            l.modifiers.new('s', 'SUBSURF').levels = 1
        o.modifiers.new('s', 'SUBSURF').levels = 1
        for p in o.data.polygons: p.use_smooth = True
        if half:  # hinge at angle 0 (x = +R): swing open about the hinge axis (Y)
            o.location = (R, 0, 0); o.data.transform(Matrix.Translation((-R, 0, 0)))
            o.rotation_euler = (0, math.radians(-open_ang), 0)
        pv = bpy.data.objects.new('pivot', None) if not parts else parts[0]
        if not parts: bpy.context.collection.objects.link(pv); parts.append(pv)
        o.parent = parts[0]
    # hinge pin and the lug the chain hangs from
    bpy.ops.mesh.primitive_cylinder_add(radius=.008, depth=band + .01, location=(R, 0, 0), rotation=(math.pi / 2, 0, 0))
    h = bpy.context.active_object; h.data.materials.append(m); h.parent = parts[0]
    bpy.ops.mesh.primitive_torus_add(major_radius=.014, minor_radius=.005, location=(-R - .016, 0, 0), rotation=(math.pi / 2, 0, 0))
    g = bpy.context.active_object; g.data.materials.append(m); g.parent = parts[0]
    parts[0].location = loc; parts[0].rotation_euler = rot
    return parts[0]

def cam_light(s, target, dist, ortho, res, top=False, warm=(1., .82, .6)):
    cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(c); s.camera = c
    cd.type = 'ORTHO'; cd.ortho_scale = ortho
    if top: c.location = (target[0], target[1], target[2] + dist); c.rotation_euler = (0, 0, 0)
    else: c.location = (target[0], target[1] - dist, target[2]); c.rotation_euler = (math.pi / 2, 0, 0)
    s.render.resolution_x, s.render.resolution_y = res
    for (p, e, sz, col) in (((-1.2, -1.4, 1.6), 170, 1.2, warm), ((1.4, -1.0, .3), 30, 2, (.6, .65, .8))):
        ld = bpy.data.lights.new('l', 'AREA'); ld.energy = e; ld.size = sz; ld.color = col
        l = bpy.data.objects.new('l', ld); bpy.context.collection.objects.link(l)
        l.location = (target[0] + p[0], target[1] + p[1], target[2] + p[2]) if not top else (target[0] + p[0], target[1] + p[2] * .3, target[2] + 1.6)
        l.rotation_euler = (Vector(target) - l.location).to_track_quat('-Z', 'Y').to_euler()

def shadow_catcher(loc, rot, size=2):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot); p = bpy.context.active_object
    p.is_shadow_catcher = True

def render(s, name):
    s.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('wrote', name)

# ------------------------------------------------------------------------------------------------------------------------
def wallchain(name='wallchain', cuff=False, n_sway=.05):
    s = reset(); m = iron()
    wall_plate(m, (0, 0, 0))
    ring(m, (0, -.03, -.07), R=.05, r=.01, rot=(math.radians(75), 0, 0))   # the big ring, hanging from the eye, nearly flat to the wall
    end = (n_sway * 1.1, -.07, -.33)
    pts = [(0, -.04, -.12), (n_sway * .3, -.05, -.2), (n_sway, -.06, -.27), end]
    chain(m, pts)
    if cuff:
        vel = mat('velvet', (.22, .0, .03), rough=.9, sheen=1.)
        R = .048; shackle_open(m, (end[0], -.075, end[2] - R - .03), (math.radians(-25), math.radians(90), 0), R=R, band=.045, lining=vel, open_ang=65)
    else:
        R = .045; shackle_open(m, (end[0], -.075, end[2] - R - .03), (math.radians(-25), math.radians(90), 0), R=R, band=.018, open_ang=55)
    shadow_catcher((0, .008, -.2), (math.pi / 2, 0, 0))
    cam_light(s, (0.0, 0, -.25), 2, .74, (330, 700))
    render(s, name)

def floorring(name='floorring'):
    s = reset(); m = iron()
    bpy.ops.mesh.primitive_cylinder_add(radius=.06, depth=.02, vertices=6, location=(0, 0, 0)); b = bpy.context.active_object; b.data.materials.append(m)
    b.modifiers.new('b', 'BEVEL').width = .004
    bpy.ops.mesh.primitive_torus_add(major_radius=.02, minor_radius=.008, location=(0, 0, .018), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(m)
    ring(m, (.06, 0, .012), R=.065, r=.011, rot=(0, math.radians(8), 0))
    rnd = random.Random(3); pts = [(.12, 0, .012)]
    for k in range(4): pts.append((pts[-1][0] + .06, pts[-1][1] + rnd.uniform(-.04, .06), .012))
    chain(m, pts)
    shackle_open(m, (pts[-1][0] + .07, pts[-1][1] + .02, .01), (math.radians(90), 0, math.radians(20)), R=.05, band=.018, open_ang=50)
    shadow_catcher((.25, 0, 0), (0, 0, 0))
    cam_light(s, (.21, .01, 0), 2, .66, (620, 330), top=True)
    render(s, name)

def coat(name, col, length=1.15, lining=(.3, .02, .05), flare=.24, sheen=.5, sleeves=True):
    """a coat hung by its collar loop from a peg: a cloth tube, gathered and pinned at the top, falls under gravity (cloth
    simulation) and settles into the folds a hung coat has. The front opening shows a little of the lining."""
    s = reset(); s.cycles.samples = 48
    cm = mat('coat', col, rough=.85, sheen=sheen, bump=.12); lm = mat('lining', lining, rough=.4, sheen=.3)
    bm = bmesh.new(); NA, NZ = 40, 46; rows = []
    for j in range(NZ + 1):
        t = j / NZ; z = -t * length; row = []
        r = .035 + (flare - .035) * min(1, t * 3.2)                       # starts as a cone from the loop, then a straight skirt
        for i in range(NA + 1):
            a = -math.pi * .92 + 2 * math.pi * .92 * i / NA                # a gap at the front: the coat hangs open a little
            row.append(bm.verts.new((r * math.sin(a), -r * math.cos(a) * .7, z)))
        rows.append(row)
    for j in range(NZ):
        for i in range(NA): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new('coat'); bm.to_mesh(me); c = bpy.data.objects.new('coat', me); bpy.context.collection.objects.link(c)
    bpy.context.view_layer.objects.active = c; c.select_set(True)
    vg = c.vertex_groups.new(name='pin'); vg.add(list(range(0, NA + 1)), 1., 'REPLACE')     # the collar loop, on the peg
    cl = c.modifiers.new('cloth', 'CLOTH'); cs = cl.settings; cs.vertex_group_mass = 'pin'; cs.quality = 6; cs.mass = .4
    cs.tension_stiffness = 30; cs.compression_stiffness = 30; cs.bending_stiffness = 1.2; cs.air_damping = 4
    cs.shrink_min = .0
    cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = .008; cl.collision_settings.distance_min = .008
    sol = c.modifiers.new('solid', 'SOLIDIFY'); sol.thickness = .01; sol.material_offset = 1
    c.modifiers.new('sub', 'SUBSURF').levels = 2
    c.data.materials.append(lm); c.data.materials.append(cm)        # the solidified outer shell is the cloth; the inside is lining
    for p in c.data.polygons: p.use_smooth = True
    # shoulders for it to hang over (not rendered), and two sleeves, pinned at the shoulder seams
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, .02, -.16)); sh = bpy.context.active_object; sh.scale = (.19, .07, .05)
    sh.modifiers.new('c', 'COLLISION'); sh.hide_render = True
    for side in ((-1, 1) if sleeves else ()):
        sb = bmesh.new(); rr = []
        for j in range(25):
            t = j / 24; z = -.15 - t * length * .55; row = []
            for i in range(16):
                a = 2 * math.pi * i / 16; row.append(sb.verts.new((side * (.17 + .02 * t) + .05 * math.cos(a), .0 + .05 * math.sin(a), z)))
            rr.append(row)
        for j in range(24):
            for i in range(16): sb.faces.new((rr[j][i], rr[j][(i + 1) % 16], rr[j + 1][(i + 1) % 16], rr[j + 1][i]))
        sm = bpy.data.meshes.new('sl'); sb.to_mesh(sm); so = bpy.data.objects.new('sleeve', sm); bpy.context.collection.objects.link(so)
        g = so.vertex_groups.new(name='pin'); g.add(list(range(16)), 1., 'REPLACE')
        sc = so.modifiers.new('cloth', 'CLOTH'); sc.settings.vertex_group_mass = 'pin'; sc.settings.quality = 5; sc.settings.bending_stiffness = 1
        sc.point_cache.frame_end = 90
        so.modifiers.new('solid', 'SOLIDIFY').thickness = .008; so.modifiers.new('sub', 'SUBSURF').levels = 2
        so.data.materials.append(cm)
        for pp in so.data.polygons: pp.use_smooth = True
    # a wall behind it, so the back of the coat lies against something
    bpy.ops.mesh.primitive_plane_add(size=3, location=(0, .2, -.6), rotation=(math.pi / 2, 0, 0)); wall = bpy.context.active_object
    wall.modifiers.new('c', 'COLLISION'); wall.is_shadow_catcher = True
    s.frame_start, s.frame_end = 1, 90; cl.point_cache.frame_end = 90
    for f in range(1, 91): s.frame_set(f)
    bpy.ops.mesh.primitive_cylinder_add(radius=.016, depth=.2, location=(0, .1, .02), rotation=(math.radians(80), 0, 0))
    p = bpy.context.active_object; p.data.materials.append(mat('brass', (.6, .42, .16), metal=1, rough=.35))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.026, location=(0, .005, .035)); k = bpy.context.active_object; k.data.materials.append(p.data.materials[0])
    cam_light(s, (0, 0, -length / 2 + .02), 3, length + .2, (400, 640))
    s.render.resolution_x = int(640 * (flare * 2 + .35) / (length + .2)); s.render.resolution_y = 640
    render(s, name)

JOBS = {
    'wallchain': lambda: wallchain('wallchain'),
    'wallchain2': lambda: wallchain('wallchain2', n_sway=-.05),
    'cuff': lambda: wallchain('cuff', cuff=True, n_sway=.03),
    'floorring': lambda: floorring(),
    'coat-black': lambda: coat('coat-black', (.012, .01, .014), sheen=.12),                          # the hall: Petunia's second-best coat
    'coat-cape': lambda: coat('coat-cape', (.08, .02, .06), length=.95, flare=.3, sleeves=False),         # the hall: a plum opera cape
    'coat-trench': lambda: coat('coat-trench', (.3, .22, .12), length=1.05, lining=(.35, .3, .22)),   # Penelope's trench coat
}
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in JOBS] or list(JOBS)
    for n in names: JOBS[n]()
