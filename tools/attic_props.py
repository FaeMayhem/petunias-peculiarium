"""The attic's things, remade with real shapes (23 Dec 2026, Marie: "items in the attic could be brought up to a more realistic
texture and shape. I don't believe it's been redone"). They were spheres, cones and plain lathes from the first 3D pass (16 Dec).
Used by tools/room3d_attic.py inside its own Blender scene; everything is life size in metres, z up.

  bones_figure   Mr. Bones: a classroom skeleton on an iron stand, sculpted bone by bone (the skull, pelvis, long bones and feet
                 from props3d / props_anatomy; spine, ribcage and hands here), hung from a hook through the top of the skull
  raven_mount    the stuffed raven: a sculpted raven with a heavy beak, a ruff of throat hackles and long folded wings, on a
                 branch set into a turned walnut base, as a taxidermist would have mounted it
  rocking_horse  a carved Victorian rocking horse: dappled grey paint, flared nostrils, a real horsehair mane and tail, a red
                 leather saddle and bridle, on two long bow rockers joined by turned stretchers
  pleated_lathe  a lathe with gathered folds that deepen toward the hem, for the dresses
  plume          a curled ostrich feather: a quill with a fringe of soft barbs
  hatbox         a round pasteboard hatbox with an overlapping lid, papered, with a cord handle
  trunk          a domed steamer trunk: canvas-covered, wooden slats, brass corners and lock, leather handles
"""
import math, random
import numpy as np
import bpy
from mathutils import Vector
from room3d import mat, box, cyl, sph, lathe
import sdf3d as D

def _sculpt(fn, lo, hi, m, name, step):
    v, f = D.mesh(fn, lo, hi, step); o = D.to_blender(v, f, name); o.data.materials.append(m); return o

def _rot(P, axis, deg):
    a = math.radians(-deg); c, s = math.cos(a), math.sin(a); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    if axis == 'x': return np.stack([X, c * Y - s * Z, s * Y + c * Z], -1)
    if axis == 'y': return np.stack([c * X + s * Z, Y, -s * X + c * Z], -1)
    return np.stack([c * X - s * Y, s * X + c * Y, Z], -1)

def _chain(P, pts, r0, r1=None, k=.006):
    r1 = r0 if r1 is None else r1; n = len(pts) - 1; d = None
    for i in range(n):
        e = D.cap(P, pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n); d = e if d is None else D.U(d, e, k)
    return d

def _aim(o, a, b):
    """stand an object that runs along its own z (centred on 0) between points a and b"""
    a, b = Vector(a), Vector(b); d = b - a
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o

def _place(objs, x, y, face, z=0.):
    """turn a group made facing -y at the origin to face angle `face` (radians about z) and move it to x, y"""
    c, s = math.cos(face), math.sin(face)
    for o in objs:
        o.rotation_mode = 'QUATERNION'; q0 = o.rotation_quaternion.copy() if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()
        lx, ly, lz = o.location
        o.location = (x + lx * c - ly * s, y + lx * s + ly * c, z + lz)
        from mathutils import Quaternion
        o.rotation_quaternion = Quaternion((0, 0, 1), face) @ q0
    return objs

# ------------------------------------------------------------------------------------------------ Mr. Bones
def bone_m():
    m = mat('bonefig', (.74, .66, .5), rough=.5, sheen=.1, coat=.2)
    b = m.node_tree.nodes.get('Principled BSDF')
    try: b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.01, .005, .003)
    except Exception: pass
    return m

