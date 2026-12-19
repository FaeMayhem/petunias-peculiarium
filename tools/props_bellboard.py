"""The kitchen bell board (19 Dec 2026): a mahogany board over the baize door, nine bells on coiled springs, a painted
plaque under each naming the room that rings it. The ninth plaque is painted over. The board renders without its bells
(kitchen-bellboard.png); one bell on its spring renders alone (kitchen-bell.png) so the site can swing each one when it
rings. Both are shot at the same scale (about 485 px to the metre). Run from tools/: python3 props_bellboard.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import room3d as R
from props_study import curve
from mathutils import Vector

ROOMS = ['FRONT DOOR', 'PARLOR', 'STUDY', 'LIBRARY', 'LABORATORY', 'MADAM', 'MISS PENELOPE', 'LODGER WING', None]
XS = [-.72 + k * .18 for k in range(9)]
RM = 'assets/rooms/'

def board():
    s = reset(); s.cycles.samples = 96
    mah = woodm((.16, .05, .025), 'mahogany', rough=.35, coat=.5); br = brass()
    box((1.6, .03, .34), (0, .02, 0), mah, bevel=.006)                                   # the board
    box((1.64, .06, .035), (0, -.005, .175), mah, bevel=.01)                              # cornice
    box((1.62, .05, .02), (0, 0, -.175), mah, bevel=.008)                                 # bottom moulding
    box((1.5, .006, .012), (0, -.002, .148), br, bevel=.002)                               # brass rail the wires run behind
    for k, x in enumerate(XS):
        box((.034, .008, .05), (x, -.0, .115), br, bevel=.003)                              # spring mount plate
        cyl(.006, .012, (x, -.008, .127), br, verts=16, rot=(math.radians(90), 0, 0))     # its screw head
        cyl(.006, .012, (x, -.008, .103), br, verts=16, rot=(math.radians(90), 0, 0))
        name = ROOMS[k]
        if name:
            lp = R.label_png(name, bg=(236, 226, 200), fg=(58, 26, 18), w=360, h=90)
            P.plane(.15, .0375, (x, -.003, -.14), (math.radians(90), 0, 0), imgmat('pl%d' % k, lp, rough=.7))
        else:   # the ninth: painted over, thickly, a long time ago
            box((.15, .004, .0375), (x, -.002, -.14), paint((.03, .025, .022), 'overpaint', rough=.55, coat=.2), bevel=.003)
    fit = [Vector((-.83, 0, -.195)), Vector((.83, 0, .2))]
    shoot(s, RM + 'kitchen-bellboard.png', elev=0, anchor='center', target=((806, 191), (0, 0, 806, 191)), fit=fit, drop=(3, 6, 7, .5))

def bell():
    s = reset(); s.cycles.samples = 96
    br = brass((.8, .55, .24), rough=.22); steel = mat('spring', (.25, .24, .23), rough=.35, metal=.9)
    # the coiled spring: a flat steel coil from the mount, then a short stalk down to the bell's crown
    pts = []
    for i in range(29):
        a = i / 28 * 2.6 * math.pi; r = .016
        pts.append((r * math.sin(a), -.012 - r * (1 - math.cos(a)) * .5, -.004 - i * .0012))
    pts += [(0, -.02, -.038), (0, -.02, -.045)]
    curve(pts, .0016, steel, 'coil', res=6)
    lathe([(0, .002), (.009, .001), (.017, -.004), (.022, -.013), (.023, -.026), (.026, -.038), (.033, -.05), (.041, -.058), (.043, -.062), (.037, -.061), (.03, -.052), (.02, -.036), (.016, -.016), (0, -.01)],
          (0, -.02, -.045), br, segs=64)
    sph(.008, (0, -.02, -.101), ironm(), scale=(1, 1, 1))                                  # the clapper's ball, just showing
    fit = [Vector((-.06, 0, -.13)), Vector((.06, 0, .016))]
    shoot(s, RM + 'kitchen-bell.png', elev=0, anchor='center', target=((58, 71), (0, 0, 58, 71)), fit=fit, drop=(2, 4, 4, .4))

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')) if False else None
    which = sys.argv[1:] or ['board', 'bell']
    if 'board' in which: board()
    if 'bell' in which: bell()
