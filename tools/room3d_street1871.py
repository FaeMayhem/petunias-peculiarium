"""The street, winter 1871 (24 Dec 2026, Marie: it leads from Petunia's refuge office to Celandine's front door and kitchen).

You come up through the coal hole in the pavement over the refuge office (vault lights set in the flags around it, behind you).
Across the street, number 13: the same house Petunia lives in now, but it is Celandine's, with a light in the fanlight and the step
swept. Gas lamps, granite setts under snow, brick row houses, a few lit windows, no electric light anywhere. The street runs on to the
wharves one way and up toward the hill the other; neither end is open yet.

The real distance from Archway Street to Charter Street is about ten minutes on foot; the street is folded so the two doors face each
other (a draft; the walk between them can be built out later).

Run:  python3 tools/room3d_street1871.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py street1871
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d_outdoor import *              # noqa

def build_street1871():
    s = reset(); world(s, .5); K = Kit(); T = K.T
    K.lit = mat('glasslit1871', (1, .72, .42), emit=((1, .62, .3), 1.4)); K.curtain = mat('curtain1871', (.8, .35, .2), emit=((.85, .35, .15), 1.0))   # gas and oil light, not electric
    box((120, 9, .1), (0, 0, -.12), K.cob, 0)
    cyl(2500, .05, (0, 0, -.2), mat('farstreets', (.035, .034, .036), rough=.85, tex=T['stone'], scale=.03, amt=.35), verts=96, bevel=0)
    for sy in (-5.5, 5.5): box((120, 2.0, .22), (0, sy, -.05), K.flag, .01)
    # behind you, on this pavement: the vault lights and the open coal hole you came up through, and the warehouse over the office
    vl = [box((1.6, 1.0, .03), (0, -5.0, .07), K.iron, .005)]
    lens = mat('lensglow', (.9, .8, .55), emit=((1, .75, .4), 1.6))
    for i in range(7):
        for j in range(4): vl.append(cyl(.05, .02, (-.66 + i * .22, -5.33 + j * .22, .09), lens, verts=12))
    hot('vaultlights', *vl)
    ch = [box((.9, .9, .02), (1.6, -4.9, .07), mat('holeblack', (.0, .0, .0), rough=1), 0),
          box((.95, .06, .9), (1.6, -5.36, .5), K.iron, .005, rot=(-.35, 0, 0))]          # the hatch, propped open
    point((1.6, -4.9, -.3), 25, (1, .7, .4), .1)                                        # her lamp, still lit below
    hot('coalhole', *ch)
    hot('warehouse', *facade(K, 0, -7.2, math.pi, 14, 3, 191, door=True, lit_p=.05, stoop=False, door_i=0))
    # across the street: number 13, Celandine's, with its neighbours
    acr = []
    for k in range(-6, 7):
        if k == 0: continue
        acr += facade(K, k * 7.6, 7.2, 0, 7.6, 3 + (abs(k) % 2), 80 + k, door=True, lit_p=.25)
    hot('across', *[o for o in acr if abs(o.location.x) < 12])
    hot('house', *facade(K, 0, 7.2, 0, 7.6, 3, 13, door=True, number='13', lit_p=.55, door_i=-1))
    hot('door13', *DOOR[:-1])
    for k in range(-5, 6):
        if k % 2: gas_lamp(K, k * 11 + 3, 4.8)
        else: gas_lamp(K, k * 11 + 3, -4.8)
    # the ends: down to the wharves, up toward the hill (closed for now)
    hot('towharves', ghost(box((4, 9, 3), (40, 0, 1.5), K.iron, 0)))
    hot('tohill', ghost(box((4, 9, 3), (-40, 0, 1.5), K.iron, 0)))
    s.render.use_freestyle = False
    area((0, 0, 30), 300, 40, (.55, .6, .8))
    snowify()
    return s

if __name__ == '__main__': main('street1871', build_street1871)