def longbone(L, r, name, m, step, ends=('ball', 'condyles')):
    def f(P):
        d = _chain(P, [(0, 0, -L / 2 + .02), (.004, 0, 0), (0, 0, L / 2 - .02)], r, r * .9, k=.01)
        for kind, z, sg in ((ends[0], L / 2, 1), (ends[1], -L / 2, -1)):
            if kind == 'ball': d = D.U(d, D.ell(P, (-.01, 0, z - sg * .014), (.023, .021, .022)), .012)
            elif kind == 'condyles': d = D.U(d, D.U(D.ell(P, (-.014, 0, z - sg * .014), (.017, .021, .017)), D.ell(P, (.014, 0, z - sg * .014), (.017, .021, .017)), .006), .012)
            elif kind == 'plateau': d = D.U(d, D.ell(P, (0, 0, z - sg * .014), (.033, .025, .015)), .014)
            elif kind == 'knob': d = D.U(d, D.ell(P, (0, 0, z - sg * .009), (r * 1.7, r * 1.5, .013)), .008)
        return d
    return _sculpt(f, (-.05, -.04, -L / 2 - .025), (.05, .04, L / 2 + .025), m, name, step)

def _skull(m, step):
    import props3d
    def f(P): return props3d.skull_sdf(P, True)
    o = _sculpt(f, (-.09, -.12, -.12), (.09, .14, .13), m, 'skull', step)
    dark = mat('fig_socket', (.04, .03, .02), rough=.9)
    eyes = [sph(.019, (sx * .033, -.072, 0), dark, scale=(1, .6, .95)) for sx in (-1, 1)]
    return [o] + eyes

def _spine(m, step):
    """24 vertebrae from the neck to the sacrum, in their S-curve, each with its processes"""
    def f(P):
        d = None
        for k in range(24):
            t = k / 23; z = .62 - k * .026; r = .009 + .011 * t
            y = .025 * math.sin(t * math.pi * 1.6 - .3)                                         # the curves of neck, back and loins
            e = D.ell(P, (0, y, z), (r * 1.35, r * 1.05, .0095 + .002 * t))
            e = D.U(e, D.cap(P, (-r * 2.2, y + .012, z), (r * 2.2, y + .012, z), .0035), .004)   # transverse processes
            e = D.U(e, D.cap(P, (0, y + .01, z), (0, y + .035 + .01 * t, z - .012), .004), .004)   # spinous process
            d = e if d is None else D.U(d, e, .0006)
        return d
    return _sculpt(f, (-.06, -.04, -.02), (.06, .09, .66), m, 'spine', step)

def _ribcage(m, step):
    def f(P):
        d = D.cap(P, (0, -.095, .18), (0, -.1, .02), .011)                                       # sternum
        d = D.U(d, D.ell(P, (0, -.092, .19), (.022, .008, .016)), .005)
        for k in range(10):
            z = .2 - k * .024; w = .07 + .075 * math.sin(min(1, (k + 2) / 7) * math.pi / 2); dep = .095 + .02 * min(1, k / 6); dr = .04 + .006 * k
            for sg in (-1, 1):
                pts = [(sg * .015, .065, z + .025), (sg * w * .85, .05, z + .005), (sg * w, .0, z - dr * .7), (sg * w * .7, -dep * .85, z - dr * 1.3),
                       (sg * w * .35, -dep * .97, z - dr * .9), (sg * .028, -dep, z - .01 * k)]
                d = D.U(d, _chain(P, pts, .0052, .0042, k=.005), .003)
        return d
    return _sculpt(f, (-.17, -.12, -.12), (.17, .09, .25), m, 'ribcage', step)

def _hand(m, step, sg):
    """a hand hanging down: palm bones and jointed fingers, a little curled"""
    def f(P):
        d = D.ell(P, (0, 0, -.015), (.024, .012, .016))                                          # the wrist bones
        for i, x in enumerate((-.022, -.008, .006, .02)):
            p0 = np.array([x * .6, 0, -.025]); p1 = np.array([x, -.004, -.09])
            d = D.U(d, D.cap(P, tuple(p0), tuple(p1), .0045, .004), .003)
            q = p1
            for j, L in enumerate((.04, .026, .02)):
                n = q + np.array([0, -.006 * (j + 1), -L]); d = D.U(d, D.cap(P, tuple(q), tuple(n), .0038 - j * .0006), .0015); q = n
        th = [np.array([sg * .022, -.01, -.03]), np.array([sg * .04, -.025, -.065]), np.array([sg * .046, -.035, -.095])]
        for a, b in zip(th, th[1:]): d = D.U(d, D.cap(P, tuple(a), tuple(b), .0045), .002)
        return d
    return _sculpt(f, (-.07, -.07, -.19), (.07, .03, .01), m, 'hand', step)

