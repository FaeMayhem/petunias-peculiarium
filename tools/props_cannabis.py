"""A big lush cannabis plant for the glasshouse (21 Dec 2026, Marie: "a big lush cannabis plant to the greenhouse because Petunia
absolutely would"). Victorian pharmacies sold Cannabis indica tincture for pain and sleep; Petunia grows her own. A tall bushy plant in
a big terracotta pot: a main stem, branches in opposite pairs, fan leaves of seven serrated leaflets, and resinous flower heads with
rust-coloured hairs at the tips.
   python3 tools/props_cannabis.py [--quick]   ->  assets/rooms/glass-cannabis.png"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
from mathutils import Vector, Matrix
import bmesh

random.seed(420)
s = reset(); s.cycles.samples = 24 if '--quick' in sys.argv else 64

leaf_m = mat('fanleaf', (.07, .2, .05), rough=.55, sheen=.2, tex=TX['nap'], scale=12, amt=.25, bump=.05)
leaf_m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .15
young_m = mat('youngleaf', (.12, .3, .07), rough=.5, sheen=.2)
stem_m = mat('stalk', (.22, .3, .12), rough=.7)
bud_m = mat('bud', (.2, .33, .12), rough=.45, coat=.3)            # frosty: a little clearcoat for the resin
hair_m = mat('pistil', (.62, .3, .1), rough=.8)
pot_m = mat('terracotta', (.55, .25, .14), rough=.8, tex=TX['stone'], scale=3, amt=.3, bump=.1)
soil_m = mat('soil', (.08, .055, .04), rough=1., tex=TX['stone'], scale=8, amt=.5, bump=.4)

bm = bmesh.new()          # every fan leaf in one mesh
def leaflet(origin, direction, up, length, width):
    """one serrated leaflet: a long pointed blade with saw teeth along both edges, slightly folded along the midrib"""
    d = direction.normalized(); side = d.cross(up).normalized(); n = side.cross(d).normalized()
    N = 22; left = []; right = []; mid = []
    for i in range(N + 1):
        t = i / N
        w = width * math.sin(math.pi * min(1, t * 1.15)) ** .8 * (1 - t) ** .25
        if i % 2 == 1: w *= 1.18                                           # the teeth
        p = origin + d * (length * t) - n * (length * .12 * t * t)         # droops toward the tip
        mid.append(bm.verts.new(p + n * w * .18)); left.append(bm.verts.new(p + side * w)); right.append(bm.verts.new(p - side * w))
    for i in range(N):
        bm.faces.new((mid[i], left[i], left[i + 1], mid[i + 1])); bm.faces.new((mid[i], mid[i + 1], right[i + 1], right[i]))

def fan_leaf(base, direction, size, young=False):
    d = direction.normalized(); up = Vector((0, 0, 1))
    if abs(d.dot(up)) > .95: up = Vector((1, 0, 0))
    side = d.cross(up).normalized(); n = side.cross(d).normalized()
    if n.z < 0: n = -n
    k = 7 if size > .09 else 5
    for j in range(k):
        a = (j - (k - 1) / 2) / ((k - 1) / 2) * math.radians(78)
        dirj = (d * math.cos(a) + side * math.sin(a)); dirj = (dirj + n * .25 * (1 - abs(a))).normalized()
        L = size * (1 - .55 * abs(a) / math.radians(78)) ** 1.2
        leaflet(base, dirj, n, L, L * .15)

def stalk(pts, r0, r1, m=stem_m):
    from props_study import curve
    curve(pts, r0, m, 'stalk', radii=[1 - (1 - r1 / r0) * i / (len(pts) - 1) for i in range(len(pts))])

budbm = bmesh.new(); hairbm = bmesh.new()      # every calyx in one mesh, every hair in another (thousands of objects is too slow)
def blob(bmx, center, rad, sz=1.4):
    m = Matrix.Translation(center) @ Matrix.Diagonal((rad, rad, rad * sz, 1))
    bmesh.ops.create_icosphere(bmx, subdivisions=1, radius=1., matrix=m)
def cola(tip, axis, length, r):
    """a flower head: overlapping calyx bumps up the stem tip, with rust hairs"""
    ax = axis.normalized()
    for i in range(int(length / .008)):
        t = i * .008 / length; p = tip - ax * (length * (1 - t))
        rr = r * (1 - .6 * t)
        for k in range(5):
            a = random.uniform(0, 2 * math.pi)
            off = Vector((math.cos(a), math.sin(a), 0)) * rr * .7
            blob(budbm, p + off, rr * random.uniform(.35, .5))
            if random.random() < .5:
                q = p + off * 1.3; d = Vector((random.uniform(-.6, .6), random.uniform(-.6, .6), 1)).normalized() * .012
                v1 = hairbm.verts.new(q); v2 = hairbm.verts.new(q + d); v3 = hairbm.verts.new(q + Vector((.0012, 0, 0)))
                hairbm.faces.new((v1, v2, v3))

# the pot
lathe([(0, 0), (.17, 0), (.18, .01), (.23, .34), (.25, .35), (.25, .39), (.22, .39), (.2, .36), (0, .36)], (0, 0, 0), pot_m, segs=48)
cyl(.2, .02, (0, 0, .355), soil_m, verts=48, bevel=0)
# the main stem, a little crooked, and branches in opposite pairs, longest at the bottom (the Christmas-tree shape)
H = 1.25
main = [Vector((0, 0, .36)), Vector((.01, .0, .7)), Vector((-.01, .01, 1.1)), Vector((0, 0, .36 + H))]
stalk(main, .016, .005)
nodes = 13
for i in range(nodes):
    t = (i + 1) / (nodes + 1); z = .36 + .06 + t * (H - .12)
    L = .55 * (1 - t) ** .9 + .1
    for side in (0, 1):
        a = (i * math.radians(90) + side * math.pi) + random.uniform(-.3, .3)
        dirv = Vector((math.cos(a), math.sin(a), .35 + .8 * t)).normalized()
        p0 = Vector((0, 0, z)); p1 = p0 + dirv * L * .5 + Vector((0, 0, -.02)); p2 = p0 + dirv * L + Vector((0, 0, .1 + .12 * (1 - t)))
        stalk([p0, p1, p2], .008 * (1 - t * .5), .003)
        big = .3 * (1 - .5 * t) + .08
        # a big fan leaf at the node, more along the branch, small ones crowding the tip
        fan_leaf(p0 + dirv * .02, Vector((dirv.x, dirv.y, .15)), big)
        for f, k_ in ((.35, 1), (.6, -1), (.85, 1)):
            q = p0.lerp(p1, f * 2) if f < .5 else p1.lerp(p2, (f - .5) * 2)
            fan_leaf(q, Vector((-dirv.y * k_, dirv.x * k_, .35)) + dirv * .4, big * (.8 - .3 * f))
        cola(p2 + Vector((0, 0, .05)), Vector((0, 0, 1)), .1 + .05 * (1 - t), .017)
        for k in range(4): fan_leaf(p2, Vector((math.cos(k * 1.6 + a), math.sin(k * 1.6 + a), .8)), .06 + .03 * (1 - t))
# the top cola, biggest
cola(Vector((0, 0, .36 + H + .1)), Vector((0, 0, 1)), .2, .032)
for k in range(6): fan_leaf(Vector((0, 0, .36 + H - .04)), Vector((math.cos(k * 1.05), math.sin(k * 1.05), .6)), .11)

for nm, bx, m in (('buds', budbm, bud_m), ('pistils', hairbm, hair_m)):
    me_ = bpy.data.meshes.new(nm); bx.to_mesh(me_); ob_ = bpy.data.objects.new(nm, me_); bpy.context.scene.collection.objects.link(ob_); ob_.data.materials.append(m)
    for p_ in me_.polygons: p_.use_smooth = True
me = bpy.data.meshes.new('fanleaves'); bm.to_mesh(me); o = bpy.data.objects.new('fanleaves', me); bpy.context.scene.collection.objects.link(o)
o.data.materials.append(leaf_m)
sol = o.modifiers.new('th', 'SOLIDIFY'); sol.thickness = .0015
for p in me.polygons: p.use_smooth = True
floor_shadow(0.)
shoot(s, 'assets/rooms/glass-cannabis.png', elev=6, yaw=10, target=((460, 720), (6, 6, 454, 714)))
