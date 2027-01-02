"""Clothes on pegs, hung by letting them fall (2 Jan 2027; Marie of the laboratory's first coat and gloves: "look like water balloons again"). Each is cut flat, front and back sewn together along the seams,
pinned where the peg holds it, and dropped with Blender's cloth until it hangs still against the wall. The gloves are MakeHuman's own hands (CC0), a size up, in leather.
Everything is made facing +x, the wall at x = 0, its peg at (x, 0, 0); move it with place().
"""
import math, random
import numpy as np
from roombake import *                     # noqa
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC
PI = math.pi; PAT = {}

def _inside(P, x, y):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
        j = i
    return c

def sewn(outline, m, step=.014, gap=.018, open_=lambda y, z: False, name='garment', one=False, depth=None):
    """front and back cut to one outline (y across, z up) and joined round the edge, except where open_ says so; one = a single sheet"""
    ys = [p[0] for p in outline]; zs = [p[1] for p in outline]; ny, nz = int((max(ys) - min(ys)) / step) + 2, int((max(zs) - min(zs)) / step) + 2; Y0, Z0 = min(ys) - step / 2, min(zs) - step / 2; ins = np.array([[_inside(outline, Y0 + i * step, Z0 + j * step) for i in range(ny + 1)] for j in range(nz + 1)]); V, F, idx, UV = [], [], {}, {}
    cell = [(i, j) for j in range(nz) for i in range(ny) if ins[j][i] and ins[j][i + 1] and ins[j + 1][i] and ins[j + 1][i + 1]]; use = {(i + a, j + b) for i, j in cell for a in (0, 1) for b in (0, 1)}; cs = set(cell); rim = {(i, j) for i, j in use if not all((i + a, j + b) in cs for a in (-1, 0) for b in (-1, 0))}
    def vid(i, j, side):
        y, z = Y0 + i * step, Z0 + j * step; seam = (i, j) in rim and not open_(y, z); k = (i, j, 0 if seam or one else side)
        if k not in idx: idx[k] = len(V); V.append(((gap * (0 if seam else side) if not one else 0) + (depth(y, z) if depth else 0), y, z)); UV[idx[k]] = (y / .5, z / .5)
        return idx[k]
    for side in ((1,) if one else (1, -1)):
        for i, j in cell: q = [vid(i, j, side), vid(i + 1, j, side), vid(i + 1, j + 1, side), vid(i, j + 1, side)]; F.append(q if side > 0 else q[::-1])
    for (i, j, sd), v in idx.items():                                       # the cut edge runs along the line of the pattern, not in steps
        if (i, j) not in rim: continue
        p = Vector((V[v][1], V[v][2])); best = None
        for a, b in zip(outline, outline[1:] + outline[:1]): a, b = Vector(a), Vector(b); t = max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared))); q = a + (b - a) * t; best = q if best is None or (q - p).length < (best - p).length else best
        if (best - p).length < step * 1.6: V[v] = (V[v][0], best.x, best.y)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); l = me.uv_layers.new(name='UVMap'); PAT[name] = (Y0, Z0, step, idx)
    for p in me.polygons: p.use_smooth = True; [setattr(l.data[li], 'uv', UV[me.loops[li].vertex_index]) for li in p.loop_indices]
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def fall(o, pin, frames=90, stiff=12., bend=.6, mass=.3, wall_=True, solids=(), selfc=True, damp=8., shrink=0.):
    """let it drop: pin(co) -> how firmly (0..1) each point is held"""
    col = bpy.context.collection; was = [q for q in col.objects if q is not o and q not in solids]; [col.objects.unlink(q) for q in was]; sc = bpy.context.scene; g = o.vertex_groups.new(name='pin')
    for v in o.data.vertices:
        w = pin(v.co)
        if w > 0: g.add([v.index], w, 'REPLACE')
    md = o.modifiers.new('cloth', 'CLOTH'); s = md.settings; s.quality = 7; s.mass = mass; s.tension_stiffness = s.compression_stiffness = s.shear_stiffness = stiff; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = damp; s.bending_damping = .8; s.air_damping = 2.; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.shrink_min = shrink; c = md.collision_settings; c.use_collision = True; c.collision_quality = 3; c.distance_min = .003; c.use_self_collision = selfc; c.self_distance_min = .0035; extra = []
    if wall_: bpy.ops.mesh.primitive_cube_add(size=1, location=(-.05, 0, -.7)); w = bpy.context.active_object; w.scale = (.1, 3, 3); extra.append(w)
    for q in extra + list(solids): k = q.modifiers.new('col', 'COLLISION'); q.collision.thickness_outer = .004; q.collision.cloth_friction = 12
    sc.frame_start = 1; sc.frame_end = frames; md.point_cache.frame_start = 1; md.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); o.vertex_groups.clear(); o.data = me; [bpy.data.objects.remove(q) for q in extra]; [q.modifiers.remove(q.modifiers['col']) for q in solids]; sc.frame_set(1); [col.objects.link(q) for q in was]
    for p in me.polygons: p.use_smooth = True
    return o

