"""The doctor's waiting room, where Nancy sits (2 Jan 2027). Marie: "I love the automaton as the receptionist"; "let's give her the name Nancy".

21 ft 4 long by 9 ft 2, 11 ft 2 high, at the east end of the house (the plan's box x 13.2 to 16.0, y -1.0 to 5.5), with the side door, so a patient comes in here first.
    -x  NORTH  the window on the street, Nancy at her desk before it, looking down the room          +x  SOUTH  a door nobody should open; the stopped clock over it
    -y  WEST   the door to the surgery (x = -.75), the row of chairs                                   +y  EAST   the side door (x = 1.25), the jars, the hat stand

Light, one bake each: `electric` (two opal shades on cloth flex), `lamp` (Nancy's desk lamp), `sky`.

    python3 tools/waiting_bake.py build | albedo | light <src> <shell|things> | ref | export      (see tools/roombake.py)
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roombake import *                     # noqa
import props_doctor as PD
import props_wunder as PW
import props_private as PV
import props_medium as PM
import props_automaton as AU
import props_waxworks as WX
import props_glass as GL
import props_china as CH
import props_cosy as PC
import props_furniture as PF
import props_vault as V
from PIL import Image, ImageDraw
PI = math.pi
W, D, Hh = 6.5, 2.8, 3.4; LX, RX, BY, FY = -3.25, 3.25, -1.4, 1.4
SOURCES = ('electric', 'lamp', 'sky'); WIN = (0., 1.15, 1.0, 1.8); WT, WW, WS, WH = WIN
DW, DH = .92, 2.2; DX, EX = -.75, 1.25; NX = -2.5                            # the surgery's door, the side door, Nancy's seat
STANDS = {'door': ((1.25, .75, 1.55), (-2.6, -.25, 1.15), 74), 'nancy': ((-1.05, .1, 1.5), (-2.6, 0, 1.12), 58), 'chairs': ((.3, .9, 1.5), (1.6, -1.4, .9), 78), 'jars': ((-.3, -.75, 1.5), (-.1, 1.4, 1.35), 74), 'end': ((.4, -.1, 1.55), (3.25, .0, 1.35), 70), 'surgerydoor': ((-.5, .7, 1.55), (-.8, -1.4, 1.2), 72)}
TAPS = {'door': [EX - DW / 2 - .1, EX + DW / 2 + .1, FY - .15, FY + .1, 0, 2.3], 'surgerydoor': [DX - DW / 2 - .1, DX + DW / 2 + .1, BY - .1, BY + .15, 0, 2.3], 'wrongdoor': [RX - .15, RX + .1, -.55, .55, 0, 2.3], 'window': [LX - .1, LX + .12, WT - WW / 2, WT + WW / 2, WS + .5, WS + WH]}
SOLID = {'round': [[2.85, 1.05, .25], [-2.9, 1.08, .24]], 'box': [[-3.25, -1.72, -.82, .82], [.02, 2.9, -1.4, -.8], [-.35, .55, 1.0, 1.4]]}
FINER = (('picture', 2.2), ('label', 2.6), ('waxface', 4.2), ('glasseyes', 7.), ('waxhands', 1.4), ('waxlids', 4.), ('mohair', .9), ('autoskirt', .15), ('autoplum', .6), ('autogold', .7), ('autolash', 1.5), ('hidden', .2)); EYES = [(1.25, .7, 1.5), (-1.0, .1, 1.5), (0, 0, 1.5), (.3, .8, 1.5), (-.4, -.6, 1.5), (2.2, 0, 1.5), (1.4, -.1, 1.2), (-1.3, .9, 1.5), (-1.3, -.9, 1.5)]
setup('waiting', (W, D, Hh), SOURCES, STANDS, TAPS, SOLID, finer=FINER, first='door', win=WIN, extra={'name': 'The doctor’s waiting room', 'thrift': True, 'finer_loose': True, 'loose_px': 3072, 'loose_margin': .0018, 'heading': 0, 'eyes': EYES})


def sign(name, w, h, rows, paper=(226, 216, 188), ink=(40, 28, 32), edge=(120, 90, 50), age=4):
    """a card or an enamelled plate: rows = [(words, height, size, 'r' or 'i', ink or None)]"""
    im = Image.new('RGB', (w, h), paper); d = ImageDraw.Draw(im); d.rectangle((w * .02, w * .02, w * .98, h - w * .02), outline=edge, width=max(3, w // 130))
    for t, y, s, k, c in rows: d.text((w / 2, y), t, font=GL.FELL(k, s), fill=c or ink, anchor='mm')
    return PM.put(PM.old(im, age), name)

def advert(k):
    """quack remedies that never were, in the printers' colours of the 1890s"""
    R_ = ((('PICKMAN’S', 90, 84, 'r', None), ('NERVE TONIC', 180, 74, 'r', (150, 34, 30)), ('for Nerves that have', 262, 50, 'i', None), ('Gone Out Without You', 318, 50, 'i', None), ('ONE SPOON & SIT DOWN', 660, 38, 'r', (150, 34, 30))), (('DR. WILLARD’S', 90, 76, 'r', None), ('EMBROCATION', 178, 70, 'r', (26, 70, 74)), ('Warms the Living.', 262, 50, 'i', None), ('Startles the Rest.', 318, 50, 'i', None), ('NOT TO BE TAKEN TWICE', 660, 36, 'r', (26, 70, 74))), (('MRS. GALE’S', 90, 76, 'r', None), ('SOOTHING SYRUP', 178, 62, 'r', (112, 66, 20)), ('Baby will not Cry.', 262, 50, 'i', None), ('Nobody will.', 318, 50, 'i', None), ('KEEP THE CORK IN', 660, 46, 'r', (112, 66, 20))))[k]
    im = Image.new('RGB', (620, 740), ((222, 206, 166), (206, 210, 184), (226, 198, 168))[k]); d = ImageDraw.Draw(im); d.rectangle((14, 14, 605, 725), outline=R_[1][4], width=7); d.rectangle((26, 26, 593, 713), outline=R_[1][4], width=2); c = R_[1][4]; cx, cy = 310, 490
    d.rounded_rectangle((cx - 62, cy - 62, cx + 62, cy + 122), 18, fill=c); d.rectangle((cx - 22, cy - 112, cx + 22, cy - 58), fill=c); d.rectangle((cx - 28, cy - 130, cx + 28, cy - 110), fill=(60, 40, 26)); d.rectangle((cx - 48, cy - 20, cx + 48, cy + 76), fill=(232, 222, 192)); d.ellipse((cx - 24, cy - 8, cx + 24, cy + 40), outline=c, width=5)
    for a in range(0, 360, 15): d.line([(cx + 150 * math.cos(math.radians(a)), cy + 120 * math.sin(math.radians(a))), (cx + 196 * math.cos(math.radians(a)), cy + 150 * math.sin(math.radians(a)))], fill=c, width=4) if abs(math.sin(math.radians(a))) < .8 else None
    [d.text((310, y), t, font=GL.FELL(f, s), fill=i or (40, 28, 32), anchor='mm') for t, y, s, f, i in R_]; return PM.put(PM.old(im, 20 + k), 'picture-advert%d' % k)

