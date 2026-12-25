"""The music room's wall of instruments, modelled properly (25 Dec 2026).

Marie: the music-room instrument "doesn't read as one" (the harp was fixed on 21 Dec; this is the rest of the wall:
the French horn had been a brass ring with a cone, the banjo a white disc on a stick, the concertina three red boxes).

Every function builds in world space against the left wall (x = wall + depth, y along the wall, z up) and returns the
objects for hot(). Used by tools/room3d_music.py.
"""
import math, bpy, bmesh
from mathutils import Vector
from room3d import box, cyl, sph, lathe, mat

def tube(pts, r, m, r_end=None, res=4):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, pt in enumerate(pts):
        sp.points[k].co = (*pt, 1); sp.points[k].radius = 1 + ((r_end / r - 1) * k / max(1, len(pts) - 1) if r_end else 0)
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    o = bpy.data.objects.new('tube', cu); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    return o

def aim(d):
    """Euler rotation that turns +z to point along d"""
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_euler()

def bell(p, d, length, r0, r1, m, segs=48):
    """a flared brass bell from radius r0 to r1, its mouth at the far end, along direction d from point p"""
    prof = []
    for k in range(25):
        t = k / 24; prof.append((r0 + (r1 - r0) * t ** 3.2, length * t))
    prof += [(r1 * 1.04, length * 1.001), (r1 * .98, length * .99)]           # the rolled rim
    o = lathe(prof, p, m, segs=segs, rot=tuple(aim(d)))
    o.data.materials.clear(); o.data.materials.append(m)
    sol = o.modifiers.new('s', 'SOLIDIFY'); sol.thickness = .0025
    return o

# ------------------------------------------------------------------------------------------------ the French horn
def french_horn(c, brass, nickel, dark):
    """hung flat on the wall by its coil: centre c (on the wall face). Main coil about 2.3 turns, the bell flaring up and out."""
    x0, yc, zc = c; P = []
    turns, n = 2.35, 220; pts = []
    for k in range(n + 1):
        t = k / n; a = math.radians(200) + t * turns * 2 * math.pi
        R = .135 - .012 * t; pts.append((x0 + .018 + .03 * t, yc + R * math.cos(a), zc + R * math.sin(a)))
    P.append(tube(pts, .0075, brass, r_end=.017))
    # the bell: carry on along the coil's last tangent, turned out toward the room so its throat shows
    end, prev = Vector(pts[-1]), Vector(pts[-4]); tang = (end - prev).normalized()
    d = (tang + Vector((1.1, 0, 0))).normalized()
    neck = [tuple(end + d * (.03 * k)) for k in range(4)]
    P.append(tube([tuple(end)] + neck[1:], .017, brass, r_end=.024))
    lacq = mat('hornlacquer', (.82, .56, .22), metal=1, rough=.32, coat=.4)            # a smooth lacquered bell (the scratched brass smeared over it)
    P.append(bell(Vector(neck[-1]), d, .2, .024, .145, lacq))
    # the leadpipe: from the mouthpiece, a half turn inside the coil, into the valve block
    lp = []
    for k in range(40):
        t = k / 39; a = math.radians(160) - t * math.pi
        R = .085; lp.append((x0 + .055, yc + R * math.cos(a), zc + R * math.sin(a)))
    P.append(tube(lp, .0045, brass, r_end=.006))
    mp = Vector(lp[0]); P.append(lathe([(.004, 0), (.0055, .035), (.009, .055), (.012, .07), (.011, .073)],
                                      mp + Vector((0, -.006, .004)), nickel, segs=24, rot=tuple(aim((0, -.4, 1)))))
    # three rotary valves in a row, with their slides looping down, and the finger levers above
    for k in range(3):
        vy = yc - .035 + k * .035; vz = zc - .01
        P.append(cyl(.016, .055, (x0 + .05, vy, vz), brass, rot=(0, math.pi / 2, 0), verts=24))
        P.append(cyl(.017, .006, (x0 + .079, vy, vz), nickel, rot=(0, math.pi / 2, 0), verts=24))
        sl = [(x0 + .05, vy - .009, vz - .016)] + [(x0 + .05, vy + .009 * math.cos(a), vz - .016 - .05 - .02 * math.sin(a))
                                                    for a in [math.pi * (1 - j / 10) for j in range(11)]] + [(x0 + .05, vy + .009, vz - .016)]
        sl = sl[:1] + [(x0 + .05, vy - .009, vz - .066 + .0)] + [(x0 + .05, vy - .009 * math.cos(math.pi * j / 10), vz - .066 - .018 * math.sin(math.pi * j / 10)) for j in range(11)] + [(x0 + .05, vy + .009, vz - .016)]
        P.append(tube(sl, .0045, brass))
        P.append(box((.008, .012, .045), (x0 + .085, vy, vz + .045), nickel, .002, rot=(.25, 0, 0)))
        P.append(sph(.008, (x0 + .088, vy, vz + .07), nickel, (1, 1, .55)))
    # the wall peg it hangs from
    P.append(cyl(.012, .06, (x0 + .03, yc, zc + .128), dark, rot=(0, math.pi / 2, 0)))
    return P

