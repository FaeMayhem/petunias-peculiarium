"""The open linen cupboard (21 Dec 2026, Marie: "It's 2D and flat. Can we do the same treatment to it that we gave to the contents of
the fridge?"). Painted pine inside, three shelves: stacks of folded sheets and towels, lavender, and the odd things tucked among them
(false teeth, a porcelain doll's arm, a horseshoe, a box marked DO NOT MOVE THESE). A thin cold light shows through the back boards.
   python3 tools/props_linen.py [--quick]   ->  assets/rooms/linen-open.png (900 x 1300), then linen-open.webp"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import numpy as np, cv2
from mathutils import Vector
from props_study import curve

random.seed(7)
s = reset(); s.cycles.samples = 24 if '--quick' in sys.argv else 64
W, Dp, Ht = .86, .46, 1.3
pine = mat('pine', (.78, .74, .62), rough=.6, tex=TX['wood'] if 'wood' in TX else None, scale=2, amt=.25, bump=.05)
frame = woodm((.2, .11, .05), 'cupboard', vertical=True)
# the back is boards with gaps; light comes through the gaps from somewhere that isn't the wall
for k in range(7):
    bx = -W / 2 + W / 14 + k * W / 7
    box((W / 7 - (.008 if k in (2, 4) else 0.), .02, Ht), (bx, Dp / 2, Ht / 2), pine, bevel=.003)
cold = mat('beyond', (.75, .85, 1.), emit=((.72, .85, 1.), .9), rough=1.)
box((W, .01, Ht), (0, Dp / 2 + .03, Ht / 2), cold, bevel=0)
for x in (-W / 2, W / 2): box((.02, Dp, Ht), (x, 0, Ht / 2), pine, bevel=.003)
box((W, Dp, .02), (0, 0, 0), pine); box((W, Dp, .02), (0, 0, Ht), pine)
SH = (.02, .44, .86)
for z in SH[1:]: box((W - .02, Dp - .02, .022), (0, .0, z), pine, bevel=.003)
for (sx, sz, x, z) in ((.06, Ht + .12, -W / 2 - .03, Ht / 2), (.06, Ht + .12, W / 2 + .03, Ht / 2), (W + .12, .07, 0, Ht + .03), (W + .12, .07, 0, -.03)):
    box((sx, .05, sz), (x, -Dp / 2 - .02, z), frame, bevel=.008)
# a strip of scalloped shelf paper on each shelf edge
paperm = mat('shelfpaper', (.93, .9, .82), rough=.8)
for z in SH:
    for k in range(17):
        x = -W / 2 + .03 + k * (W - .06) / 16
        cyl(.022, .003, (x, -Dp / 2 + .012, z + .002), paperm, rot=(math.pi / 2, 0, 0), verts=16, bevel=0).scale = (1, 1, .6)

def sheet_stack(x, z, n, col, w=.3, d=.28, t=.028, stripe=None):
    """folded sheets: soft slabs, each a little off square, the folds bulging at the front"""
    zz = z + .011
    for k in range(n):
        c = tuple(min(1, max(0, v + random.uniform(-.03, .03))) for v in col)
        m = cloth(c, name='sheet', sheen=.35, tex='nap', scale=6)
        o = box((w + random.uniform(-.015, .015), d, t), (x + random.uniform(-.012, .012), -.02, zz + t / 2), m, bevel=t * .45, rot=(0, 0, random.uniform(-.04, .04)))
        o.modifiers.new('sub', 'SUBSURF').levels = 2
        if stripe and k % 2 == 0:
            box((w * .98, .004, t * .25), (x, -.02 - d / 2 - .002, zz + t * .5), mat('stripe', stripe, rough=.8), bevel=.001)
        zz += t * .93
    return zz

# bottom shelf: blankets and towels
top0 = sheet_stack(-.22, SH[0], 6, (.62, .56, .48), w=.34, t=.05)
top1 = sheet_stack(.2, SH[0], 7, (.92, .9, .86), w=.3, t=.04, stripe=(.55, .12, .12))
# middle shelf: sheets, pillowcases, and the lavender
sheet_stack(-.23, SH[1], 8, (.95, .94, .9), w=.32)
sheet_stack(.16, SH[1], 6, (.93, .9, .82), w=.28)
stem = mat('stem', (.32, .38, .22), rough=.8); lav = mat('lavender', (.45, .35, .62), rough=.85)
for b in range(2):
    bx, by = -.16 + b * .05, -.14 + b * .03
    for k in range(14):
        a = random.uniform(-.25, .25)
        p0 = Vector((bx, by, SH[2] + .02)); p1 = p0 + Vector((math.sin(a) * .2, -.05 + random.uniform(-.02, .02), .02 + random.uniform(0, .02)))
        curve([p0, p1], .0015, stem, 'stem')
        for j in range(6):
            q = p1 + (p1 - p0).normalized() * (j * .008)
            sph(.004, q, lav, scale=(1, 1, 1.3))
    cyl(.008, .012, (bx, by, SH[2] + .021), mat('ribbon', (.45, .25, .5), rough=.6), rot=(0, math.pi / 2, 0), verts=16, bevel=.001)
# top shelf: towels, and the odd things
sheet_stack(.25, SH[2], 5, (.86, .88, .9), w=.26, t=.035, stripe=(.2, .3, .55))
# the false teeth, on a folded handkerchief
TX0, TY0, TZ = -.02, -.13, SH[1]
box((.12, .1, .012), (TX0, TY0, TZ + .017), cloth((.95, .95, .93), name='hanky'), bevel=.004)
gum = mat('gum', (.85, .45, .45), rough=.3, coat=.6); tooth = mat('tooth', (.92, .9, .82), rough=.25, coat=.4)
for jaw, zj in ((0, .03), (1, .052)):
    for k in range(12):
        a = math.pi * (k + .5) / 12; r = .034
        x, y = TX0 + r * math.cos(a), TY0 - .005 - .028 * math.sin(a)
        sph(.008, (x, y, TZ + zj), gum, scale=(1, 1, .8))
        box((.008, .006, .01), (x, y - .006, TZ + zj + (.009 if jaw == 0 else -.009)), tooth, bevel=.003, rot=(0, 0, a))
# the porcelain doll's arm, lying across a towel
bisque = mat('bisque', (.95, .86, .8), rough=.35, coat=.5)
AX = -.36
arm = curve([(AX, -.16, SH[2] + .03), (AX + .07, -.18, SH[2] + .032), (AX + .15, -.17, SH[2] + .034)], .024, bisque, 'arm', radii=[1., .8, .6])
sph(.016, (AX + .165, -.168, SH[2] + .034), bisque, scale=(1.3, .8, .5))
for k in range(4): cyl(.0035, .022, (AX + .182, -.178 + k * .007, SH[2] + .034), bisque, rot=(0, math.pi / 2, .2 * k), verts=10, bevel=.001)
sph(.017, (AX - .005, -.16, SH[2] + .03), mat('kid', (.62, .48, .32), rough=.7))     # the kid-leather joint at the shoulder
# the horseshoe, propped against the back, points up for luck
iron = ironm((.08, .06, .05), rough=.6)
pts = [(-.26 + .045 * math.cos(math.radians(a)), Dp / 2 - .04, SH[2] + .07 + .05 * math.sin(math.radians(a))) for a in range(-30, 211, 20)]
curve(pts, .008, iron, 'shoe')
# the box: DO NOT MOVE THESE (moved right, clear of the lavender)
lab = np.full((200, 400, 3), (180, 214, 228), np.uint8)
cv2.putText(lab, 'DO NOT', (70, 85), cv2.FONT_HERSHEY_TRIPLEX, 1.8, (30, 30, 90), 3, cv2.LINE_AA)
cv2.putText(lab, 'MOVE THESE', (18, 165), cv2.FONT_HERSHEY_TRIPLEX, 1.6, (30, 30, 90), 3, cv2.LINE_AA)
bxm = mat('pasteboard', (.5, .36, .22), rough=.75)
box((.2, .14, .1), (.0, .06, SH[2] + .061), bxm, bevel=.004, rot=(0, 0, .08))
pl = plane(.15, .075, (.0 - .0056, .06 - .082, SH[2] + .061), (math.pi / 2, 0, .08), imgmatc('dnm', lab, rough=.8), name='dnmlabel')
# light: warm from the landing in front, the cold glow from behind
shoot(s, 'assets/rooms/linen-open.png', elev=4, anchor='center', target=((900, 1300), (30, 30, 870, 1270)), key=1.1)
