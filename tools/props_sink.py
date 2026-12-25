"""The kitchen's soapstone sink and cast-iron pitcher pump, modelled properly (25 Dec 2026; it had been a solid box with a dark
square on top, and the pump three iron rods). Used by tools/room3d_kitchen.py. The anchors a-sink, a-gush and a-handle stay put."""
import math, bpy
from mathutils import Vector
from room3d import box, cyl, sph, lathe, mat
from props_instruments import tube

def carve(o, cutter):
    m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(cutter, do_unlink=True); return o

def sink(cx, cy, stone, iron, brass, rubber, dark, wood, soap, enamel):
    P = []; top = .96
    # the basin: one block of soapstone, hollowed, with a rolled front lip
    b = box((1.0, .6, .29), (cx, cy, top - .145), stone, .02)
    cut = box((.84, .46, .3), (cx, cy, top - .2 + .15), None, .05)
    P.append(carve(b, cut))
    P.append(box((1.04, .05, .035), (cx, cy + .3, top - .005), stone, .015))          # the front lip
    P.append(box((1.04, .04, .14), (cx, cy - .305, top + .06), stone, .01))           # the splash board against the wall
    # the drain with a brass strainer, and the plug on its chain hooked over the rim
    dx, dy = cx + .22, cy + .02
    P.append(cyl(.035, .006, (dx, dy, top - .197), brass, verts=32))
    for k in range(6): P.append(cyl(.004, .008, (dx + .016 * math.cos(k), dy + .016 * math.sin(k), top - .196), dark, verts=8))
    P.append(cyl(.005, .008, (dx, dy, top - .196), dark, verts=8))
    P.append(lathe([(.03, 0), (.034, .02), (.006, .028)], (cx - .3, cy + .29, top + .0), rubber, segs=24))
    links = []
    for k in range(22):
        t = k / 21; links.append((cx - .3 + (dx + .02 - (cx - .3)) * t, cy + .29 - (.29 - .04) * t ** .7, top + .02 - .2 * math.sin(math.pi * min(1, t * 1.3)) * (1 if t > .2 else t * 5)))
    P.append(tube(links, .0022, brass, res=2))
    # the drainboard to the left: a grooved, sloping soapstone slab
    bx0, bx1 = cx - 1.05, cx - .5
    P.append(box((bx1 - bx0, .6, .05), ((bx0 + bx1) / 2, cy, top - .025), stone, .01, rot=(0, -.03, 0)))
    for k in range(7): P.append(box((bx1 - bx0 - .08, .012, .004), ((bx0 + bx1) / 2, cy - .21 + .07 * k, top + .0), dark, 0, rot=(0, -.03, 0)))
    P.append(box((.08, .6, .7), (bx0 + .04, cy, .35), stone, .02))                     # its leg
    # on the rim and the board: a cake of yellow soap, a scrubbing brush, an enamel jug
    P.append(box((.08, .05, .03), (cx - .38, cy - .22, top + .015), soap, .008))
    P.append(box((.13, .05, .03), (cx + .15, cy - .24, top + .03), wood, .008))
    for k in range(10): P.append(box((.008, .04, .03), (cx + .095 + .012 * k, cy - .24, top + .0), mat('bristle', (.55, .45, .3), rough=.9), 0))
    P.append(lathe([(.06, 0), (.065, .02), (.07, .1), (.05, .17), (.045, .2), (.05, .22)], (bx0 + .2, cy - .05, top + .005), enamel, segs=40))
    P.append(tube([(bx0 + .2 + .06, cy - .05, top + .18), (bx0 + .2 + .11, cy - .05, top + .15), (bx0 + .2 + .1, cy - .05, top + .06), (bx0 + .2 + .068, cy - .05, top + .04)], .007, enamel, res=2))
    return P

