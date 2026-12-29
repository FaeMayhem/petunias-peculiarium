"""The front parlor with baked light: a test corner (27 Dec 2026).

Marie, after a post on making browser 3D look like a real place: "I want the realistic version." The live front parlor is lit
by the browser, a few lamps and no bounced light, which is why it reads as a game. Here the room is built in Blender, Cycles
works out how the light really falls (soft shadows, bounce, the fire's glow on the hearth), and that light is painted onto
the surfaces. The page (lab/parlor-baked.html) only shows it: no live lamps at all.

So that each light can still be switched, and the fire can still flicker, the light is baked once per source (the gasolier,
the fire, the oil lamp) and the page adds the three up. The colour of every surface is baked once, separately. Only the
flames, the mirror and the shine on polished things are worked out live.

    python3 tools/parlor_bake.py build              the scene, joined into two meshes with one map layout each
    python3 tools/parlor_bake.py albedo             the colour of every surface (4096 each)
    python3 tools/parlor_bake.py light gas shell    one light, one mesh: gas | fire | lamp, shell | things   (PEC_LM_PX, PEC_LM_SAMPLES)
    python3 tools/parlor_bake.py ref                a Cycles picture from where the visitor first stands, to compare the page with
    python3 tools/parlor_bake.py export             assets/parlor-baked/: room.glb (packed with gltfpack), the maps as WebP, room.json

Building again lays the maps out differently (the packing is not repeatable), so after `build` every bake must be run again.
Work files go in /home/claude/scratch/parlor-bake (PEC_BAKE_DIR). Each step opens the saved scene, so a step that is cut
short can be run again by itself.
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_furniture as PF
import props_cosy as COSY
from PIL import Image, ImageDraw

WORK = os.environ.get('PEC_BAKE_DIR', '/home/claude/scratch/parlor-bake'); os.makedirs(WORK, exist_ok=True)
DEST = os.path.join(ROOT, 'assets', 'parlor-baked')
BLEND = os.path.join(WORK, 'scene.blend')
W, D, Hh = 5.4, 5.0, 3.2
SOURCES = ('gas', 'fire', 'lamp', 'sky', 'sconce')
DIM = {'bark': .1, 'liq-sherry': .75}                                  # the logs sit inside the fire's own light, which bleached them pale; the page takes their light down so they read as charred wood
WIN = (-.1, 1.15, 1.0, 1.65)                        # the street window, in the left wall: its middle along the wall, width, sill height, height
DRINK = {'liq-sherry': (.64, .41, .09)}                              # a clear drink (29 Dec): the colour 8 cm of it gives to what is seen through it (Marie: sherry is "amber, a gold brown", not pale gold). The page works the rest out (drinkBody in assets/house3d/house.js); its paint in the colour map is no longer used
GROUPS = {'shell': 4096, 'things': 4096}           # the size of each mesh's colour map
STAND = ((.35, -1.9, 1.5), (0, 2.5, 1.15), 52)       # where the visitor first stands, what they look at, and the lens (degrees, up and down)
# THE WHOLE ROOM (28 Dec 2026, segment 1 of the rebuild). Which way is which: the house fronts north, and the street window is in the
# left wall (-x), so -x is north, the fireplace wall (+y) is west, +x is south, and the wall behind the visitor (-y) is the wall the
# front hall is on the other side of. In the hall's plan (room3d_hall.py) the parlor door is on the hall's left wall, 3.05 m back from
# the front of the house; with the parlor's north wall flush with the front of the house, that puts the door at x = -W/2 + 3.05.
DOOR = (-W / 2 + 3.05, .95, 2.2)                    # along the back wall, width, height
# the tappable things and where they are, for the page (segment 2): a box each in room metres, x0 x1 y0 y1 z0 z1
TAPS = {'parlordoor': [DOOR[0] - .5, DOOR[0] + .5, -D / 2 - .1, -D / 2 + .15, 0, DOOR[2]], 'organ': [W / 2 - .65, W / 2, -.95, .35, 0, 2.15],
        'chinacase': [W / 2 - .45, W / 2, -2.5, -1.4, 0, 2.1], 'divan': [-2.7, -1.72, -2.5, -1.18, 0, 1.0], 'canopy': [-2.7, -1.5, -2.5, -1.12, 1.95, 3.0], 'teatable': [-1.6, -.72, -1.44, -.56, .6, .95],
        'caruso': [-2.4, -2.06, .4, .74, 1.15, 1.68],
        'decanter': [-1.2, -.62, -2.5, -2.0, .8, 1.15], 'picture_flight': [-1.29, -.57, -2.5, -2.4, 1.3, 2.3],
        'picture_gravedigger': [1.0, 1.58, -2.5, -2.4, 1.38, 2.14], 'picture_vangogh': [1.63, 2.23, -2.5, -2.4, 1.38, 2.14], 'picture_rosine': [2.6, 2.7, 1.54, 2.2, 1.5, 2.34],
        'picture_burial': [-2.7, -2.6, 1.62, 2.42, 1.2, 1.84], 'picture_sabbath': [-2.7, -2.6, 1.62, 2.42, 1.9, 2.34], 'picture_vesalius': [-2.7, -2.6, 1.08, 1.56, 1.12, 1.82], 'picture_fiddle': [-2.7, -2.6, 1.1, 1.54, 1.88, 2.36], 'picture_isle': [1.45, 2.45, 2.3, 2.5, 1.3, 2.15],
        'picture_nightmare': [-2.45, -1.45, 2.3, 2.5, 1.3, 2.15], 'sconce0': [2.3, 2.7, -1.35, -1.05, 1.65, 2.0], 'sconce1': [2.3, 2.7, .85, 1.15, 1.65, 2.0],
        'fire': [-.42, .42, 1.75, 2.45, .05, .8], 'mirror': [-.66, .66, 2.09, 2.16, 1.38, 2.55], 'clock': [-.16, .16, 1.85, 2.08, 1.28, 1.68], 'vase0': [-.48, -.32, 1.88, 2.06, 1.28, 1.6], 'vase1': [.32, .48, 1.88, 2.06, 1.28, 1.6],
        'lamp': [2.02, 2.38, 1.7, 2.06, .68, 1.25], 'gasolier': [-.5, .5, -.5, .5, 2.2, 3.1], 'window': [-2.8, -2.56, -.7, .5, .95, 2.7], 'curtain0': [-2.7, -2.42, -1.2, -.7, .05, 2.9], 'curtain1': [-2.7, -2.42, .5, 1.0, .05, 2.9],
        'wingchair0': [-1.92, -1.08, .68, 1.52, 0, 1.28], 'wingchair1': [1.08, 1.92, .68, 1.52, 0, 1.28], 'footstool': [-1.3, -.84, 1.3, 1.74, 0, .34], 'chair': [-2.3, -1.76, -.68, -.12, 0, 1.15], 'stool': [1.36, 1.8, -.56, -.04, 0, .58]}
# where nobody can stand: rounds (x, y, radius) and boxes (x0, x1, y0, y1), for walking about in the page
SOLID = {'round': [[-1.5, 1.1, .56], [1.5, 1.1, .56], [-1.16, -1.0, .5], [-2.02, -.4, .36], [-2.23, .57, .3], [-1.07, 1.52, .32], [2.2, 1.88, .42], [1.58, -.3, .34]],
         'box': [[-1.2, 1.2, 1.35, 2.5], [-2.7, -1.6, -2.5, -1.05], [-1.7, -.3, -2.5, -1.95], [1.95, 2.7, -1.05, .45], [2.1, 2.7, -2.5, -1.35], [-2.7, -2.35, -1.2, 1.0]]}
STANDS = {'door': ((DOOR[0], -1.9, 1.5), (0, 2.5, 1.15), 52),              # just inside the door, looking at the fire (the first stand)
          'fire': ((.3, 1.0, 1.5), (DOOR[0], -2.5, 1.1), 60),              # by the hearth, looking back at the door
          'window': ((-1.6, -1.2, 1.5), (2.7, .3, 1.2), 60)}               # by the window, looking at the organ wall

# THE COMPASS (segment 4). Drawn as above, with the window on the visitor's left as they come in, the parlor would have to lie on the EAST
# of the hall; the hall's plan has it on the WEST, where walking in from the hall puts the street on your right. FLIP turns the whole room
# over left for right (furniture and all) as it is built, so everything above and below is written the old way round and comes out agreeing with the
# hall. The pictures, the clock's face and the organ's keys are turned back so they read the right way.
FLIP = os.environ.get('PEC_FLIP', '1') == '1'
if FLIP:
    TAPS = {k: [-b[1], -b[0]] + b[2:] for k, b in TAPS.items()}
    SOLID = {'round': [[-c[0]] + c[1:] for c in SOLID['round']], 'box': [[-b[1], -b[0]] + b[2:] for b in SOLID['box']]}
    STANDS = {k: ((-a[0],) + a[1:], (-b[0],) + b[1:], f) for k, (a, b, f) in STANDS.items()}; STAND = STANDS['door']


def dial_png():
    px = 256; im = Image.new('RGB', (px, px), (6, 5, 5)); d = ImageDraw.Draw(im); c = px / 2          # the corners are the ebony of the case
    d.ellipse((6, 6, px - 6, px - 6), fill=(236, 226, 200), outline=(60, 40, 20), width=3)
    for k in range(60):
        a = k * math.pi / 30; r0 = c - (26 if k % 5 == 0 else 16); r1 = c - 10
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)), fill=(30, 20, 12), width=4 if k % 5 == 0 else 1)
    for (ang, ln, wd) in ((math.radians(305), 58, 7), (math.radians(52), 86, 5)):          # the hands, at about nine minutes past ten
        d.line((c, c, c + ln * math.sin(ang), c - ln * math.cos(ang)), fill=(20, 14, 10), width=wd)
    d.ellipse((c - 7, c - 7, c + 7, c + 7), fill=(20, 14, 10))
    p = os.path.join(TEX, 'pb-dial.png'); im.save(p); return p


def light(name, loc, energy, col, radius):
    o = point(loc, energy, col, radius, name=name); return o


# -------------------------------------------------------------------------------------------------------------- the furniture for the
# other three walls (28 Dec). Each piece is built from the house's own helpers so it matches the chairs and the chimneypiece.
def settee(loc, ang, wood, uph, w=1.5):
    """a Victorian settee: a buttoned back with a serpentine crest, rolled arms, a deep seat on turned legs. Faces -y in its own frame."""
    P = PF._placer(loc, ang); rz = (0, 0, ang); parts = []
    parts += PF.cushion((w, .62, .22), P(0, 0, .35), ang, uph, .3)                                      # the seat
    parts += PF.cushion((w - .1, .5, .12), P(0, -.04, .52), ang, uph, .7)                               # the loose cushion
    parts += PF.cushion((w - .02, .18, .62), P(0, .26, .78), ang, uph, .35, tufts=7, tuft_m=wood)       # the buttoned back
    parts.append(cyl(.06, w * .8, P(0, .29, 1.085), wood, rot=(0, math.pi / 2, ang), verts=20, bevel=.004))   # the crest rail
    parts.append(sph(.1, P(0, .28, 1.11), wood, (1.1, .6, .7)))                                        # its carved middle
    for sx in (-1, 1):
        parts.append(cyl(.075, .55, P(sx * (w / 2 - .06), .0, .64), uph, rot=(math.pi / 2, 0, ang), verts=20))   # the rolled arm
        parts += PF.cushion((.12, .55, .3), P(sx * (w / 2 - .06), 0, .5), ang, uph, .3)
        parts.append(cyl(.065, .05, P(sx * (w / 2 - .06), -.3, .64), wood, rot=(math.pi / 2, 0, ang), verts=20))  # the arm's roundel
        for sy in (-.26, .24):
            parts.append(lathe([(.025, 0), (.035, .02), (.025, .06), (.038, .1), (.042, .17), (.03, .23)], P(sx * (w / 2 - .12), sy, .0), wood, segs=16))
    parts.append(box((w - .1, .03, .05), P(0, -.3, .24), wood, .01, rot=rz))                           # the show-wood front rail
    return parts

def tea_table(loc, wood, r=.42, h=.7):
    """a round tilt-top tea table on a turned pillar with three cabriole-ish feet, with a tray, a teapot and two cups"""
    x, y, z = loc; parts = [cyl(r, .025, (x, y, z + h - .012), wood, verts=48, bevel=.006)]
    parts.append(lathe([(.03, 0), (.05, .02), (.035, .06), (.06, .12), (.045, .2), (.07, .3), (.04, .4), (.055, .5), (.03, .58), (.09, .62), (.1, h - .03)], (x, y, z), wood, segs=24))
    for k in range(3):
        a = k * 2 * math.pi / 3 + .5
        parts.append(box((.3, .05, .05), (x + math.cos(a) * .15, y + math.sin(a) * .15, z + .03), wood, .012, rot=(0, 0, a)))
        parts.append(sph(.035, (x + math.cos(a) * .29, y + math.sin(a) * .29, z + .03), wood, (1, .8, .8)))
    silver = mat('silver', (.85, .85, .8), metal=.75, rough=.28)
    # the tea service: white china with a blue pattern and gilt bands (the pattern is the house's damask, printed small and blue)
    china = mat('teachina', (.94, .93, .9), rough=.18, coat=.7, tex=gen_textures()['damask'], scale=12, amt=.0)
    blueprint = mat('tea-print', (.4, .52, .88), rough=.18, coat=.7, tex=gen_textures()['damask'], scale=10, amt=.8)
    gilt = mat('tea-gilt', (.85, .66, .28), metal=1, rough=.25)
    parts.append(cyl(.26, .012, (x, y, z + h + .006), silver, verts=48, bevel=.004))                   # the tray
    px, py, pz = x - .07, y + .05, z + h + .012
    parts.append(lathe([(.035, 0), (.055, .005), (.082, .03), (.095, .07), (.09, .105), (.07, .13), (.052, .14)], (px, py, pz), blueprint, segs=36))   # the pot's squat body
    parts.append(lathe([(.052, 0), (.054, .008), (.045, .015), (.03, .03), (.012, .038), (.0, .04)], (px, py, pz + .14), china, segs=28))            # the domed lid
    parts.append(sph(.011, (px, py, pz + .183), gilt))                                                                                              # its knob
    for (r, zz) in ((.095, .07), (.056, .138)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.003, location=(px, py, pz + zz)); bpy.context.active_object.data.materials.append(gilt); parts.append(bpy.context.active_object)
    cu = bpy.data.curves.new('spout', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS'); sp.points.add(3)                                # a curved spout, fatter at the body
    for (k, (dx, dz)) in enumerate(((.07, .05), (.12, .07), (.15, .11), (.165, .145))): sp.points[k].co = (px + dx, py, pz + dz, 1)
    sp.use_endpoint_u = True; cu.bevel_depth = .011; cu.bevel_resolution = 4; cu.use_fill_caps = True
    so = bpy.data.objects.new('spout', cu); bpy.context.collection.objects.link(so); so.data.materials.append(china); parts.append(so)
    cu = bpy.data.curves.new('handle', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS'); sp.points.add(4)                               # the loop handle
    for (k, (dx, dz)) in enumerate(((-.075, .11), (-.13, .13), (-.15, .09), (-.13, .04), (-.085, .03))): sp.points[k].co = (px + dx, py, pz + dz, 1)
    sp.use_endpoint_u = True; cu.bevel_depth = .008; cu.bevel_resolution = 4; cu.use_fill_caps = True
    ho = bpy.data.objects.new('handle', cu); bpy.context.collection.objects.link(ho); ho.data.materials.append(china); parts.append(ho)
    for (cx, cy) in ((.12, -.09), (-.1, -.13)):                                                                                                    # two cups on saucers, gilt rims
        parts.append(cyl(.058, .006, (x + cx, y + cy, z + h + .015), china, verts=32, bevel=.002))
        parts.append(lathe([(.025, 0), (.028, .004), (.04, .04), (.045, .062), (.042, .062), (.037, .04), (.03, .012)], (x + cx, y + cy, z + h + .018), blueprint, segs=24))   # hollow
        parts.append(cyl(.0385, .002, (x + cx, y + cy, z + h + .066), mat('tea', (.2, .07, .02), rough=.08, coat=.8), verts=24, bevel=0))                      # with tea in it
        bpy.ops.mesh.primitive_torus_add(major_radius=.045, minor_radius=.0025, location=(x + cx, y + cy, z + h + .08)); bpy.context.active_object.data.materials.append(gilt); parts.append(bpy.context.active_object)
        bpy.ops.mesh.primitive_torus_add(major_radius=.016, minor_radius=.004, location=(x + cx + .052, y + cy, z + h + .05), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(china); parts.append(bpy.context.active_object)
    parts.append(lathe([(.04, 0), (.045, .004), (.038, .01), (.045, .06), (.05, .075), (.056, .08), (.053, .08), (.046, .07), (.041, .05)], (x + .02, y - .15, z + h + .012), blueprint, segs=24))   # the sugar bowl, hollow
    for k in range(7): parts.append(box((.015, .015, .015), (x + .02 + .021 * math.cos(k * 1.05) * (k > 0), y - .15 + .021 * math.sin(k * 1.05) * (k > 0), z + h + .07 + .004 * (k % 2)), mat('sugar', (.95, .94, .9), rough=.8), .002, rot=(.2 * k, .3 * k, k)))
    return parts

def china_case(loc, ang, wood, size=(1.0, .42, 2.05)):
    """a cabinet: panelled doors below, open shelves of china above, a moulded cornice. The front is at -y in its own frame."""
    w, d, h = size; P = PF._placer(loc, ang); rz = (0, 0, ang)
    parts = PF.panel_case((w, d, .88), loc, ang, wood, cols=2, rows=1, kind='doors', cornice=0, plinth=.1)
    parts.append(box((w + .04, d + .03, .04), P(0, -.01, .9), wood, .008, rot=rz))                      # the waist moulding
    parts.append(box((w, .03, h - .92), P(0, d / 2 - .03, .92 + (h - .92) / 2), wood, .004, rot=rz))      # the back board of the upper part, open at the front
    for sx in (-1, 1): parts.append(box((.05, d - .04, h - .92), P(sx * (w / 2 - .025), .0, .92 + (h - .92) / 2), wood, .004, rot=rz))
    shelves = [.92 + k * (h - .98) / 3 for k in range(1, 3)] + [h - .06]
    for zs in shelves: parts.append(box((w - .1, d - .02, .025), P(0, 0, zs), wood, .004, rot=rz))
    parts.append(box((w + .06, d + .05, .05), P(0, -.015, h - .025), wood, .01, rot=rz))                # the cornice
    # the china itself (remade 28 Dec: tools/props_china.py): the big pieces at the waist, plates and cups on the middle shelf, the glasses above
    import props_glass as GL, props_china as CH
    ware = CH.ware(); cg = GL.glass_m('clearglass', (.62, .68, .66)); ruby = GL.glass_m('rubyglass', (.42, .02, .045)); f_ = ang - math.pi / 2; up = math.radians(76)
    z = .9205; parts += CH.ginger_jar(P(-.3, .02, z), ware, .28); parts += CH.teapot(P(.0, -.03, z), ware, f_ + 1.35, .165); parts += CH.jug(P(.31, -.02, z), ware, f_ + 1.0, .18)
    z = shelves[0] + .0128
    for u in (-.29, 0, .29): parts += CH.plate(P(u, .115, z + .118), .118, ware, up, f_)
    for (u, a_) in ((-.33, 1.1), (-.115, 1.4), (.1, 1.0), (.325, 1.25)): parts += CH.cup(P(u, -.08, z), ware, f_ - a_, True, 1.1)
    z = shelves[1] + .0128; parts += CH.ginger_jar(P(0, .02, z), ware, .2)
    for (u, v, kind, gh, r) in ((-.36, -.05, 'coupe', .15, .036), (-.26, .05, 'coupe', .15, .036), (-.16, -.05, 'coupe', .15, .036), (.16, -.05, 'sherry', .135, .029), (.24, .05, 'sherry', .135, .029), (.31, -.05, 'sherry', .135, .029), (.38, .05, 'sherry', .135, .029)): parts += GL.wineglass(P(u, v, z), cg, gh, r, None, kind, bowl_m=ruby if kind == 'coupe' else None, gilt=ware['gilt'])
    return parts

def organ(loc, ang, wood, brass, keys_w, keys_b):
    """a parlor reed organ: a tall case with a music rack and a shelf gallery, a fall of keys, a row of stop knobs, two carpet-covered
    pedals. The player sits at -y in its own frame."""
    P = PF._placer(loc, ang); rz = (0, 0, ang); parts = []; w, d = 1.22, .6
    parts.append(box((w, d, .72), P(0, .02, .46), wood, .006, rot=rz))                                   # the lower case
    parts.append(box((w + .04, d + .02, .1), P(0, .01, .05), wood, .01, rot=rz))
    for sx in (-1, 1): parts.append(box((w / 2 - .12, .015, .5), P(sx * (w / 4 - .01), -.285, .43), wood, .01, rot=rz))      # raised panels on the front
    parts.append(box((w, .3, .08), P(0, -.14, .86), wood, .006, rot=rz))                                 # the key bed
    nk = 49; kw = (w - .2) / nk
    for k in range(nk):
        u = (-w / 2 + .1 + (k + .5) * kw) * (-1 if FLIP else 1)
        parts.append(box((kw - .002, .135, .014), P(u, -.2, .912), keys_w, .0025, rot=rz))
        if k % 7 in (0, 1, 3, 4, 5) and k < nk - 1: parts.append(box((kw * .58, .085, .012), P(u + kw / 2 * (-1 if FLIP else 1), -.173, .93), keys_b, .002, rot=rz))
    parts.append(box((w - .2, .012, .022), P(0, -.273, .9), wood, .003, rot=rz))                        # the key slip below the key fronts
    parts.append(box((w - .2, .03, .04), P(0, -.12, .95), mat('feltrail', (.4, .06, .05), rough=.95), .004, rot=rz))   # the name board, red felt
    for sx in (-1, 1): parts.append(box((.1, .3, .08), P(sx * (w / 2 - .05), -.14, .94), wood, .006, rot=rz))   # the key cheeks
    parts.append(box((w - .2, .05, .05), P(0, -.05, 1.0), wood, .004, rot=rz))                           # the stop rail
    for k in range(11):
        u = -w / 2 + .14 + (k + .5) * (w - .28) / 11
        parts.append(lathe([(.012, 0), (.014, .02), (.01, .05), (.015, .06)], P(u, -.1, 1.005), mat('stopknob', (.08, .05, .035), rough=.3, coat=.6), segs=12, rot=(math.pi / 2, 0, ang)))
    parts.append(box((w, .25, .95), P(0, .17, 1.37), wood, .006, rot=rz))                                # the upper case
    parts.append(box((w - .3, .02, .5), P(0, .03, 1.37), wood, .004, rot=rz))                            # the music rack's panel
    for k in range(-2, 3):                                                                               # its fretwork
        parts.append(box((.025, .02, .44), P(k * .11, .015, 1.37), wood, .004, rot=rz)); parts.append(cyl(.03, .02, P(k * .11, .015, 1.37), wood, rot=(math.pi / 2, 0, ang), verts=16, bevel=.003))
    parts.append(box((w - .26, .06, .03), P(0, .0, 1.12), wood, .004, rot=rz))                           # the music ledge
    parts.append(box((w + .06, d + .04, .04), P(0, .02, 1.86), wood, .01, rot=rz))                       # the top shelf
    parts.append(box((w - .1, .04, .22), P(0, .28, 1.99), wood, .006, rot=rz))                           # the gallery back
    for sx in (-1, 1):
        parts.append(lathe([(.02, 0), (.028, .02), (.016, .1), (.024, .2), (.018, .24)], P(sx * (w / 2 - .04), .04, 1.88), wood, segs=12))
        parts.append(lathe([(.03, 0), (.04, .02), (.02, .08), (.035, .14), (.025, .18)], P(sx * .45, -.08, 1.88), brass, segs=20))   # a pair of candle sconces on the top
        parts.append(cyl(.01, .1, P(sx * .45, -.08, 2.1), mat('wax', (.9, .86, .74), rough=.5), verts=12, bevel=0))
        parts.append(box((.24, .14, .03), P(sx * .25, -.5, .06), mat('pedalcarpet', (.3, .08, .06), rough=.95), .004, rot=(.35, 0, ang)))   # the pedals
    parts.append(box((.5, .32, .05), P(0, -.78, .47), wood, .008, rot=rz))                               # the stool
    parts += PF.cushion((.46, .28, .07), P(0, -.78, .52), ang, mat('stooluph', (.3, .08, .06), rough=.9, sheen=1), .4)
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append(lathe([(.025, 0), (.03, .02), (.02, .1), (.03, .25), (.025, .35), (.035, .44)], P(sx * .2, -.78 + sy * .12, 0), wood, segs=12))
    return parts

def pier_table(loc, ang, wood, brass):
    """a narrow table against the wall, with a tray, a decanter and two glasses on it"""
    parts = PF.turned_table(loc, ang, wood, w=1.0, d=.42, h=.8, drawer=False)
    x, y, z = loc; P = PF._placer(loc, ang)
    parts.append(box((.5, .32, .01), P(0, 0, .805), brass, .003, rot=(0, 0, ang)))
    import props_glass as GL                                                                    # remade 29 Dec (Marie: the old one "looks like a ghost of itself"): cut glass, a silver tag, sherry you can see, a glass poured for each of you
    f_ = ang - math.pi / 2; cg = GL.glass_m('clearglass', (.62, .68, .66)); gilt = mat('decantergilt', (.8, .58, .2), metal=1, rough=.25)
    parts += GL.cart_glass('sherry', P(-.1, .01, .811), f_ + math.pi, brass, flip=FLIP)
    for (u, v) in ((.07, -.05), (.165, .02)): parts += GL.wineglass(P(u, v, .811), cg, .14, .031, GL.liquid_m('liq-sherry', (.9, .55, .03), (1, .72, .08)), 'sherry', gilt=gilt)
    return parts

def sconce(loc, ax, brass, shade_m, name):
    """a gas bracket on a wall: a round back plate, an arm out into the room, a tap, a gallery and a tulip shade, with its light
    inside. ax is -1 or 1: which way the arm points along x."""
    x, y, z = loc; parts = [cyl(.05, .012, (x, y, z), brass, rot=(0, math.pi / 2, 0), verts=24), cyl(.03, .03, (x + ax * .015, y, z), brass, rot=(0, math.pi / 2, 0), verts=16)]
    parts.append(cyl(.009, .2, (x + ax * .1, y, z + .01), brass, rot=(0, math.pi / 2, 0), verts=10, bevel=0))
    parts.append(cyl(.009, .09, (x + ax * .2, y, z + .05), brass, verts=10, bevel=0))
    parts.append(box((.012, .04, .008), (x + ax * .1, y, z - .02), brass, .002))
    parts.append(lathe([(.012, 0), (.02, .012), (.045, .02), (.047, .03), (.02, .034)], (x + ax * .2, y, z + .09), brass, segs=24))
    g = lathe([(.03, 0), (.062, .03), (.075, .075), (.068, .12), (.058, .15), (.066, .17)], (x + ax * .2, y, z + .115), shade_m, segs=32); g.visible_shadow = False; parts.append(g)
    light(name, (x + ax * .2, y, z + .2), 16, (1, .78, .5), .05)
    return parts

def footstool(loc, ang, wood, uph):
    parts = PF.cushion((.44, .32, .12), loc[:2] + (loc[2] + .24,), ang, uph, .5)
    P = PF._placer(loc, ang)
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append(lathe([(.02, 0), (.028, .015), (.018, .06), (.026, .12), (.02, .18)], P(sx * .17, sy * .11, 0), wood, segs=12))
    return parts


FINER = (('canary', 3.), ('beadeye', 3.), ('beak', 3.), ('tea-', 4.), ('teachina', 3.), ('sugar', 3.), ('dial', 3.), ('pic', 2.8), ('china', 2.6), ('clearglass', .6), ('label-ticket', 6.), ('ivory', 1.5), ('tiles', 1.4), ('carpet', 1.3), ('redv', .8), ('wains', .9))

def check_maps(o, N=4096):
    """no piece may share its place on the map with another: count the dots that two islands both claim, and stop if there are more than a few edge ones"""
    me = o.data; n = len(me.uv_layers['atlas'].data) * 2; u = np.empty(n, np.float32); me.uv_layers['atlas'].data.foreach_get('uv', u); u = u.reshape(-1, 2); own = np.zeros((N, N), np.int32); par = list(range(len(me.polygons)))
    def root(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    at = {}
    for p in me.polygons:
        for l in p.loop_indices:
            k = (me.loops[l].vertex_index, round(float(u[l, 0]), 6), round(float(u[l, 1]), 6))
            if k in at: par[root(p.index)] = root(at[k])
            else: at[k] = p.index
    bad = {}
    for p in me.polygons:
        q = u[p.loop_start:p.loop_start + p.loop_total] * N; q = np.c_[q[:, 0], N - q[:, 1]]; c = q.mean(0); q = c + (q - c) * .96 - .5
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 1; r = own[y0:y1, x0:x1]
        if not r.size: continue
        m = np.zeros(r.shape, np.uint8); cv2.fillPoly(m, [np.round(q - [x0, y0]).astype(np.int32)], 1); g = root(p.index) + 1; m = m > 0; b = m & (r != 0) & (r != g)
        if b.any(): bad[me.materials[p.material_index].name] = bad.get(me.materials[p.material_index].name, 0) + int(b.sum())
        r[m] = g
    print(o.name, 'map: %.0f%% used, %d dots claimed twice' % (100 * (own > 0).mean(), sum(bad.values())), bad)
    if sum(bad.values()) > 1500: raise SystemExit('the map of %s has pieces on top of each other: pack it again' % o.name)


def hide_unseen(shell, things, eyes_n=170):
    """take out of `things` every face no visitor can ever see (backs, undersides, joints): rays from a spread of places a head could be,
    and from the mirror. They become 'hidden': there for the shadows, never baked, never exported."""
    import random
    from mathutils.bvhtree import BVHTree
    me = things.data; see = {i for i, m in enumerate(me.materials) if 'glass' in m.name}; vs = [v.co.copy() for v in me.vertices]; n0 = len(vs); vs += [v.co.copy() for v in shell.data.vertices]
    tree = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons if p.material_index not in see] + [tuple(v + n0 for v in p.vertices) for p in shell.data.polygons])
    rnd = random.Random(4); eyes = [Vector(v[0]) for v in STANDS.values()]
    while len(eyes) < eyes_n:
        e = Vector((rnd.uniform(-W / 2 + .3, W / 2 - .3), rnd.uniform(-D / 2 + .3, D / 2 - .7), rnd.choice((.95, 1.25, 1.5, 1.65))))
        if tree.find_nearest(e)[3] > .16: eyes.append(e)
    eyes += [Vector((x, D / 2 - .37, z)) for x in (-.5, 0, .5) for z in (1.5, 1.9, 2.3)]
    seen = bytearray(len(me.polygons))
    for p in me.polygons:
        c = p.center; n = p.normal; pts = [c] + ([c.lerp(vs[v], .8) for v in p.vertices] if p.area > 4e-4 else [])
        for q in pts:
            q = q + n * .0015
            for e in eyes:
                d = e - q
                if d.dot(n) <= 0: continue
                if tree.ray_cast(q, d.normalized(), d.length)[0] is None: seen[p.index] = 1; break
            if seen[p.index]: break
    touch = bytearray(n0)                                                                  # and a ring of neighbours, so no hole can open at an edge
    for p in me.polygons:
        if seen[p.index]:
            for v in p.vertices: touch[v] = 1
    bpy.ops.object.select_all(action='DESELECT'); things.select_set(True); bpy.context.view_layer.objects.active = things
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    k = 0
    small = {i for i, m in enumerate(me.materials) if m.name.startswith(('canary', 'beak', 'beadeye', 'birdleg'))}     # Caruso is seen between bars, which the rays mostly hit
    for p in me.polygons: p.select = p.material_index not in small and not any(touch[v] for v in p.vertices); k += p.select
    print('things: %d of %d faces never seen' % (k, len(me.polygons)))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    next(o for o in bpy.context.selected_objects if o is not things and o.name != things.name).name = 'hidden'


def turn_over(boxes):
    """the whole room, left for right: every mesh in its own place, every lamp, and the shell's boxes. Pictures and the clock's face are turned
    back on their own surfaces, so they aren't seen in a looking-glass."""
    S = Matrix.Scale(-1, 4, (1, 0, 0)); bpy.context.view_layer.update()
    for c in [o for o in bpy.data.objects if o.type == 'CURVE']:
        bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c; bpy.ops.object.convert(target='MESH')
    for o in list(bpy.data.objects):
        if o.type == 'MESH':
            if o.data.users > 1: o.data = o.data.copy()
            M = S @ o.matrix_world; o.data.transform(M); o.matrix_world = Matrix.Identity(4); o.data.flip_normals()
            if o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('-')[0].split('.')[0] in ('pic', 'dial') and o.data.uv_layers:
                for d in o.data.uv_layers[0].data: d.uv = (1 - d.uv[0], d.uv[1])
        elif o.type == 'LIGHT':
            o.location.x *= -1
            if o.data.type == 'AREA': o.rotation_euler.y *= -1
    for (lo, hi) in boxes: lo.x, hi.x = -hi.x, -lo.x


