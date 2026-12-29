"""A desk typewriter, modelled part by part (29 Dec 2026; Marie: "a typewriter in the library"). A front-strike standard machine of about 1900: a black japanned
frame with gold lining, four banks of round glass-topped keys in nickel rings, a space bar, the fan of type bars in its basket, two ribbon spools, and on top the carriage:
a rubber platen with its knobs, the paper table, the scale, the line-space lever. About 14 in wide across the knobs, 13 in deep, 10 in high.

    typewriter(loc, face, name='STANDARD', paper=True)      -> the list of its parts. loc: the middle of its base on the table; face: the way its keys look (radians, 0 = toward -y)

No maker's name is used: the plate reads whatever `name` says. `python3 tools/props_typewriter.py out.png` makes a picture of it alone.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_china as CH
from PIL import Image, ImageDraw, ImageFont

ROWS = ('2345678901-', 'QWERTYUIOP', 'ASDFGHJKL;', 'ZXCVBNM,.?')          # back to front


def _plate(name, w=560, h=120):
    im = Image.new('RGB', (w, h), (10, 10, 11)); d = ImageDraw.Draw(im); g = (196, 150, 62); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 46)
    d.rounded_rectangle((8, 8, w - 8, h - 8), 16, outline=g, width=3); d.rounded_rectangle((16, 16, w - 16, h - 16), 11, outline=(120, 90, 36), width=1)
    d.text((w / 2 - d.textlength(name, font=F) / 2, h / 2 - 30), name, font=F, fill=g)
    for x in (40, w - 40): d.ellipse((x - 9, h / 2 - 9, x + 9, h / 2 + 9), outline=g, width=3)
    p = os.path.join(TEX, 'tw-plate-%s.png' % name.lower().replace(' ', '-')); im.save(p); return p

def _keys_png():
    """the key tops, one sheet: a letter on ivory under glass, sixteen across"""
    n = 8; s = 64; im = Image.new('RGB', (n * s, 6 * s), (226, 218, 196)); d = ImageDraw.Draw(im); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34)
    for i, ch in enumerate(''.join(ROWS)):
        x, y = (i % n) * s, (i // n) * s; d.ellipse((x + 3, y + 3, x + s - 3, y + s - 3), fill=(236, 230, 212), outline=(40, 34, 30), width=3); d.text((x + s / 2 - d.textlength(ch, font=F) / 2, y + s / 2 - 21), ch, font=F, fill=(26, 22, 20))
    p = os.path.join(TEX, 'tw-keys.png'); im.save(p); return p

def _page_png(seed=3, w=420, h=560):
    """a sheet in the machine: lines of typing too small to read, a paragraph begun"""
    import random; r = random.Random(seed); im = Image.new('RGB', (w, h), (236, 231, 216)); d = ImageDraw.Draw(im)
    for k in range(7):
        y = h - 60 - k * 22; x = 52 + (34 if k == 6 else 0); end = w - 50 - (r.randint(60, 200) if k == 0 else r.randint(0, 26))
        while x < end:
            l = r.randint(8, 44); d.line((x, y, min(end, x + l), y), fill=(52, 46, 44), width=3); x += l + 9
    p = os.path.join(TEX, 'tw-page-%d.png' % seed); im.save(p); return p


def typewriter(loc, face=0., name='STANDARD', paper=True, seed=3):
    bpy.context.view_layer.update(); before = set(bpy.data.objects); B = bpy.data.materials
    blk = B.get('twblack') or mat('twblack', (.012, .012, .014), rough=.22, coat=.8); nk = B.get('twnickel') or mat('twnickel', (.72, .72, .7), metal=1, rough=.22)
    rub = B.get('twrubber') or mat('twrubber', (.03, .03, .03), rough=.8); steel = B.get('twsteel') or mat('twsteel', (.34, .34, .35), metal=1, rough=.38); rib = B.get('twribbon') or mat('twribbon', (.02, .015, .03), rough=.9, sheen=.4)
    gilt = B.get('twgilt') or mat('twgilt', (.72, .52, .2), metal=1, rough=.3)
    # ------------------------------------------------------------ the frame
    box((.3, .31, .03), (0, -.01, .023), blk, .008)                                       # the bed
    for sx in (-1, 1):
        box((.028, .16, .145), (sx * .136, .075, .085), blk, .012)                         # the side towers that carry the carriage
        box((.016, .15, .04), (sx * .142, -.085, .05), blk, .006)                          # the keyboard's cheeks
        box((.0015, .13, .003), (sx * .1508, .075, .135), gilt, 0); box((.0015, .13, .003), (sx * .1508, .075, .04), gilt, 0)      # gold lining
        for sy in (-.13, .12): cyl(.013, .01, (sx * .125, sy - .01, .005), rub, verts=14, bevel=0)                                 # rubber feet
    box((.3, .028, .15), (0, .141, .083), blk, .01); box((.3, .014, .022), (0, -.158, .041), blk, .005)                            # the back, the front rail
    box((.246, .12, .012), (0, .085, .152), blk, .004)                                                                             # the top plate, under the carriage
    box((.246, .012, .06), (0, .012, .068), blk, .004)                                                                             # the shield behind the keys
    pl = plane_img(_plate(name), .15, .032, (0, .0055, .07), (math.pi / 2, 0, 0), name='twplate', rough=.3)
    # ------------------------------------------------------------ the keys: four banks, each a step higher
    kp = _keys_png(); km = imgmat('twkeys-m', kp, .12, 0.); i = 0
    for r_, row in enumerate(ROWS):
        y = -.058 - r_ * .026; z = .104 - r_ * .013; n = len(row)
        for k in range(n):
            x = (k - (n - 1) / 2) * .0232 + (r_ - 1.5) * .0045
            cyl(.0098, .005, (x, y, z), nk, verts=14, bevel=0)
            bpy.ops.mesh.primitive_circle_add(vertices=14, radius=.0082, fill_type='NGON', location=(x, y, z + .0027)); t = bpy.context.active_object; t.data.materials.append(km)
            uv = t.data.uv_layers.new(name='UVMap') if not t.data.uv_layers else t.data.uv_layers[0]; cu, cv = (i % 8 + .5) / 8, 1 - (i // 8 + .5) / 6
            for lp in t.data.loops: v = t.data.vertices[lp.vertex_index].co; uv.data[lp.index].uv = (cu + v.x / .0082 * .058, cv + v.y / .0082 * .077)
            cyl(.0016, z - .03, (x, y + .004, (z + .03) / 2), steel, verts=5, bevel=0); i += 1
    box((.2, .016, .009), (0, -.142, .054), blk, .004); [cyl(.0016, .03, (sx * .08, -.138, .04), steel, verts=5, bevel=0) for sx in (-1, 1)]       # the space bar
    for sx in (-1, 1): cyl(.0098, .005, (sx * .128, -.11, .065), nk, verts=14, bevel=0); cyl(.0083, .0012, (sx * .128, -.11, .0682), blk, verts=14, bevel=0)   # the shift keys
    # ------------------------------------------------------------ the basket: a fan of type bars lying in their half circle, and the guide they strike through
    C = Vector((0, .05, .15)); Fw = Vector((0, -math.cos(.6), -math.sin(.6))); X = Vector((1, 0, 0)); Up = X.cross(Fw)
    for k in range(30):
        a = math.radians(-78 + 156 * k / 29); p0 = C + (X * math.sin(a) + Fw * math.cos(a)) * .03; p1 = C + (X * math.sin(a) + Fw * math.cos(a)) * .092 - Up * .004
        b = box((.0028, (p1 - p0).length, .0022), (0, 0, 0), steel, 0); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Vector((0, 1, 0)).rotation_difference((p1 - p0).normalized()); b.location = (p0 + p1) / 2
        box((.0042, .0042, .005), tuple(p1), steel, 0)
    arc = lambda r, dz: [tuple(C + (X * math.sin(math.radians(t)) + Fw * math.cos(math.radians(t))) * r - Up * dz) for t in range(-84, 85, 12)]
    CH.tube(arc(.098, .006), [.0055] * 15, blk, 8, 'twsegment'); CH.tube(arc(.027, -.002), [.004] * 15, nk, 6, 'twcomb')
    box((.012, .004, .02), (0, .05, .168), nk, .001)                                                                               # the type guide
    # ------------------------------------------------------------ the ribbon and its spools
    for sx in (-1, 1):
        cyl(.027, .011, (sx * .088, .075, .1645), blk, verts=24, bevel=.002); cyl(.0285, .0015, (sx * .088, .075, .171), nk, verts=24, bevel=0); cyl(.006, .008, (sx * .088, .075, .174), nk, verts=10, bevel=0)
    box((.172, .0012, .011), (0, .053, .171), rib, 0)
    # ------------------------------------------------------------ the carriage
    box((.33, .03, .012), (0, .118, .164), nk, .003); box((.33, .012, .012), (0, .086, .164), steel, .002)                          # its rails
    for sx in (-1, 1):
        box((.007, .072, .052), (sx * .158, .112, .192), blk, .004)                                                                 # its ends
        cyl(.021, .014, (sx * .178, .112, .2), blk, rot=(0, math.pi / 2, 0), verts=20, bevel=.003); cyl(.0225, .003, (sx * .1715, .112, .2), nk, rot=(0, math.pi / 2, 0), verts=20, bevel=0)      # the platen's knobs
    cyl(.0195, .306, (0, .112, .2), rub, rot=(0, math.pi / 2, 0), verts=28, bevel=0)                                                # the platen
    box((.27, .0025, .014), (0, .089, .184), nk, .0008)                                                                              # the scale
    cyl(.0022, .29, (0, .1, .2235), nk, rot=(0, math.pi / 2, 0), verts=8, bevel=0); [cyl(.0065, .007, (sx * .06, .1, .2235), rub, rot=(0, math.pi / 2, 0), verts=12, bevel=0) for sx in (-1, 1)]    # the paper bail and its rollers
    pt = box((.276, .0025, .078), (0, .147, .222), blk, .001, rot=(-.62, 0, 0)); box((.25, .001, .003), (0, .1478, .2437), gilt, 0, rot=(-.62, 0, 0))   # the paper table, lined in gold
    CH.tube(CH.smooth([(-.158, .125, .21), (-.185, .09, .222), (-.196, .04, .228), (-.19, -.005, .231)], 4), [.0032, .003, .003, .0034], nk, 8, 'twlever')    # the line-space lever
    box((.014, .022, .003), (-.19, -.012, .231), nk, .001)
    if paper:                                                                                                                      # a sheet in the machine, standing up behind the platen and falling back
        bm = bmesh.new(); nu, nv = 6, 14; rows = []; uvl = bm.loops.layers.uv.new('UVMap'); w2 = .1
        for j in range(nv + 1):
            t = j / nv; h = t * .27; y = .121 + .012 * t + .16 * t * t * t; z = .214 + h * (1 - .28 * t * t)
            rows.append([bm.verts.new(((i / nu * 2 - 1) * w2, y + .002 * math.sin(i / nu * math.pi) * t, z)) for i in range(nu + 1)])
        for j in range(nv):
            for i in range(nu):
                f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
                for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (a / nu, .52 * b / nv)
        me = bpy.data.meshes.new('twpage'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('twpage', me); bpy.context.collection.objects.link(o); me.materials.append(imgmat('twpage%d-m' % seed, _page_png(seed), .9, 0.))
        for p in me.polygons: p.use_smooth = True
        s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0006; s.offset = 0
    # ------------------------------------------------------------ set it down where it goes
    bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in before]; T = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(face, 4, 'Z')
    for o in new: o.matrix_world = T @ o.matrix_world
    return new


if __name__ == '__main__':
    s = reset(); T = gen_textures(); wood = mat('wood', (.14, .07, .04), rough=.35, tex=T['wood'], scale=1, amt=.4, coat=.5); box((1.2, .8, .04), (0, 0, -.02), wood, .01); typewriter((0, 0, 0), .5)
    area((0.3, -.6, 1.2), 160, 1.2, (1, .9, .78), rot=(.5, .2, 0)); area((-.8, .3, .6), 30, 1., (.8, .85, 1), rot=(0, -1.2, 0))
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(co); a = Vector((.34, -.62, .44)); co.location = a; co.rotation_euler = (Vector((0, 0, .1)) - a).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(38); s.camera = co
    s.cycles.samples = 48; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1000, 760; s.render.resolution_percentage = 100; s.render.use_freestyle = False
    s.world.node_tree.nodes['Background'].inputs[1].default_value = .15
    s.render.filepath = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/scratch/typewriter.png'; bpy.ops.render.render(write_still=True)
