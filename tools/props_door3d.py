"""A real six-panel door for the 3D rooms (21 Dec 2026, Marie: in the 3D test room the door's grain was blurry, being painted into
the wall picture). Mahogany in the real wood scan, raised and fielded panels, a moulded architrave, brass hinges, a brass knob and
escutcheon with patina, and a glazed transom over it. Built standing on z=0, its face toward -y, and exported as a 3D model:
   PEC_GLB=1 python3 tools/props_door3d.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P

def door():
    s = reset()
    wood = mat('mahogany', (.2, .075, .04), rough=.38, coat=.45, tex=TX['woodv'], scale=1.6, amt=.45, bump=.25)
    trim = mat('archtrim', (.17, .065, .035), rough=.4, coat=.4, tex=TX['woodv'], scale=1.6, amt=.45, bump=.25)
    br = mat('doorbrass', (.78, .55, .22), metal=1, rough=.3, tex=TX['scratch'], scale=6, amt=.2)
    W, H, T = .92, 2.2, .045
    box((W, T, H), (0, 0, H / 2), wood, .004)                                                       # the leaf
    # six raised and fielded panels: two small at the top, two tall in the middle, two at the bottom
    for (z0, z1) in ((1.62, 2.06), (.86, 1.5), (.14, .74)):
        for sx in (-1, 1):
            w_, h_, cx, cz = .34, z1 - z0, sx * .2, (z0 + z1) / 2
            box((w_, .012, h_), (cx, -T / 2 - .002, cz), wood, .01)                                 # the sunk field's surround
            box((w_ - .07, .02, h_ - .07), (cx, -T / 2 - .01, cz), wood, .02)                       # the raised field, bevelled
            for (dx, dz, ww, hh) in ((0, h_ / 2, w_ + .02, .018), (0, -h_ / 2, w_ + .02, .018), (w_ / 2, 0, .018, h_), (-w_ / 2, 0, .018, h_)):
                box((ww, .014, hh), (cx + dx, -T / 2 - .006, cz + dz), trim, .004)                  # the bolection moulding
    # the architrave: fluted sides with corner blocks and a cornice, and plinth blocks at the floor
    for sx in (-1, 1):
        box((.12, .04, H + .02), (sx * (W / 2 + .06), -.01, (H + .02) / 2), trim, .006)
        for k in range(3): box((.012, .01, H - .3), (sx * (W / 2 + .06) + (k - 1) * .03, -.033, H / 2 + .1), trim, .003)
        box((.14, .05, .22), (sx * (W / 2 + .06), -.012, .11), trim, .006)                        # plinth block
        box((.14, .05, .14), (sx * (W / 2 + .06), -.012, H + .09), trim, .006)                    # corner block
        cyl(.035, .012, (sx * (W / 2 + .06), -.04, H + .09), trim, rot=(math.pi / 2, 0, 0), verts=24)   # its roundel
    box((W, .04, .14), (0, -.01, H + .09), trim, .006)
    box((W + .36, .07, .05), (0, -.02, H + .185), trim, .01)                                        # the cornice
    # a glazed transom over it, in its own frame
    box((W, .04, .04), (0, -.01, H + .23), trim, .004); box((W, .04, .04), (0, -.01, H + .55), trim, .004)
    box((W - .04, .01, .28), (0, -.005, H + .39), glass((.8, .85, .8), rough=.05), 0)
    for k in (-1, 0, 1): box((.02, .02, .3), (k * .3, -.012, H + .39), trim, .003)
    # brass: three hinges on the right, a knob with its rose and an escutcheon below it on the left
    for z in (.25, 1.1, 1.95): box((.03, .05, .1), (W / 2 - .01, -.02, z), br, .004); cyl(.008, .12, (W / 2 + .005, -.03, z), br, verts=12)
    cyl(.03, .012, (-W / 2 + .08, -T / 2 - .006, 1.0), br, rot=(math.pi / 2, 0, 0), verts=24)
    sph(.028, (-W / 2 + .08, -T / 2 - .05, 1.0), br, (1, .8, 1)); cyl(.008, .04, (-W / 2 + .08, -T / 2 - .025, 1.0), br, rot=(math.pi / 2, 0, 0), verts=12)
    box((.035, .006, .07), (-W / 2 + .08, -T / 2 - .006, .9), br, .002)
    box((.008, .008, .025), (-W / 2 + .08, -T / 2 - .01, .9), mat('keyhole', (.02, .02, .02), rough=.8), 0)
    shoot(s, 'assets/3d/door-six-panel.png')

T = {'door': door}
if __name__ == '__main__': run(T)