def _foot(m, step):
    def f(P):
        d = D.ell(P, (0, .03, .02), (.02, .03, .02))                                              # heel and talus
        d = D.U(d, D.ell(P, (0, -.02, .025), (.035, .045, .018)), .012)                           # the arch
        for k, x in enumerate((-.03, -.014, 0, .014, .028)):
            r = .0065 if k == 0 else .0048
            d = D.U(d, D.cap(P, (x * .7, -.05, .02), (x, -.12, .008), r, r * .85), .003)
            d = D.U(d, D.cap(P, (x, -.12, .008), (x * 1.05, -.15 + .006 * k, .005), r * .8, r * .6), .002)
        return d
    return _sculpt(f, (-.06, -.18, -.01), (.06, .07, .05), m, 'foot', step)

def _pelvis(m, step):
    def f(P):
        d = None
        for sg in (-1, 1):
            w = D.ell(_rot(_rot(P - np.array([sg * .09, .01, .04], np.float32), 'z', -sg * 38), 'y', sg * 28), (0, 0, 0), (.07, .017, .065))
            w = D.S(w, D.ell(_rot(_rot(P - np.array([sg * .08, -.008, .046], np.float32), 'z', -sg * 38), 'y', sg * 28), (0, 0, 0), (.056, .013, .053)), .006)
            ring = D.ell(P, (sg * .053, -.03, -.06), (.042, .021, .04)); ring = D.S(ring, D.ell(P, (sg * .06, -.027, -.064), (.021, .04, .022)), .004)
            sock = D.ell(P, (sg * .093, -.016, -.03), (.023, .026, .023)); sock = D.S(sock, D.ell(P, (sg * .108, -.03, -.03), (.016, .016, .016)), .003)
            e = D.U(D.U(w, ring, .025), sock, .015); d = e if d is None else D.U(d, e, .005)
        d = D.U(d, D.ell(P, (0, .027, 0), (.04, .024, .066)), .012)                               # sacrum
        return d
    return _sculpt(f, (-.19, -.08, -.15), (.19, .08, .13), m, 'pelvis', step)