# ------------------------------------------------------------------------------------------------ the banjo
def banjo(c, wood, nickel, vellum, ebony, pearl, gut):
    """hung on a peg by its rim, head facing the room, neck lying out along the wall to the left (-y)"""
    x0, yc, zc = c; P = []; R = .14; dz = .065
    P.append(cyl(R, dz, (x0 + dz / 2, yc, zc), wood, rot=(0, math.pi / 2, 0), verts=64))         # the maple rim
    bpy.ops.mesh.primitive_torus_add(major_radius=R + .003, minor_radius=.006, location=(x0 + dz - .004, yc, zc), rotation=(0, math.pi / 2, 0))
    t = bpy.context.active_object; t.data.materials.append(nickel); P.append(t)                    # the flange
    P.append(cyl(R - .002, .004, (x0 + dz + .004, yc, zc), vellum, rot=(0, math.pi / 2, 0), verts=64))    # the calfskin head
    bpy.ops.mesh.primitive_torus_add(major_radius=R - .002, minor_radius=.005, location=(x0 + dz + .007, yc, zc), rotation=(0, math.pi / 2, 0))
    t = bpy.context.active_object; t.data.materials.append(nickel); P.append(t)                    # the tension hoop
    for k in range(24):                                                                             # brackets and hooks round the rim
        a = 2 * math.pi * k / 24; y, z = yc + (R + .01) * math.cos(a), zc + (R + .01) * math.sin(a)
        P.append(box((.05, .006, .006), (x0 + dz - .02, y, z), nickel, .001, rot=(a, 0, 0)))
        P.append(sph(.005, (x0 + dz - .045, y, z), nickel))
    # the neck: heel at the rim, fingerboard with frets and pearl dots, the peghead with four pegs, the fifth-string peg
    L = .64; ny0 = yc - R + .01; ny1 = ny0 - L
    P.append(box((.03, L, .045), (x0 + dz - .02, (ny0 + ny1) / 2, zc), wood, .006))
    P.append(box((.006, L + .12, .05), (x0 + dz + .0, (ny0 + ny1) / 2 + .06, zc), ebony, .002))      # fingerboard runs over the head
    for f in range(1, 19):
        y = ny0 - L * (1 - 2 ** (-f / 12)) * 1.06
        if y < ny1 + .02: break
        P.append(box((.0025, .002, .05), (x0 + dz + .004, y, zc), nickel, 0))
        if f in (5, 7, 10, 12, 15, 17): P.append(cyl(.004, .002, (x0 + dz + .004, y + .012, zc), pearl, rot=(0, math.pi / 2, 0), verts=12))
    hy = ny1 - .085                                                                                 # the peghead, a little scroll shape
    P.append(box((.018, .17, .075), (x0 + dz - .01, hy, zc), wood, .012))
    P.append(box((.003, .16, .068), (x0 + dz, hy, zc), ebony, .006))
    for j, (oy, oz) in enumerate(((-.02, .045), (-.07, .045), (-.02, -.045), (-.07, -.045))):
        P.append(cyl(.005, .03, (x0 + dz - .01, hy + .03 + oy, zc + oz * .75), nickel, rot=(math.pi / 2, 0, 0)))
        P.append(sph(.011, (x0 + dz - .01, hy + .03 + oy, zc + oz * 1.25), pearl, (1, .8, .45)))
    p5 = ny0 - L * (1 - 2 ** (-5 / 12)) * 1.06
    P.append(cyl(.004, .025, (x0 + dz - .01, p5, zc - .036), nickel)); P.append(sph(.009, (x0 + dz - .01, p5, zc - .055), pearl, (1, .8, .45)))
    # bridge, tailpiece and the five strings
    by = yc + .045; P.append(box((.012, .006, .05), (x0 + dz + .012, by, zc), wood, .001))
    P.append(box((.006, .07, .03), (x0 + dz + .01, yc + R - .02, zc), nickel, .003))
    for s in range(5):
        z = zc - .016 + s * .008
        y_end = p5 if s == 0 else hy + .06
        P.append(tube([(x0 + dz + .019, yc + R - .05, z), (x0 + dz + .019, by, z), (x0 + dz + .009, ny0 + .05, z), (x0 + dz + .009, y_end, z)], .0005, gut, res=1))
    P.append(cyl(.008, .07, (x0 + .035, yc, zc + R + .012), wood, rot=(0, math.pi / 2, 0)))             # its peg
    return P