def finish_cloth(o, thick=.0022, sub=1, most=None):
    bpy.context.view_layer.objects.active = o; [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True)
    if sub: o.modifiers.new('s', 'SUBSURF').levels = sub; bpy.ops.object.modifier_apply(modifier='s')
    if thick: k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = thick; k.offset = 0; bpy.ops.object.modifier_apply(modifier='t')
    if most: PM.few(o, most)
    return o

def worn(o, name, side=1):
    """where a place on the flat pattern (y, z) has got to now that the cloth has fallen: at(y, z, lift)"""
    Y0, Z0, st, idx = PAT[name]; P = [v.co.copy() for v in o.data.vertices]; N = [v.normal.copy() for v in o.data.vertices]; g = lambda i, j: idx.get((i, j, side), idx.get((i, j, 0)))
    def at(y, z, d=0.):
        a, b = (y - Y0) / st, (z - Z0) / st; i, j = int(math.floor(a)), int(math.floor(b)); u, v = a - i, b - j; q = [(g(i, j), (1 - u) * (1 - v)), (g(i + 1, j), u * (1 - v)), (g(i, j + 1), (1 - u) * v), (g(i + 1, j + 1), u * v)]; q = [(k, w + 1e-6) for k, w in q if k is not None]
        if not q: return None
        W = sum(w for _, w in q); p = sum((P[k] * w for k, w in q), Vector()) / W; n = sum((N[k] * w for k, w in q), Vector()); n = n.normalized() if n.length > 1e-6 else Vector((1, 0, 0)); return p + n * d
    return at

def _tree(o):
    from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])