def bones_figure(x, y, face, iron, quick=False):
    """Mr. Bones, life size (about 1.7 m), hanging from the hook of an iron stand, facing angle `face` (0 = facing -y)"""
    m = bone_m(); st = .006 if quick else .0032
    parts = []
    # the stand: a heavy iron foot on casters, an upright, a gallows arm and the hook into the skull
    parts.append(lathe([(.24, 0), (.24, .03), (.2, .05), (.05, .08), (.03, .12), (0, .12)], (0, .12, 0), iron, segs=40))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4; parts.append(sph(.025, (.2 * math.cos(a), .12 + .2 * math.sin(a), .025), iron))
    parts.append(cyl(.014, 1.84, (0, .12, .92), iron, verts=16))
    parts.append(_aim(cyl(.01, .13, (0, 0, 0), iron, verts=12), (0, .12, 1.83), (0, .02, 1.83)))
    parts.append(cyl(.004, .06, (0, .02, 1.8), iron, verts=8))
    # skull, its crown just under the hook; jaw wired on
    for o in _skull(m, st * .7): o.location = Vector(o.location) + Vector((0, .0, 1.66)); parts.append(o)
    sp = _spine(m, st * .8); sp.location = (0, .03, .92); parts.append(sp)                    # from the pelvis (z .92) up to the neck
    rc = _ribcage(m, st * .8); rc.location = (0, .02, 1.2); parts.append(rc)
    pv = _pelvis(m, st); pv.location = (0, .0, .95); parts.append(pv)
    parts.append(box((.3, .022, .018), (0, -.03, 1.465), m, .008))                             # collarbones, as one bar where they meet
    for sg in (-1, 1):
        parts.append(sph(.05, (sg * .17, .03, 1.44), m, (.5, .9, .7)))                         # shoulder blades
        sh, el, wr = (sg * .19, 0, 1.44), (sg * .22, .03, 1.15), (sg * .23, -.01, .9)
        parts.append(_aim(longbone(.3, .011, 'humerus', m, st), sh, el))
        ul = longbone(.25, .008, 'forearm', m, st, ('knob', 'knob')); _aim(ul, el, wr); ul.location.x -= sg * .008; parts.append(ul)
        ra = longbone(.24, .007, 'forearm2', m, st, ('knob', 'knob')); _aim(ra, el, wr); ra.location.x += sg * .01; parts.append(ra)
        hd = _hand(m, st * .6, sg); hd.location = Vector(wr) + Vector((0, 0, -.005)); parts.append(hd)
        hp, kn, an = (sg * .095, -.015, .9), (sg * .1, -.005, .5), (sg * .1, .01, .09)
        parts.append(_aim(longbone(.43, .013, 'femur', m, st), hp, kn))
        parts.append(_aim(longbone(.39, .013, 'tibia', m, st, ('plateau', 'knob')), kn, an))
        fb = longbone(.36, .006, 'fibula', m, st, ('knob', 'knob')); _aim(fb, kn, an); fb.location.x += sg * .025; parts.append(fb)
        parts.append(sph(.022, (sg * .1, -.03, .5), m, (1, .5, 1.1)))                           # kneecap
        ft = _foot(m, st * .7); ft.location = (sg * .1, .0, .015); parts.append(ft)
    # the brass wire and little hooks at the joints, as on a teaching skeleton
    wire = mat('figwire', (.55, .42, .2), metal=1, rough=.35)
    for z in (1.44, 1.15, .9, .5):
        for sg in (-1, 1): parts.append(cyl(.003, .03, (sg * (.19 if z > 1.3 else .22 if z > 1 else .1), .0, z), wire, verts=6, rot=(0, math.pi / 2, 0)))
    return _place(parts, x, y, face)