def opal(x, y, drop, opm, bulb, brass, flex, porc):
    """a schoolroom shade of white opal glass on a cloth flex"""
    z = Hh - drop; s_ = GL.turn([(.03, .1, 1), (.06, .085), (.12, .05), (.15, 0), (.13, -.05), (.07, -.085), (0, -.095, 1)], (x, y, z), opm, 34, 3, 'opal'); s_.visible_shadow = False; return [s_, GL.turn([(.034, .1, 1), (.036, .13), (.012, .15, 1)], (x, y, z), brass, 22, 2, 'gallery'), PM.rod((x, y, z + .14), (x, y, Hh - .02), .0045, flex, 7), GL.turn([(.05, 0, 1), (.045, .02), (0, .03, 1)], (x, y, Hh - .032), porc, 20, 2, 'rosecap')]

def dead_plant(at, pot, soil, leaf, rn):
    """an aspidistra that gave up in 1931"""
    x, y, z = at; o = [GL.turn([(.1, 0, 1), (.11, .01), (.14, .12), (.15, .2), (.165, .215), (.165, .235, 1), (.15, .235, 1), (.14, .2)], at, pot, 34, 3, 'pot'), GL.turn([(.142, .205, 1), (0, .212, 1)], at, soil, 26, 1, 'soil')]
    for k in range(13):
        a = k * 2.4 + rn.uniform(-.3, .3); L = rn.uniform(.38, .62); c, s = math.cos(a), math.sin(a); up = rn.uniform(.22, .42); w = rn.uniform(.035, .055); tw = rn.uniform(-.5, .5)
        def f(u, v, c=c, s=s, L=L, up=up, w=w, tw=tw): r = .03 + L * (v ** 1.3) * .8; h = up * math.sin(min(1, v * 1.25) * PI * .62) - .5 * L * max(0, v - .5) ** 1.2 * 1.6; q = (u - .5) * 2 * w * math.sin(PI * min(1, .06 + v) ** .8) ** .8; b = tw * v; return Vector((x + c * r - s * q * math.cos(b), y + s * r + c * q * math.cos(b), z + .21 + h + .35 * abs(q) + q * math.sin(b)))
        o.append(PC._grid('deadleaf', 4, 12, f, leaf, thick=.0015, out=(0, 0, 1)))
    return o

