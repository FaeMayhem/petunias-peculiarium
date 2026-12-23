"""The house's last primitive props, remade with real shapes (23 Dec 2026, Marie: "Scan the house for anything that escaped a
visual upgrade in the same way the attic was"). Used inside each room's own Blender scene (room3d_<room>.py); life size, metres, z up.

  globe            the map room globe: Natural Earth coastlines on aged varnish (tools/globe_map.py), tilted on its axis in a brass
                   meridian ring and a wooden horizon ring, on a turned tripod stand
  ham              a cured ham hung by its shank in a net of twine
  sack             a slumped hessian sack, gathered and tied at the neck, with a stencilled word
  piano_stool      a revolving piano stool: a buttoned, piped velvet seat on a screw column and three turned, splayed legs
  foxglove_spike   a stalk of drooping tubular bells, largest at the bottom, buds at the tip, with leaves
  aconite_spike    wolfsbane: hooded helmet flowers up a stalk
  poppy            a cupped four-petal poppy with a dark heart and a seed head, on a curving stem
  pitcher          a pitcher plant's trumpet: hollow, flared at the lip, a lid leaning over it, veined
  cloche           a 1920s cloche: a deep bell crown, a short brim turned down, a ribbon band and a flat bow
  towel_over_rail  a towel folded over a rail, the two falls hanging at different lengths, a woven stripe near the hem
  mattress         a ticking mattress with rounded edges, a rumpled blanket and a pillow
"""
import math, random, os
import numpy as np
import bpy, bmesh
from mathutils import Vector
from room3d import mat, box, cyl, sph, lathe
import sdf3d as D

HERE = os.path.dirname(os.path.abspath(__file__))

def _sculpt(fn, lo, hi, m, name, step):
    v, f = D.mesh(fn, lo, hi, step); o = D.to_blender(v, f, name); o.data.materials.append(m); return o

def _aim(o, a, b):
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); return o

def _stem(a, b, r, m, verts=8):
    return _aim(cyl(r, (Vector(b) - Vector(a)).length, (0, 0, 0), m, verts=verts), a, b)

def _sheet(name, w, h, nx, ny, fn, m, solid=.004):
    """a cloth-like sheet: grid u in [-w/2, w/2], v in [0, h]; fn(u, v) -> (x, y, z)"""
    bm = bmesh.new(); vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u = -w / 2 + w * i / nx; v = h * j / ny; row.append(bm.verts.new(fn(u, v)))
        vs.append(row)
    uvl = bm.loops.layers.uv.new()
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uvl].uv = (a / nx, b / ny)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    if solid: s = o.modifiers.new('th', 'SOLIDIFY'); s.thickness = solid
    return o