def coat(m, button, x=.045, seed=1, most=5200):
    """a doctor's long holland coat, hung by the loop inside its collar"""
    half = [(.0, .0), (.075, .01), (.13, -.02), (.235, -.07), (.285, -.14), (.335, -.42), (.365, -.70), (.285, -.715), (.235, -.45), (.205, -.3), (.22, -.6), (.262, -1.18), (.0, -1.18)]; out = half + [(-a, b) for a, b in half[::-1][1:-1]]
    o = sewn(out, m, .0155, .02, lambda y, z: z < -1.15 or (z > -.03 and abs(y) < .085) or (abs(y) > .26 and z < -.68), 'coat'); rn = random.Random(seed)
    for v in o.data.vertices: v.co.x += x + .03 + .006 * math.sin(v.co.y * 31) + .004 * rn.uniform(-1, 1)
    def pin(p): return 1. if p.z > -.028 and abs(p.y) < .03 and p.x < x + .03 else 0.
    fall(o, pin, 110, 9., .35, .32); t = _tree(o); L = []; on = lambda y, z, d: (lambda h: h[0] + Vector((d, 0, 0)) if h[0] else None)(t.ray_cast(Vector((1, y, z)), Vector((-1, 0, 0))))
    at = worn(o, 'coat')
    def strip(pts, w, name): Q = [q for q in pts if q]; L.append(CH.tube([tuple(q) for q in Q], [w] * 3, m, 5, name)) if len(Q) > 3 else None
    strip([at(.022, z, .0022) for z in np.linspace(-.27, -1.16, 60)], .003, 'frontedge'); strip([at(-.03, z, .001) for z in np.linspace(-.27, -1.14, 60)], .0013, 'stitch')
    for z in (-.3, -.44, -.58, -.72): q = at(-.004, z, .0045); q and L.append(PM.ico(.0095, tuple(q), button, 2, (.5, 1, 1)))
    for s in (-1, 1):                                                       # the collar and lapels, sewn on and lying open; a pocket on each side, a cuff on each sleeve
        L.append(PC._grid('lapel', 22, 6, lambda u, v, s=s: at(s * (.022 + .016 * (1 - u) + (.078 + .018 * math.sin(min(1, u * 1.4) * PI)) * (1 - u) ** .5 * v), -.03 - .235 * u, .0045 + .006 * math.sin(v * PI)) or Vector((x, 0, -.03)), m, thick=.002, out=(1, 0, 0)))
        L.append(PC._grid('pocket', 10, 10, lambda u, v, s=s: at(s * (.07 + .11 * u), -.66 - .14 * v, .004 + .006 * (1 - v) * math.sin(u * PI)) or Vector((x, 0, -.7)), m, thick=.002, out=(1, 0, 0)))
        L.append(PC._grid('cuffturn', 8, 4, lambda u, v, s=s: at(s * (.288 + .068 * u), -.64 - .055 * v, .004) or Vector((x, 0, -.6)), m, thick=.002, out=(1, 0, 0)))
    finish_cloth(o, .002, 1, most); return [o] + L

def apron(m, x=.045, most=2200):
    """a leather apron hung by its neck strap: stiff, creased where it has been folded, its waist ties dangling"""
    half = [(0, -.2), (.12, -.2), (.13, -.3), (.235, -.44), (.245, -.95), (.2, -1.0), (0, -1.0)]; o = sewn(half + [(-a, b) for a, b in half[::-1][1:-1]], m, .02, 0, name='apron', one=True, depth=lambda y, z: x + .012 + .012 * math.sin(y * 24 + z * 3))
    fall(o, lambda p: 1. if p.z > -.225 and abs(abs(p.y) - .1) < .016 else 0., 70, 25., 9., .9, selfc=False); t = _tree(o); P = [v.co for v in o.data.vertices]; c = [max((p for p in P if p.y * s > .06), key=lambda p: p.z).copy() for s in (-1, 1)]; L = [CH.tube(CH.smooth([tuple(c[0]), (x + .012, -.055, -.07), (x + .008, -.008, .008), (x + .008, .008, .008), (x + .012, .055, -.07), tuple(c[1])], 6), [.0045] * 3, m, 6, 'neckstrap')]
    on = lambda y, z, d: (lambda h: h[0] + Vector((d, 0, 0)) if h[0] else Vector((x + .03, y, z)))(t.ray_cast(Vector((1, y, z)), Vector((-1, 0, 0)))); L.append(PC._grid('apronpocket', 10, 8, lambda u, v: on((u - .5) * .22, -.56 - .15 * v, .004 + .006 * (1 - v) * math.sin(u * PI)), m, thick=.003, out=(1, 0, 0)))
    for s in (-1, 1): e = max((p for p in P if abs(p.z + .46) < .05), key=lambda p: p.y * s).copy(); L.append(CH.tube(CH.smooth([tuple(e), (e.x + .006, e.y + s * .018, e.z - .05), (e.x + .01, e.y + s * .012, e.z - .2), (e.x + .004, e.y + s * .02, e.z - .36)], 6), [.0035, .0035, .003], m, 5, 'tie'))
    finish_cloth(o, .0035, 1, most); return [o] + L