# ------------------------------------------------------------------------------------------------ the raven
def raven_mount(x, y, z, face, wood, quick=False):
    """a mounted raven on a branch and a turned base, facing angle `face` (0 = beak toward -y); about 0.55 m beak to tail"""
    st = .005 if quick else .0026
    fe = mat('ravenfeather', (.012, .012, .02), rough=.32, sheen=.8, coat=.5)
    try: fe.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value = (.35, .4, .9, 1)
    except Exception: pass
    def body(P):
        d = D.cap(P, (0, .05, .2), (0, -.07, .26), .075, .085)                                     # body, chest forward and up
        d = D.U(d, D.ell(P, (0, -.13, .34), (.05, .058, .052)), .05)                               # head
        d = D.U(d, D.ell(P, (0, -.1, .285), (.045, .05, .05)), .03)                                # the shaggy throat
        for k in range(6):                                                                        # throat hackles, a ragged beard
            a = (k - 2.5) * .35; d = D.U(d, D.cap(P, (math.sin(a) * .03, -.12, .3), (math.sin(a) * .04, -.15, .255 - .008 * abs(k - 2.5)), .007, .002), .006)
        d = D.U(d, D.cap(P, (0, -.17, .345), (0, -.26, .325), .02, .004), .012)                    # the heavy beak
        d = D.U(d, D.ell(P, (0, -.2, .352), (.016, .04, .016)), .01)                               # its arched ridge
        d = D.U(d, D.cap(P, (0, .1, .19), (0, .3, .13), .03, .042), .02)                           # the wedge tail
        d = D.S(d, D.box(P, (0, .32, .13), (.06, .05, .015)), .01)
        for sy in (-1, 1):
            d = D.U(d, D.cap(P, (sy * .068, -.05, .25), (sy * .05, .22, .16), .038, .012), .016)   # long folded wings
            d = D.U(d, D.ell(P, (sy * .07, -.03, .245), (.02, .06, .05)), .015)                    # shoulders
        return d
    o = _sculpt(body, (-.13, -.3, .07), (.13, .36, .42), fe, 'raven', st)
    parts = [o]
    eye = mat('raveneye', (.03, .025, .02), rough=.05, coat=1)
    for sy in (-1, 1): parts.append(sph(.008, (sy * .042, -.155, .35), eye))
    leg = mat('ravenleg', (.03, .03, .03), rough=.45)
    for sy in (-1, 1):
        parts.append(cyl(.006, .1, (sy * .03, -.02, .11), leg, verts=8))
        for k in (-1, 0, 1): parts.append(_aim(cyl(.004, .045, (0, 0, 0), leg, verts=6), (sy * .03, -.02, .065), (sy * .03 + k * .018, -.06, .055)))
    # the branch, gripped, set into a turned walnut base
    parts.append(_aim(cyl(.018, .42, (0, 0, 0), mat('ravenbranch', (.16, .11, .07), rough=.85, tex=None), verts=12), (-.17, .03, .055), (.2, -.06, .07)))
    parts.append(_aim(cyl(.012, .14, (0, 0, 0), mat('ravenbranch2', (.16, .11, .07), rough=.85), verts=10), (.05, -.02, .06), (.12, .05, .14)))
    parts.append(lathe([(.17, 0), (.17, .015), (.155, .025), (.15, .04), (.13, .05), (0, .05)], (0, 0, -.0), wood, segs=48))
    for o2 in parts: o2.location = Vector(o2.location) + Vector((0, 0, 0))
    return _place(parts, x, y, face, z)