# ------------------------------------------------------------------------------------------------ the globe
def globe(x, y, wood, brass, r=.3, height=1.15):
    m = bpy.data.materials.new('globemap'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'room3d-art', 'globe-map.jpg'))
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32
    try: b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .15
    except Exception: pass
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=96, ring_count=48, location=(x, y, height)); g = bpy.context.active_object
    g.data.materials.append(m); bpy.ops.object.shade_smooth()
    tilt = math.radians(23.4)
    g.rotation_euler = (0, tilt, math.radians(200))            # the Atlantic toward the room
    parts = [g]
    # the brass meridian ring, holding the axis at the tilt; the axis pins at the poles
    bpy.ops.mesh.primitive_torus_add(major_radius=r + .025, minor_radius=.008, major_segments=96, location=(x, y, height), rotation=(math.pi / 2, tilt, 0))
    mr = bpy.context.active_object; mr.scale = (1, 1, 1); mr.data.materials.append(brass); parts.append(mr)
    ax = Vector((math.sin(tilt), 0, math.cos(tilt)))
    for sg in (-1, 1): parts.append(_stem(Vector((x, y, height)) + ax * sg * (r - .01), Vector((x, y, height)) + ax * sg * (r + .05), .006, brass))
    # the horizon ring: a flat wooden band round the globe's middle, with a printed calendar ring on it
    hz = lathe([(r + .03, 0), (r + .085, 0), (r + .085, .018), (r + .03, .018)], (x, y, height - .009), wood, segs=96); parts.append(hz)
    paper = mat('horizonpaper', (.78, .7, .52), rough=.7)
    parts.append(lathe([(r + .035, .0185), (r + .08, .0185), (r + .08, .0195), (r + .035, .0195)], (x, y, height - .009), paper, segs=96))
    # four curved supports from the horizon ring down to a turned column on a tripod of cabriole legs
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p0 = Vector((x + (r + .06) * math.cos(a), y + (r + .06) * math.sin(a), height - .01)); p1 = Vector((x + .07 * math.cos(a), y + .07 * math.sin(a), height - r - .12))
        parts.append(_stem(p0, (p0 + p1) / 2 + Vector((0, 0, -.06)), .012, wood)); parts.append(_stem((p0 + p1) / 2 + Vector((0, 0, -.06)), p1, .012, wood))
    col_top = height - r - .12
    parts.append(lathe([(.07, col_top), (.05, col_top - .05), (.035, col_top - .15), (.05, col_top - .25), (.035, col_top - .35), (.06, .32), (.08, .26), (.05, .22)], (x, y, 0), wood, segs=32))
    for k in range(3):
        a = k * 2 * math.pi / 3 + .3
        k0 = Vector((x + .05 * math.cos(a), y + .05 * math.sin(a), .24)); k1 = Vector((x + .2 * math.cos(a), y + .2 * math.sin(a), .1)); k2 = Vector((x + .3 * math.cos(a), y + .3 * math.sin(a), .03))
        parts += [_stem(k0, k1, .024, wood), _stem(k1, k2, .018, wood), sph(.025, tuple(k2), wood, (1.3, 1.3, .8))]
    return parts

# ------------------------------------------------------------------------------------------------ the ham
def ham(x, y, z_top, quick=False):
    """hung from a hook at z_top: shank up, the round of the leg hanging below"""
    cured = mat('hamcure', (.42, .17, .08), rough=.35, coat=.5)
    try:
        nt = cured.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .15
    except Exception: pass
    def f(P):
        d = D.ell(P, (0, 0, -.34), (.13, .11, .17))                                 # the round of the leg
        d = D.U(d, D.cap(P, (0, 0, -.25), (.0, .015, -.08), .09, .045), .06)        # tapering up to the hock
        d = D.U(d, D.cap(P, (0, .015, -.08), (0, .02, -.01), .03, .026), .02)       # the shank
        d = D.S(d, D.ell(P, (.0, -.11, -.36), (.1, .03, .1)), .03)                  # flattened where it was cut
        return d
    o = _sculpt(f, (-.17, -.15, -.53), (.17, .15, .02), cured, 'ham', .008 if quick else .004)
    o.location = (x, y, z_top)
    bone = mat('hambone', (.8, .74, .6), rough=.5)
    parts = [o, cyl(.018, .025, (x, y + .02, z_top), bone)]
    twine = mat('hamtwine', (.62, .52, .36), rough=.9)
    for k in range(6):                                                              # the net: rings round it and strings down it
        z = z_top - .14 - .065 * k; rr = .055 + .09 * math.sin(min(1, (k + 1) / 5) * math.pi / 2)
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=.0025, major_segments=40, location=(x, y + .01, z)); t = bpy.context.active_object
        t.scale = (1, .85, 1); t.data.materials.append(twine); parts.append(t)
    parts.append(_stem((x, y + .02, z_top), (x, y + .02, z_top + .12), .003, twine))
    return parts