def gauntlets(m, clip, x=.05, most=2600):
    """a pair of long leather gloves, pegged up by their cuffs, the fingers hanging as the hand left them"""
    import mh_body as MB, props_automaton as AU; b = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1}, 'gloves'); A = b.arm.pose.bones; up_ = bpy.context.view_layer.update; up_(); rn = random.Random(4)
    for s_, S in (('L', 1), ('R', -1)):
        for k in range(1, 6):
            for j in (1, 2, 3):
                pb = A['finger%d-%d.%s' % (k, j, s_)]; K5, K2 = A['finger5-1.' + s_].head, A['finger2-1.' + s_].head; ac = (K5 - K2).normalized(); M = pb.matrix.copy(); pb.matrix = Matrix.Translation(pb.head) @ Matrix.Rotation(math.radians((9 + 5 * k * (j > 1) * .6 + rn.uniform(-4, 6)) * (-S if k > 1 else -S * .4)), 4, ac) @ Matrix.Translation(-pb.head) @ M; up_()
    ob = b.obj; bpy.context.view_layer.objects.active = ob; [q.select_set(False) for q in bpy.context.selected_objects]; ob.select_set(True); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(ob.modifiers)]; ob.parent = None; L = []
    for s_, S in (('L', 1), ('R', -1)):
        w, e = A['wrist.' + s_].head.copy(), A['lowerarm01.' + s_].head.copy(); d = (w - e).normalized(); ac = (A['finger5-1.' + s_].head - A['finger2-1.' + s_].head).normalized(); near = lambda p: (p - e - d * (p - e).dot(d)).length < .11
        q = ob.copy(); q.data = ob.data.copy(); q.name = 'gauntlet'; bpy.context.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (near(f.calc_center_median()) and (f.calc_center_median() - w).dot(d) > -.2)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); 
        for _ in range(7): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update(); nr = ac.cross(d).normalized(); R_ = Matrix((nr, ac, -d)); R_ = Matrix((nr * (1 if Matrix((nr, ac, -d)).determinant() > 0 else -1), ac, -d))
        for v in bm.verts:
            t = (v.co - w).dot(d); v.co += v.normal * (.0088 + .001 * math.sin(v.co.x * 400 + v.co.z * 300)); p = R_ @ (v.co - w)
            if t < .02: k = min(1, (.02 - t) / .2); p.x *= 1 + .9 * k ** .8; p.y *= 1 + 1.0 * k ** .8; p += Vector((math.sin(p.z * 130 + p.y * 30) * .0022, 0, 0)) * (1 - k)
            if p.x < 0: p.x *= .8                                            # the back of an empty glove lies flat to the wall
            p.x *= .86; v.co = p
        zt = max(v.co.z for v in bm.verts); [setattr(v, 'co', v.co * 1.1 + Vector((x + .012, S * .085, -zt * 1.1 - .035))) for v in bm.verts]; bm.to_mesh(q.data); bm.free(); q.data.materials.clear(); q.data.materials.append(m); q.vertex_groups.clear(); q.matrix_world = Matrix.Rotation(S * .05, 4, 'X'); tx = bpy.data.textures.get('glovecrease') or bpy.data.textures.new('glovecrease', 'CLOUDS'); tx.noise_scale = .022; bpy.context.view_layer.objects.active = q; [z.select_set(False) for z in bpy.context.selected_objects]; q.select_set(True); q.modifiers.new('s', 'SUBSURF').levels = 2; dm = q.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = .0065; dm.mid_level = .55; k = q.modifiers.new('t', 'SOLIDIFY'); k.thickness = .0022; k.offset = -1; [bpy.ops.object.modifier_apply(modifier=z.name) for z in list(q.modifiers)]; [setattr(p, 'use_smooth', True) for p in q.data.polygons]; PM.few(q, most); L.append(q)
        L += [box((.03, .012, .06), (x + .012, S * .085, -.028), clip, .002), PM.rod((x + .012, S * .085, -.0), (x + .006, S * .03, .012), .0022, clip, 6)]
    bpy.data.objects.remove(ob); bpy.data.objects.remove(b.arm); return L