# ------------------------------------------------------------------------------------------------ the rocking horse
def rocking_horse(x, y, face, quick=False):
    """a carved rocking horse, about 1.1 m long and 1 m to the ears, facing angle `face` (0 = head toward -y)"""
    st = .008 if quick else .0045
    paint = mat('dapplegrey', (.72, .7, .67), rough=.35, coat=.5)
    # the dapples: a cellular noise mixed into the paint, darker rings round paler spots, as the old makers sponged them
    nt = paint.node_tree; bs = nt.nodes['Principled BSDF']
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 16.
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = .0; ramp.color_ramp.elements[0].color = (.36, .355, .35, 1)   # dark grey where the cells meet
    ramp.color_ramp.elements[1].position = .34; ramp.color_ramp.elements[1].color = (.8, .78, .74, 1)    # pale dapples in the middle of each
    old = bs.inputs['Base Color'].links
    for l in list(old): nt.links.remove(l)
    nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    def body(P):
        d = D.ell(P, (0, 0, .7), (.13, .32, .15))                                                  # barrel
        d = D.U(d, D.ell(P, (0, .2, .72), (.12, .14, .13)), .06)                                   # haunches
        d = D.U(d, D.ell(P, (0, -.2, .74), (.12, .13, .14)), .06)                                  # chest
        d = D.U(d, D.cap(P, (0, -.26, .8), (0, -.36, 1.0), .085, .06), .06)                        # neck, arched up and forward
        d = D.U(d, D.cap(P, (0, -.38, 1.02), (0, -.52, .92), .06, .042), .04)                      # head, nose down
        d = D.U(d, D.ell(P, (0, -.53, .9), (.045, .04, .04)), .02)                                 # muzzle
        for sx in (-1, 1):
            d = D.S(d, D.ell(P, (sx * .022, -.57, .9), (.01, .012, .012)), .004)                   # flared nostrils
            d = D.U(d, D.cap(P, (sx * .03, -.36, 1.06), (sx * .04, -.33, 1.13), .016, .004), .01)   # ears, pricked
            d = D.S(d, D.ell(P, (sx * .05, -.44, .99), (.012, .016, .01)), .003)                   # eye sockets
            # legs at full gallop, as rocking horses are carved: forelegs reaching forward, hind legs back
            d = D.U(d, _chain(P, [(sx * .07, -.2, .64), (sx * .08, -.32, .45), (sx * .085, -.42, .27)], .04, .022, .02), .03)
            d = D.U(d, _chain(P, [(sx * .07, .2, .64), (sx * .085, .3, .45), (sx * .09, .43, .28)], .045, .022, .02), .03)
            for yy, zz in ((-.425, .25), (.435, .26)): d = D.U(d, D.ell(P, (sx * .087, yy, zz), (.026, .03, .022)), .008)   # hooves
        return d
    parts = [_sculpt(body, (-.2, -.65, .2), (.2, .55, 1.2), paint, 'horse', st)]
    hoof = mat('hoofblack', (.03, .025, .02), rough=.4, coat=.6)
    for sx in (-1, 1):
        for yy, zz in ((-.425, .245), (.435, .255)): parts.append(sph(.028, (sx * .087, yy, zz), hoof, (1, 1.1, .7)))
        parts.append(sph(.011, (sx * .055, -.44, .99), mat('horseeye', (.02, .015, .01), rough=.05, coat=1)))
    # the bow rockers, long shallow arcs, red with a gilt line, joined by turned stretchers; the hooves bolted to them
    red = mat('rockerred', (.38, .05, .04), rough=.35, coat=.6)
    gilt = mat('rockergilt', (.72, .52, .2), metal=.9, rough=.3)
    R_, cz = 2.6, 2.6 + .04
    for sx in (-1, 1):
        pts = [(sx * .09, R_ * math.sin(t), cz - R_ * math.cos(t)) for t in np.linspace(-.27, .27, 18)]
        for a, b in zip(pts, pts[1:]):
            parts.append(_aim(box((.035, .06, math.dist(a, b) + .004), (0, 0, 0), red, .006), a, b))
        for a, b in zip(pts[1:-2:3], pts[2:-1:3]):
            pa = (a[0] + sx * .019, a[1], a[2] + .01); pb = (b[0] + sx * .019, b[1], b[2] + .01)
            parts.append(_aim(cyl(.004, math.dist(pa, pb), (0, 0, 0), gilt, verts=6), pa, pb))
        for yy, zz in ((-.425, .2), (.435, .2)):
            parts.append(cyl(.018, .12, (sx * .087, yy, zz + .0), red, verts=12))               # the posts from hoof to rocker
    for yy in (-.55, -.2, .2, .55):
        zz = cz - math.sqrt(R_ * R_ - yy * yy) + .03
        parts.append(_aim(lathe([(.02, 0), (.026, .04), (.018, .09), (.026, .14), (.02, .18)], (0, 0, -.09), red, segs=16), (-.09, yy, zz), (.09, yy, zz)))
    # the tack: a red leather saddle with a girth, stirrups, a bridle and reins; a real horsehair mane and tail
    leather = mat('saddleleather', (.32, .04, .03), rough=.45, coat=.3)
    sad = lathe([(0, 0), (.15, 0), (.16, .015), (.14, .03), (0, .035)], (0, .02, .845), leather, segs=40); sad.scale = (1, 1.5, 1); parts.append(sad)
    parts.append(box((.3, .04, .2), (0, .03, .78), leather, .008))
    for sx in (-1, 1):
        parts.append(_aim(cyl(.004, .2, (0, 0, 0), leather, verts=6), (sx * .14, .03, .82), (sx * .15, .03, .62)))
        bpy.ops.mesh.primitive_torus_add(major_radius=.028, minor_radius=.004, location=(sx * .15, .03, .6), rotation=(0, math.pi / 2, 0)); t = bpy.context.active_object
        t.data.materials.append(gilt); parts.append(t)
        parts.append(_aim(cyl(.004, .26, (0, 0, 0), leather, verts=6), (sx * .05, -.47, .95), (sx * .1, -.12, .88)))   # reins
    bpy.ops.mesh.primitive_torus_add(major_radius=.05, minor_radius=.006, location=(0, -.47, .94), rotation=(math.pi / 2 - .5, 0, 0)); t = bpy.context.active_object
    t.scale = (1, 1.2, 1); t.data.materials.append(leather); parts.append(t)                     # the noseband
    hair = mat('horsehair', (.06, .045, .035), rough=.7, sheen=.6)
    rnd = random.Random(7)
    for k in range(22):                                                                           # the mane, along the crest of the neck
        u = k / 21; a = (0, -.26 - .12 * u, .9 + .17 * u); b = (rnd.uniform(-.06, .06) + (.05 if k % 2 else -.05), a[1] + .03, a[2] - .14 - .05 * rnd.random())
        parts.append(_aim(cyl(.007, math.dist(a, b), (0, 0, 0), hair, verts=5), a, b))
    for k in range(16):                                                                           # the tail, a long switch of real hair
        a = (0, .44, .78); b = (rnd.uniform(-.05, .05), .55 + rnd.uniform(0, .06), .38 + rnd.uniform(-.05, .05))
        parts.append(_aim(cyl(.006, math.dist(a, b), (0, 0, 0), hair, verts=5), a, b))
    return _place(parts, x, y, face)