# ------------------------------------------------------------------------------------------------ the sack
def sack(x, y, word, quick=False, h=.6, face=0.):
    hess = mat('hessian', (.52, .43, .3), rough=1, sheen=.5)
    def f(P):
        X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
        r = .23 + .03 * np.sin(Z * 9) - .14 * np.clip((Z - h * .62) / (h * .3), 0, 1) ** 1.4      # full belly, drawn in at the neck
        sl = 1 + .25 * np.clip(1 - Z / (h * .45), 0, 1)                                              # slumped, wider at the floor
        d = np.sqrt((X / sl) ** 2 + (Y / (sl * .8)) ** 2) - r
        d = np.maximum(d, -Z); d = np.maximum(d, Z - h)
        d = d + .006 * np.sin(np.arctan2(Y, X) * 9 + Z * 14)                                       # folds in the cloth
        top = D.cap(P, (0, 0, h - .02), (.02, .01, h + .12), .06, .025)                             # the gathered ear above the tie
        return D.U(d, top, .03)
    o = _sculpt(f, (-.4, -.35, -.01), (.4, .35, h + .16), hess, 'sack', .01 if quick else .005)
    o.location = (x, y, 0); o.rotation_euler = (0, 0, face)
    parts = [o]
    bpy.ops.mesh.primitive_torus_add(major_radius=.06, minor_radius=.008, major_segments=24, location=(x, y, h - .01)); t = bpy.context.active_object
    t.data.materials.append(mat('sacktwine', (.6, .5, .32), rough=.9)); parts.append(t)
    # the stencilled word, painted on the front
    from room3d import text
    c, s_ = math.cos(face), math.sin(face)
    # stencilled on, following the cloth (23 Dec: as a flat plate the first letter sank into the bulge and it read ONE MEAL)
    tx = text(word, (x + .4 * s_, y - .4 * c, h * .42), (math.pi / 2, 0, face), .065, mat('stencil', (.12, .08, .06), rough=1), extrude=0)
    bpy.ops.object.select_all(action='DESELECT'); tx.select_set(True); bpy.context.view_layer.objects.active = tx
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.subdivide(number_cuts=3); bpy.ops.object.mode_set(mode='OBJECT')
    sw = tx.modifiers.new('onto', 'SHRINKWRAP'); sw.target = o; sw.wrap_method = 'PROJECT'; sw.use_project_x = sw.use_project_y = sw.use_project_z = False
    sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = .003
    sw.use_project_z = True                                     # project along the text's own normal (its local z), onto the sack
    parts.append(tx)
    return parts

# ------------------------------------------------------------------------------------------------ the piano stool
def piano_stool(x, y, seat_m, wood, brass, z_seat=.55):
    parts = []
    seat = lathe([(0, 0), (.19, 0), (.2, .02), (.2, .045), (.185, .07), (.12, .085), (0, .088)], (x, y, z_seat - .045), seat_m, segs=64); parts.append(seat)
    bpy.ops.mesh.primitive_torus_add(major_radius=.2, minor_radius=.007, major_segments=64, location=(x, y, z_seat - .025)); t = bpy.context.active_object
    t.data.materials.append(seat_m); parts.append(t)                                                     # the piping
    btn = mat('stoolbutton', (.18, .02, .04), rough=.5, sheen=.6)
    for k in range(7):                                                                                   # buttons, one in the middle and a ring
        a = k * 2 * math.pi / 6; rr = 0 if k == 6 else .09
        parts.append(sph(.009, (x + rr * math.cos(a), y + rr * math.sin(a), z_seat + .04 - (.004 if rr else 0)), btn, (1, 1, .5)))
    parts.append(lathe([(.11, 0), (.12, .02), (.1, .035)], (x, y, z_seat - .08), wood, segs=40))
    parts.append(cyl(.022, .16, (x, y, z_seat - .16), brass, verts=16))                                  # the revolving screw
    for k in range(10): parts.append(cyl(.026, .006, (x, y, z_seat - .23 + k * .015), brass, verts=16))
    parts.append(lathe([(.06, 0), (.07, .03), (.05, .06), (.06, .1), (.045, .14)], (x, y, z_seat - .38), wood, segs=32))
    for k in range(3):
        a = k * 2 * math.pi / 3 + .5
        k0 = Vector((x + .05 * math.cos(a), y + .05 * math.sin(a), z_seat - .33)); k1 = Vector((x + .2 * math.cos(a), y + .2 * math.sin(a), .04))
        parts.append(_stem(k0, k1, .022, wood)); parts.append(sph(.028, tuple(k1 - Vector((0, 0, .01))), brass, (1, 1, .8)))   # glass-ball-and-claw feet, in brass
    return parts

