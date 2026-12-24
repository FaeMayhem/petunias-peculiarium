"""The night shift's break room (24 Dec 2026): the things in it, as real 3D models for assets/nightshift/.
   python3 tools/props_nightshift.py [coat furniture]   ->  assets/nightshift/models/<name>.glb
Colours are plain here; assets/nightshift/room.js lays the scanned wood on anything whose material is called wood or worktop."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
OUT = os.path.join(ROOT, 'assets/nightshift/models'); os.makedirs(OUT, exist_ok=True)

def export(name, tris=None):
    for o in bpy.context.scene.objects: o.select_set(False)
    keep = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render]
    for o in keep:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        if not o.data.uv_layers:
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1., scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        o.select_set(False)
    for o in keep: o.select_set(True)
    p = os.path.join(OUT, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=p, use_selection=True, export_format='GLB', export_apply=True, export_yup=True)
    print('wrote', p, os.path.getsize(p) // 1024, 'KB', flush=True)

def tube(pts, r, m, name=None, r2=None, seg=12):
    cu = bpy.data.curves.new(name or 'tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.; cu.bevel_resolution = 4; cu.resolution_u = seg; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); n = len(pts)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = r + ((r2 if r2 is not None else r) - r) * i / (n - 1)
    o = bpy.data.objects.new(name or 'tube', cu); bpy.context.collection.objects.link(o); cu.materials.append(m)
    for q in bpy.context.scene.objects: q.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object
    for p in o.data.polygons: p.use_smooth = True
    return o

def coat():
    """an oilskin on its loop: one cloth, cut like a coat (shoulders, a front that overlaps), dropped and left to hang against the wall"""
    reset(); L = 1.08; F = 90
    oil = mat('oilskin', (.72, .40, .035), rough=.38); lin = mat('lining', (.33, .27, .15), rough=.8)
    def cloth(o, stiff, pin, mass=.5, selfc=True):
        g = o.vertex_groups.new(name='pin'); g.add(pin, 1., 'REPLACE')
        c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.vertex_group_mass = 'pin'; s.quality = 8; s.mass = mass; s.air_damping = 3
        s.tension_stiffness = 40; s.compression_stiffness = 40; s.shear_stiffness = 20; s.bending_stiffness = stiff
        c.collision_settings.use_self_collision = selfc; c.collision_settings.self_distance_min = .006; c.collision_settings.distance_min = .006; c.point_cache.frame_end = F
    NA, NZ = 60, 56; bm = bmesh.new(); rows = []
    for j in range(NZ + 1):
        t = j / NZ; z = -.045 - t * L; k = min(1, t * 4.2); k = math.sin(k * math.pi / 2)
        rx = .055 + (.158 - .055) * k + .06 * t; ry = .045 + (.08 - .045) * k + .045 * t; row = []
        for i in range(NA + 1):
            a = -math.pi * 1.04 + 2 * math.pi * 1.04 * i / NA                 # the fronts overlap
            lap = 1 + .06 * (i / NA) + (.10 * math.sin(7 * a + .6) + .06 * math.sin(11 * a)) * max(0, t - .1)      # fullness, to fall into folds
            row.append(bm.verts.new((rx * lap * math.sin(a + math.pi), ry * lap * math.cos(a + math.pi) * 1. - .06, z)))
        rows.append(row)
    # seam at the front (-y): i = 0 and NA both sit there
    for j in range(NZ):
        for i in range(NA): bm.faces.new((rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1]))
    me = bpy.data.meshes.new('body'); bm.to_mesh(me); body = bpy.data.objects.new('body', me); bpy.context.collection.objects.link(body)
    cloth(body, 2.2, list(range(NA + 1)))
    # what it hangs on and against (not exported)
    w = box((2, .02, 3), (0, .075, -1), None, bevel=0); w.modifiers.new('c', 'COLLISION'); w.hide_render = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, -.045, -.2)); sh = bpy.context.active_object; sh.scale = (.142, .05, .06); sh.modifiers.new('c', 'COLLISION'); sh.hide_render = True
    slv = []
    for sd in (-1, 1):
        sb = bmesh.new(); rr = []; n, m_ = 22, 30
        for j in range(m_ + 1):
            t = j / m_; k = min(1, t / .2); q = max(0, (t - .2) / .8)          # out along the shoulder, then down
            ang = (1 - k ** 1.5) * 1.05                                           # how far the ring still faces sideways
            cx = .06 + .125 * math.sin(k * math.pi / 2) + .035 * q; cz = -.115 - .15 * (1 - math.cos(k * math.pi / 2)) - .55 * q; r = .034 + .022 * k + .004 * q
            ring = []
            for i in range(n):
                h = 2 * math.pi * i / n; u = r * math.cos(h); wv = r * .85 * math.sin(h)
                ring.append(sb.verts.new((sd * (cx + u * math.cos(ang)), -.05 + wv, cz + u * math.sin(ang))))
            rr.append(ring)
        for j in range(m_):
            for i in range(n): sb.faces.new((rr[j][i], rr[j + 1][i], rr[j + 1][(i + 1) % n], rr[j][(i + 1) % n]))
        sm = bpy.data.meshes.new('sl'); sb.to_mesh(sm); so = bpy.data.objects.new('sleeve', sm); bpy.context.collection.objects.link(so)
        cloth(so, 1.6, list(range(n * 7)), mass=.45); slv.append(so)
    s = bpy.context.scene; s.frame_start, s.frame_end = 1, F
    for f in range(1, F + 1): s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); done = []
    for o, thick in [(body, .007)] + [(x, .006) for x in slv]:
        nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new('oil', nm); bpy.context.collection.objects.link(q)
        nm.materials.clear(); nm.materials.append(oil); nm.materials.append(lin)
        for p in nm.polygons: p.use_smooth = True; p.material_index = 0
        bmm = bmesh.new(); bmm.from_mesh(nm); bmesh.ops.recalc_face_normals(bmm, faces=bmm.faces); bmm.to_mesh(nm); bmm.free()
        so = q.modifiers.new('s', 'SOLIDIFY'); so.thickness = thick; so.offset = 0; so.material_offset = 1; so.material_offset_rim = 0
        done.append(q); o.hide_render = True
    # buttons and their flap: sewn on where the front edge really came to rest
    V = done[0].data.vertices; black = mat('button', (.02, .018, .016), rough=.3)
    for j in (9, 19, 29, 39):
        row = [V[j * (NA + 1) + i].co for i in range(NA + 1)]
        c = min(row, key=lambda v: v.y + abs(v.x) * .6); cyl(.013, .008, (c.x, c.y - .008, c.z), black, rot=(math.pi / 2, 0, 0), verts=20, bevel=.002)
    # collar: corduroy, turned over
    cord = mat('collar', (.13, .06, .025), rough=.95, sheen=.4)
    bm = bmesh.new(); rows = []
    for j, (dr, z) in enumerate(((.0, -.05), (.004, -.02), (.012, -.002), (.026, -.012), (.04, -.045), (.05, -.085))):
        rows.append([bm.verts.new(((.05 + dr) * math.sin(a), -.06 - (.042 + dr) * math.cos(a), z - (.02 if j > 3 else 0) * max(0, math.cos(a)))) for a in [(-.93 + 1.86 * i / 40) * math.pi for i in range(41)]])
    for a, b in zip(rows, rows[1:]):
        for i in range(40): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    me = bpy.data.meshes.new('collar'); bm.to_mesh(me); c = bpy.data.objects.new('collar', me); bpy.context.collection.objects.link(c); me.materials.append(cord)
    for p in me.polygons: p.use_smooth = True
    c.modifiers.new('s', 'SOLIDIFY').thickness = .006; c.modifiers.new('u', 'SUBSURF').levels = 1
    tube([(-.018, -.02, -.02), (-.012, -.012, .02), (0, -.01, .03), (.012, -.012, .02), (.018, -.02, -.02)], .003, cord, seg=6)
    # the sou'wester, slung over the same hook by its chin strap
    bm = bmesh.new(); rows = []; n = 48
    prof = [(0.001, .125), (.03, .122), (.06, .108), (.082, .08), (.094, .045), (.1, .01), (.108, -.002)]
    for r, z in prof: rows.append([bm.verts.new((r * .92 * math.cos(2 * math.pi * i / n), r * 1.08 * math.sin(2 * math.pi * i / n), z * (1 + .015 * math.cos(6 * 2 * math.pi * i / n)))) for i in range(n)])
    for e, d in ((.5, .012), (1., .034)):
        row = []
        for i in range(n):
            a = 2 * math.pi * i / n; back = max(0, math.sin(a)); w = (.028 + .085 * back ** 1.5) * e; r = .108 + w
            row.append(bm.verts.new((r * .92 * math.cos(a), r * 1.08 * math.sin(a), -.002 - d * (1 + 1.1 * back) + .003 * math.sin(5 * a))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    me = bpy.data.meshes.new('hat'); bm.to_mesh(me); h = bpy.data.objects.new('hat', me); bpy.context.collection.objects.link(h); me.materials.append(oil); me.materials.append(lin)
    for p in me.polygons: p.use_smooth = True
    so = h.modifiers.new('s', 'SOLIDIFY'); so.thickness = .005; so.material_offset = 1; h.modifiers.new('u', 'SUBSURF').levels = 1
    h.rotation_euler = (math.radians(62), math.radians(7), 0); h.location = (.012, -.10, .055)
    export('coat-001')

def furniture():
    reset(); wood = mat('wood', (.3, .17, .08), rough=.55); top = mat('worktop', (.5, .33, .18), rough=.5); paint = mat('paint', (.09, .16, .13), rough=.5)
    # the table
    T = .74; box((1.16, .7, .034), (0, 0, T - .017), top, bevel=.008)
    for y in (-.28, .28): box((.96, .022, .09), (0, y, T - .079), wood, bevel=.003)
    for x in (-.5, .5): box((.022, .54, .09), (x, 0, T - .079), wood, bevel=.003)
    leg = [(.017, 0), (.021, .03), (.017, .05), (.02, .12), (.029, .34), (.031, .46), (.024, .52), (.033, .545), (.024, .57)]
    for x in (-.5, .5):
        for y in (-.28, .28): lathe(leg, (x, y, 0), wood, segs=20); box((.062, .062, .16), (x, y, .646), wood, bevel=.004)
    export('table')
    reset(); wood = mat('wood', (.3, .17, .08), rough=.55); seat = mat('seat', (.33, .07, .05), rough=.6)
    # a kitchen chair: hooped back, turned legs, splayed
    z = .45; lathe([(.001, 0), (.19, 0), (.205, .012), (.205, .026), (.19, .034), (.1, .026), (.001, .024)], (0, 0, z - .03), wood, segs=40)
    for sx in (-1, 1):
        for sy in (-1, 1): tube([(sx * .13, sy * .13, z - .02), (sx * .165, sy * .165, .2), (sx * .19, sy * .19, 0)], .017, wood, r2=.013)
    for sy in (-1, 1): tube([(-.165, sy * .165, .2), (.165, sy * .165, .2)], .009, wood)
    tube([(-.17, .1, z), (-.19, .17, z + .2), (-.13, .23, z + .42), (0, .25, z + .48), (.13, .23, z + .42), (.19, .17, z + .2), (.17, .1, z)], .012, wood, seg=16)
    for x in (-.09, -.045, 0, .045, .09): tube([(x, .165, z), (x * 1.1, .21, z + .24), (x * 1.15, .245, z + .47 - abs(x) * .5)], .0065, wood)
    export('chair')
    reset(); wood = mat('wood', (.36, .2, .09), rough=.55); seat = mat('seat', (.33, .06, .045), rough=.55)
    lathe([(.001, .02), (.155, .02), (.17, .03), (.172, .055), (.15, .075), (.08, .082), (.001, .084)], (0, 0, .4), seat, segs=40)
    lathe([(.001, 0), (.15, 0), (.15, .024), (.001, .024)], (0, 0, .4), wood, segs=40)
    for k in range(3): a = 2.1 * k + .4; tube([(.1 * math.cos(a), .1 * math.sin(a), .41), (.175 * math.cos(a), .175 * math.sin(a), 0)], .017, wood, r2=.013)
    export('stool')
    reset(); paint = mat('paint', (.10, .19, .15), rough=.5); top = mat('worktop', (.5, .33, .18), rough=.5); iron = mat('iron', (.03, .03, .032), rough=.55, metal=.6); br = mat('brass', (.62, .42, .16), rough=.35, metal=1.)
    # the cupboard: against the wall at +y, gas ring on top
    H = .86; box((.9, .44, H - .1), (0, 0, .07 + (H - .1) / 2), paint, bevel=.006); box((.86, .4, .07), (0, .01, .035), iron, bevel=.002); box((.96, .5, .034), (0, 0, H - .012), top, bevel=.008)
    for sx in (-1, 1):
        x = sx * .222; y = -.226
        for (w, h, dx, dz) in ((.41, .065, 0, .29), (.41, .065, 0, -.29), (.06, .52, -.175, 0), (.06, .52, .175, 0)): box((w, .02, h), (x + dx, y, .44 + dz), paint, bevel=.004)
        sph(.014, (sx * .05, y - .022, .46), br)
    lathe([(.105, 0), (.112, .006), (.1, .014), (.07, .016), (.055, .03), (.04, .03), (.04, .012), (.001, .012)], (-.18, 0, H + .005), iron, segs=36)
    for k in range(4):
        a = k * math.pi / 2 + .785; tube([(-.18 + .055 * math.cos(a), .055 * math.sin(a), H + .036), (-.18 + .12 * math.cos(a), .12 * math.sin(a), H + .04), (-.18 + .125 * math.cos(a), .125 * math.sin(a), H + .006)], .006, iron)
    tube([(-.29, 0, H + .014), (-.4, .04, H + .014), (-.42, .2, H + .05), (-.42, .235, H + .25)], .007, br); cyl(.012, .03, (-.35, .02, H + .03), br)
    export('cupboard')
    reset(); en = mat('enamel', (.035, .115, .16), rough=.14); iron = mat('iron', (.03, .03, .032), rough=.4); inn = mat('cream', (.75, .7, .58), rough=.2)
    # the kettle
    lathe([(.001, 0), (.1, 0), (.112, .008), (.114, .03), (.104, .075), (.084, .115), (.062, .138), (.054, .142)], (0, 0, 0), en, segs=48)
    lathe([(.0545, 0), (.058, .003), (.052, .012), (.03, .021), (.012, .024), (.008, .03), (.016, .038), (.017, .046), (.01, .053), (.001, .054)], (0, 0, .141), en, segs=36)
    tube([(.085, 0, .055), (.13, 0, .075), (.152, 0, .115), (.178, 0, .145)], .024, en, r2=.0115)
    tube([(-.06, 0, .125), (-.085, 0, .2), (-.045, 0, .255), (.045, 0, .255), (.085, 0, .2), (.06, 0, .125)], .0055, iron, seg=16)
    tube([(-.05, 0, .254), (0, 0, .259), (.05, 0, .254)], .0125, mat('wood', (.1, .05, .025), rough=.4))
    export('kettle')
    reset(); en = mat('mug', (.75, .7, .58), rough=.2); rim = mat('rim', (.03, .06, .12), rough=.2)
    lathe([(.001, .002), (.036, 0), (.04, .004), (.041, .08), (.0385, .08), (.0375, .008), (.001, .007)], (0, 0, 0), en, segs=36)
    bpy.ops.mesh.primitive_torus_add(major_radius=.0398, minor_radius=.0021, location=(0, 0, .0805), major_segments=36, minor_segments=8); o = bpy.context.active_object; o.data.materials.append(rim); bpy.ops.object.shade_smooth()
    tube([(.039, 0, .064), (.066, 0, .06), (.068, 0, .032), (.039, 0, .02)], .0045, rim)
    export('mug')

if __name__ == '__main__':
    todo = sys.argv[1:] or ['coat', 'furniture']
    for k in todo: globals()[k]()
