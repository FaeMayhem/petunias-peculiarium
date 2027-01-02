"""Petunia's doctor's office: the surgery (2 Jan 2027). Marie: "Perhaps Dusty and unused because she's a bad doctor but just the same"; "There should be wax models and anatomical models and specimens all over the office... a variety of them in the old-fashioned medieval to Victorian style".

16 ft 5 by 18 ft 8, 11 ft 2 high, on the ground floor east of the map room (the plan's box x 7.3 to 13.0, y .5 to 5.5: the two doctor's rooms changed places, so a patient doesn't walk in through the surgery).
    +y  EAST   the door to the waiting room (x = 0), the eye chart, moulages       -y  WEST   the cabinet of wonders, the flayed man and the man of veins
    -x  NORTH  the window on the street, her desk                                 +x  SOUTH  the couch, the instrument case, the sink; the wax lady in her glass case stands out in the middle

Light, one bake each: `electric` (a green-shaded pendant over the wax lady, on cloth flex), `lamp` (the desk lamp, and the viewing box with a hand in it, 1926), `sky`.

    python3 tools/surgery_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_doctor as PD
import props_wunder as PW
import props_private as PV
import props_medium as PM
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import props_vault as V
import props_hearth as H
import props_automaton as AU
import props_waxworks as WX
from PIL import Image, ImageDraw
PI = math.pi
W, D, Hh = 5.0, 5.7, 3.4; LX, RX, BY, FY = -2.5, 2.5, -2.85, 2.85
SOURCES = ('electric', 'lamp', 'sky'); WIN = (-.35, 1.25, .95, 1.8); WT, WW, WS, WH = WIN
DW, DH = .95, 2.2; WXX, WXY = .15, -.35                                    # the door; the wax lady's case
STANDS = {'door': ((0, 2.2, 1.55), (.1, -2.85, 1.15), 70), 'wax': ((.2, .75, 1.55), (.15, -.5, 1.0), 64), 'cabinet': ((-.5, -1.3, 1.5), (-.6, -2.85, 1.25), 72), 'desk': ((-1.1, .9, 1.5), (-2.5, 1.2, 1.1), 68), 'couch': ((1.0, 1.0, 1.5), (2.5, .9, 1.0), 72), 'figures': ((1.1, -1.5, 1.5), (1.5, -2.85, 1.3), 68)}
TAPS = {'door': [-DW / 2 - .1, DW / 2 + .1, FY - .15, FY + .1, 0, 2.3], 'window': [LX - .1, LX + .1, WT - WW / 2, WT + WW / 2, WS, WS + WH]}
SOLID = {'round': [[-1.05, 2.55, .27], [-2.12, 2.42, .3], [1.15, -2.5, .22], [1.95, -2.45, .22], [-1.55, 1.35, .26]], 'box': [[WXX - 1.08, WXX + 1.08, WXY - .48, WXY + .48], [-1.5, .4, -2.85, -2.38], [-2.5, -1.82, .75, 2.15], [1.75, 2.5, .0, 1.95], [2.02, 2.5, -1.55, -.4], [-2.5, -2.05, -2.5, -1.75], [1.2, 2.0, 2.35, 2.85]]}
FINER = (('picture', 2.2), ('label', 2.6), ('wax', 1.5), ('plasterwhite', 1.5), ('musclewax', 1.6), ('hidden', .2)); EYES = [(0, 2.0, 1.5), (-1.3, .6, 1.5), (1.3, .8, 1.5), (.2, .6, 1.5), (-1.4, -1.0, 1.5), (-.5, -1.4, 1.5), (1.2, -1.5, 1.5), (1.5, -.9, 1.4), (-1.0, 2.1, 1.5)]
setup('surgery', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'Petunia’s surgery', 'thrift': True, 'heading': 0, 'eyes': EYES})


def eyechart():
    im = Image.new('RGB', (620, 980), (220, 210, 182)); d = ImageDraw.Draw(im); y = 70
    for w, s in (('E', 190), ('T U', 130), ('R N B', 96), ('A C K Y', 72), ('O U A R E', 54), ('S T A N D I', 40), ('N G O N H I M', 30)): d.text((310, y + s * .5), w, font=GL.FELL('r', s), fill=(30, 24, 22), anchor='mm'); y += s * 1.02 + 16
    return PM.put(PM.old(im, 6), 'picture-eyechart')

def diploma():
    im = Image.new('RGB', (900, 660), (222, 210, 178)); d = ImageDraw.Draw(im); d.rectangle((24, 24, 876, 636), outline=(120, 90, 50), width=5); d.rectangle((36, 36, 864, 624), outline=(120, 90, 50), width=2)
    for t, y, s, k in (('The New England College', 110, 62, 'r'), ('of Physic & Related Matters', 172, 44, 'i'), ('has been persuaded that', 250, 34, 'i'), ('PETUNIA PICKMAN', 325, 66, 'r'), ('may call herself a Doctor', 400, 40, 'i'), ('provided nobody checks', 450, 34, 'i')): d.text((450, y), t, font=GL.FELL(k, s), fill=(44, 30, 26), anchor='mm')
    d.ellipse((390, 500, 510, 620), fill=(140, 30, 30)); d.ellipse((408, 518, 492, 602), outline=(190, 90, 80), width=4); return PM.put(PM.old(im, 9), 'picture-diploma')

def xray():
    im = Image.new('L', (520, 680), 18); d = ImageDraw.Draw(im); L = lambda p, q, w, c=210: (d.line((*p, *q), fill=c, width=w), [d.ellipse((a[0] - w * .8, a[1] - w * .7, a[0] + w * .8, a[1] + w * .7), fill=min(255, c + 20)) for a in (p, q)])
    d.polygon([(150, 670), (120, 400), (80, 240), (130, 90), (400, 90), (450, 330), (390, 470), (380, 670)], fill=62)
    for k, (x, t) in enumerate(((150, 120), (222, 70), (292, 78), (358, 140))): x0 = 196 + 42 * k; L((x0, 430), (x + 8, 292), 17); L((x + 6, 272), (x + 2, 200), 13); L((x + 1, 184), (x - 1, t + 40), 11); L((x - 1, t + 26), (x - 2, t), 8)
    L((352, 470), (420, 392), 16); L((428, 378), (456, 320), 12); [d.ellipse((188 + 40 * (k % 4) + 8 * (k // 4), 452 + 34 * (k // 4), 222 + 40 * (k % 4) + 8 * (k // 4), 484 + 34 * (k // 4)), fill=190) for k in range(8)]; L((216, 545), (210, 672), 30); L((306, 545), (312, 672), 22); d.ellipse((210, 222, 252, 250), outline=255, width=9)
    im = im.filter(ImageFilter_()); return PM.put(Image.merge('RGB', (im.point(lambda v: int(v * .72)), im.point(lambda v: int(v * .9)), im)), 'picture-xray')

def ImageFilter_():
    from PIL import ImageFilter; return ImageFilter.GaussianBlur(3)

def glass_case(loc, ang, metal, glass_, shelf, w=1.1, h=1.75, d=.42):
    """an instrument cabinet of the 1900s: enamelled iron, glass on every side, glass shelves"""
    o = [box((.022, .022, h), (sx * (w / 2 - .011), -d / 2 + sy * (d / 2 - .011), h / 2), metal, .003) for sx in (-1, 1) for sy in (-1, 1)] + [box((w - .004, d - .004, .022), (0, -d / 2, z), metal, .003) for z in (.18, h - .012)] + [box((w - .05, d - .05, .008), (0, -d / 2, z), shelf, 0) for z in (.58, .98, 1.38)] + [box((w - .05, .003, h - .22), (0, -d + .012, .18 + (h - .22) / 2), glass_, 0)] + [box((.003, d - .05, h - .22), (sx * (w / 2 - .012), -d / 2, .18 + (h - .22) / 2), glass_, 0) for sx in (-1, 1)] + [box((.018, .02, h - .22), (0, -d + .004, .18 + (h - .22) / 2), metal, .002)] + [PM.ico(.012, (.028, -d - .012, .98), metal, 2)]
    return PM.place(o, loc, ang)


def build():
    AU.DET[0] = 0; s = reset(); T = gen_textures(); HOT.clear(); rn = random.Random(1888)
    oak = mat('darkoak', (.11, .06, .032), rough=.4, tex=T['wood'], scale=1.1, amt=.5, coat=.35); oakv = mat('darkoakv', (.11, .06, .032), rough=.42, tex=T['woodv'], scale=1.1, amt=.5, coat=.35); mahv = mat('mahoganyv', (.14, .045, .026), rough=.3, tex=T['woodv'], scale=1.1, amt=.42, coat=.6); carve = mat('mahcarved', (.115, .036, .02), rough=.36, tex=T['woodv'], scale=2.5, amt=.3, coat=.5); brass = mat('brass', (.5, .35, .15), rough=.42, metal=.8, tex=T['scratch'], scale=4, amt=.3); iron = mat('iron', (.05, .048, .047), rough=.5, metal=.45); steel = mat('steel', (.5, .5, .5), metal=.85, rough=.32); enam = mat('whiteenamel', (.6, .58, .5), rough=.25, coat=.6, tex=T['plaster'], scale=3, amt=.15); black = mat('blackbase', (.015, .012, .012), rough=.2, coat=.7)
    bone = mat('peabone', (.66, .6, .46), rough=.6); silver = mat('silverplate', (.6, .58, .54), rough=.25, metal=.7); waxf = mat('waxflesh', (.62, .4, .27), rough=.34, coat=.35); sore = mat('waxsore', (.42, .03, .03), rough=.25, coat=.7); lin = mat('linen', (.58, .54, .45), rough=.95, sheen=.2, tex=T['nap'], scale=5, amt=.2); velvet = mat('casevelvet', (.13, .014, .035), rough=.95, sheen=.5, tex=T['nap'], scale=4, amt=.4); hide = mat('oxhide', (.07, .03, .02), rough=.5, tex=T['nap'], scale=3, amt=.45, coat=.3); glass_ = GL.glass_m('clearglass', (.66, .7, .68)); dust = mat('dustsheet', (.5, .47, .4), rough=1., sheen=.2, tex=T['nap'], scale=5, amt=.2); flex = mat('flexcord', (.11, .075, .04), rough=.9); porc = mat('porcelain', (.72, .7, .64), rough=.15, coat=.8)
    # the figures first, while the scene is empty: posing a body makes Blender go over everything there is
    silk = mat('palesilk', (.46, .42, .31), rough=.45, sheen=.5)
    def solo(fn):                                                               # with the rest out of the scene: every step makes Blender go over all there is
        col = bpy.context.collection; was = list(col.objects); [col.objects.unlink(o) for o in was]; r = fn(); [col.objects.link(o) for o in was]; return r
    import time; t0 = time.time(); 
    first = {'waxlady': lambda: WX.venus_case(mahv, brass, glass_, silk, velvet), 'vanitas': lambda: WX.vanitas((-1.05, FY - .3, .8), 0, black, velvet, glass_), 'votives': lambda: WX.votives((RX - .12, .12, 2.62), (RX - .12, 2.1, 2.62), .2, iron, mat('votivecord', (.3, .2, .1), rough=.9), 4, 11), 'skeleton': lambda: WX.skeleton((-2.12, 2.42, 0), -.55 + PI / 2 - PI / 2, lean, iron, mahv), 'flayed': lambda: PD.flayed((1.15, -2.5, .785), PI - .15, black, .46, 'muscle'), 'veinman': lambda: PD.flayed((1.95, -2.45, .785), PI + .25, black, .46, 'veins'), 'torso': lambda: PD.torso((-2.24, -2.12, .745), PI / 2 + .5, mat('papiermache', (.56, .36, .22), rough=.5, coat=.3), mahv, .56), 'manikin': lambda: PD.manikin((RX - .23, -.85, 1.386), -PI / 2, mahv, velvet, .19), 'casts': lambda: {k: PD.moulage(k, p, f, black, waxf, sore, lin) for k, (p, f) in enumerate((((.82, FY, 1.5), (0, -1)), ((1.14, FY, 1.86), (0, -1)), ((1.46, FY, 1.5), (0, -1)), ((1.78, FY, 1.86), (0, -1)), ((2.1, FY, 1.5), (0, -1)), ((.82, FY, 2.22), (0, -1)), ((1.46, FY, 2.22), (0, -1)), ((2.1, FY, 2.22), (0, -1)), ((RX, .3, 1.75), (-1, 0)), ((RX, .65, 1.75), (-1, 0)), ((RX, 1.0, 1.75), (-1, 0))))}}
    first = {k: (solo(v), print(k, round(time.time() - t0), flush=True))[0] for k, v in first.items()}
    wall = img_wall_mat(PD.paper(), 1 / .9, rough=.85); ceil = mat('ceilcream', (.34, .31, .24), rough=.9, tex=T['plaster'], scale=1.2, amt=.25); floor = img_floor_mat(PD.lino(), 1 / 1.2, rough=.5, coat=.15)
    shell0 = set(bpy.data.objects); room_shell_gaps(W, D, Hh, wall, oak, floor, ceil, oak, dado=1.05, rail=2.7, gaps={'front': [(-DW / 2 - .09, DW / 2 + .09, DH + .11)], 'left': [(WT - WW / 2, WT + WW / 2, WS + WH)]}); sh = [o for o in bpy.data.objects if o not in shell0]; sh += under_window(LX, WIN, wall, oak, oak, 1.05); M_ = type('M', (), {'HOT': HOT, 'hot': staticmethod(hot)})
    hot('doorleaf', *door(FY, 'x', 0, DW, DH, oakv, oak, brass, 'door_')); HOT.pop('door_', None); hot('windowframe', *open_window(M_, LX, WIN, oak, brass, mat('holland', (.34, .3, .2), rough=.95, sheen=.2, tex=T['nap'], scale=4, amt=.25), cw=.22, floor=.75))
    # ---- the wax lady, and the lamp over her
    hot('waxlady', *PM.place(first['waxlady'], (WXX, WXY, 0), 0)); sg = mat('greenshade', (.03, .1, .06), rough=.25, coat=.7); eb = glow('glow_electric_bulb', (1, .86, .6), (1, .8, .5), 5.); lz = 2.16
    hot('pendant', GL.turn([(.19, 0, 1), (.185, .012), (.12, .06), (.05, .1), (.035, .135, 1)], (WXX, WXY, lz), sg, 36, 3, 'shade'), GL.turn([(.188, .002, 1), (.118, .057), (.048, .096, 1)][::-1], (WXX, WXY, lz), enam, 36, 3, 'shadelining'), PM.rod((WXX, WXY, lz + .13), (WXX, WXY, Hh - .03), .0045, flex, 7), GL.turn([(.05, 0, 1), (.045, .02), (.0, .03, 1)], (WXX, WXY, Hh - .032), porc, 20, 2, 'rosecap')); b = PM.ico(.032, (WXX, WXY, lz + .012), eb, 3, (1, 1, 1.2)); b.visible_shadow = False; hot('pendant', b); light('L_electric0', (WXX, WXY, lz - .03), 120, (1, .78, .5), .04)
    up = [(x, WXY, Hh - .001, (0, 0, -1)) for x in (WXX + .1, .9, 1.6, 2.2)]; hot('pendant', *V.knob_line(up, porc, flex), *V.knob_line([(RX - .001, WXY, z, (-1, 0, 0)) for z in (3.2, 2.6, 2.0, 1.5)], porc, flex))
    # ---- west: the cabinet of wonders, the two figures; the torso and the great eye on their stands
    MM = {'wood': mahv, 'carve': carve, 'brass': brass, 'bone': bone, 'silver': silver, 'iron': iron, 'wax': waxf, 'black': black, 'back': mat('cabinetback', (.045, .06, .045), rough=.95, sheen=.2), 'bark': mat('rootbark', (.14, .09, .05), rough=.9, tex=T['plaster'], scale=6, amt=.6), 'lean': lean}
    for k, v in PW.cabinet(MM, (-.55, BY + .02, 0), PI).items(): hot(k, *v)
    for x, y, k_, n in ((1.15, -2.5, 'muscle', 'flayed'), (1.95, -2.45, 'veins', 'veinman')): hot(n, *PM.tripod_table((x, y, 0), .19, .78, mahv), *first[n])
    hot('torso', *PM.tripod_table((-2.24, -2.12, 0), .2, .74, mahv), *first['torso'])
    hot('vanitas', *PM.tripod_table((-1.05, FY - .3, 0), .24, .8, mahv), *first['vanitas']); hot('votives', *first['votives']); hot('skeleton', *first['skeleton'])
    # ---- south: the couch, half under a sheet; the instrument case; the basin
    cx, cy = RX - .36, .98; hot('couch', box((.66, 1.86, .1), (cx, cy, .6), hide, .03), box((.66, .5, .1), (cx, cy + .78, .76), hide, .03, rot=(.55, 0, 0)), box((.6, 1.8, .07), (cx, cy, .52), oak, .008), *[GL.turn([(.022, 0, 1), (.035, .03), (.022, .08), (.034, .26), (.024, .44), (.036, .49, 1)], (cx + a * .26, cy + b_ * .8, 0), oakv, 14, 3, 'leg') for a in (-1, 1) for b_ in (-1, 1)], *[PM.ico(.009, (cx - .333, cy - .86 + .09 * k, .6), brass, 1) for k in range(20)]); hot('couch', PC._grid('throwsheet', 36, 40, lambda u, v: (lambda x, y: Vector((x if x > cx - .345 else cx - .35 - .012 * math.sin(y * 40), y, .662 + .006 * math.sin(x * 30) * math.sin(y * 21) - max(0, cx - .345 - x))))(cx + .32 - .98 * u, cy - .9 + 1.15 * v), lin, thick=.005, out=(0, 0, 1)))
    gc = (RX - .03, -.97, 0); hot('instruments', *glass_case(gc, -PI / 2, enam, glass_, GL.glass_m('shelfglass', (.5, .62, .58))), *[PM.rod((gc[0] - .12 - .05 * (k % 4), gc[1] - .4 + .115 * (k // 4) + .02 * (k % 3), z + .012), (gc[0] - .12 - .05 * (k % 4) - .02 * (k % 2), gc[1] - .4 + .115 * (k // 4) + .1, z + .012), .0035 + .001 * (k % 3), (steel, oak, black)[k % 3] if k % 5 == 0 else steel, 7, .0015) for z in (.58, .98) for k in range(28)]); hot('greateye', *PD.great_eye((gc[0] - .22, gc[1] + .25, 1.39), -PI / 2 - .5, black, 1.) if False else PD.great_eye((1.62, 2.58, .8), PI + .5, black))
    hot('manikin', *first['manikin']); import props_lab as PL, props_anatomy as AN; lidm = mat('pewterlid', (.3, .3, .31), metal=.6, rough=.4); jr = {'brain': (gc[0] - .21, gc[1] - .3, 1.386, -PI / 2), 'spleen': (gc[0] - .21, gc[1] - .3, .192, -PI / 2), 'liver': (gc[0] - .21, gc[1], .192, -PI / 2), 'larynx': (gc[0] - .21, gc[1] + .3, .192, -PI / 2)}; og = PL.organs(jr, .09, .28, lean); [hot('casejars', *PW.jar((x, y, z), .095, .29, lidm), *og[k]) for k, (x, y, z, _) in jr.items()]
    hot('tallboy', *PF.panel_case((.78, .46, .8), (1.6, FY - .25, 0), PI if False else 0, oakv, None, 2, 1, 'doors', brass)) if False else hot('washstand', *PM.place([box((.8, .46, .74), (0, 0, .37), oakv, .01), box((.84, .5, .03), (0, 0, .785), mat('sinkmarble', (.5, .48, .42), rough=.25, tex=T['plaster'], scale=2, amt=.3, coat=.5), .006), *[box((.33, .02, .56), (q * .19, -.235, .38), oak, .01) for q in (-1, 1)], *[PM.ico(.012, (q * .04, -.255, .42), brass, 2) for q in (-1, 1)]], (1.6, FY - .27, 0), 0)); hot('washstand', GL.turn([(.06, 0, 1), (.07, .008), (.15, .08), (.17, .1, 1), (.16, .1, 1), (.14, .078), (.05, .018), (0, .016, 1)], (1.83, FY - .28, .8), porc, 34, 3, 'basin'))
    # ---- north: her desk, the lamp, the viewing box; the chair; the weighing of babies
    dx, dy = LX + .36, 1.45; hot('desk', *PF.turned_table((dx, dy, 0), PI / 2, oakv, 1.3, .62, .76, True, brass), box((.34, .46, .006), (dx + .04, dy - .02, .765), mat('blotter', (.05, .1, .07), rough=.95), .001)); hot('casebook', *PM.open_book((dx + .05, dy, .77), PI / 2, PM.grimoire_pages() if False else H.receipt_pages(), .15, .21)) ; gs = glow('glow_lamp_shade', (.05, .2, .1), (.45, 1, .5), .9); bu = glow('glow_lamp_bulb', (1, .86, .6), (1, .8, .5), 4.); lx, ly = dx - .12, dy + .44
    hot('desklamp', GL.turn([(.075, 0, 1), (.08, .01), (.03, .025), (.01, .04), (.009, .32, 1)], (lx, ly, .76), brass, 26, 2, 'foot'), PM.ico(.024, (lx + .02, ly - .05, 1.09), bu, 2)); sh_ = PC._grid('bankershade', 24, 12, lambda u, v: Vector((lx + .02 + .09 * math.sin((v - .5) * 2.6), ly - .05 + (u - .5) * .26, 1.05 + .095 * math.cos((v - .5) * 2.6))), gs, thick=.004, out=(0, 0, 1)); sh_.visible_shadow = False; hot('desklamp', sh_); light('L_lamp0', (lx + .03, ly - .05, 1.05), 30, (1, .8, .5), .04); vb = (LX + .1, 1.38, 1.6)
    hot('viewbox', box((.12, .5, .62), vb, oak, .01), plane_img(xray(), .4, .52, (vb[0] + .0625, vb[1], vb[2]), (PI / 2, 0, PI / 2), name='picture-xraylit', rough=.3)); light('L_lamp1', (vb[0] + .2, vb[1], vb[2]), 5, (.7, .9, 1), .15)
    hot('deskchair', *PD.waiting_chair((-1.55, 1.35, 0), PI / 2 - .5, oakv, mat('canework', (.4, .29, .14), rough=.8, tex=T['woodv'], scale=5, amt=.5))); hot('phrenology2', *PW.phrenology((dx - .14, dy - .5, .765), PI / 2 - .2, mat('glazehead', (.66, .63, .55), rough=.12, coat=.9), mat('glazeblue', (.04, .09, .26), rough=.2, coat=.6))); hot('waxhead2', *PW.head_wax((1.34, FY - .25, .8), PI + .3 - PI, waxf, mat('waxmuscle', (.4, .06, .04), rough=.35, coat=.5), mat('waxvein', (.06, .09, .28), rough=.3), bone, mat('glasseye', (.75, .72, .66), rough=.05, coat=1.), mat('glassiris', (.06, .16, .1), rough=.05, coat=1.), black))
    # ---- the walls: the chart, the diploma, the moulages, the zodiac man and the wounds
    fr = mat('printframe', (.035, .02, .016), rough=.3, coat=.5); hot('eyechart', plane_img(eyechart(), .5, .79, (-1.05, FY - .012, 1.95), (PI / 2, 0, 0), name='picture-eyechart', rough=.9), *[PM.rod((-1.32, FY - .018, z), (-.78, FY - .018, z), .011, black, 9) for z in (2.35, 1.55)]); hot('diploma', box((.62, .025, .48), (-1.95, FY - .013, 2.45), fr, .008), plane_img(diploma(), .54, .4, (-1.95, FY - .0275, 2.45), (PI / 2, 0, 0), name='picture-diploma', rough=.6))
    [hot('moulages', *v) for v in first['casts'].values()]
    for k, at, f in ((1, (1.15, BY, 2.2), (0, 1)), (0, (1.95, BY, 2.2), (0, 1)), (3, (RX, 1.5, 1.85), (-1, 0)), (5, (RX, 2.25, 1.85), (-1, 0)), (4, (RX, -1.95, 2.0), (-1, 0)), (6, (RX, -.55, 2.55), (-1, 0)), (2, (LX, -1.45, 1.95), (1, 0)), (7, (LX, -2.2, 2.1), (1, 0))): hot('prints', *PW.framed(k, at, f, fr, 1.45))
    hot('radiator', *PV.radiator((LX + .15, WT, 0), PI / 2, mat('radiatorpaint', (.3, .28, .2), rough=.45, metal=.3), 11, .62)); bc = (-1.75, -1.55)
    hot('sheeted1', *PD.sheet_over((-1.95, -.98 - .55, 0), .3, .5, .5, .5, dust, 1.0, 4)) if False else None
    ck = mat('corkm', (.42, .28, .15), rough=.9); C = (((.2, .04, .35), (.55, .3, .8)), ((.05, .3, .08), (.3, .75, .35)), ((.5, .25, .03), (.9, .62, .2)), ((.35, .02, .03), (.75, .1, .1))); [hot('bottles', *V.phial(('tall', 'round', 'squat')[k % 3], (x, y, z), GL.liquid_m('liq-sg%d' % (k % 4), *C[k % 4]), ck, ('Tonic', None, 'Not This')[k % 3], a)) for k, (x, y, z, a) in enumerate([(1.28 + .09 * j, FY - .42, .8, 0) for j in range(3)] + [(LX - .02, WT - .45 + .11 * j, WS + .005, PI / 2) for j in range(8)])]
    s['info'] = json.dumps({'spots': {}}); boxes_from_hot(M_, skip=('doorleaf', 'windowframe')); finish(sh, None)


if __name__ == '__main__':
    main(build, __doc__)