def pump(px, py, iron, brass, turn=.7):
    """a cast-iron pitcher pump bolted to the sink's back corner, the spout turned out over the basin, the handle up and back.
    Returns (objects, spout tip, handle end)."""
    P = []; z0 = .96; S = 1.25; u = Vector((-math.sin(turn), math.cos(turn), 0))          # the way the spout points
    def at(d, z): return (px + u.x * d * S, py + u.y * d * S, z0 + (z - z0) * S)
    P.append(cyl(.075, .025, (px, py, z0 + .012), iron, verts=32))
    for k in range(4): P.append(sph(.01, (px + .06 * math.cos(k * math.pi / 2 + .78), py + .06 * math.sin(k * math.pi / 2 + .78), z0 + .026), iron))
    body = [(r * S, h * S) for r, h in [(.045, 0), (.05, .03), (.04, .07), (.05, .12), (.055, .3), (.06, .42), (.07, .45), (.072, .5), (.062, .52), (.064, .56), (.04, .6), (.012, .62)]]
    P.append(lathe(body, (px, py, z0 + .02), iron, segs=40))
    for k in range(3): P.append(cyl((.058 + .004 * k) * S, .01, (px, py, z0 + (.2 + .1 * k) * S), iron, verts=40))    # cast rings on the barrel
    sp = [at(.05 + .27 * (k / 12), z0 + .43 + .03 * math.sin(math.pi * (k / 12) * .8) - .06 * (k / 12) ** 3) for k in range(13)]
    P.append(tube(sp, .03 * S, iron, r_end=.017 * S))
    tip = Vector(sp[-1]); P.append(lathe([(.017, 0), (.022, .01), (.02, .02)], tip + Vector((0, 0, -.015)), iron, segs=24, rot=(math.pi, 0, 0)))
    fz = z0 + .62; side = Vector((u.y, -u.x, 0))
    for sx in (-.022, .022):
        q = Vector(at(-.03, fz + .04)) + side * sx; P.append(box((.012, .012, .12), tuple(q), iron, .004))
    P.append(cyl(.009, .07, at(-.04, fz + .085), brass, rot=tuple(Vector((0, 0, 1)).rotation_difference(side).to_euler())))
    hl = [at(-.04 - .3 * (k / 12), fz + .085 + .2 * (k / 12) - .09 * (k / 12) ** 2) for k in range(13)]
    P.append(tube(hl, .018, iron, r_end=.013)); P.append(sph(.022, hl[-1], iron, (1.2, 1.2, 1)))
    P.append(tube([at(-.02, fz + .02), at(-.03, fz + .085)], .012, iron))
    return P, tip, Vector(hl[-1])

def gingham_png():
    """red-and-white gingham, woven: the overlap of two stripe sets, with a fine thread texture"""
    import os, numpy as np
    from PIL import Image
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room3d-art', 'gingham.png')
    if os.path.exists(p): return p
    n = 512; x = np.arange(n); band = ((x // 32) % 2).astype(np.float32)
    a = band[None, :] + band[:, None]                                       # 0 white, 1 half, 2 full red
    rng = np.random.default_rng(4); thread = .93 + .07 * np.sin(x[None, :] * 2.1) * np.sin(x[:, None] * 2.3) + rng.normal(0, .02, (n, n))
    white = np.array([235, 228, 214], np.float32); red = np.array([150, 28, 34], np.float32)
    col = white[None, None] + (red - white)[None, None] * (a[..., None] / 2) ** .8
    Image.fromarray(np.clip(col * thread[..., None], 0, 255).astype(np.uint8)).save(p); return p

def curtain(cx, y, z_top, w, h, m, folds=9):
    """a gathered curtain on a rod: a sheet waved into soft folds, hem a little fuller than the head"""
    import bmesh
    bm = bmesh.new(); nu, nv = 64, 12; uv_rows = []; vs = []
    for j in range(nv + 1):
        t = j / nv; row = []
        for i in range(nu + 1):
            s = i / nu; amp = .013 + .008 * t
            row.append(bm.verts.new((cx - w / 2 + w * s, y + amp * math.sin(s * folds * 2 * math.pi), z_top - h * t)))
        vs.append(row)
    uv = bm.loops.layers.uv.new()
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / nu * 6.5, 1 - b / nv * 2.6)
    me = bpy.data.meshes.new('curtain'); bm.to_mesh(me); o = bpy.data.objects.new('curtain', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(m); o.modifiers.new('s', 'SOLIDIFY').thickness = .003
    for p in me.polygons: p.use_smooth = True
    return o