def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.12, .17, .1), rough=.85, tex=T['damask'], scale=.75, amt=.5, sheen=.3, bump=.1)
    wains = mat('wains', (.11, .055, .035), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.5)
    trim = mat('trim', (.09, .045, .03), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.17, .09, .045), rough=.3, tex=T['planks'], scale=.32, amt=.55, coat=.6, bump=.15)
    ceil = mat('ceil', (.55, .5, .42), rough=.9, tex=T['plaster'], scale=.5, amt=.2)
    marble = mat('marble', (.045, .045, .05), rough=.15, coat=1, tex=T['marble'], scale=1, amt=.6)
    brass = mat('brass-polish', (.78, .56, .22), metal=1, rough=.26, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.72, .52, .2), metal=.9, rough=.32)
    redv = mat('redv', (.33, .035, .06), rough=.9, sheen=1, tex=T['nap'], scale=2, amt=.25)
    wax = mat('wax', (.9, .86, .74), rough=.5)
    brick = mat('firebrick', (.1, .055, .04), rough=.95, tex=brick_png('pb-firebrick', wash=False, seed=7), scale=1.3, amt=.7, bump=.35)   # sooted
    tiles = img_wall_mat(tiles_png('pb-slip'), 1.7, rough=.14, coat=.8); tiles.name = 'tiles'
    soot = mat('soot', (.012, .011, .01), rough=1)
    iron = mat('grateiron', (.02, .02, .022), metal=.7, rough=.45)
    FY = D / 2
    # ---------------------------------------------------------------- the shell, and the chimney breast with a real firebox in it
    wt, ww, wsill, wh = WIN; dt, dwid, dhgt = DOOR
    room_shell(W, D, Hh, wall, wains, floor, ceil, trim, dado=.95, rail=2.4, gaps={'left': (wt - ww / 2, wt + ww / 2, wsill + wh), 'back': (dt - dwid / 2 - .1, dt + dwid / 2 + .1, dhgt + .12)})
    # the wall under the window, with its wainscot, skirting and rail carried across (the shell's opening runs to the floor, like a door's)
    LX = -W / 2
    box((.1, ww, wsill), (LX - .05, wt, wsill / 2), wall, 0); box((.03, ww, .95), (LX + .015, wt, .475), wains, .004)
    box((.05, ww, .18), (LX + .025, wt, .09), trim, .006); box((.06, ww, .05), (LX + .03, wt, .95), trim, .01)
    box((.02, ww - .12, .57), (LX + .035, wt, .515), wains, .012)
    lathe([(.0, -.08), (.05, -.08), (.13, -.06), (.24, -.03), (.33, -.04), (.44, -.02), (.46, 0)], (0, 0, Hh - .005), mat('rose', (.6, .55, .46), rough=.85), segs=48)
    bw, bd, ow, oh = 2.3, .35, .8, .78; mw, mh, md = 1.8, 1.25, .34; by = FY - bd; my = by - md * .5
    pier = (bw - ow) / 2
    for sx in (-1, 1):
        box((pier, bd, Hh), (sx * (ow / 2 + pier / 2), FY - bd / 2, Hh / 2), wall, 0)
        box((.03, bd, .95), (sx * (bw / 2 + .015), FY - bd / 2, .475), wains, .004); box((.05, bd + .05, .18), (sx * (bw / 2 + .025), FY - bd / 2 - .025, .09), trim, .006)
        box((.06, bd + .06, .05), (sx * (bw / 2 + .03), FY - bd / 2 - .03, .95), trim, .01); box((.035, bd + .035, .035), (sx * (bw / 2 + .018), FY - bd / 2 - .018, 2.4), trim, .008)
        box(((bw - mw) / 2 + .02, .03, .95), (sx * (mw / 2 + (bw - mw) / 4), by - .015, .475), wains, .004)
    box((ow, bd, Hh - oh), (0, FY - bd / 2, (Hh + oh) / 2), wall, 0)
    box((bw + .07, .035, .035), (0, by - .018, 2.4), trim, .008)
    box((bw + .32, .16, .12), (0, by - .06, Hh - .06), trim, .02); box((bw + .18, .09, .08), (0, by - .03, Hh - .16), trim, .015)
    for sx in (-1, 1): box((.16, bd, .12), (sx * (bw / 2 + .06), FY - bd / 2, Hh - .06), trim, .02)
    fd = FY - my                                                                             # how deep the firebox goes
    box((ow, .03, oh), (0, FY - .06, oh / 2), brick, 0)                               # in front of the wainscot that runs behind
    for sx in (-1, 1): box((.03, fd, oh), (sx * (ow / 2 - .015), my + fd / 2, oh / 2), brick, 0)
    box((ow, fd, .03), (0, my + fd / 2, .015), brick, 0); box((ow, fd, .03), (0, my + fd / 2, oh - .015), soot, 0)
    shell = [o for o in bpy.data.objects if o.type == 'MESH']
    boxes = [(Vector([min(c[i] for c in bb) for i in range(3)]), Vector([max(c[i] for c in bb) for i in range(3)])) for bb in
             ([o.matrix_world @ Vector(c) for c in o.bound_box] for o in shell if len(o.data.vertices) == 8)]
    # ---------------------------------------------------------------- the chimneypiece: the house's own, with its solid middle taken out
    parts = PF.mantelpiece((0, my, 0), 0, marble, w=mw, h=mh, d=md, opening=(ow, oh), tile_m=tiles, iron=iron, brass=brass)
    for o in [parts[0]] + [p for p in parts if p.data.materials and p.data.materials[0].name.startswith('firebackdark')]:
        bpy.data.objects.remove(o)
    for sx in (-1, 1): box(((mw - ow) / 2, md * .5, mh), (sx * (mw + ow) / 4, my + md * .25, mh / 2), marble, .005)
    box((ow, md * .5, mh - oh), (0, my + md * .25, (mh + oh) / 2), marble, .005)
    # the fire: a basket, three logs, a bed of embers, and the light it gives
    box((ow * .78, .3, .02), (0, my + .14, .135), iron, .004)
    bark = mat('bark', (.014, .01, .008), rough=1, tex=T['wood'], scale=4, amt=.6, bump=.5)     # charred: the fire's own light is fierce this close
    for (x, y, z, yaw, r, ln) in ((-.03, my + .2, .2, .1, .055, .5), (.04, my + .09, .2, -.16, .05, .46), (0, my + .15, .285, .5, .045, .4)):
        cyl(r, ln, (x, y, z), bark, rot=(0, math.pi / 2, yaw), verts=14, bevel=.008)
    embers = mat('glow_fire_embers', (.9, .25, .05), rough=1, emit=((1, .3, .06), 5.)); embers['emit'] = 5.
    sph(.15, (0, my + .15, .165), embers, (1.7, .8, .3))
    light('L_fire', (0, my + .06, .43), 42, (1, .5, .2), .07)
    # ---------------------------------------------------------------- over the mantel: the mirror, the clock, candlesticks and vases
    mz = mh + .03 + .09 + .52                                                                 # the mirror's middle
    for (dw, dh, ox, oz) in ((1.32, .09, 0, .52 + .045), (1.32, .09, 0, -.52 - .045), (.09, 1.04, .615, 0), (.09, 1.04, -.615, 0)):
        box((dw, .06, dh), (ox, by - .03, mz + oz), gilt, .016)
    for (dw, dh, ox, oz) in ((1.16, .02, 0, .53), (1.16, .02, 0, -.53), (.02, 1.08, .57, 0), (.02, 1.08, -.57, 0)):
        box((dw, .075, dh), (ox, by - .0375, mz + oz), gilt, .006)
    box((.3, .05, .1), (0, by - .03, mz + .52 + .13), gilt, .03)
    glass = box((1.14, .01, 1.04), (0, by - .012, mz), mat('mirror', (.92, .92, .92), metal=1, rough=.02), 0, name='mirror')
    sz = mh + .03
    ebony = mat('ebony', (.02, .016, .014), rough=.25, coat=.8, tex=T['woodv'], scale=2, amt=.3)
    box((.3, .14, .05), (0, my - .02, sz + .025), ebony, .008); box((.24, .12, .2), (0, my - .02, sz + .15), ebony, .012)
    cyl(.12, .12, (0, my - .02, sz + .25), ebony, rot=(math.pi / 2, 0, 0), verts=40, bevel=.008)
    cyl(.094, .012, (0, my - .086, sz + .25), brass, rot=(math.pi / 2, 0, 0), verts=40, bevel=.003)
    dl = plane_img(dial_png(), .16, .16, (0, my - .0935, sz + .25), (math.pi / 2, 0, 0), name='dial', rough=.4)
    for sx in (-1, 1):
        lathe([(.055, 0), (.05, .012), (.02, .03), (.014, .09), (.024, .11), (.012, .13), (.012, .2), (.03, .215), (.034, .23), (.016, .235)], (sx * .66, my - .02, sz), brass, segs=28)
        cyl(.011, .17, (sx * .66, my - .02, sz + .32), wax, verts=14, bevel=0); cyl(.0015, .012, (sx * .66, my - .02, sz + .411), soot, verts=6, bevel=0)
        lathe([(.035, 0), (.04, .01), (.022, .03), (.05, .1), (.062, .16), (.05, .22), (.024, .26), (.03, .29), (.036, .3)], (sx * .4, my - .02, sz),
              mat('lustre%d' % sx, (.04, .11, .2), rough=.12, coat=1), segs=36)
    # ---------------------------------------------------------------- the carpet, two wing chairs turned to the fire, a lamp table
    rug = Image.open(os.path.join(HERE, 'room3d-art', 'guest-src', 'floor-persian.png')).convert('RGB').crop((212, 143, 606, 675)).rotate(90, expand=True)   # the guest rooms' rug, without their floor
    rp = os.path.join(TEX, 'pb-rug.png'); rug.save(rp)
    plane_img(rp, 3.1, 3.1 * rug.size[1] / rug.size[0], (0, FY - 2.0, .006), (0, 0, 0), name='carpet', rough=.95)
    PF.wing_chair((-1.5, FY - 1.4, 0), math.pi - .8, wains, redv); PF.wing_chair((1.5, FY - 1.4, 0), math.pi + .8, wains, redv)
    lx, ly = 2.2, FY - .62
    PF.turned_table((lx, ly, 0), 0, wains, w=.52, d=.52, h=.68, drawer=False)
    lathe([(.07, 0), (.075, .012), (.03, .03), (.02, .08), (.05, .11), (.066, .15), (.05, .19), (.02, .2), (.024, .23)], (lx, ly, .68), brass, segs=32)
    shade = mat('glow_lamp_shade', (.95, .88, .7), rough=.4, emit=((1, .72, .4), 2.)); shade['emit'] = 2.
    sh = sph(.085, (lx, ly, .68 + .33), shade, (1, 1, .9)); sh.visible_shadow = False
    cyl(.03, .1, (lx, ly, .68 + .44), mat('chimneyglass', (.9, .9, .85), rough=.1, alpha=.35), verts=20, bevel=0).visible_shadow = False
    light('L_lamp', (lx, ly, .68 + .33), 14, (1, .7, .4), .07)
    # ---------------------------------------------------------------- the gasolier: three arms, three globes
    gz = 2.42
    cyl(.014, Hh - gz + .12, (0, 0, (Hh + gz - .12) / 2), brass, verts=14)
    lathe([(.0, 0), (.03, .01), (.05, .05), (.03, .09), (.045, .13), (.02, .17), (.014, .2)], (0, 0, gz - .14), brass, segs=28)
    globe = mat('glow_gas_globe', (.95, .9, .78), rough=.35, emit=((1, .78, .5), 2.5)); globe['emit'] = 2.5
    for k in range(3):
        a = math.radians(90 + 120 * k); ax, ay = math.cos(a), math.sin(a)
        cyl(.011, .4, (ax * .2, ay * .2, gz - .08), brass, rot=(0, math.pi / 2, a), verts=10)
        lathe([(.012, 0), (.03, .02), (.04, .05), (.012, .06)], (ax * .4, ay * .4, gz - .09), brass, segs=20)
        g = sph(.075, (ax * .4, ay * .4, gz + .04), globe, (1, 1, .95)); g.visible_shadow = False
        light('L_gas%d' % k, (ax * .4, ay * .4, gz + .04), 32, (1, .78, .5), .075)
    # ---------------------------------------------------------------- the street window (the house fronts north, so no sun comes straight
    # in: its light is the sky's). The opening is real, so the page can show the live Boston sky through it; the light that comes in
    # is baked once, white, and the page tints and dims it by the hour and the weather.
    wparts = window(LX, 'y', wt, ww, wh, wsill, trim)
    bpy.data.objects.remove(wparts[0])                                                       # the helper's stand-in pane: here the hole is real
    cyl(.016, ww + .9, (LX + .16, wt, wsill + wh + .22), brass, rot=(math.pi / 2, 0, 0), verts=14)
    for sy in (-1, 1):
        sph(.03, (LX + .16, wt + sy * (ww / 2 + .45), wsill + wh + .22), brass)
        bm = bmesh.new(); nu, nv = 60, 24; cw = .42; rows = []                               # a curtain drawn back each side, hanging in folds
        for j in range(nv + 1):
            v = j / nv; z = wsill + wh + .2 - v * (wsill + wh + .17); row = []
            for i in range(nu + 1):
                u = i / nu; fold = math.sin(u * math.pi * 9) * (.022 + .02 * v) + math.sin(u * math.pi * 4 + 1) * .012
                row.append(bm.verts.new((LX + .16 + fold, wt + sy * (ww / 2 + .08 + u * cw), z)))
            rows.append(row)
        for j in range(nv):
            for i in range(nu): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        me = bpy.data.meshes.new('curtain'); bm.to_mesh(me); bm.free(); co_ = bpy.data.objects.new('curtain', me); bpy.context.collection.objects.link(co_)
        for p_ in me.polygons: p_.use_smooth = True
        me.materials.append(redv); so_ = co_.modifiers.new('s', 'SOLIDIFY'); so_.thickness = .008
    ld = bpy.data.lights.new('L_sky', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = wh; ld.size_y = ww; ld.energy = 220; ld.color = (1, 1, 1)
    lo = bpy.data.objects.new('L_sky', ld); bpy.context.collection.objects.link(lo); lo.location = (LX - .2, wt, wsill + wh / 2); lo.rotation_euler = (0, -math.pi / 2, 0); lo.visible_camera = False
    # ---------------------------------------------------------------- a picture either side of the breast: Fuseli's Nightmare and Böcklin's Isle
    frame_pic(os.path.join(ROOT, 'assets', 'house', 'paintings', 'nightmare.png'), .92, .76, (-1.95, FY - .06, 1.72), (math.pi / 2, 0, 0), gilt, border=.08)
    frame_pic(os.path.join(ROOT, 'assets', 'house', 'paintings', 'isle.png'), .92, .69, (1.95, FY - .06, 1.72), (math.pi / 2, 0, 0), gilt, border=.08)
    # ================================================================ THE OTHER THREE WALLS (28 Dec, segment 1 of the rebuild)
    # ---------------------------------------------------------------- behind the visitor (y = -D/2, the hall's wall): the real door to the
    # hall, the hall's own six-panel door (so the two sides agree), and a pier table with the decanter under a picture
    BY = -D / 2
    doorwood = mat('parlordoor', (.13, .06, .03), rough=.35, tex=T['woodv'], scale=1, amt=.4, coat=.5)
    dp = door(BY, 'x', dt, dwid, dhgt, doorwood, trim, brass, 'parlordoor')
    if FLIP: dp[-1].location.x = 2 * dt - dp[-1].location.x                                    # the knob on the edge the hall's side has it (south)
    hang = lambda f, w, h, at, rot, b=.06: frame_pic(os.path.join(ROOT, 'assets', 'house', 'paintings', f + '.png'), w, h, at, rot, gilt, border=b)
    BACKW, LEFTW, RIGHTW = (math.pi / 2, 0, math.pi), (math.pi / 2, 0, math.pi / 2), (math.pi / 2, 0, -math.pi / 2)
    pier_table((-.93, BY + .24, 0), 0, wains, brass)
    hang('flight', .58, .8, (-.93, BY + .06, 1.78), BACKW, .07)
    # the seven paintings from the old parlor (Marie, 28 Dec: "the paintings move"), hung in groups the way the house hangs them: Wiertz's
    # two and a half by the window, the gravedigger and the smoking skeleton as a pair by the door, Rosine by herself over the oil lamp
    hang('gravedigger', .45, .612, (1.29, BY + .06, 1.76), BACKW); hang('vangogh', .476, .612, (1.93, BY + .06, 1.76), BACKW)
    LW = -W / 2 + .06
    hang('burial', .68, .492, (LW, 2.02, 1.52), LEFTW); hang('sabbath', .68, .272, (LW, 2.02, 2.12), LEFTW)
    hang('vesalius', .345, .566, (LW, 1.32, 1.47), LEFTW); hang('fiddle', .3, .363, (LW, 1.32, 2.12), LEFTW)
    hang('rosine', .52, .7025, (W / 2 - .06, 1.87, 1.92), RIGHTW, .07)
    # ---------------------------------------------------------------- the window corner: the divan under its canopy (Marie: "The divan is
    # nice"), the tea table drawn up to it, the caller's chair across from it, and Caruso against the window
    COSY.textures(T); gold = mat('bullion', (.56, .38, .12), rough=.6, sheen=.4)
    COSY.corner_divan((-W / 2 + .035, BY + .035), 1, 1, wains, brass, gold, w=1.28, d=.94, top=Hh - .16)
    tea_table((-1.16, -1.0, 0), wains)
    chair((-2.02, -.4, 0), math.atan2(-.6, .86) - math.pi / 2, wains, redv)
    COSY.canary_cage((-2.23, .57, 0), brass, wains, facing=.9)
    footstool((-1.07, 1.52, 0), math.pi - .8, wains, redv)
    # ---------------------------------------------------------------- the fourth wall (x = +W/2, south, no window): the parlor organ, the
    # china cabinet, and a gas bracket either side so the wall has light of its own when the gasolier is out
    RX = W / 2
    organ((RX - .34, -.3, 0), -math.pi / 2, wains, brass, mat('ivory', (.9, .86, .74), rough=.35, coat=.3), ebony)
    china_case((RX - .22, -1.95, 0), -math.pi / 2, wains)
    sshade = mat('glow_sconce_shade', (.95, .9, .78), rough=.35, emit=((1, .78, .5), 2.2)); sshade['emit'] = 2.2
    for (sy, nm) in ((-1.2, 'L_sconce0'), (1.0, 'L_sconce1')): sconce((RX - .006, sy, 1.75), -1, brass, sshade, nm)

    # ================================================================ two meshes, each with one map layout
    if FLIP: turn_over(boxes)
    # the glowing things (globes, lamp shade, embers) stay a mesh of their own: they must not shadow the lights inside them, and the page
    # draws them as plain light, so they need no maps
    glows = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('glow_')]
    for c in [o for o in bpy.data.objects if o.type == 'CURVE']:                            # curves (the teapot's spout and handle) must be meshes, or they are left behind
        bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.context.view_layer.objects.active = c; bpy.ops.object.convert(target='MESH')
    things = [o for o in bpy.data.objects if o.type == 'MESH' and o not in shell and o not in glows and o is not glass]
    def join(objs, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.hide_render = False; o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.make_single_user(object=True, obdata=True)
        bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o
    sh_o = join(shell, 'shell'); th_o = join(things, 'things'); join(glows, 'glows').visible_shadow = False
    # faces of the shell that are never seen are taken out, so the map is spent on what is: the outside of the room, and every face
    # pressed against another piece (the back of the wainscot against the wall, and so on). The shell is all boxes, so a face is buried
    # when its middle and its corners, taken a hair forward, all lie inside other boxes.
    bm = bmesh.new(); bm.from_mesh(sh_o.data); bm.faces.ensure_lookup_table()
    def inside(p): return any(lo.x < p.x < hi.x and lo.y < p.y < hi.y and lo.z < p.z < hi.z for (lo, hi) in boxes)
    def buried(f):
        c = f.calc_center_median()
        if abs(c.x) > W / 2 + .001 or abs(c.y) > D / 2 + .001 or c.z < -.001 or c.z > Hh + .001: return True
        return all(inside(q_ + f.normal * .002) for q_ in [c] + [c + (v.co - c) * .85 for v in f.verts])
    gone = [f for f in bm.faces if buried(f)]
    print('shell: %d of %d faces buried or outside' % (len(gone), len(bm.faces)))
    bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(sh_o.data); bm.free()
    hide_unseen(sh_o, th_o)
    for o in (sh_o, th_o):
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        uv = o.data.uv_layers.new(name='atlas'); o.data.uv_layers.active = uv
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        if o is th_o:                                                                     # more of the map for what is looked at closely, less for plain cloth and wood
            k_ = np.array([next((k for (n, k) in FINER if m.name.startswith(n)), 1.) for m in o.data.materials]); np_ = len(o.data.polygons)
            mi = np.empty(np_, np.int32); o.data.polygons.foreach_get('material_index', mi); tot = np.empty(np_, np.int32); o.data.polygons.foreach_get('loop_total', tot)
            uv = o.data.uv_layers['atlas']; u_ = np.empty(len(uv.data) * 2, np.float32); uv.data.foreach_get('uv', u_); uv.data.foreach_set('uv', (u_.reshape(-1, 2) * np.repeat(k_[mi], tot)[:, None]).ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(margin=.0011, margin_method='ADD', shape_method='CONCAVE')          # 'ADD': 'FRACTION' laid pieces on top of each other (a black strip on a picture frame, 28 Dec)
        bpy.ops.object.mode_set(mode='OBJECT'); check_maps(o)
        for m in o.data.materials:                                                        # every material gets the node the bake writes to
            nt = m.node_tree; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'
            nt.links.new(u.outputs['UV'], n.inputs['Vector'])
        print(o.name, len(o.data.polygons), 'faces,', len(o.data.materials), 'materials')
    s.cycles.diffuse_bounces = 4; s.cycles.sample_clamp_indirect = 8.
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); bpy.context.collection.objects.link(co); s.camera = co
    co.location = STAND[0]; co.rotation_euler = (Vector(STAND[1]) - Vector(STAND[0])).to_track_quat('-Z', 'Y').to_euler()
    cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(STAND[2]); cam.clip_start = .05
    bpy.ops.wm.save_as_mainfile(filepath=BLEND); print('saved', BLEND)


# -------------------------------------------------------------------------------------------------------------- baking
def opened():
    bpy.ops.wm.open_mainfile(filepath=BLEND); return bpy.context.scene

def only(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def aim(o, img):
    for m in o.data.materials:
        n = m.node_tree.nodes['BAKE']; n.image = img; m.node_tree.nodes.active = n
        for x in m.node_tree.nodes: x.select = x.name == 'BAKE'

def sources(s, on):
    """switch the lights: on is the set of sources that are lit"""
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = not any(o.name.startswith('L_' + k) for k in on)
    for m in bpy.data.materials:
        if m.name.startswith('glow_'):
            m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = m['emit'] if any(m.name.startswith('glow_' + k) for k in on) else 0.

def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)[::-1]

def albedo():
    s = opened(); s.cycles.samples = 4; s.cycles.use_denoising = False
    for m in bpy.data.materials:                                                          # every surface gives off its own colour, and nothing else
        if not m.use_nodes or 'BAKE' not in m.node_tree.nodes: continue
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        e = nt.nodes.new('ShaderNodeEmission'); src = b.inputs['Base Color']
        if src.is_linked: nt.links.new(src.links[0].from_socket, e.inputs['Color'])
        else: e.inputs['Color'].default_value = src.default_value
        nt.links.new(e.outputs[0], out.inputs['Surface'])
    for name, px in GROUPS.items():
        o = bpy.data.objects[name]; img = bpy.data.images.new('alb-' + name, px, px, alpha=True); img.generated_color = (0, 0, 0, 0)
        aim(o, img); only(o)
        bpy.ops.object.bake(type='EMIT', margin=max(4, px // 256), use_clear=True)
        a = pixels(img); cv2.imwrite(os.path.join(WORK, 'alb-%s.png' % name), cv2.cvtColor((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA))
        print('albedo', name, px, 'covered %.0f%%' % (100 * (a[..., 3] > .5).mean()))

def bake_light(src, name):
    px = int(os.environ.get('PEC_LM_PX', 1024)); smp = int(os.environ.get('PEC_LM_SAMPLES', 96))
    s = opened(); s.cycles.samples = smp; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; sources(s, (src,))
    # metal has no matt layer for light to land on, so its bake would come out black, and the page needs to know how much light reaches the
    # brass to decide how brightly it may shine: for the light bakes every material is treated as matt
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            i = m.node_tree.nodes['Principled BSDF'].inputs['Metallic']
            for l in list(i.links): m.node_tree.links.remove(l)
            i.default_value = 0.
            m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.
            if 'glass' in m.name:                                                          # the light on the glass itself is baked; every other ray goes through it
                nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = 1.; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                lp = nt.nodes.new('ShaderNodeLightPath'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
                nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    o = bpy.data.objects[name]; img = bpy.data.images.new('lm', px, px, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    aim(o, img); only(o)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8, use_clear=True)
    a = pixels(img)[..., :3]; np.save(os.path.join(WORK, 'lm-%s-%s.npy' % (name, src)), a.astype(np.float16))
    print('light', src, name, px, smp, 'mean %.4f max %.2f' % (a.mean(), a.max()))

def ref():
    s = opened(); on = tuple(x for x in os.environ.get('PEC_REF', 'gas,fire,lamp,sconce').split(',') if x); sources(s, on); bpy.data.objects['hidden'].visible_camera = False    # as the page will have it
    s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 64)); s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = 1200, 750; s.render.filepath = os.path.join(WORK, 'ref-%s%s.png' % ('-'.join(on), os.environ.get('PEC_TAG', '')))
    if os.environ.get('PEC_STAND'):                                                       # one of the named stands
        a, b, f = STANDS[os.environ['PEC_STAND']]; a = Vector(a); b = Vector(b)
        s.camera.location = a; s.camera.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.angle_y = math.radians(f)
    if os.environ.get('PEC_CAM'):                                                         # another view: "x,y,z;x,y,z;lens" (stand, look at, degrees)
        a, b, f = os.environ['PEC_CAM'].split(';'); a = Vector([float(v) for v in a.split(',')]); b = Vector([float(v) for v in b.split(',')])
        s.camera.location = a; s.camera.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); s.camera.data.angle_y = math.radians(float(f))
    if os.environ.get('PEC_PX'): s.render.resolution_x, s.render.resolution_y = [int(v) for v in os.environ['PEC_PX'].split('x')]
    s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('ref', s.render.filepath)


# -------------------------------------------------------------------------------------------------------------- export
def encode(name, src, mask):
    """a baked light as an 8-bit picture: cleaned of render grain, then stored as the cube root of its share of a ceiling value
    (the cube root keeps the dim end fine-grained, where the eye is fussiest)"""
    f = os.path.join(WORK, 'lm-%s-%s.npy' % (name, src))
    if not os.path.exists(f): print('NOT BAKED YET:', name, src); Image.new('RGB', (8, 8)).save(os.path.join(DEST, 'lm-%s-%s.webp' % (name, src))); return 1.
    a = np.load(f).astype(np.float32); a = np.nan_to_num(a, nan=0., posinf=0., neginf=0.)
    px = a.shape[0]; mk = cv2.resize(mask, (px, px), interpolation=cv2.INTER_AREA) > 0
    lum = a.max(axis=2); top = float(np.percentile(lum[mk], 99.8)) if mk.any() else 1.
    e = cv2.medianBlur(np.cbrt(np.clip(a / top, 0, 1)), 3)                                # lone bright specks first
    e = cv2.bilateralFilter(e, 7, .05, 2.2); e = cv2.bilateralFilter(e, 5, .035, 1.6)
    rng = np.random.default_rng(5); q = np.clip(e * 255 + rng.uniform(-.5, .5, e.shape), 0, 255).astype(np.uint8)
    Image.fromarray(q).save(os.path.join(DEST, 'lm-%s-%s.webp' % (name, src)), quality=int(os.environ.get('PEC_LM_Q', 90)), method=6)
    return top

def export():
    os.makedirs(DEST, exist_ok=True); s = opened(); info = {'stand': STAND[0], 'look': STAND[1], 'fov': STAND[2], 'size': [W, D, Hh], 'win': [WIN[0]] + list(WIN[1:]), 'winwall': 'right' if FLIP else 'left', 'mats': {}, 'tops': {}, 'lights': {},
                                                           'stands': {k: {'at': v[0], 'look': v[1], 'fov': v[2]} for k, v in STANDS.items()}, 'door': [-DOOR[0] if FLIP else DOOR[0]] + list(DOOR[1:]), 'taps': TAPS, 'solid': SOLID, 'sources': list(SOURCES)}
    for o in bpy.data.objects:
        if o.type == 'LIGHT': info['lights'][o.name] = {'at': [round(v, 4) for v in o.location], 'watts': o.data.energy, 'col': [round(v, 3) for v in o.data.color], 'r': round(o.data.shadow_soft_size, 4)}
    for m in bpy.data.materials:
        if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        b = m.node_tree.nodes['Principled BSDF']; nt = m.node_tree
        d = {'rough': round(b.inputs['Roughness'].default_value, 3), 'metal': round(b.inputs['Metallic'].default_value, 3), 'coat': round(b.inputs['Coat Weight'].default_value, 3), 'sheen': round(b.inputs['Sheen Weight'].default_value, 3)}
        if m.name in DIM: d['dim'] = DIM[m.name]
        if m.name in DRINK: d['drink'] = list(DRINK[m.name])
        if m.name.startswith('glow_'): d['glow'] = m.name.split('_')[1]; d['emit'] = [round(v, 3) for v in b.inputs['Emission Color'].default_value[:3]] + [m['emit']]; d.update({'own': [round(v, 3) for v in b.inputs['Base Color'].default_value[:3]]} if not any(w in m.name for w in ('_sky_', '_flame', '_embers')) else {})   # its colour when it is out
        info['mats'][m.name] = d
        for n in list(nt.nodes):                                                          # plain materials for the file: the page lays the baked maps on
            if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): nt.nodes.remove(n)
    for name, px in GROUPS.items():
        o = bpy.data.objects[name]
        for l in [l.name for l in o.data.uv_layers if l.name != 'atlas']: o.data.uv_layers.remove(o.data.uv_layers[l])
        al = cv2.imread(os.path.join(WORK, 'alb-%s.png' % name), cv2.IMREAD_UNCHANGED)
        Image.fromarray(cv2.cvtColor(al[..., :3], cv2.COLOR_BGR2RGB)).save(os.path.join(DEST, 'alb-%s.webp' % name), quality=86, method=6)
        info['tops'][name] = {src: round(encode(name, src, al[..., 3]), 5) for src in SOURCES}
    bpy.ops.object.select_all(action='DESELECT')
    for n in ('shell', 'things', 'mirror', 'glows'): bpy.data.objects[n].select_set(True)
    raw = os.path.join(WORK, 'room-raw.glb')
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_cameras=False, export_lights=False, export_tangents=False, export_animations=False)
    # the mesh is packed small with gltfpack (npm install gltfpack; the site already carries the reader for it). Names are kept, and
    # the map coordinates stay as plain numbers, because the page lays its own maps on
    import subprocess, shutil
    gp = os.environ.get('PEC_GLTFPACK', '/home/claude/scratch/three170/node_modules/.bin/gltfpack')
    if os.path.exists(gp): subprocess.run([gp, '-i', raw, '-o', os.path.join(DEST, 'room.glb'), '-cc', '-kn', '-km', '-kv', '-vtf', '-vp', '15'], check=True)
    else: print('gltfpack not found: the mesh is left unpacked'); shutil.copy(raw, os.path.join(DEST, 'room.glb'))
    json.dump(info, open(os.path.join(DEST, 'room.json'), 'w'), indent=1)
    for f in sorted(os.listdir(DEST)): print('%8d  %s' % (os.path.getsize(os.path.join(DEST, f)), f))


if __name__ == '__main__':
    step = sys.argv[1] if len(sys.argv) > 1 else ''
    if step == 'build': build()
    elif step == 'albedo': albedo()
    elif step == 'light': bake_light(sys.argv[2], sys.argv[3])
    elif step == 'ref': ref()
    elif step == 'export': export()
    else: print(__doc__)