# ------------------------------------------------------------------------------------------------ glasshouse flowers
def foxglove_spike(base, top, bell_m, inside_m, stem_m, rnd, n=14, lean=(0, -1)):
    base = Vector(base); top = Vector(top); parts = [_stem(base, top, .007, stem_m)]
    bell = None
    for j in range(n):
        u = j / (n - 1); p = base.lerp(top, .25 + .72 * u); sz = (1 - .65 * u)
        if u > .82:                                                                            # tight buds at the tip
            parts.append(sph(.012 * sz + .004, tuple(p + Vector((lean[0], lean[1], 0)) * .01), bell_m, (1, 1, 1.5))); continue
        a = math.atan2(lean[1], lean[0]) + rnd.uniform(-.7, .7)
        dirv = Vector((math.cos(a), math.sin(a), -.9)).normalized()
        L = .05 * sz + .012
        b = lathe([(0, 0), (.006, 0), (.013 * sz + .006, L * .55), (.017 * sz + .008, L * .92), (.02 * sz + .009, L)], (0, 0, 0), bell_m, segs=14)
        b.location = p + Vector((math.cos(a), math.sin(a), 0)) * .008
        b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dirv); parts.append(b)
        sp = sph(.012 * sz + .004, tuple(b.location + dirv * L * .95), inside_m, (1, 1, .25))
        sp.rotation_mode = 'QUATERNION'; sp.rotation_quaternion = b.rotation_quaternion; parts.append(sp)
    return parts

def aconite_spike(base, top, fl_m, stem_m, rnd, n=9):
    base = Vector(base); top = Vector(top); parts = [_stem(base, top, .006, stem_m)]
    for j in range(n):
        u = j / (n - 1); p = base.lerp(top, .35 + .62 * u); sz = 1 - .5 * u; a = rnd.uniform(0, 6.28)
        c = p + Vector((math.cos(a), math.sin(a), 0)) * .015
        parts.append(_stem(p, c, .002, stem_m))
        parts.append(sph(.016 * sz, tuple(c + Vector((0, 0, .012 * sz))), fl_m, (.8, .8, 1.35)))       # the helmet
        h = sph(.013 * sz, tuple(c + Vector((math.cos(a), math.sin(a), 0)) * .01), fl_m, (1.2, .6, .5)); parts.append(h)   # its lower lip
    return parts

def poppy(base, head, petal_m, heart_m, stem_m, rnd):
    base = Vector(base); head = Vector(head); mid = base.lerp(head, .5) + Vector((rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), 0))
    parts = [_stem(base, mid, .004, stem_m), _stem(mid, head, .004, stem_m)]
    for k in range(4):
        a = k * math.pi / 2 + rnd.uniform(-.2, .2)
        def fn(u, v, a=a):
            th = a + u * 2.6; rr = .012 + v * .9; z = .015 + v * .55 - (v * 1.2) ** 2 * .3
            return (head.x + rr * math.cos(th), head.y + rr * math.sin(th), head.z + z)
        parts.append(_sheet('petal', .55, .05, 8, 6, fn, petal_m, .0015))
    parts.append(sph(.012, tuple(head + Vector((0, 0, .02))), heart_m, (1, 1, .7)))
    parts.append(cyl(.013, .003, tuple(head + Vector((0, 0, .03))), heart_m, verts=12))              # the seed head's stigma disc
    return parts

