"""The study's last two flat things, in 3D (17 Dec 2026, Marie: "I still see flat objects, like the card table and books on it and the box
nearby in the study"). Both were drawn as inline SVG in house.js; these replace them with Blender renders at the same proportions.
   python3 tools/props_gtable.py [gtable crate] [--quick]
Writes assets/house/gtable.png (440 x 464, the gaming table) and assets/house/crate.png (400 x 288, THE SUBJECT crate)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
from PIL import Image, ImageDraw, ImageFont

H = 'assets/house/'
SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SERIF_I = '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-BoldItalic.ttf'


def pil_bgr(im): a = np.array(im.convert('RGB')); return a[:, :, ::-1].copy()


def book(loc, size, col, rot_z, name):
    """a cloth-bound book: boards, page block, two gilt bands on the spine"""
    (w, d, t), (x, y, z) = size, loc
    cover = cloth(col, name + 'c', sheen=.35, tex='nap', scale=6)
    pages = mat(name + 'p', (.86, .82, .7), rough=.9, tex=TX['planks'], scale=30, amt=.15, bump=.05)
    gilt = mat(name + 'g', (.85, .62, .25), metal=1, rough=.3)
    objs = [box((w, d, t * .14), (x, y, z + t * .07), cover, .002), box((w, d, t * .14), (x, y, z + t * .93), cover, .002),
            box((w * .97, d * .94, t * .74), (x + w * .01, y + d * .02, z + t * .5), pages, .001),
            box((w * .04, d, t), (x - w * .49, y, z + t * .5), cover, .003)]
    for k in (.3, .7): objs.append(box((w * .045, d * .9, t * .06), (x - w * .5, y, z + t * k), gilt, .001))
    for o in objs:
        o.rotation_euler.z = rot_z; o.location = (x + (o.location.x - x) * math.cos(rot_z) - (o.location.y - y) * math.sin(rot_z),
                                                   y + (o.location.x - x) * math.sin(rot_z) + (o.location.y - y) * math.cos(rot_z), o.location.z)
    return objs


def gtable():
    """a small oval card table: mahogany rim, green baize, four turned legs; three books stacked, a fanned deck, a die"""
    s = reset(); w = woodm((.13, .055, .026), 'gt', coat=.45)
    baize = cloth((.07, .2, .09), 'baize', sheen=.3, tex='nap', scale=10)
    rim = lathe([(0, 0), (.36, 0), (.38, .012), (.38, .035), (.36, .045), (0, .045)], (0, 0, .70), w, segs=72)
    rim.scale = (1, .68, 1)
    top = cyl(.335, .006, (0, 0, .747), baize, verts=72); top.scale = (1, .68, 1)
    box((.6, .36, .07), (0, 0, .665), w, .01)                                   # the apron under the top
    for sx in (-1, 1):
        for sy in (-1, 1): turned_leg(sx * .24, sy * .13, 0, .63, w, r=.026)
    rnd = random.Random(3)
    # three books, the games of the house: blue, red, green (bottom to top), slightly askew
    z = .75
    for (col, t, rz, dx) in (((.13, .22, .3), .05, .05, 0), ((.42, .08, .07), .045, -.12, .015), ((.16, .22, .1), .04, .14, -.01)):
        book((-.12 + dx, .02, z), (.21, .15, t), col, rz, 'bk%d' % int(z * 1000)); z += t
    # a deck of cards, fanned a little, the ace of spades on top
    card = np.full((350, 250, 3), 246, np.uint8); card[:, :, 0] = 228
    im = Image.fromarray(card[:, :, ::-1]); d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 243, 343), outline=(120, 40, 36), width=4)
    f = ImageFont.truetype(SERIF_B, 170); d.text((125, 175), '\u2660', font=f, fill=(25, 18, 16), anchor='mm')
    f2 = ImageFont.truetype(SERIF_B, 46); d.text((30, 34), 'A', font=f2, fill=(25, 18, 16), anchor='mm')
    face = imgmatc('aceface', pil_bgr(im), rough=.5)
    back = mat('cardback', (.42, .08, .07), rough=.5)
    for k in range(6):
        a = math.radians(-26 + k * 7)
        o = box((.063, .088, .0012), (.14 + .012 * k, .0 + .004 * k, .7505 + .0013 * k), back, .0004, rot=(0, 0, a))
    P.plane(.062, .087, (.14 + .012 * 5, .02, .7505 + .0013 * 6 + .0007), (0, 0, math.radians(9) + math.pi), face)
    # a bone die with two pips up
    die = box((.026, .026, .026), (.16, -.11, .763), bone_mat('die'), .004, rot=(0, 0, .4))
    for (u, v) in ((-.006, -.006), (.006, .006)):
        sph(.0028, (.16 + u * math.cos(.4) - v * math.sin(.4), -.11 + u * math.sin(.4) + v * math.cos(.4), .7765), mat('pip', (.05, .03, .02), rough=.4))
    floor_shadow()
    shoot(s, H + 'gtable.png', elev=16, yaw=0, target=((440, 464), (8, 6, 432, 458)), samples=None)


def crate():
    """a slatted pine packing crate, THE SUBJECT / PARTS TO FOLLOW stencilled on it with the pencil skull, a paper tag: to the basement"""
    s = reset()
    pine = woodm((.33, .2, .09), 'pine', rough=.75, coat=0., scale=1.5)
    dark = woodm((.25, .15, .07), 'pine2', rough=.8, coat=0., scale=1.7)
    W, D, Hh = .62, .42, .38
    for k in range(4):                                                       # the side slats, with gaps between
        z = .02 + k * (Hh - .04) / 4 + .04
        for (y, w_) in ((-D / 2, W), (D / 2, W)): box((w_, .016, .075), (0, y, z), pine if k % 2 else dark, .003)
        for x in (-W / 2, W / 2): box((.016, D, .075), (x, 0, z), dark if k % 2 else pine, .003)
    for x in (-W / 2 + .02, W / 2 - .02):                                    # corner battens
        for y in (-D / 2 - .012, D / 2 + .012): box((.04, .012, Hh), (x, y, Hh / 2), dark, .003)
    box((W - .02, D - .02, .015), (0, 0, .008), dark, .002)                  # the floor of it
    for k in range(5): box((W + .02, D / 5 - .006, .018), (0, -D / 2 + D / 10 + k * D / 5, Hh + .01), pine, .003)   # the lid boards
    # the stencil on the front, as a decal: THE SUBJECT, PARTS TO FOLLOW, the pencil skull
    px = Image.new('RGBA', (1240, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(px)
    f1 = ImageFont.truetype(SERIF_B, 128); f2 = ImageFont.truetype(SERIF_B, 76)
    d.text((620, 290), 'THE  SUBJECT', font=f1, fill=(22, 14, 8, 215), anchor='mm')
    d.text((620, 450), 'PARTS  TO  FOLLOW', font=f2, fill=(22, 14, 8, 200), anchor='mm')
    sk = [(150, 560), (110, 590), (100, 640), (115, 690), (145, 710), (145, 740), (215, 740), (215, 710), (245, 690), (260, 640), (250, 590), (210, 560), (150, 560)]
    d.line(sk, fill=(22, 14, 8, 170), width=8); d.ellipse((130, 615, 165, 650), fill=(22, 14, 8, 170)); d.ellipse((195, 615, 230, 650), fill=(22, 14, 8, 170))
    arr = np.array(px); rnd = np.random.default_rng(5); arr[:, :, 3] = (arr[:, :, 3] * (0.75 + 0.25 * rnd.random(arr.shape[:2]))).astype(np.uint8)   # worn paint
    path = teximg('stencil', arr[:, :, [2, 1, 0, 3]]) if False else os.path.join(P.TMP if hasattr(P, 'TMP') else '/tmp', 'stencil.png')
    Image.fromarray(arr).save(path)
    sm_ = bpy.data.materials.new('stencil'); sm_.use_nodes = True; nt = sm_.node_tree; bs = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(path)
    nt.links.new(ti.outputs['Color'], bs.inputs['Base Color']); nt.links.new(ti.outputs['Alpha'], bs.inputs['Alpha']); bs.inputs['Roughness'].default_value = .8
    try: sm_.blend_method = 'BLEND'
    except Exception: pass
    P.plane(W - .02, (W - .02) * 760 / 1240, (0, -D / 2 - .0095, Hh / 2 + .01), (math.pi / 2, 0, 0), sm_)
    # the tag, tied to a corner batten with string
    tag = Image.new('RGB', (420, 200), (232, 220, 192)); d = ImageDraw.Draw(tag)
    d.text((230, 100), 'to the basement', font=ImageFont.truetype(SERIF_I, 44), fill=(58, 42, 26), anchor='mm'); d.ellipse((30, 88, 54, 112), outline=(100, 85, 60), width=4)
    t = P.plane(.15, .07, (W / 2 - .1, -D / 2 - .03, .1), (math.radians(90), math.radians(-8), 0), imgmatc('tag', pil_bgr(tag), rough=.85))
    cyl(.0015, .12, (W / 2 - .03, -D / 2 - .028, .17), mat('string', (.7, .62, .45), rough=.9), rot=(0, math.radians(30), 0), verts=6)
    floor_shadow()
    shoot(s, H + 'crate.png', elev=12, yaw=-14, target=((400, 288), (6, 4, 394, 284)))


T = {'gtable': gtable, 'crate': crate}
if __name__ == '__main__': run(T)
