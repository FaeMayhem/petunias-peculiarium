"""Furniture that had still been plain boxes, modelled properly (25 Dec 2026, from the site assessment's item 5).

Every maker builds in a local frame (x across the piece, y its depth with the front at -y, z up), is placed at loc and turned by
ang about z, and returns its objects for hot(). Used by the room scripts.
"""
import math, random, os, bpy, bmesh
from mathutils import Vector, Matrix
from room3d import box, cyl, sph, lathe, mat

def _placer(loc, ang):
    x, y, z = loc; R = Matrix.Rotation(ang, 3, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, dz)); return (x + v.x, y + v.y, z + v.z)
    return P

def _mesh(name, bm, m, smooth=True, bevel=0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return o

def cushion(size, loc, ang, m, puff=.35, tufts=0, tuft_m=None):
    """an upholstered pad: a box that swells in the middle and rounds at its edges, with optional buttoned tufts on its front (-y) face"""
    sx, sy, sz = size; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
    P = _placer(loc, ang); out = []
    for v in bm.verts:
        u, w, h = v.co.x * 2, v.co.y * 2, v.co.z * 2                       # -1..1
        r = max(abs(u), abs(w), abs(h)); n = Vector((u, w, h)).normalized() if r else Vector((0, 0, 1))
        q = Vector((u, w, h)) * (1 - puff * .5) + n * puff * .5 * 1.5      # between a box and a ball
        v.co = Vector(P(q.x * sx / 2, q.y * sy / 2, q.z * sz / 2))
    o = _mesh('cushion', bm, m); o.modifiers.new('s', 'SUBSURF').levels = 1; out.append(o)
    if tufts:
        cols = tufts; rows = max(2, int(round(tufts * sz / sx)))
        for i in range(cols):
            for j in range(rows):
                u = (i + .5 + (.5 if j % 2 else 0)) / (cols + .5) * 2 - 1; h = (j + .5) / rows * 2 - 1
                out.append(sph(.014, P(u * sx * .42, -sy * .5 * 1.02, h * sz * .4), tuft_m or m, (1, .5, 1)))
    return out

def wing_chair(loc, ang, frame_m, uph, name=None):
    """a Victorian wing armchair: deep buttoned back, scrolled wings, rolled arms, a loose seat cushion, turned front legs on brass
    castors and raked back legs. It faces -y in its own frame (the same way round as the old one)."""
    P = _placer(loc, ang); parts = []; rz = (0, 0, ang)
    brass = mat('castor', (.8, .6, .25), metal=1, rough=.3)
    parts += cushion((.74, .66, .26), P(0, 0, .33), ang, uph, .3)                                   # the seat box
    parts += cushion((.6, .56, .16), P(0, -.03, .53), ang, uph, .7)                                 # the loose cushion
    parts += cushion((.72, .2, .86), P(0, .29, .86), ang, uph, .35, tufts=4, tuft_m=frame_m)        # the buttoned back
    for sx in (-1, 1):
        parts.append(cyl(.085, .6, P(sx * .37, -.02, .66), uph, rot=(math.pi / 2, 0, ang), verts=20))        # the rolled arm
        parts += cushion((.13, .6, .34), P(sx * .37, -.02, .5), ang, uph, .3)
        parts.append(cyl(.07, .04, P(sx * .37, -.33, .66), frame_m, rot=(math.pi / 2, 0, ang), verts=20))    # the arm's carved roundel
        parts += cushion((.13, .3, .58), P(sx * .385, .18, 1.02), ang, uph, .5)                              # the wing
        parts.append(lathe([(.02, 0), (.03, .02), (.022, .05), (.035, .09), (.04, .15), (.03, .2)], P(sx * .32, -.29, .035), frame_m, segs=16))
        parts.append(sph(.022, P(sx * .32, -.29, .022), brass))
        b = box((.045, .045, .24), P(sx * .32, .31, .1), frame_m, .01, rot=(-.22, 0, ang)); parts.append(b)
    parts.append(box((.7, .03, .05), P(0, -.33, .22), frame_m, .01, rot=rz))                         # the show-wood front rail
    return parts

def panel_case(size, loc, ang, m, panel_m=None, cols=2, rows=1, kind='doors', pull_m=None, cornice=.06, plinth=.08, feet=False, label_m=None, top_m=None):
    """a piece of case furniture made the way one is: a carcass, a moulded cornice, a plinth or bun feet, and a front of framed
    panels. kind = 'doors' (raised panels, a knob or escutcheon each) or 'drawers' (each with cup pulls, and a brass label holder if
    label_m is given). The front is at -y."""
    w, d, h = size; P = _placer(loc, ang); rz = (0, 0, ang); parts = []; pm = panel_m or m
    pull_m = pull_m or mat('casebrass', (.8, .6, .25), metal=1, rough=.3)
    z0 = plinth
    parts.append(box((w, d, h - plinth - cornice), P(0, 0, z0 + (h - plinth - cornice) / 2), m, .004, rot=rz))
    if cornice:
        parts.append(box((w + .05, d + .04, cornice * .45), P(0, -.01, h - cornice * .22), top_m or m, .008, rot=rz))
        parts.append(box((w + .025, d + .02, cornice * .55), P(0, -.005, h - cornice * .72), m, .012, rot=rz))
    if feet:
        for sx in (-1, 1):
            for sy in (-1, 1): parts.append(lathe([(.03, 0), (.045, .02), (.04, plinth * .6), (.03, plinth)], P(sx * (w / 2 - .06), sy * (d / 2 - .06), 0), m, segs=14))
    else:
        parts.append(box((w + .03, d + .02, plinth), P(0, -.005, plinth / 2), m, .01, rot=rz))
    fw, fh = w / cols, (h - plinth - cornice) / rows
    for i in range(cols):
        for j in range(rows):
            u = -w / 2 + fw * (i + .5); zc = z0 + fh * (j + .5); st = min(.045, fw * .14)
            # the frame: two stiles and two rails standing proud, then the panel raised in two steps inside them
            for q in (-1, 1):
                parts.append(box((st, .02, fh - .012), P(u + q * (fw / 2 - st / 2 - .004), -d / 2 - .008, zc), m, .003, rot=rz))
                parts.append(box((fw - 2 * st + .004, .017, st), P(u, -d / 2 - .0075, zc + q * (fh / 2 - st / 2 - .004)), m, .003, rot=rz))
            parts.append(box((fw - 2 * st - .02, .012, fh - 2 * st - .02), P(u, -d / 2 - .004, zc), pm, .006, rot=rz))
            if kind == 'doors':
                parts.append(box((fw - 2 * st - .07, .012, fh - 2 * st - .07), P(u, -d / 2 - .012, zc), pm, .008, rot=rz))
                side = 1 if i < cols / 2 else -1
                parts.append(sph(.016, P(u + side * (fw / 2 - st / 2), -d / 2 - .03, zc), pull_m))
                parts.append(cyl(.012, .004, P(u + side * (fw / 2 - st / 2), -d / 2 - .02, zc - .06), pull_m, rot=(math.pi / 2, 0, ang), verts=12))
            else:
                n = 2 if fw > .5 else 1
                for q in range(n):
                    pu = u + (q - (n - 1) / 2) * fw * .5
                    bpy.ops.mesh.primitive_torus_add(major_radius=.028, minor_radius=.007, location=P(pu, -d / 2 - .022, zc - .012), rotation=(math.pi / 2, 0, ang))
                    t = bpy.context.active_object; t.scale = (1, 1, .55); t.data.materials.append(pull_m); parts.append(t)
                if label_m and fh > .09:
                    parts.append(box((.09, .004, .035), P(u, -d / 2 - .02, zc + fh * .22), pull_m, .002, rot=rz))
                    parts.append(box((.078, .004, .024), P(u, -d / 2 - .023, zc + fh * .22), label_m, 0, rot=rz))
    return parts

def mantelpiece(loc, ang, stone, w=1.8, h=1.25, d=.34, opening=(.8, .78), tile_m=None, iron=None, brass=None):
    """a chimneypiece: plinth blocks, pilasters with capitals, a frieze with a centre tablet, corbels under a moulded shelf, a
    tiled slip round the opening, a cast-iron register grate with bars, and a brass fender. Its face is at -y; the wall at +y."""
    P = _placer(loc, ang); rz = (0, 0, ang); parts = []; ow, oh = opening
    iron = iron or mat('grateiron', (.02, .02, .022), metal=.7, rough=.45); brass = brass or mat('fenderbrass', (.8, .6, .25), metal=1, rough=.3)
    tile_m = tile_m or mat('slip', (.08, .2, .16), rough=.12, coat=.8)
    parts.append(box((w, d * .5, h), P(0, d * .25, h / 2), stone, .005, rot=rz))                       # the body against the wall
    for sx in (-1, 1):
        px = sx * (w / 2 - .14)
        parts.append(box((.28, d * .75, .16), P(px, d * .12, .08), stone, .01, rot=rz))               # plinth block
        parts.append(box((.2, d * .62, h - .42), P(px, d * .16, .16 + (h - .42) / 2), stone, .008, rot=rz))   # pilaster
        for k in (-1, 0, 1): parts.append(box((.025, .02, h - .5), P(px + k * .055, -d * .16, .2 + (h - .5) / 2), stone, .008, rot=rz))   # its flutes, as fillets
        parts.append(box((.26, d * .72, .07), P(px, d * .13, h - .23), stone, .012, rot=rz))           # capital
        cb = lathe([(.0, 0), (.05, .0), (.09, .05), (.06, .1), (.1, .15)], P(px, -d * .15, h - .19), stone, segs=4); parts.append(cb)   # corbel
    parts.append(box((w - .1, d * .58, .17), P(0, d * .2, h - .105), stone, .008, rot=rz))             # frieze
    parts.append(box((.42, .03, .11), P(0, -d * .1, h - .105), stone, .012, rot=rz))                   # its centre tablet
    parts.append(box((w + .16, d + .1, .05), P(0, -.02, h + .005), stone, .014, rot=rz))                # the shelf, in two mouldings
    parts.append(box((w + .08, d + .04, .04), P(0, -.01, h - .035), stone, .014, rot=rz))
    sw = (w - .56 - ow) / 2                                                                             # tiled slips
    for sx in (-1, 1): parts.append(box((sw, .02, oh + .1), P(sx * (ow / 2 + sw / 2), -.005, (oh + .1) / 2), tile_m, .002, rot=rz))
    parts.append(box((ow + 2 * sw, .02, h - .2 - oh - .1), P(0, -.005, oh + .1 + (h - .2 - oh - .1) / 2), tile_m, .002, rot=rz))
    parts.append(box((ow, d * .5, oh), P(0, d * .26 - .012, oh / 2), mat('firebackdark', (.008, .007, .006), rough=1), 0, rot=rz))   # the dark of the opening
    parts.append(box((ow + .04, .03, .05), P(0, -.01, oh + .02), iron, .006, rot=rz))                   # the register's hood
    for k in range(7): parts.append(cyl(.009, ow * .8, P(0, -.04 - .012 * (k % 2), .14 + k * .035), iron, rot=(0, math.pi / 2, ang), verts=8))   # grate bars
    for sx in (-1, 1): parts.append(lathe([(.02, 0), (.012, .05), (.016, .36), (.028, .4), (.012, .44)], P(sx * ow * .42, -.05, 0), iron, segs=10))
    parts.append(box((ow + .5, .5, .03), P(0, -.3, .015), mat('hearthslab', (.06, .06, .065), rough=.4), .004, rot=rz))        # the hearth
    for (sz_, lc) in (((ow + .46, .02, .09), (0, -.53, .075)), ((.02, .44, .09), (-(ow + .46) / 2, -.31, .075)), ((.02, .44, .09), ((ow + .46) / 2, -.31, .075))):
        parts.append(box(sz_, P(*lc), brass, .004, rot=rz))                                              # the fender
    return parts

def turned_table(loc, ang, m, w=1.5, d=.85, h=.76, drawer=True, pull_m=None):
    """a scrubbed kitchen table: a thick plank top with breadboard ends, a deep apron with a drawer, four turned legs"""
    P = _placer(loc, ang); rz = (0, 0, ang); parts = []
    parts.append(box((w - .15, d, .045), P(0, 0, h - .022), m, .008, rot=rz))                                               # it stops inside the breadboard ends (30 Dec: ending in one plane with them, it flickered on phones and baked black)
    for sx in (-1, 1): parts.append(box((.09, d + .004, .047), P(sx * (w / 2 - .045), 0, h - .022), m, .006, rot=rz))        # breadboard ends
    for k in range(1, 5): parts.append(box((w - .18, .003, .002), P(0, -d / 2 + k * d / 5, h + .0005), mat('plankjoin', (.05, .03, .02), rough=1), 0, rot=rz))
    parts.append(box((w - .22, d - .2, .13), P(0, 0, h - .11), m, .004, rot=rz))                                           # apron
    prof = [(.04, 0), (.028, .02), (.036, .07), (.024, .11), (.04, .28), (.03, .38), (.042, .46), (.034, .5), (.045, .52), (.045, h - .17)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(lathe(prof, P(sx * (w / 2 - .14), sy * (d / 2 - .12), 0), m, segs=16))
            parts.append(box((.09, .09, .13), P(sx * (w / 2 - .14), sy * (d / 2 - .12), h - .11), m, .004, rot=rz))
    if drawer:
        parts.append(box((.5, .02, .09), P(0, -(d - .2) / 2 - .008, h - .11), m, .006, rot=rz))
        parts.append(sph(.022, P(0, -(d - .2) / 2 - .035, h - .11), pull_m or m))
    return parts

def starchart_png(name, seed, px=600):
    """a pinned star chart, drawn: a polar grid, stars of several magnitudes, and a few constellation figures joined by lines"""
    from PIL import Image, ImageDraw
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room3d-art', 'starchart-%s.png' % name)
    rnd = random.Random(seed); W, H = px, int(px * .8); im = Image.new('RGB', (W, H), (226, 214, 186)); d = ImageDraw.Draw(im)
    ink = (38, 46, 80); faint = (150, 150, 160); cx, cy = W / 2, H / 2
    d.rectangle((8, 8, W - 9, H - 9), outline=ink, width=3); d.rectangle((16, 16, W - 17, H - 17), outline=ink, width=1)
    for r in range(60, int(W * .7), 60): d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=faint)
    for k in range(12):
        a = k * math.pi / 6; d.line((cx, cy, cx + math.cos(a) * W, cy + math.sin(a) * W), fill=faint)
    d.rectangle((0, 0, W, 16), fill=(226, 214, 186)); d.rectangle((0, H - 16, W, H), fill=(226, 214, 186))
    d.rectangle((0, 0, 16, H), fill=(226, 214, 186)); d.rectangle((W - 16, 0, W, H), fill=(226, 214, 186))
    d.rectangle((8, 8, W - 9, H - 9), outline=ink, width=3); d.rectangle((16, 16, W - 17, H - 17), outline=ink, width=1)
    for k in range(170):
        x, y = rnd.uniform(26, W - 26), rnd.uniform(26, H - 26); r = rnd.choice((1, 1, 1, 1.5, 2)); d.ellipse((x - r, y - r, x + r, y + r), fill=ink)
    for c in range(5):
        x, y = rnd.uniform(90, W - 90), rnd.uniform(80, H - 80); pts = [(x, y)]
        for k in range(rnd.randint(3, 6)):
            x += rnd.uniform(-70, 70); y += rnd.uniform(-55, 55); x = min(max(x, 30), W - 30); y = min(max(y, 30), H - 30); pts.append((x, y))
        d.line(pts, fill=ink, width=2)
        if rnd.random() < .5: d.line((pts[1], pts[-1]), fill=ink, width=1)
        for (x, y) in pts:
            r = rnd.choice((3, 4, 5)); d.ellipse((x - r, y - r, x + r, y + r), fill=ink)
            if r == 5:
                for a in range(4): d.line((x, y, x + 9 * math.cos(a * math.pi / 2 + .78), y + 9 * math.sin(a * math.pi / 2 + .78)), fill=ink)
    im.save(p); return p
