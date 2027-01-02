"""Petunia's own room (1 Jan 2027), from its picture room (tools/room3d_private.py), made again in tools/props_private.py. Through the P. P. door in the Society room; Marie's devices only.

17 ft across, 23 ft 7 long, 11 ft 2 high, at the east end of the ground floor.
    +y  EAST   the black velvet four-poster, the skull lamp; the ring, the chain and the cuff at its foot      -y  WEST   the door to the Society room (x = 0), her desk, the strongbox
    -x  NORTH  the window (no sun, the street), the radiator, the chaise, Pip's cage                       +x  SOUTH  the toilette, the wardrobe

Light, one bake each: `sconce` (two gas brackets by the bed, one by the toilette), `candle` (the skull, and two on the toilette), `lamp` (the desk lamp, and a lava lamp from 1968), `sky`.

    python3 tools/private_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_private as PV
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import props_vault as V
import props_hearth as H
import papers as PA
import props_wunder as PW
from PIL import Image, ImageDraw
PI = math.pi

W, D, Hh = 5.2, 7.2, 3.4; LX, RX, BY, FY = -2.6, 2.6, -3.6, 3.6
SOURCES = ('sconce', 'candle', 'lamp', 'sky')
WIN = (-.1, 1.25, .8, 1.95); WT, WW, WS, WH = WIN
DW, DH = .98, 2.2; BX = -.4                                                 # the door; the middle of the bed
STANDS = {'door': ((.0, -3.05, 1.55), (-.25, 3.6, 1.2), 68), 'bed': ((.1, .3, 1.5), (-.4, 3.0, .95), 68), 'toilette': ((.75, -.55, 1.5), (2.6, -.45, 1.15), 66), 'wardrobe': ((.9, 1.0, 1.5), (2.5, 2.1, 1.25), 70), 'window': ((-.7, .2, 1.5), (-2.6, -.2, 1.4), 70), 'desk': ((.9, -1.75, 1.5), (1.65, -3.6, 1.05), 66), 'pip': ((-.85, -1.0, 1.5), (-2.15, -1.55, 1.35), 62)}
TAPS = {'door': [-DW / 2 - .1, DW / 2 + .1, BY - .1, BY + .15, 0, 2.3], 'window': [LX - .1, LX + .1, WT - WW / 2, WT + WW / 2, WS, WS + WH]}
SOLID = {'round': [[-2.1, -1.5, .26], [-1.5, -2.45, .34], [1.62, -2.72, .26], [1.62, -.45, .24]], 'box': [[BX - .95, BX + .95, 1.42, 3.6], [.82, 1.3, 3.05, 3.6], [1.95, 2.6, 1.3, 2.86], [1.4, 2.0, 2.78, 3.02], [2.04, 2.6, -1.18, .28], [2.1, 2.6, .5, 1.1], [1.0, 2.3, -3.6, -3.02], [2.1, 2.6, -3.0, -1.34], [-2.3, -1.55, -3.6, -3.1], [-2.6, -1.78, .86, 2.66], [-2.6, -2.32, -.5, .3]]}
FINER = (('picture', 2.2), ('label', 2.6), ('moth', 2.), ('prvquilt', 1.2), ('carpet', 1.1), ('peabone', 2.), ('toiletglass', 1.), ('lprecord', 2.), ('hidden', .2))
EYES = [(0, -2.6, 1.5), (0, -1.0, 1.5), (.3, .6, 1.5), (-1.45, .6, 1.5), (1.1, .2, 1.5), (.9, 1.0, 1.5), (.8, 2.2, 1.5), (-1.45, 2.9, 1.5), (-.9, -2.2, 1.4), (1.1, -2.0, 1.4)]
setup('private', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'Petunia’s room', 'thrift': True, 'heading': 0, 'eyes': EYES})


def mothbox(k, w=.44, h=.34):
    """a case of pinned moths, by name; one pin has nothing on it"""
    im = Image.new('RGB', (880, 680), (214, 202, 170)); s = PA.Sheet('#d6caaa', .44, .34); N = (('Luna', '#9db58a', '#7f9a78'), ('Cecropia', '#8a5a44', '#5c3a34'), ('Sphinx', '#8d8478', '#5f5850'), ('Io', '#c49a4a', '#8d4a3a'), ('Polyphemus', '#b08a5a', '#7d5a3c'), ('Underwing', '#7a756c', '#a0443a'))
    for i in range(6):
        x, y = .08 + .14 * (i % 3), .245 - .15 * (i // 3)
        if (k, i) != (1, 4): s.put(lambda c: (c.scale(.235, .235), PV.moth(c, 1., N[(i + k) % 6][1], N[(i + k) % 6][2])), x, y)
    a = (np.clip(s.array(), 0, 1) * 255).astype(np.uint8); im = Image.fromarray(a).resize((880, 680)); d = ImageDraw.Draw(im)
    for i in range(6):
        x, y = 160 + 280 * (i % 3), 290 + 300 * (i // 3); t = 'not yet' if (k, i) == (1, 4) else N[(i + k) % 6][0]; d.rectangle((x - 80, y - 6, x + 80, y + 32), fill=(236, 228, 204), outline=(120, 100, 70)); d.text((x, y + 13), t, font=GL.FELL('i', 30), fill=(50, 34, 26), anchor='mm'); d.ellipse((x - 3, y - 105, x + 3, y - 99), fill=(20, 16, 20))
    return PM.put(im, 'mothbox%d' % k)


def build():
    s = reset(); T = gen_textures(); HOT.clear(); rnd = random.Random(1861)
    eb = mat('ebonized', (.034, .02, .024), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.55); ebf = mat('ebonizedflat', (.038, .023, .026), rough=.3, tex=T['wood'], scale=1, amt=.4, coat=.55); mah = mat('mahogany', (.14, .045, .026), rough=.27, tex=T['wood'], scale=1.1, amt=.42, coat=.7); mahv = mat('mahoganyv', (.14, .045, .026), rough=.3, tex=T['woodv'], scale=1.1, amt=.42, coat=.65); carve = mat('mahcarved', (.115, .036, .02), rough=.36, tex=T['woodv'], scale=2.5, amt=.3, coat=.5)
    brass = mat('brass', (.58, .4, .16), rough=.32, metal=.8, tex=T['scratch'], scale=4, amt=.25); iron = mat('iron', (.05, .048, .047), rough=.5, metal=.45); steel = mat('steel', (.55, .55, .56), metal=.85, rough=.25); wax = mat('wax', (.76, .7, .55), rough=.45); bone = mat('peabone', (.66, .6, .46), rough=.6); silver = mat('silverplate', (.66, .65, .62), rough=.17, metal=.7, tex=T['scratch'], scale=5, amt=.12)
    velvet = mat('blackvelvet', (.03, .02, .034), rough=.95, sheen=.45, tex=T['nap'], scale=4, amt=.4); wine = mat('winevelvet', (.13, .012, .035), rough=.95, sheen=.5, tex=T['nap'], scale=4, amt=.4); lin = mat('linen', (.66, .62, .54), rough=.95, sheen=.2, tex=T['nap'], scale=5, amt=.15); gold = mat('goldfringe', (.42, .29, .09), rough=.7, sheen=.3)
    wall = img_wall_mat(PV.paper(), 1 / .86, rough=.85); tin = mat('plumplaster', (.16, .115, .15), rough=.9, tex=T['plaster'], scale=1.2, amt=.2); floor = imgmat('prvfloor', H.boards_png('prvfloor', W, D, ((74, 46, 30), (64, 39, 26), (86, 54, 34)), .15, seed=8), rough=.34); trim = eb
    shell0 = set(bpy.data.objects); room_shell_gaps(W, D, Hh, wall, eb, floor, tin, ebf, dado=.9, rail=2.72, gaps={'back': [(-DW / 2 - .09, DW / 2 + .09, DH + .11)], 'left': [(WT - WW / 2, WT + WW / 2, WS + WH)]}); sh = [o for o in bpy.data.objects if o not in shell0]
    for o in sh:
        if o.data.materials and o.data.materials[0] == floor:
            l = o.data.uv_layers.active or o.data.uv_layers.new()
            for lp in o.data.loops: c = o.matrix_world @ o.data.vertices[lp.vertex_index].co; l.data[lp.index].uv = ((c.x - LX) / W, (c.y - BY) / D)
    sh += under_window(LX, WIN, wall, eb, trim, .9); sh += [box((.09, D, .1), (x, 0, Hh - .05), ebf, .01) for x in (-.87, .87)] + [box((W, .09, .1), (0, y, Hh - .051), ebf, .01) for y in (-1.8, 0, 1.8)]
    hot('doorleaf', *door(BY, 'x', 0, DW, DH, mat('plumdoor', (.07, .022, .05), rough=.3, tex=T['woodv'], scale=1, amt=.4, coat=.6), ebf, brass, 'door_')); HOT.pop('door_', None)
    M_ = type('M', (), {'HOT': HOT, 'hot': staticmethod(hot)}); hot('windowframe', *open_window(M_, LX, WIN, trim, brass, wine, cw=.36, floor=.03))
    # ---- the bed, the night table, the skull; the ring in the floor
    q = PC.cloth('prvquilt', PV.quilt_png(), rough=.7, sheen=.15); hot('bed', *PM.place(PV.bed(mahv, carve, velvet, lin, q, gold), (BX, FY - .02, 0)))
    nt = (1.06, FY - .29); hot('nightstand', *PM.tripod_table((*nt, 0), .24, .68, mah)); doily = PM.disc_img(PM.put(_lace(), 'picture-lace'), .2, (*nt, .685), (0, 0, 0), 'lace', rough=.95); hot('nightstand', doily)
    fl = glow('glow_candle_flame', (1, .74, .36), (1, .62, .26), 9.); flame = lambda p: GL.turn([(.003, 0, 1), (.0085, .012), (.006, .028), (0, .045, 1)], p, fl, 10, 2, 'flame')
    sk = PM.skull((nt[0] - .02, nt[1] - .02, .69), PI + .25, .82); sk = sk if isinstance(sk, list) else [sk]; bpy.context.view_layer.update(); zt = max((o.matrix_world @ Vector(c)).z for o in sk for c in o.bound_box); cd = [GL.turn([(.036, -.012, 1), (.032, .0), (.018, .008), (.0165, .09, 1), (.0, .088, 1)], (nt[0] - .02, nt[1] - .0, zt - .004), wax, 18, 2, 'candle'), flame((nt[0] - .02, nt[1], zt + .088))] + [CH.tube([(nt[0] - .02 + .018 * math.cos(a), nt[1] + .018 * math.sin(a), zt + .02), (nt[0] - .02 + .036 * math.cos(a), nt[1] + .036 * math.sin(a), zt - .005 - .02 * (k % 2)), (nt[0] - .02 + .05 * math.cos(a), nt[1] + .05 * math.sin(a), zt - .04 - .015 * (k % 3))], [.005, .004, .005], wax, 6, 'drip') for k, a in enumerate((.3, 1.6, 3.0, 4.2, 5.3))]; cd[1].visible_shadow = False; hot('skull', *sk, *cd); light('L_candle0', (nt[0] - .02, nt[1], zt + .13), 24, (1, .6, .27), .03)
    hot('cuff', *PV.shackle((.35, 1.02), iron, wine))
    # ---- the toilette: hatpins, a green jar, rouge, brushes, two candles, the drier; the stool
    mir = mat('toiletsilver', (.4, .385, .42), metal=1, rough=.16); ty = -.45; P = lambda u, v, z: (RX - .03 - v, ty + u, z); hot('dressing', *PM.place(PV.toilette(mahv, carve, brass, mir, None), (RX - .03, ty, 0), -PI / 2)); zt_ = .801
    hot('hatpins', *PV.hatpins(P(-.28, .36, zt_), wine, steel)); hot('dressing', GL.turn([(.032, 0, 1), (.036, .01), (.036, .05), (.028, .06), (.03, .066, 1), (0, .066, 1)], P(-.1, .4, zt_), mat('greenjar', (.02, .16, .06), rough=.08, coat=1.), 22, 2, 'jar'), GL.turn([(.026, 0, 1), (.028, .02), (.02, .03), (0, .032, 1)], P(.03, .42, zt_), mat('rougepot', (.34, .03, .06), rough=.2, coat=.7), 20, 2, 'rouge'), *[o for k in range(2) for o in (H.extrude([(.035 * math.cos(a) + (.0), .05 * math.sin(a)) for a in np.linspace(0, 2 * PI, 20)[:-1]], .012, silver, P(.16 + .1 * k, .4, zt_ + .012), 'xy', 'brush', .004), box((.1, .016, .01), P(.16 + .1 * k, .31, zt_ + .012), silver, .004))], PM.torus(.05, .003, P(.34, .42, zt_ + .006), mat('pearlbead', (.72, .68, .6), rough=.15, coat=.8), seg=40, minor=5, scale=(1.3, .8, 1)))
    for k, u in enumerate((-.5, .5)): o = PM.candlestick(P(u, .2, .978), brass, wax, fl, .13, .09); hot('toiletcandles', *flat_(o))
    light('L_candle1', P(0, .26, 1.24), 24, (1, .6, .27), .16)
    hot('stool', GL.turn([(.0, .4, 1), (.19, .4, 1), (.2, .415), (.195, .44), (.2, .46), (.17, .5), (.08, .515), (0, .517, 1)], (1.62, ty, 0), wine, 30, 3, 'seat'), *[CH.tube(CH.smooth([(1.62 + .13 * math.cos(a), ty + .13 * math.sin(a), .4), (1.62 + .19 * math.cos(a), ty + .19 * math.sin(a), .25), (1.62 + .14 * math.cos(a), ty + .14 * math.sin(a), .1), (1.62 + .19 * math.cos(a), ty + .19 * math.sin(a), .012)], 5), [.024, .017, .02], carve, 9, 'leg') for a in (.8, 2.37, 3.94, 5.5)], PM.torus(.198, .006, (1.62, ty, .415), gold, seg=36, minor=6))
    # ---- the wardrobe; the record player on its crate, 1963
    gowns = [mat('gownblack', (.014, .012, .016), rough=.8, sheen=.6), mat('gownjet', (.022, .018, .026), rough=.4, sheen=.4, coat=.2), mat('gownplum', (.12, .02, .1), rough=.7, sheen=.7), mat('gownburgundy', (.17, .012, .03), rough=.75, sheen=.7), mat('gownbone', (.5, .45, .34), rough=.9, sheen=.3)]; hot('wardrobe', *PM.place(PV.wardrobe(mahv, carve, brass, mir, gowns), (RX - .02, 2.08, 0), -PI / 2))
    rx, ry = RX - .27, .8; red = mat('rexine', (.3, .02, .03), rough=.5, tex=T['nap'], scale=7, amt=.3); crm = mat('rexinecream', (.55, .5, .38), rough=.5, tex=T['nap'], scale=7, amt=.3); vin = mat('vinyl', (.012, .012, .013), rough=.25, coat=.5); crate = mat('cratewood', (.3, .2, .1), rough=.85, tex=T['wood'], scale=1.4, amt=.6)
    hot('records', *[box((.38, .5, .012), (rx, ry, z), crate, .002) for z in (.02, .3)], *[box((.38, .012, .07), (rx, ry + q * .25, z), crate, .002) for q in (-1, 1) for z in (.06, .15, .24)], *[box((.3, .004, .3), (rx - .02 + .006 * (k % 3), ry - .2 + .021 * k, .177), mat('sleeve%d' % (k % 6), ((.3, .05, .05), (.05, .12, .2), (.45, .36, .12), (.06, .06, .07), (.4, .38, .32), (.16, .05, .2))[k % 6], rough=.6), .001, rot=(.03 * (k % 2), 0, 0)) for k in range(19)], box((.34, .36, .12), (rx, ry, .366), red, .014), box((.345, .365, .012), (rx, ry, .42), crm, .004), cyl(.145, .008, (rx, ry + .02, .434), vin, verts=40), *[PM.torus(r, .0012, (rx, ry + .02, .4385), mat('groove', (.03, .03, .032), rough=.35), seg=40, minor=4) for r in (.07, .09, .11, .13)], PM.disc_img(PM.put(_record(), 'lprecord'), .048, (rx, ry + .02, .4392), (0, 0, -PI / 2), 'lprecord', rough=.5), CH.tube([(rx + .13, ry - .15, .45), (rx + .1, ry - .12, .462), (rx - .0, ry - .06, .45)], [.006, .005, .006], steel, 8, 'arm'), cyl(.018, .03, (rx + .13, ry - .15, .436), steel, verts=14), box((.02, .36, .3), (rx + .185, ry, .56), red, .012, rot=(0, .16, 0)))
    # ---- the door wall: her desk, the lamp, the lava lamp, the scripts; the strongbox
    dx, dy = 1.65, BY + .33; hot('desk', *PF.turned_table((dx, dy, 0), PI, mahv, 1.25, .56, .76, True, brass)); hx = mat('pigeonwood', (.13, .042, .024), rough=.32, tex=T['wood'], scale=1.2, amt=.4, coat=.5); hot('desk', box((1.2, .2, .02), (dx, BY + .13, 1.1), hx, .004), box((1.2, .012, .34), (dx, BY + .035, .94), hx, .002), *[box((.014, .19, .33), (dx - .6 + .2 * k, BY + .13, .93), hx, .002) for k in range(7)], box((1.2, .18, .012), (dx, BY + .125, .93), hx, .002), *[box((.15, .14, .004), (dx - .5 + .2 * (k % 6), BY + .13, (.772 if k < 6 else .942) + .006 * (k % 4)), mat('letterpaper', (.66, .59, .43), rough=.95), 0, rot=(0, 0, .06 * (k % 3 - 1))) for k in range(15)])
    im = Image.new('RGB', (520, 720), (226, 216, 186)); d_ = ImageDraw.Draw(im); d_.text((260, 70), 'EPISODE', font=GL.FELL('r', 52), fill=(44, 30, 30), anchor='mm'); d_.line((60, 110, 460, 110), fill=(120, 90, 60), width=3); [d_.line((60, 160 + 34 * k, 460 - (k * 53 % 190 if k % 4 == 3 else k * 17 % 40), 160 + 34 * k + (k % 3)), fill=(70, 56, 54), width=4) for k in range(15)]; d_.line((70, 262, 330, 268), fill=(150, 30, 40), width=5)
    hot('scripts', *[box((.2, .28, .004), (dx - .12 + .11 * k, dy + .08, .763 + .004 * k), mat('letterpaper', (.66, .59, .43), rough=.95), 0, rot=(0, 0, .1 * k - .1)) for k in range(3)], plane_img(PM.put(PM.old(im, 4), 'picture-script'), .195, .272, (dx + .1, dy + .08, .7742), (0, 0, PI + .1), name='picture-script', rough=.95), *PM.quill((dx - .36, dy + .1, .76), 2.0))
    ls = glow('glow_lamp_shade', (.62, .34, .42), (1, .5, .52), 2.2); lx, ly = dx + .47, dy + .02; lp = [GL.turn([(.075, 0, 1), (.08, .008), (.05, .02), (.016, .05), (.024, .12), (.013, .2), (.011, .33, 1)], (lx, ly, .76), brass, 26, 3, 'lampfoot'), GL.turn([(.15, .0, 1), (.135, .06), (.09, .14), (.07, .17, 1)], (lx, ly, 1.02), ls, 32, 3, 'lampshade')]; lp[1].visible_shadow = False; hot('desklamp', *lp, *PM.ring_fringe(lx, ly, 1.02, .15, .03, gold)) if False else hot('desklamp', *lp); light('L_lamp0', (lx, ly, 1.1), 46, (1, .62, .46), .05)
    lg = glow('glow_lamp_lava', (.45, .06, .2), (1, .12, .32), 1.5); hot('lava', *PV.lava((dx - .52, BY + .13, 1.11), steel, lg, glow('glow_lamp_lump', (.9, .3, .1), (1, .42, .1), 3.))); light('L_lamp1', (dx - .52, BY + .2, 1.34), 5, (1, .2, .3), .05)
    hot('deskchair', *PM.balloon_chair((1.62, -2.72, 0), PI - .25, mahv, wine, gold)); pl = Image.new('RGB', (300, 90), (150, 112, 48)); ImageDraw.Draw(pl).text((150, 44), 'PARCELS', font=GL.FELL('r', 56), fill=(36, 22, 10), anchor='mm'); bxx, byy = -1.92, BY + .27
    hot('strongbox', box((.66, .44, .42), (bxx, byy, .25), iron, .012), box((.69, .47, .07), (bxx, byy, .495), iron, .016), *[box((.05, .455, .44), (bxx + q * .2, byy, .255), mat('ironstrap', (.085, .075, .07), rough=.45, metal=.5), .004) for q in (-1, 1)], *[ico_(.011, (bxx + q * .2, byy + .232, .1 + .09 * k), iron) for q in (-1, 1) for k in range(4)], box((.09, .02, .12), (bxx, byy + .228, .36), brass, .006), plane_img(PM.put(pl, 'label-parcels'), .18, .054, (bxx, byy + .2215, .2), (PI / 2, 0, PI), name='label-parcels', rough=.4), *[PM.torus(.045, .008, (bxx + q * .345, byy, .36), iron, rot=(0, PI / 2, 0), seg=18, minor=6) for q in (-1, 1)])
    # ---- the window wall: the radiator, the chaise and Poe, the cases of moths, Pip
    hot('radiator', *PV.radiator((LX + .15, WT, 0), PI / 2, mat('radiatorpaint', (.26, .2, .15), rough=.45, metal=.3), 11, .6)); hot('chaise', *V.chaise(LX + .43, .92, 2.6, mahv, wine, brass)); pb = mat('poecloth', (.05, .012, .016), rough=.7); hot('poe', *[box((.115, .17, .006), (LX + .47 + q * .056, 1.42, .47), pb, .002, rot=(0, q * .22, 0)) for q in (-1, 1)], *[box((.108, .16, .012), (LX + .47 + q * .054, 1.42, .461), mat('pageedge', (.62, .55, .4), rough=.95), .002, rot=(0, q * .22, 0)) for q in (-1, 1)])
    fr = mat('caseframe', (.05, .03, .022), rough=.35, coat=.5)
    for k, (y, z) in enumerate(((1.42, 1.95), (2.02, 1.72), (1.42, 1.48))): hot('moths', box((.05, .5, .4), (LX + .026, y, z), fr, .01), plane_img(mothbox(k), .44, .34, (LX + .0525, y, z), (PI / 2, 0, PI / 2), name='mothcase%d' % k, rough=.5))
    cg = PC.canary_cage((-2.1, -1.5, 0), brass, mahv, 1.2); cut = [o for o in cg if any(w in (o.name + (o.data.materials[0].name if getattr(o.data, 'materials', None) and o.data.materials[0] else '')).lower() for w in ('caruso', 'canary', 'beak', 'claw', 'birdeye'))]; [bpy.data.objects.remove(o) for o in cut]; cg = [o for o in cg if o not in cut]; bpy.context.view_layer.update(); hot('cage', *cg, *PM.place(PV.pip((0, 0, 0), bone), (-2.1, -1.5, 1.22 + .118 + .005), 1.9))
    # ---- the gas: two brackets by the bed, one by the toilette; carpet; potions
    gs = glow('glow_sconce_shade', (.86, .62, .6), (1, .68, .5), 1.7); [hot('sconce', *sconce(p, a, brass, gs, 'L_sconce%d' % k, 34)) for k, (p, a) in enumerate((((-1.95, FY, 1.9), (0, -1)), ((1.55, FY, 1.9), (0, -1)), ((RX, .6, 1.95), (-1, 0)), ((-1.35, BY, 1.9), (0, 1))))]
    hot('carpet', plane_img(PV.rug(3.3, 3.55), 3.3, 3.55, (-.15, -.02, .006), (0, 0, 0), name='carpet', rough=.95)); ck = mat('corkm', (.42, .28, .15), rough=.9); LQ = lambda n, a, b: GL.liquid_m('liq-' + n, a, b); C = {'violet': ((.2, .04, .35), (.55, .3, .8)), 'green': ((.05, .3, .08), (.3, .75, .35)), 'rose': ((.45, .06, .14), (.9, .4, .5)), 'blue': ((.02, .1, .35), (.3, .5, .9)), 'amber': ((.5, .25, .03), (.9, .62, .2))}
    for k, (key, pts) in enumerate((('potion1', [(nt[0] + .13, nt[1] - .06, .69), (nt[0] + .1, nt[1] + .1, .69)]), ('potion2', [P(-.57, .38, zt_), P(-.49, .44, zt_), P(.46, .42, zt_)]), ('potion3', [(dx + .2, BY + .12, 1.11), (dx + .3, BY + .15, 1.11), (dx + .41, BY + .11, 1.11)]), ('potion4', [(LX - .02, WT - .28, WS + .005), (LX - .01, WT - .18, WS + .005), (LX - .02, WT + .3, WS + .005)]))):
        for j, p in enumerate(pts): n = list(C)[(k * 2 + j) % 5]; hot(key, *V.phial(('tall', 'round', 'tall')[j], p, LQ('prv' + n, *C[n]), ck, None, (-PI / 2 if k == 1 else 0)))
    # ---- the Wunderkammer, and the rest of it (Marie, 1 Jan: "maximalist, and very esoteric and odd. Think witchy, think medical")
    black = mat('blackbase', (.015, .012, .012), rough=.2, coat=.7); waxf = mat('waxflesh', (.62, .4, .27), rough=.34, coat=.35); bark = mat('rootbark', (.14, .09, .05), rough=.9, tex=T['plaster'], scale=6, amt=.6)
    MM = {'wood': mahv, 'carve': carve, 'brass': brass, 'bone': bone, 'silver': silver, 'iron': iron, 'wax': waxf, 'black': black, 'back': mat('cabinetback', (.07, .016, .045), rough=.95, sheen=.3), 'bark': bark, 'lean': lean}
    for k, v in PW.cabinet(MM, (RX - .02, -2.17, 0), -PI / 2).items(): hot(k, *v)
    hot('crocodile', *PW.crocodile((-.55, 1.05, Hh - .1), (.45, -1.3, Hh - .1), iron)); fw = mat('printframe', (.035, .02, .016), rough=.3, coat=.5)
    for k, at, f, z_ in ((3, (1.35, BY, 1.9), (0, 1), 1.), (0, (1.85, BY, 1.9), (0, 1), 1.), (6, (.88, BY, 1.9), (0, 1), .92), (4, (1.6, BY, 2.44), (0, 1), .8), (1, (-2.2, BY, 1.95), (0, 1), 1.), (2, (LX, -2.95, 1.95), (1, 0), 1.), (5, (LX, -2.42, 1.95), (1, 0), 1.), (7, (1.0, FY, 1.62), (0, -1), 1.), (4, (1.0, FY, 2.24), (0, -1), .9), (2, (-2.22, FY, 2.3), (0, -1), .8), (6, (-2.22, FY, 1.45), (0, -1), .9), (3, (LX, 2.95, 1.95), (1, 0), .95)): hot('prints', *PW.framed(k, at, f, fw, z_))
    # the circle she stands in, chalked on the boards, and the candles round it; the altar on the strongbox
    chalk = mat('chalkline', (.62, .6, .54), rough=1.); cx, cy = -1.5, -2.45; ring = lambda R_, n=60: [(cx + R_ * math.cos(a), cy + R_ * math.sin(a)) for a in np.linspace(0, 2 * PI, n)]; zc = .0085; hot('circle', PM.chalk_line(ring(.5), .009, chalk, 1, zc), PM.chalk_line(ring(.62), .007, chalk, 2, zc), *[PM.chalk_line([(cx + .5 * math.cos(PI / 2 + k * 4 * PI / 7), cy + .5 * math.sin(PI / 2 + k * 4 * PI / 7)), (cx + .5 * math.cos(PI / 2 + (k + 1) * 4 * PI / 7), cy + .5 * math.sin(PI / 2 + (k + 1) * 4 * PI / 7))], .006, chalk, 3 + k, zc) for k in range(7)], *[PM.glyph('☉☽☿♀♂♃♄'[k], (cx + .56 * math.cos(PI / 2 + (k + .5) * 2 * PI / 7), cy + .56 * math.sin(PI / 2 + (k + .5) * 2 * PI / 7), zc), .085, chalk, (k + .5) * 2 * PI / 7) for k in range(7)])
    for k in range(7):
        a = PI / 2 + k * 2 * PI / 7; x, y, hh = cx + .7 * math.cos(a), cy + .7 * math.sin(a), .05 + .045 * ((k * 3) % 4)
        if y < BY + .55 and x < -1.5: continue
        f_ = flame((x, y, hh + .004)); f_.visible_shadow = False; hot('floorcandles', GL.turn([(.045, 0, 1), (.04, .004), (.024, .012), (.0215, .03), (.02, hh, 1), (.012, hh - .004), (0, hh - .005, 1)], (x, y, .002), mat('blackwax', (.03, .022, .028), rough=.35, coat=.4) if k % 2 else wax, 16, 2, 'taper'), f_)
    light('L_candle2', (cx + .35, cy + .5, .5), 20, (1, .6, .27), .2); az = .53; ax, ay = bxx, byy
    hot('altar', PC._grid('altarcloth', 40, 24, lambda u, v: (lambda x, y: Vector((x if abs(x) < .35 else math.copysign(.352 + .006 * math.sin(y * 50), x), min(y, .24), az + .004 - max(0, abs(x) - .35) - max(0, y - .24))))((u - .5) * 1.05, -.2 + .66 * v) + Vector((ax, ay, 0)), velvet, thick=.005, out=(0, 0, 1)), PM.chalice((ax - .22, ay + .02, az + .008), silver), *PM.open_book((ax + .03, ay + .03, az + .008), PI, PM.grimoire_pages(), .13, .18), *flat_(PM.skull((ax + .24, ay - .06, az + .008), PI - .3, .74)), rod_((ax - .12, ay + .17, az + .014), (ax - .02, ay + .19, az + .014), .006, black), H.extrude([(0, -.008), (.12, 0), (0, .008)], .003, steel, (ax - .02, ay + .19, az + .014), 'xy', 'blade', .001))
    for k, (x, y, hh) in enumerate(((-.29, -.12, .2), (-.19, -.15, .27), (.1, -.15, .24))): f_ = flame((ax + x, ay + y, az + hh + .01)); f_.visible_shadow = False; hot('altar', GL.turn([(.036, 0, 1), (.03, .005), (.02, .014), (.019, hh - .01), (.02, hh, 1), (.01, hh - .005), (0, hh - .006, 1)], (ax + x, ay + y, az + .008), wax if k % 2 else mat('redwax', (.3, .015, .02), rough=.35, coat=.4), 16, 2, 'taper'), f_)
    H.herb_mats(T)
    for k, (x, y, q_) in enumerate(((-.87, -2.9, 'sage'), (-.87, -2.5, 'lavender'), (-.87, .5, 'rue'), (-.87, .95, 'night'), (.87, -2.95, 'yarrow'), (.87, -2.45, 'rose'), (.87, .3, 'tansy'), (.87, .8, 'lavender'), (-1.9, 0, 'night'), (-1.5, 0, 'sage'), (1.6, 0, 'rue'), (2.0, 0, 'rose'))): hot('herbs', *H.hang(q_, (x, y, Hh - .105), .3 + .03 * (k % 3), k + 21, .05 + .03 * (k % 2), k * 1.3))
    hot('waxface', *PW.head_wax(P(.24, .2, zt_), PI / 2 + .25 - PI, waxf, mat('waxmuscle', (.4, .06, .04), rough=.35, coat=.5), mat('waxvein', (.06, .09, .28), rough=.3), bone, mat('glasseye', (.75, .72, .66), rough=.05, coat=1.), mat('glassiris', (.06, .16, .1), rough=.05, coat=1.), black)) if False else None
    s['info'] = json.dumps({'spots': {'petunia': [-1.5, -2.45, 0, 1.78]}}); boxes_from_hot(M_, skip=('doorleaf', 'windowframe')); finish(sh, None)


def flat_(o): return [x for q in o for x in flat_(q)] if isinstance(o, (list, tuple)) and not isinstance(o, Vector) else [o] if isinstance(o, bpy.types.Object) else []

def rod_(a, b, r, m): return PM.rod(a, b, r, m, 10)

def ico_(r, p, m): return PM.ico(r, p, m, 1)

def _lace():
    im = Image.new('RGBA', (700, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (226, 216, 192, 255); d.ellipse((120, 120, 580, 580), fill=c)
    for k in range(24): a = k * PI / 12; x, y = 350 + 270 * math.cos(a), 350 + 270 * math.sin(a); d.ellipse((x - 42, y - 42, x + 42, y + 42), fill=c); d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(120, 96, 84, 255))
    for k in range(18): a = k * PI / 9; x, y = 350 + 165 * math.cos(a), 350 + 165 * math.sin(a); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(150, 124, 106, 255))
    b = Image.new('RGB', im.size, (150, 124, 106)); b.paste(im, (0, 0), im); return b

def _record():
    im = Image.new('RGB', (420, 420), (150, 28, 34)); d = ImageDraw.Draw(im); d.ellipse((196, 196, 224, 224), fill=(12, 12, 12)); d.text((210, 110), 'Slow Waltz', font=GL.FELL('i', 62), fill=(236, 220, 180), anchor='mm'); d.text((210, 300), 'SIDE TWO', font=GL.FELL('r', 40), fill=(236, 220, 180), anchor='mm'); d.ellipse((12, 12, 408, 408), outline=(236, 220, 180), width=4); return im


if __name__ == '__main__':
    main(build, __doc__)