# ------------------------------------------------------------------------------------------------ the concertina
def concertina(c, wood, leather, paper, ivory, dark, nickel):
    """an Anglo concertina standing on the shelf with one hexagonal fretwork end toward the room, bellows half open"""
    x0, yc, z0 = c; P = []; Rh = .1; zc = z0 + Rh * .87; R90 = (0, math.pi / 2, 0)
    def hexring(x, r, m, d): return cyl(r, d, (x, yc, zc), m, rot=R90, verts=6)
    for sgn in (-1, 1):
        xe = x0 + sgn * .07
        P.append(hexring(xe, Rh, wood, .028))
        P.append(hexring(xe + sgn * .0145, Rh * .9, dark, .002))
        for k in range(18):
            a = 2 * math.pi * k / 18; rr = .052 if k % 2 else .032
            P.append(cyl(.0075, .002, (xe + sgn * .016, yc + rr * math.cos(a), zc + rr * math.sin(a)), wood, rot=R90, verts=10))
        P.append(cyl(.014, .002, (xe + sgn * .016, yc, zc), wood, rot=R90, verts=6))
        bpy.ops.mesh.primitive_torus_add(major_radius=.042, minor_radius=.003, location=(xe + sgn * .016, yc, zc), rotation=R90)
        t = bpy.context.active_object; t.data.materials.append(wood); P.append(t)
        for b in range(5):                                                              # buttons along the top edge
            for row in range(2): P.append(cyl(.0045, .012, (xe - sgn * .006 + .0 * row, yc - .03 + .015 * b, zc + .068 + .0 * row), ivory, verts=12))
        P.append(box((.012, .1, .014), (xe + sgn * .021, yc, zc - .03), leather, .004))      # hand strap
    folds = 9
    for k in range(folds + 1):
        x = x0 - .056 + .112 * k / folds
        P.append(hexring(x, Rh * (.99 if k % 2 else .9), paper, .112 / folds * .95))
        if k % 2: P.append(hexring(x, Rh * 1.0, leather, .002))
    return P

# ------------------------------------------------------------------------------------------------ the flute
def flute(y0, y1, x, z, silver):
    """a silver Boehm flute lying along the shelf: head joint, lip plate, body with key cups and rods, foot joint"""
    P = []; r = .0095; L = y1 - y0
    P.append(cyl(r, L, (x, (y0 + y1) / 2, z + r), silver, rot=(math.pi / 2, 0, 0), verts=24))
    P.append(cyl(r * 1.15, .012, (x, y0 + .21, z + r), silver, rot=(math.pi / 2, 0, 0), verts=24))       # the joint ferrules
    P.append(cyl(r * 1.15, .012, (x, y1 - .1, z + r), silver, rot=(math.pi / 2, 0, 0), verts=24))
    P.append(cyl(r * 1.1, .02, (x, y0 + .01, z + r), silver, rot=(math.pi / 2, 0, 0), verts=24))          # the crown
    P.append(box((.012, .03, .004), (x + .004, y0 + .1, z + 2 * r), silver, .002, rot=(0, -.3, 0)))         # lip plate
    P.append(cyl(.004, .002, (x + .006, y0 + .1, z + 2 * r + .003), mat('hole', (.01, .01, .01)), verts=16, rot=(0, -.3, 0)))
    P.append(cyl(.0012, L * .62, (x + .011, y0 + .23 + L * .31, z + r + .006), silver, rot=(math.pi / 2, 0, 0), verts=8))   # the key rod
    for k in range(13):
        y = y0 + .25 + k * (L - .37) / 12
        P.append(cyl(.0065, .003, (x + .002, y, z + 2 * r + .001), silver, verts=20))                       # key cups
        if k % 3 == 1: P.append(cyl(.0025, .002, (x + .002, y, z + 2 * r + .003), mat('hole', (.01, .01, .01)), verts=12))
    return P