# ------------------------------------------------------------------------------------------------ dresses, plumes, hatboxes, trunks
def pleated_lathe(profile, loc, m, segs=96, folds=18, amp=.02, name='dress', seed=1):
    """a turned shape whose surface gathers into soft folds that deepen toward the hem (profile from the top down is fine)"""
    import bmesh
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    zs = [p[1] for p in profile]; zmax, zmin = max(zs), min(zs)
    bm = bmesh.new(); rings = []
    for (r, z) in profile:
        depth = (1 - (z - zmin) / max(1e-6, zmax - zmin)) ** 1.6     # nothing at the waist, deepest at the hem
        ring = []
        for i in range(segs):
            th = 2 * math.pi * i / segs
            w = math.sin(folds * th + ph[0] + .6 * math.sin(3 * th + ph[1])) + .35 * math.sin(2.3 * folds * th + ph[2])
            rr = r + (amp * depth * w if r > .03 else 0)
            ring.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs): bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o

def plume(root, direction, length, m, curl=.6, seed=0, quick=False):
    """an ostrich plume: a tapering quill curving over, with a deep soft fringe of barbs either side drooping at the tip"""
    rnd = random.Random(seed); root = np.array(root, np.float32); dv = np.array(direction, np.float32); dv /= np.linalg.norm(dv)
    side = np.cross(dv, [0, 0, 1]); side = side / (np.linalg.norm(side) + 1e-6)
    pts = []; p = root.copy(); d = dv.copy()
    for k in range(14):
        pts.append(p.copy()); p = p + d * length / 13; d = d + np.array([0, 0, -curl / 8], np.float32); d /= np.linalg.norm(d)
    lo = np.min(pts, 0) - length * .35; hi = np.max(pts, 0) + length * .35
    def f(P):
        q = _chain(P, [tuple(x) for x in pts], .004, .001, k=.003)
        fr = None
        for k in range(1, 13):
            u = k / 12; w = length * (.12 + .18 * math.sin(u * math.pi)) * (1 - .3 * u)
            for sg in (-1, 1):
                a = pts[k]; b = a + side * sg * w + np.array([0, 0, -w * (.6 + .5 * u)], np.float32)
                e = D.cap(P, tuple(a), tuple(b), .012 * (1 - .4 * u), .004); fr = e if fr is None else D.U(fr, e, .02)
        return D.U(q, fr, .01)
    return _sculpt(f, tuple(lo), tuple(hi), m, 'plume', .006 if quick else .0035)