def pitcher(base, h, m, lid_m, tilt=(0, 0)):
    p = lathe([(0, 0), (.015, 0), (.02, h * .3), (.028, h * .75), (.032, h * .92), (.04, h), (.034, h), (.027, h * .92), (.022, h * .75), (.014, h * .3), (.0, h * .05)],
              (0, 0, 0), m, segs=24)
    p.location = base; p.rotation_euler = (tilt[0], tilt[1], 0)
    lid = sph(.03, (0, 0, 0), lid_m, (1, .8, .15)); lid.parent = p; lid.location = (0, -.025, h + .04); lid.rotation_euler = (-.9, 0, 0)
    return [p, lid]

# ------------------------------------------------------------------------------------------------ Penelope's cloche
def cloche(x, y, z, felt, band, tilt=(.25, 0, 0)):
    crown = lathe([(0, .17), (.05, .168), (.09, .155), (.115, .12), (.125, .07), (.13, .02), (.15, .0), (.165, -.025), (.16, -.03), (.135, -.005), (.12, .02), (.11, .07), (.1, .12), (.07, .15), (0, .16)],
                  (x, y, z), felt, segs=64)
    crown.rotation_euler = tilt
    rib = lathe([(.128, .02), (.131, .03), (.131, .055), (.126, .06)], (0, 0, 0), band, segs=64); rib.parent = crown
    bow = [box((.05, .018, .03), (0, 0, 0), band, .006), box((.05, .018, .03), (0, 0, 0), band, .006)]
    for k, b in enumerate(bow): b.parent = crown; b.location = (.125, -.02 + .04 * k, .04); b.rotation_euler = (0, 0, .5 - k)
    return [crown, rib] + bow

# ------------------------------------------------------------------------------------------------ towels
def towel_over_rail(x, y, z, w, front_len, back_len, m, stripe_m, face=0., seed=1):
    """folded over a horizontal rail at height z (the rail runs along the towel's width); face turns it about z.
    n is the direction out from the wall: the front fall hangs on the room side, the back fall against the wall"""
    c, s = math.cos(face), math.sin(face)
    def P(u, n, zz): return (x + u * c - n * s, y + u * s + n * c, zz)
    def front(u, v): k = v / front_len; return P(u, -.024 - .02 * k - .012 * k * (.5 + .5 * math.sin(u * 38 + seed * 2)), z + .02 - v + .01 * k * math.sin(u * 19 + seed))
    def back(u, v): return P(u, .024, z + .02 - v)
    def top(u, v): a = v / .05 * math.pi; return P(u, -.024 * math.cos(a), z + .02 + .022 * math.sin(a))
    parts = [_sheet('towelf', w, front_len, 12, 20, front, m, .006), _sheet('towelb', w, back_len, 12, 12, back, m, .006), _sheet('towelt', w, .05, 12, 6, top, m, .006)]
    parts.append(_sheet('towelstripe', w * 1.01, .035, 12, 2, lambda u, v: (lambda p: (p[0] + .003 * s, p[1] - .003 * c, p[2]))(front(u, front_len - .09 + v)), stripe_m, .007))
    return parts

# ------------------------------------------------------------------------------------------------ a bed made up
def mattress(cx, cy, w, L, z0, thick, tick_m, blanket_m, pillow_m, seed=1, head=1):
    """a mattress along y with rounded edges, a rumpled blanket over most of it that falls over the side, a pillow at +y"""
    rnd = random.Random(seed); parts = [box((w, L, thick), (cx, cy, z0 + thick / 2), tick_m, thick * .35)]
    top = z0 + thick
    def fn(u, v):
        # u across the bed, v from the foot; drape over both long edges, rumples
        hw = w / 2; over = abs(u) - hw
        z = top + .03 + .012 * math.sin(v * 9 + seed) * math.cos(u * 7) + .01 * math.sin(v * 23 + u * 5)
        xx = u
        if over > 0: xx = math.copysign(hw + .03, u); z = top + .02 - over
        return (cx + xx, cy - head * (L / 2 - .05 - v), z)
    parts.append(_sheet('blanket', w + .5, L * .72, 30, 30, fn, blanket_m, .008))
    pl = sph(1, (cx, cy + head * (L / 2 - .25), top + .07), pillow_m, (w * .38, .2, .07)); parts.append(pl)
    return parts