# ------------------------------------------------------------------------------------------------ the tambourine
def tambourine(c, wood, vellum, brass, red):
    """hung on the wall by its shell, head facing the room: a bent-wood shell with slots and pairs of jingles"""
    x0, yc, zc = c; P = []; R = .12; d = .05
    P.append(lathe([(R - .006, 0), (R, 0), (R, d), (R - .006, d)], (x0, yc, zc), wood, segs=64, rot=(0, math.pi / 2, 0)))
    P.append(cyl(R - .001, .002, (x0 + d, yc, zc), vellum, rot=(0, math.pi / 2, 0), verts=64))
    for k in range(5):                                                                  # five slots, each with a pair of jingles
        a = 2 * math.pi * (k + .5) / 5; y, z = yc + R * math.cos(a), zc + R * math.sin(a)
        P.append(box((.03, .006, .03), (x0 + d / 2, y * 1 + .0, z), mat('slotdark', (.02, .015, .01)), 0, rot=(a, 0, 0)))
        for s in (-.004, .004):
            P.append(cyl(.02, .0015, (x0 + d / 2 + s, y + .004 * math.cos(a), z + .004 * math.sin(a)), brass, rot=(0, math.pi / 2, 0), verts=24))
    for k in range(20): a = 2 * math.pi * k / 20; P.append(sph(.0035, (x0 + d - .004, yc + (R + .001) * math.cos(a), zc + (R + .001) * math.sin(a)), brass))
    return P

# ------------------------------------------------------------------------------------------------ the musical saw and its bow
def saw(c, steel, wood, hair):
    """a carpenter's saw stood on its handle against the wall, the blade sprung into an S as it is when played, a bow beside it"""
    x0, yc, z0 = c; P = []; L = .37; bm = bmesh.new(); n = 32; rows = []
    for i in range(n + 1):
        t = i / n; z = z0 + .12 + L * t; w = .15 - .085 * t; bend = .025 * math.sin(2 * math.pi * t) * t
        rows.append((bm.verts.new((x0 + .02 + bend, yc - w / 2, z)), bm.verts.new((x0 + .02 + bend, yc + w / 2, z))))
    for i in range(n): bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
    me = bpy.data.meshes.new('saw'); bm.to_mesh(me); o = bpy.data.objects.new('saw', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(steel); s_ = o.modifiers.new('s', 'SOLIDIFY'); s_.thickness = .0012; P.append(o)
    for i in range(n):
        t = i / n; z = z0 + .12 + L * t; w = .15 - .085 * t; bend = .025 * math.sin(2 * math.pi * t) * t
        P.append(box((.0012, .006, .006), (x0 + .02 + bend, yc - w / 2 - .002, z), steel, 0, rot=(.785, 0, 0)))
    P.append(box((.03, .05, .13), (x0 + .02, yc - .01, z0 + .065), wood, .014))              # the handle, a pistol grip
    P.append(box((.032, .022, .07), (x0 + .02, yc - .012, z0 + .06), mat('gripdark', (.02, .01, .005)), .008))
    for k in range(3): P.append(cyl(.005, .036, (x0 + .02, yc + .01, z0 + .08 + .018 * k), mat('brassrivet', (.7, .5, .2), metal=1, rough=.3), rot=(0, math.pi / 2, 0)))
    by = yc + .11; bx = x0 + .05                                                            # the bow leaning beside it
    P.append(tube([(bx, by, z0 + .005), (bx - .01, by - .01, z0 + .25), (bx - .02, by - .02, z0 + .5)], .0035, wood, res=2))
    P.append(tube([(bx + .006, by + .004, z0 + .06), (bx - .016, by - .016, z0 + .49)], .0025, hair, res=1))
    P.append(box((.022, .012, .045), (bx + .004, by + .002, z0 + .05), mat('ebonyf', (.03, .02, .02), rough=.3, coat=.6), .003))
    return P

# ------------------------------------------------------------------------------------------------ the ocarina
def ocarina(c, clay, dark, glaze):
    """a sweet-potato ocarina lying on the shelf: a fat teardrop body, the mouthpiece and window, ten finger holes"""
    x0, yc, z0 = c; P = []; zc = z0 + .035
    P.append(sph(.045, (x0, yc, zc), clay, (.85, 1.55, .78)))
    P.append(box((.03, .06, .02), (x0, yc - .085, zc), clay, .009))                         # the mouthpiece
    P.append(box((.012, .006, .012), (x0 + .004, yc - .115, zc + .002), dark, .001))
    P.append(box((.016, .012, .006), (x0 + .006, yc - .045, zc + .033), dark, .001))         # the window
    for k, (oy, ox) in enumerate(((-.02, -.018), (.0, -.022), (.022, -.02), (.044, -.012), (-.02, .018), (.0, .022), (.022, .02), (.044, .012))):
        P.append(cyl(.0042, .004, (x0 + ox, yc + oy, zc + .034 - abs(ox) * .4), dark, verts=12, rot=(0, ox * 9, 0)))
    return P
