"""The open icebox (19 Dec 2026, Marie: \"that 3D image is delightful\"): the zinc-lined inside with its eleven things on three shelves, shown in the icebox card. Run from tools/: python3 props_icebox.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P, sdf3d as D
import props_anatomy as A
from mathutils import Vector
from props_study import curve, wrap_label

def place(fn, loc, s=1., rot=(0, 0, 0)):
    before = set(bpy.context.scene.objects); keep = {o: tuple(o.rotation_euler) for o in before}
    fn()
    for o, r in keep.items(): o.rotation_euler = r          # the eyeball sculpt turns every mesh in the scene; undo that for the rest
    return gather(before, loc, s, rot)

s = reset(); s.cycles.samples = 64
W, Dp = .72, .44
oak = woodm((.32, .18, .08), 'oak', vertical=True); zinc = mat('zinc', (.62, .64, .65), rough=.35, metal=.85, tex=TX['scratch'], scale=3, amt=.3, bump=.05)
# the zinc-lined inside: back, sides, floor, top, two shelves of slats
box((W, .02, 1.24), (0, Dp / 2, .62), zinc, bevel=.004)
for x in (-W / 2, W / 2): box((.02, Dp, 1.24), (x, 0, .62), zinc, bevel=.004)
box((W, Dp, .02), (0, 0, 0), zinc); box((W, Dp, .02), (0, 0, 1.24), zinc)
for z in (.42, .82):
    for k in range(9): box((W - .02, .03, .012), (0, -Dp / 2 + .03 + k * .046, z), mat('rack', (.55, .57, .58), rough=.3, metal=.9), bevel=.002)
# oak frame round the opening, and the open door to the left, hinged, its inside zinc too
for (sx, sz, x, z) in ((.06, 1.36, -W / 2 - .03, .62), (.06, 1.36, W / 2 + .03, .62), (W + .12, .07, 0, 1.28), (W + .12, .07, 0, -.04), (W + .12, .05, 0, .42), (W + .12, .05, 0, .82)):
    box((sx, .05, sz), (x, -Dp / 2 - .02, z), oak, bevel=.008)
# drip tray under it, full
box((W - .1, .1, .03), (0, -Dp / 2 + .06, .03), zinc, bevel=.004); box((W - .14, .08, .005), (0, -Dp / 2 + .06, .043), mat('water', (.4, .45, .5), rough=.05, coat=1.))

# top: the ice from Fresh Pond
ice = mat('ice', (.86, .94, .97), rough=.15, transmission=.6); ice.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .4
box((.36, .3, .26), (-.12, .03, .99), ice, bevel=.025, rot=(0, 0, .06))
# top: milk bottle, butter crock
gl = glass((.95, .96, .95), rough=.03)
lathe([(0, 0), (.04, 0), (.042, .01), (.042, .15), (.026, .19), (.02, .24), (.022, .25), (0, .25)], (.18, 0, .86), gl, segs=48)
lathe([(0, .004), (.038, .004), (.039, .15), (.024, .185), (.017, .22), (0, .22)], (.18, 0, .86), A.flesh('milk', (.95, .94, .9), sss=.5, rough=.3), segs=40)
cyl(.024, .012, (.18, 0, 1.115), mat('cap', (.72, .1, .1), rough=.4), verts=32)
crock = mat('crock', (.86, .8, .66), rough=.4, coat=.3)
lathe([(0, 0), (.065, 0), (.07, .02), (.068, .08), (.072, .09), (0, .09)], (.3, -.04, .84), crock, segs=48)
box((.08, .05, .035), (.3, -.04, .945), mat('butter', (.96, .82, .36), rough=.45), bevel=.008)

# second shelf: the heart on its plate, cheese, eggs, oysters
china = mat('china', (.95, .94, .9), rough=.12, coat=.6)
lathe([(0, 0), (.1, 0), (.12, .012), (.125, .018), (0, .006)], (-.24, -.06, .432), china, segs=64)
bpy.ops.mesh.primitive_torus_add(major_radius=.112, minor_radius=.002, location=(-.24, -.06, .449)); bpy.context.active_object.data.materials.append(mat('rim', (.15, .25, .5), rough=.3))
hg = place(A.heart, (-.24, -.06, .51), s=1., rot=(math.radians(-70), 0, math.radians(20)))
def _bb(e):   # world bounds of everything under an empty
    ps = [o.matrix_world @ Vector(c) for o in e.children_recursive if o.type == 'MESH' for c in o.bound_box]
    return [min(p[i] for p in ps) for i in range(3)], [max(p[i] for p in ps) for i in range(3)]
lo, hi = _bb(hg); hg.location.z -= lo[2] - .441; hg.location.x -= (lo[0] + hi[0]) / 2 + .24; hg.location.y -= (lo[1] + hi[1]) / 2 + .06   # sits in the well of the plate, centred
bpy.context.view_layer.update()
ch = A.flesh('cheddar', (.92, .68, .25), sss=.2, rough=.6); rind = mat('rind', (.55, .32, .12), rough=.7)
bm = bmesh.new(); pts = [(0, 0), (.14, -.05), (.14, .05)]
vs = [bm.verts.new((x, y, 0)) for x, y in pts] + [bm.verts.new((x, y, .07)) for x, y in pts]
for f_ in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)): bm.faces.new([vs[i] for i in f_])
me = bpy.data.meshes.new('ch'); bm.to_mesh(me); o = bpy.data.objects.new('cheese', me); bpy.context.collection.objects.link(o); o.data.materials.append(ch)
o.location = (.01, .14, .432); o.rotation_euler = (0, 0, math.radians(-150)); o.modifiers.new('b', 'BEVEL').width = .004
bowl = mat('bowl', (.32, .4, .5), rough=.25, coat=.5)
lathe([(0, 0), (.05, 0), (.08, .04), (.085, .055), (.075, .05), (0, .012)], (.07, 0, .432), bowl, segs=48)
for k, (dx, dy, dz, col) in enumerate(((-.03, -.02, .06, (.93, .86, .72)), (.03, -.015, .06, (.9, .8, .64)), (0, .03, .062, (.95, .9, .8)), (0, -.005, .095, (.3, .55, .45)))):
    e = sph(.028, (.07 + dx, dy, .432 + dz), mat('egg%d' % k, col, rough=.4, coat=.3 if k < 3 else .7), scale=(.78, .78, 1))
    e.rotation_euler = (math.radians(70), 0, k)
jar = lambda x, y, h, r, z=.432: lathe([(0, 0), (r, 0), (r, h), (r * .85, h + .01), (r * .85, h + .02), (0, h + .02)], (x, y, z), glass((.85, .95, .9), rough=.03), segs=48)
jar(.24, 0, .16, .055); cyl(.052, .12, (.24, 0, .495), mat('brine', (.75, .82, .7), rough=.05, transmission=.7), verts=32)
for k in range(5): sph(.022, (.24 + .02 * math.cos(k * 2.3), .02 * math.sin(k * 2.3), .47 + k * .02), A.flesh('oyster', (.82, .78, .7), sss=.3, rough=.3), scale=(1, .7, .45))
cyl(.05, .02, (.24, 0, .61), mat('lid', (.55, .42, .2), rough=.4, metal=.6), verts=32)

# bottom: brain in a pudding basin labelled NOT PUDDING, a jar of eyes, Monday's hand, one lemon
basin = mat('basin', (.9, .87, .8), rough=.3, coat=.4)
lathe([(0, 0), (.06, 0), (.1, .09), (.105, .1), (.098, .1), (0, .01)], (-.22, 0, .01), basin, segs=48)
place(A.brain, (-.22, 0, .12), s=.95, rot=(0, 0, math.radians(-20)))
lp = R.label_png('NOT PUDDING', bg=(240, 234, 216), fg=(60, 30, 25), w=360, h=90)
P.plane(.1, .025, (-.22, -.103, .06), (math.radians(80), 0, 0), imgmat('np', lp, rough=.8))
jar(0, 0, .18, .06, .01); cyl(.057, .15, (0, 0, .09), mat('brine2', (.8, .86, .76), rough=.05, transmission=.7), verts=32)
cyl(.055, .02, (0, 0, .2), mat('lid2', (.55, .42, .2), rough=.4, metal=.6), verts=32)
for k, (dx, dz, rz) in enumerate(((-.02, .05, 40), (.022, .08, -30), (-.01, .12, 10), (.02, .14, 70))):
    place(A.eyeball, (dx, -.01, .01 + dz), s=1.6, rot=(0, 0, math.radians(rz)))
mus = cloth((.88, .84, .74), 'muslin', sheen=.2, tex='nap', scale=10)
def hand(P_):
    d = D.ell(P_, (0, 0, 0), (.05, .03, .02))
    for k, a in enumerate((-.5, -.17, .15, .45)): d = D.U(d, D.cap(P_, (.045, .02 * math.sin(a) * 2, 0), (.1 - abs(a) * .03, .05 * math.sin(a), -.003), .011, .009), .006)
    d = D.U(d, D.cap(P_, (-.01, .028, -.002), (.03, .055, -.004), .011, .01), .006); d = D.U(d, D.cap(P_, (-.05, 0, 0), (-.09, 0, 0), .026), .01)
    return d + .002 * np.sin(P_[..., 0] * 300 + P_[..., 1] * 200)
v, f_ = D.mesh(hand, (-.13, -.08, -.04), (.13, .1, .04), .0025); h = D.to_blender(v, f_, 'hand'); h.data.materials.append(mus)
h.location = (.18, .02, .04); h.rotation_euler = (0, 0, math.radians(200))
tag = R.label_png('MONDAY', bg=(232, 224, 200), fg=(50, 40, 30), w=260, h=90)
P.plane(.06, .022, (.2, -.06, .072), (math.radians(30), 0, math.radians(-10)), imgmat('mon', tag, rough=.85))
lem = mat('lemon', (.95, .78, .08), rough=.35, coat=.3, tex=TX['plaster'], scale=40, amt=.2, bump=.3)
sph(.038, (.3, -.05, .045), lem, scale=(1.25, 1, 1)); sph(.008, (.35, -.05, .045), lem)

# each thing on its own, as a real 3D model you can turn (21 Dec 2026, Marie: "can contents rotate?"): PEC_ICE_GLB=1 exports
# assets/3d/ice-<key>.glb, one per thing, found by where it sits; the zinc, the oak, the racks and the drip tray stay behind
ITEMS = {'ice': (-.12, .03, .99), 'milk': (.18, 0, .98), 'butter': (.3, -.04, .9), 'heart': (-.24, -.06, .48), 'cheese': (-.04, .1, .46),
         'eggs': (.07, 0, .48), 'oysters': (.24, 0, .52), 'brain': (-.22, 0, .1), 'eyes': (0, 0, .1), 'hand': (.17, -.01, .05), 'lemon': (.31, -.05, .045)}
if os.environ.get('PEC_ICE_GLB'):
    SKIP = {'zinc', 'rack', 'oak', 'water'}
    groups = {k: [] for k in ITEMS}
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type not in ('MESH', 'CURVE', 'FONT') or getattr(o, 'is_shadow_catcher', False): continue
        if any(ms.material and ms.material.name.split('.')[0] in SKIP for ms in o.material_slots): continue
        c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
        if c.z > 1.2 or (abs(c.x) > W / 2 - .01): continue
        k = min(ITEMS, key=lambda n: (Vector(ITEMS[n]) - c).length); groups[k].append(o)
    for k, objs in groups.items():
        for o in bpy.context.scene.objects: o.hide_render = o not in objs
        P.export_glb('assets/3d/ice-%s.png' % k)
    sys.exit()
lamp_glow((0, -.45, .9), 3, (.9, .95, 1.), .3)
shoot(s, '/home/claude/petunias-peculiarium/assets/rooms/icebox-open.png', elev=4, anchor='center', target=((900, 1300), (30, 30, 870, 1270)), key=1.2)
from PIL import Image
Image.open('/home/claude/petunias-peculiarium/assets/rooms/icebox-open.png').save('/home/claude/petunias-peculiarium/assets/rooms/icebox-open.webp', quality=86, method=6)
os.remove('/home/claude/petunias-peculiarium/assets/rooms/icebox-open.png')   # the site uses the webp