def hatstand(at, wood, brass):
    x, y, z = at; o = [GL.turn([(.03, .3, 1), (.034, .34), (.022, .4), (.03, .9), (.02, 1.0), (.026, 1.4), (.018, 1.5), (.024, 1.72), (.03, 1.76), (.0, 1.82, 1)], at, wood, 20, 3, 'post')]
    for k in range(4): a = k * PI / 2 + .4; c, s = math.cos(a), math.sin(a); o += [CH.tube(CH.smooth([(x, y, .36), (x + .1 * c, y + .1 * s, .3), (x + .19 * c, y + .19 * s, .08), (x + .24 * c, y + .24 * s, .015)], 6), [.017, .015, .014], wood, 9, 'foot'), CH.tube(CH.smooth([(x, y, 1.56), (x + .08 * c, y + .08 * s, 1.55), (x + .17 * c, y + .17 * s, 1.63), (x + .15 * c, y + .15 * s, 1.72)], 6), [.012, .011, .01], wood, 8, 'hook'), PM.ico(.016, (x + .15 * c, y + .15 * s, 1.73), wood, 2)]
    o.append(PM.torus(.17, .008, (x, y, .56), brass, seg=30, minor=7)); return o

def bowler(at, felt, band, tilt=(0, 0, 0)):
    o = [GL.turn([(0, .125, 1), (.05, .12), (.085, .095), (.096, .05), (.094, .012), (.1, .004), (.13, .006), (.15, .018), (.152, .022, 1), (.13, .011), (.095, .0, 1)], (0, 0, 0), felt, 34, 3, 'crown'), PM.torus(.0965, .006, (0, 0, .022), band, seg=34, minor=6)]; M = Matrix.Translation(at) @ Euler(tilt).to_matrix().to_4x4(); bpy.context.view_layer.update()
    for q in o: q.matrix_world = M @ q.matrix_world
    return o