def paper_mat(name, base, stripe, kind='stripe', seed=1):
    """a printed hatbox paper, drawn here: faded stripes or a small sprig, with foxing"""
    from room3d import imgmat
    from PIL import Image, ImageDraw
    W, H = 512, 256; im = Image.new('RGB', (W, H), base); g = ImageDraw.Draw(im); rnd = random.Random(seed)
    if kind == 'stripe':
        for x in range(0, W, 32): g.rectangle([x, 0, x + 10, H], fill=stripe); g.rectangle([x + 16, 0, x + 18, H], fill=stripe)
    else:
        for k in range(60):
            cx, cy = rnd.randrange(W), rnd.randrange(H); g.line([cx, cy, cx + 6, cy - 10], fill=stripe, width=2)
            for a in (-1, 1): g.ellipse([cx + 3 + a * 5 - 3, cy - 8 - 3, cx + 3 + a * 5 + 3, cy - 8 + 3], fill=stripe)
    for k in range(90):                                                                           # foxing: rusty age spots
        cx, cy, r = rnd.randrange(W), rnd.randrange(H), rnd.uniform(1, 5); g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(int(c * .82) for c in base))
    import room3d, os
    path = os.path.join(room3d.TEX, name + '.png'); im.save(path)
    return imgmat(name, path, rough=.8)

def hatbox(x, y, z, r, h, paper, lid_paper, cord):
    parts = [cyl(r, h, (x, y, z + h / 2), paper, verts=48, bevel=.002)]
    parts.append(cyl(r + .006, h * .22, (x, y, z + h - h * .11 + .004), lid_paper, verts=48, bevel=.002))
    parts.append(cyl(r + .004, .004, (x, y, z + h + .004), lid_paper, verts=48))
    for sg in (-1, 1): parts.append(_aim(cyl(.003, h * .6, (0, 0, 0), cord, verts=6), (x + sg * r * .35, y, z + h + .006), (x, y, z + h + .07)))
    return parts

def trunk(x, y, z, L, W_, H_, canvas, slat, brassm, leather, face=0.):
    """a domed steamer trunk on its side wall, long side toward the room; L along y"""
    parts = [box((W_, L, H_), (0, 0, H_ / 2), canvas, .015)]
    bpy.ops.mesh.primitive_cylinder_add(radius=W_ / 2, depth=L, location=(0, 0, H_), rotation=(math.pi / 2, 0, 0), vertices=40)
    dome = bpy.context.active_object; dome.scale = (1, .45, 1); dome.data.materials.append(canvas); parts.append(dome)
    for yy in np.linspace(-L / 2 + .06, L / 2 - .06, 4):                                         # wooden slats, over the dome too
        parts.append(box((W_ + .012, .045, H_ + .004), (0, yy, H_ / 2), slat, .006))
        for k in range(9):
            a = -math.pi / 2 + math.pi * k / 8; parts.append(box((.03, .045, .03), (W_ / 2 * math.sin(a) * 1.02, yy, H_ + W_ / 2 * .45 * math.cos(a) * 1.02), slat, .005))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for zz in (.02, H_ - .02): parts.append(box((.06, .06, .05), (sx * (W_ / 2 - .02), sy * (L / 2 - .02), zz), brassm, .008))
    parts.append(box((.012, .08, .08), (-W_ / 2 - .006, 0, H_ - .04), brassm, .006))                 # the lock
    for sy in (-1, 1): parts.append(box((.012, .03, .14), (0, sy * (L / 2 + .006), H_ * .7), leather, .006, rot=(math.pi / 2, 0, 0)))
    for o in parts:
        o.location = Vector(o.location) + Vector((0, 0, 0))
    return _place(parts, x, y, face, z)