def umbrella(a, b, cloth, wood, brass):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); L = (b - a).length; f = GL.turn([(.004, 0, 1), (.008, .02), (.022, .2), (.03, .5), (.022, .62), (.012, .66, 1)], (0, 0, 0), cloth, 14, 2, 'furled'); PM.aim_z(f, tuple(a), tuple(a + d)); top = a + d * L; return [f, PM.rod(tuple(a + d * .6), tuple(top), .0065, wood, 9), CH.tube(CH.smooth([tuple(top), tuple(top + d * .05 + Vector((.01, 0, 0))), tuple(top + d * .07 + Vector((.05, 0, 0))), tuple(top + d * .03 + Vector((.075, 0, 0)))], 5), [.009, .009, .008], wood, 9, 'crook'), PM.rod(tuple(a - d * .03), tuple(a + d * .02), .004, brass, 8)]


def build():
    AU.DET[0] = 0; s = reset(); T = gen_textures(); HOT.clear(); rn = random.Random(1911)
    oak = mat('darkoak', (.11, .06, .032), rough=.4, tex=T['wood'], scale=1.1, amt=.5, coat=.35); oakv = mat('darkoakv', (.11, .06, .032), rough=.42, tex=T['woodv'], scale=1.1, amt=.5, coat=.35); mahv = mat('mahoganyv', (.14, .045, .026), rough=.3, tex=T['woodv'], scale=1.1, amt=.42, coat=.6); mah = mat('mahogany', (.14, .045, .026), rough=.3, tex=T['wood'], scale=1.1, amt=.42, coat=.6); carve = mat('mahcarved', (.115, .036, .02), rough=.36, tex=T['woodv'], scale=2.5, amt=.3, coat=.5); brass = mat('brass', (.5, .35, .15), rough=.42, metal=.8, tex=T['scratch'], scale=4, amt=.3); iron = mat('iron', (.05, .048, .047), rough=.5, metal=.45); black = mat('blackbase', (.015, .012, .012), rough=.2, coat=.7); porc = mat('porcelain', (.72, .7, .64), rough=.15, coat=.8); flex = mat('flexcord', (.11, .075, .04), rough=.9); cane = mat('canework', (.4, .29, .14), rough=.8, tex=T['woodv'], scale=5, amt=.5); dust = mat('dustsheet', (.5, .47, .4), rough=1., sheen=.2, tex=T['nap'], scale=5, amt=.2); lidm = mat('pewterlid', (.3, .3, .31), metal=.6, rough=.4); glass_ = GL.glass_m('clearglass', (.66, .7, .68)); waxf = mat('waxflesh', (.62, .4, .27), rough=.34, coat=.35); sore = mat('waxsore', (.42, .03, .03), rough=.25, coat=.7); lin = mat('linen', (.58, .54, .45), rough=.95, sheen=.2, tex=T['nap'], scale=5, amt=.2); boot = mat('bootblack', (.025, .02, .018), rough=.35, coat=.3); velvet = mat('casevelvet', (.13, .014, .035), rough=.95, sheen=.5, tex=T['nap'], scale=4, amt=.4); bone = mat('peabone', (.66, .6, .46), rough=.6)
    def solo(fn):
        col = bpy.context.collection; was = list(col.objects); [col.objects.unlink(o) for o in was]; r = fn(); [col.objects.link(o) for o in was]; return r
    SEAT = .5; AU.DET[0] = .5; nan = solo(lambda: AU.receptionist((NX, 0, SEAT), PI / 2, blink=True, pale=.84)); AU.DET[0] = 0; print('nancy', sum(len(p.vertices) - 2 for q in nan for p in q.data.polygons), flush=True)
    wall = img_wall_mat(PD.paper(), 1 / .9, rough=.85); ceil = mat('ceilcream', (.34, .31, .24), rough=.9, tex=T['plaster'], scale=1.2, amt=.25); floor = img_floor_mat(PD.lino(), 1 / 1.2, rough=.5, coat=.15)
    shell0 = set(bpy.data.objects); room_shell_gaps(W, D, Hh, wall, oak, floor, ceil, oak, dado=1.05, rail=2.7, gaps={'front': [(EX - DW / 2 - .09, EX + DW / 2 + .09, DH + .11)], 'back': [(DX - DW / 2 - .09, DX + DW / 2 + .09, DH + .11)], 'right': [(-.46 - .09, .46 + .09, DH + .11)], 'left': [(WT - WW / 2, WT + WW / 2, WS + WH)]}); sh = [o for o in bpy.data.objects if o not in shell0]; sh += under_window(LX, WIN, wall, oak, oak, 1.05); M_ = type('M', (), {'HOT': HOT, 'hot': staticmethod(hot)})
    hot('doorleaf', *door(FY, 'x', EX, DW, DH, oakv, oak, brass, 'door_')); hot('surgeryleaf', *door(BY, 'x', DX, DW, DH, oakv, oak, brass, 'door2_')); hot('wrongleaf', *door(RX, 'y', 0, DW, DH, oakv, oak, brass, 'door3_')); [HOT.pop(k, None) for k in ('door_', 'door2_', 'door3_')]
    hot('windowframe', *open_window(M_, LX, WIN, oak, brass, mat('holland', (.34, .3, .2), rough=.95, sheen=.2, tex=T['nap'], scale=4, amt=.25), cw=.16, floor=1.05))
    # ---- Nancy and her desk
    dx, dt = -2.02, .755; lid_ = AU.LIDS['open'] + AU.LIDS['shut']; her = [q for q in nan if q not in lid_]; hot('nancy', *her); loose('nancy', her); loose('lids-open', AU.LIDS['open'], alt='lids', first=True); loose('lids-shut', AU.LIDS['shut'], alt='lids'); hot('desk', box((.62, 1.52, .045), (dx, 0, dt - .0225), mah, .01), box((.56, 1.44, .09), (dx, 0, dt - .09), mahv, .006), box((.03, 1.4, .58), (dx + .24, 0, .36), mahv, .006), *[box((.018, .6, .42), (dx + .262, q * .34, .37), carve, .006) for q in (-1, 1)], *[box((.5, .3, .6), (dx, q * .55, .33), mahv, .008) for q in (-1, 1)], *[GL.turn([(.03, 0, 1), (.04, .03), (.03, .06, 1)], (dx + a * .22, q * .62, 0), carve, 14, 2, 'bun') for a in (-1, 1) for q in (-1, 1)]); ch = PD.waiting_chair((NX - .02, 0, 0), -PI / 2, oakv, cane); hot('nancychair', *ch)
    hot('card', plane_img(sign('card-nancy', 900, 520, [('The doctor will', 180, 118, 'i', None), ('see you shortly.', 320, 118, 'i', None)]), .22, .127, (dx + .235, .0, dt + .052), (1.1, 0, PI / 2), name='label-nancycard', rough=.9))
    bx, by = dx + .12, -.46; hot('bell', GL.turn([(.05, 0, 1), (.054, .006), (.05, .012, 1), (.012, .014), (.01, .03, 1)], (bx, by, dt), black, 30, 2, 'bellbase'), GL.turn([(.046, .0, 1), (.045, .01), (.034, .03), (.012, .041), (0, .042, 1)], (bx, by, dt + .027), brass, 36, 4, 'bell'), PM.ico(.009, (bx, by, dt + .075), brass, 2))
    hot('inkwell', GL.turn([(.04, 0, 1), (.044, .006), (.04, .035), (.02, .045), (.018, .05, 1), (0, .048, 1)], (dx - .05, .36, dt), glass_, 26, 3, 'ink'), GL.turn([(.037, .006, 1), (.035, .03), (0, .03, 1)], (dx - .05, .36, dt), mat('ink', (.01, .01, .03), rough=.1), 20, 1, 'inkl')); hot('ledger', *PM.open_book((dx - .1, -.02, dt), -PI / 2, __import__('props_hearth').receipt_pages(), .15, .2))
    gs = glow('glow_lamp_shade', (.05, .2, .1), (.02, .2, .07), .6); bu = glow('glow_lamp_bulb', (1, .86, .6), (1, .8, .5), 4.); lx, ly = dx - .02, .56; hot('desklamp', GL.turn([(.075, 0, 1), (.08, .01), (.03, .025), (.01, .04), (.009, .34, 1)], (lx, ly, dt), brass, 26, 2, 'foot'), PM.ico(.024, (lx, ly - .05, dt + .35), bu, 2)); sh_ = PC._grid('bankershade', 24, 12, lambda u, v: Vector((lx - .09 * math.sin((v - .5) * 2.6), ly - .05 + (u - .5) * .26, dt + .3 + .095 * math.cos((v - .5) * 2.6))), gs, thick=.004, out=(0, 0, 1)); sh_.visible_shadow = False; hot('desklamp', sh_); light('L_lamp0', (lx, ly - .05, dt + .29), 26, (1, .8, .5), .04)
    # ---- the light: two opal shades
    op = glow('glow_electric_opal', (.8, .76, .66), (1, .86, .62), 2.2)
    for k, x in enumerate((-1.35, 1.35)): hot('pendant', *opal(x, 0, .95, op, None, brass, flex, porc)); light('L_electric%d' % k, (x, 0, Hh - .97), 62, (1, .8, .54), .12)
    hot('pendant', *V.knob_line([(x, 0, Hh - .001, (0, 0, -1)) for x in (-1.25, -.4, .5, 1.25)], porc, flex), *V.knob_line([(x, 0, Hh - .001, (0, 0, -1)) for x in (1.45, 2.2, 3.1)] + [(RX - .001, .66, z, (-1, 0, 0)) for z in (3.1, 2.4, 1.6)], porc, flex))
    # ---- west: five chairs; one has been waiting a long time
    for k in range(5):
        x = .32 + .58 * k
        if k == 3: o_ = PD.sheet_over((x, BY + .36, 0), PI, .46, .5, .86, dust, 1.34, 9); hot('patient', *o_, *bowler((x, BY + .3, 1.335), boot, black, (.1, .06, 0)), *[GL.turn([(0, 0, 1), (.045, .0, 1), (.05, .02), (.042, .07), (.048, .17, 1), (.04, .17, 1)], (x + q * .1, BY + .78, 0), boot, 18, 2, 'bootleg') for q in (-1, 1)], *[PM.ico(.05, (x + q * .1, BY + .85, .035), boot, 3, (.95, 1.7, .72)) for q in (-1, 1)])
        else: hot('chairs', *PD.waiting_chair((x, BY + .36, 0), PI + rn.uniform(-.12, .12), oakv, cane))
    for k, x in enumerate((.42, 1.36, 2.3)): fr = mat('printframe', (.035, .02, .016), rough=.3, coat=.5); hot('adverts', box((.66, .026, .78), (x, BY + .013, 1.95), fr, .008), plane_img(advert(k), .59, .705, (x, BY + .0275, 1.95), (PI / 2, 0, PI), name='picture-advert%d' % k, rough=.55))
    hot('serving', box((.34, .022, .42), (-1.62, BY + .011, 1.72), black, .006), plane_img(sign('label-serving', 620, 770, [('NOW', 110, 100, 'r', (230, 220, 190)), ('SERVING', 220, 100, 'r', (230, 220, 190)), ('4', 480, 400, 'r', (226, 190, 80))], (24, 22, 24), (230, 220, 190), (190, 150, 70), 2), .31, .385, (-1.62, BY + .0235, 1.72), (PI / 2, 0, PI), name='label-serving', rough=.4)); hot('tickets', box((.12, .1, .16), (-1.62, BY + .05, 1.35), mat('ticketred', (.3, .025, .02), rough=.3, coat=.5), .012), GL.turn([(.045, 0, 1), (.045, .04, 1), (0, .04, 1)], (-1.62, BY + .1, 1.35), brass, 24, 1, 'dial'), plane_img(sign('label-ticket', 200, 260, [('9', 90, 130, 'r', None), ('0', 190, 110, 'r', None)], edge=(160, 60, 50)), .034, .045, (-1.62, BY + .103, 1.262), (PI / 2, 0, PI), name='label-ticket', rough=.9))
    # ---- east: jars and heads on an étagère, a low table of old magazines; the hat stand by the side door
    ex = .1; hot('etagere', *[box((.86, .3, .022), (ex, FY - .17, z), mah, .006) for z in (.32, .72, 1.12, 1.5)], *[GL.turn([(.02, 0, 1), (.03, .03), (.016, .07), (.022, .2), (.014, .3, 1)] if j == 0 else [(.014, 0, 1), (.022, .05), (.013, .11), (.023, .2), (.013, .29), (.022, .36), (.014, .378, 1)], (ex + a * .4, FY - .17 + b_ * .12, z), carve, 12, 3, 'baluster') for a in (-1, 1) for b_ in (-1, 1) for j, z in enumerate((.02, .342, .742, 1.142))], box((.9, .33, .05), (ex, FY - .17, .02), mah, .01))
    import props_lab as PL; Y_ = FY - .17; jr = {'lungs': (ex - .27, Y_, 1.131, 0), 'heart': (ex, Y_, 1.131, 0), 'tongue': (ex + .27, Y_, 1.131, 0), 'kidneys': (ex - .27, Y_, .731, 0), 'eyes': (ex, Y_, .731, 0), 'guts': (ex + .27, Y_, .731, 0)}; og = solo(lambda: PL.organs(jr, .085, .26, lean)); [hot('jars', *PW.jar((x, y, z), .09, .27, lidm), *og[k]) for k, (x, y, z, _) in jr.items()]
    hot('phrenology', *PW.phrenology((ex + .25, Y_, 1.511), 0, mat('glazehead', (.66, .63, .55), rough=.12, coat=.9), mat('glazeblue', (.04, .09, .26), rough=.2, coat=.6))); hot('waxheads', *PW.head_wax((ex - .25, Y_, 1.511), .2, waxf, mat('waxmuscle', (.4, .06, .04), rough=.35, coat=.5), mat('waxvein', (.06, .09, .28), rough=.3), bone, mat('glasseye', (.75, .72, .66), rough=.05, coat=1.), mat('glassiris', (.06, .16, .1), rough=.05, coat=1.), black)); hot('magazines', *[box((.21, .275, .007), (ex - .2 + .004 * (k % 3), Y_ - .005, .336 + .0075 * k), mat('mag%d' % (k % 4), ((.3, .06, .05), (.09, .16, .17), (.42, .33, .16), (.2, .17, .1))[k % 4], rough=.6), .001, rot=(0, 0, .12 * math.sin(k * 2.3))) for k in range(9)], *[box((.21, .275, .007), (ex + .17, Y_, .336 + .0075 * k), mat('mag%d' % ((k + 2) % 4), (.3, .2, .1), rough=.6), .001, rot=(0, 0, .1 * math.cos(k * 1.7))) for k in range(6)])
    for k, (x, z) in enumerate(((-.62, 1.5), (-.62, 1.95), (-1.0, 1.72), (-1.38, 1.5), (-1.38, 1.95), (-.05, 2.3), (.42, 2.3), (2.1, 1.55), (2.1, 2.0), (2.5, 1.78))): hot('moulages', *solo(lambda k=k, x=x, z=z: PD.moulage(k + 11, (x, FY, z), (0, -1), black, waxf, sore, lin)))
    hot('hatstand', *hatstand((2.85, 1.05, 0), oakv, brass)); hot('hats', *bowler((2.99, 1.11, 1.68), boot, black, (.3, .25, 0)), *umbrella((2.79, 1.0, .03), (2.87, 1.13, .84), mat('umbrellasilk', (.02, .022, .03), rough=.7, sheen=.3), oakv, brass))
    hot('plant', *PM.tripod_table((-2.9, 1.08, 0), .17, .62, mahv), *dead_plant((-2.9, 1.08, .62), mat('majolica', (.03, .16, .12), rough=.2, coat=.8), mat('pottingsoil', (.03, .02, .014), rough=1.), mat('deadleaf', (.2, .12, .045), rough=.85), rn))
    hot('radiator', *PV.radiator((LX + .15, -.98, 0), PI / 2, mat('radiatorpaint', (.3, .28, .2), rough=.45, metal=.3), 8, .62)); hot('spittoon', GL.turn([(.1, 0, 1), (.11, .01), (.13, .07), (.1, .13), (.06, .15), (.09, .175), (.14, .19, 1), (.135, .195, 1), (.055, .155), (.09, .12), (.1, .05), (0, .03, 1)], (3.02, -1.08, 0), brass, 34, 3, 'spittoon'))
    # ---- south: the door nobody should open, and the clock over it
    hot('surgeryplate', plane_img(sign('label-surgery', 620, 200, [('SURGERY', 100, 84, 'r', None)], age=9), .3, .097, (DX, BY + .112, 1.66), (PI / 2, 0, PI), name='label-surgery', rough=.7))
    hot('wrongplate', plane_img(sign('label-notthis', 620, 200, [('NOT THIS ONE', 100, 66, 'r', None)], age=7), .3, .097, (RX - .112, 0, 1.66), (PI / 2, 0, -PI / 2), name='label-notthis', rough=.7)); hot('clock', *PM.place([PM.cyl(.17, .05, (0, .025, 0), oak, rot=(PI / 2, 0, 0), verts=40) if hasattr(PM, 'cyl') else GL.turn([(.17, 0, 1), (.175, .01), (.165, .05, 1), (0, .05, 1)], (0, 0, 0), oak, 40, 2, 'case')], (RX - .05, 0, 2.52), -PI / 2)) if False else None
    dial = Image.new('RGB', (600, 600), (224, 214, 186)); dd = ImageDraw.Draw(dial); [dd.text((300 + 232 * math.sin(k * PI / 6), 300 - 232 * math.cos(k * PI / 6)), ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')[k], font=GL.FELL('r', 62), fill=(30, 24, 22), anchor='mm') for k in range(12)]; [dd.line([(300 + 282 * math.sin(k * PI / 30), 300 - 282 * math.cos(k * PI / 30)), (300 + 294 * math.sin(k * PI / 30), 300 - 294 * math.cos(k * PI / 30))], fill=(30, 24, 22), width=3) for k in range(60)]; [dd.line([(300 - .14 * l * math.sin(a), 300 + .14 * l * math.cos(a)), (300 + l * math.sin(a), 300 - l * math.cos(a))], fill=(20, 16, 16), width=w_) for a, l, w_ in ((math.radians(127), 150, 15), (math.radians(84), 220, 9))]; dd.ellipse((284, 284, 316, 316), fill=(20, 16, 16)); m = imgmat('label-dial', PM.put(PM.old(dial, 5), 'waitdial'), .5, 0.)
    face = PC._grid('dial', 40, 2, lambda u, v: Vector((RX - .052, -.15 * v * math.cos(u * 2 * PI) * -1 * -1, 2.58 + .15 * v * math.sin(u * 2 * PI))), m, uv=lambda u, v: (.5 + .5 * v * math.cos(u * 2 * PI), .5 + .5 * v * math.sin(u * 2 * PI)), out=(-1, 0, 0)); hot('clock', face, PM.torus(.162, .017, (RX - .03, 0, 2.58), oakv, rot=(0, PI / 2, 0), seg=44, minor=9), PM.torus(.149, .005, (RX - .05, 0, 2.58), brass, rot=(0, PI / 2, 0), seg=40, minor=6))
    s['info'] = json.dumps({'spots': {}}); boxes_from_hot(M_, skip=('doorleaf', 'surgeryleaf', 'wrongleaf', 'windowframe')); finish(sh, None)


if __name__ == '__main__':
    main(build, __doc__)
