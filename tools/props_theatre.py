"""The Theatre's furniture in 3D (27 Dec 2026, Marie: "a small home screening room with one wall intended to be the screen …
   film reels kept in [one wall] … a booth or a table at the back with the projector … a table of snacks … a little popcorn
   machine, an old-fashioned one"). See props3d.py.
   PEC_GLB=1 python3 tools/props_theatre.py [projector reelcase popcorn theatrechair snacktable]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P

S = 'assets/theatre/'

def reel(r, loc, m, spokes=5, rot=(0, 0, 0), film=None, film_r=None, cut=None):
    """a film reel: two thin spoked discs and a hub, with a wound film between them if film is given"""
    for dz in (-.011, .011):
        d = cyl(r, .002, (loc[0], loc[1], loc[2] + dz), m, rot=rot, verts=36)
        cut = cut or mat('cut', (.02, .02, .02), rough=.9)
        for k in range(spokes):     # the cut-outs are faked as dark discs on the face: cheap on triangles
            a = k * 2 * math.pi / spokes
            # the reel's own axis is rotated: place the cut-outs in the reel's plane
            off = (0, math.cos(a) * r * .55, math.sin(a) * r * .55) if rot[1] else (math.cos(a) * r * .55, math.sin(a) * r * .55, 0)
            cyl(r * .3, .0025, (loc[0] + off[0] + (dz if rot[1] else 0), loc[1] + off[1], loc[2] + off[2] + (0 if rot[1] else dz)), cut, rot=rot, verts=14)
    cyl(.018, .026, loc, m, rot=rot, verts=16)
    if film: cyl(film_r or r * .85, .018, loc, film, rot=rot, verts=48)

def projector():
    """a 1920s home projector, two reels up, on a tall oak table; the lens looks along -y"""
    s = reset(); w = woodm((.22, .12, .05), 'ptable'); ir = ironm((.05, .05, .055)); br = brass(); film = mat('film', (.08, .07, .06), rough=.45)
    # the table
    box((.8, .5, .03), (0, 0, .85), w, bevel=.006)
    for x, y in ((-.36, -.21), (.36, -.21), (-.36, .21), (.36, .21)): box((.05, .05, .84), (x, y, .42), w, bevel=.004)
    box((.72, .42, .04), (0, 0, .3), w, bevel=.004)                              # a shelf underneath, spare reels on it
    rng = random.Random(7)
    for i in range(4):
        cyl(.1, .022, (-.25 + i * .17, .02, .34), ironm((.1, .1, .11)), verts=40)    # film cans
    # the machine: a cast body, a lamp house behind, lens barrel in front, two reel arms above
    box((.14, .3, .2), (0, .02, .97), ir, bevel=.01)
    box((.12, .12, .14), (0, .2, 1.0), ir, bevel=.008)                           # lamp house
    cyl(.035, .14, (0, -.2, .99), ir, rot=(math.pi / 2, 0, 0), verts=24)         # lens barrel
    cyl(.028, .01, (0, -.272, .99), glass((.85, .9, 1.)), rot=(math.pi / 2, 0, 0), verts=24)
    cyl(.02, .03, (.09, .0, .9), br, rot=(0, math.pi / 2, 0), verts=16)          # crank
    box((.02, .02, .1), (.12, 0, .93), br, bevel=.003)
    box((.03, .04, .34), (0, -.03, 1.22), ir, bevel=.004)                         # front reel arm
    box((.03, .04, .34), (0, .11, 1.22), ir, bevel=.004)                          # rear reel arm
    reel(.16, (.025, -.03, 1.4), ir, rot=(0, math.pi / 2, 0), film=film, film_r=.06)
    reel(.16, (.025, .11, 1.4), ir, rot=(0, math.pi / 2, 0), film=film, film_r=.14)
    # the film path, a thin band from reel to reel through the gate
    for (y0, z0, y1, z1) in ((-.03, 1.26, -.04, 1.08), (.11, 1.26, .1, 1.08)):
        L = math.hypot(y1 - y0, z1 - z0); a = math.atan2(z1 - z0, y1 - y0)
        box((.035, L, .002), (.025, (y0 + y1) / 2, (z0 + z1) / 2), film, rot=(a - math.pi / 2, 0, 0), bevel=0)
    R.hot('projector', *[o for o in bpy.context.scene.objects if o.type == 'MESH'])
    floor_shadow(); shoot(s, S + 'projector.png', elev=8)

def reelcase():
    """a glass-fronted cabinet of film cans and reels, the family's collection, labelled by hand"""
    s = reset(); w = woodm((.16, .08, .035), 'rcase'); ir = ironm((.09, .09, .1)); rng = random.Random(11)
    cans = [ironm((g, g, g + .01)) for g in (.08, .11, .14)]; films = [mat('film%d' % k, (.1 - k * .01, .09, .08), rough=.5) for k in range(3)]
    cut = mat('cut', (.02, .02, .02), rough=.9)
    Wd, D, H = 1.3, .34, 2.0
    # the carcass: back, two sides, top and bottom, so the shelves inside can be seen through the glass
    box((Wd, .03, H), (0, D / 2 - .015, H / 2), w, bevel=.004)
    for sx in (-1, 1): box((.04, D, H), (sx * (Wd / 2 - .02), 0, H / 2), w, bevel=.004)
    box((Wd, D, .05), (0, 0, .025), w, bevel=.004); box((Wd, D, .05), (0, 0, H - .025), w, bevel=.004)
    box((Wd - .08, .01, H - .12), (0, D / 2 - .035, H / 2 + .03), mat('rback', (.05, .03, .02), rough=.9), bevel=0)   # the dark lining
    shelves = 5
    for i in range(shelves + 1):
        z = .08 + i * (H - .16) / shelves
        box((Wd - .08, D - .06, .025), (0, -.01, z), w, bevel=.003)
    # cans stacked flat and reels standing, with paper labels
    for i in range(shelves):
        z0 = .08 + i * (H - .16) / shelves + .0125
        x = -Wd / 2 + .12
        while x < Wd / 2 - .12:
            kind = rng.random()
            if kind < .45:       # a stack of cans
                n = rng.randint(2, 4); r = rng.uniform(.085, .11)
                for k in range(n):
                    cyl(r, .022, (x, -.02, z0 + .011 + k * .024), rng.choice(cans), verts=24)
                lab = R.label_png(rng.choice(['REEL 1', 'REEL 2', 'HÄXAN', 'GOLEM', 'FAUST', 'ORLAC', 'NOSFERATU', 'MABUSE', 'CALIGARI', '1922', 'DO NOT LEND']),
                                  bg=(222, 208, 176), fg=(60, 30, 20), w=200, h=80)
                P.plane(.07, .03, (x, -.02 - r - .001, z0 + .011 + (n - 1) * .024), (math.pi / 2, 0, 0), imgmat('lab%d%d' % (i, int(x * 100)), lab, rough=.9))
                x += r * 2 + .03
            else:                # reels standing on edge in a wooden rack
                r = rng.uniform(.1, .14)
                for k in range(rng.randint(2, 4)):
                    reel(r, (x + k * .03, -.03, z0 + r + .005), ir, rot=(0, math.pi / 2, 0), film=rng.choice(films), film_r=r * rng.uniform(.5, .9), cut=cut)
                x += .12 + .03 * 3
    # glass doors, two, with brass pulls
    gl = glass((.9, .95, .95))
    for sx in (-1, 1):
        box((Wd / 2 - .05, .006, H - .2), (sx * (Wd / 4), -D / 2 + .002, H / 2 + .02), gl, bevel=0)
        box((Wd / 2 - .04, .02, .04), (sx * (Wd / 4), -D / 2 + .01, H - .1), w, bevel=.003)
        box((.04, .02, H - .2), (sx * (Wd / 2 - .06), -D / 2 + .01, H / 2 + .02), w, bevel=.003)
        cyl(.012, .03, (sx * .08, -D / 2 - .01, H / 2), brass(), rot=(math.pi / 2, 0, 0), verts=12)
    box((Wd + .06, D + .04, .06), (0, 0, H + .03), w, bevel=.008)   # cornice
    R.hot('reelcase', *[o for o in bpy.context.scene.objects if o.type == 'MESH'])
    floor_shadow(); shoot(s, S + 'reelcase.png', elev=6)

def popcorn():
    """an old popcorn wagon: red-painted cart, brass-framed glass case, a kettle hanging inside, a heap of popcorn, a warming lamp"""
    s = reset(); red = mat('cart', (.5, .06, .05), rough=.4, coat=.4); br = brass(); gl = glass((.92, .95, .9)); ir = ironm()
    gold = mat('gilt', (.8, .62, .2), rough=.3, metal=1.)
    # cart body on four spoked wheels
    box((.8, .5, .45), (0, 0, .5), red, bevel=.01)
    box((.84, .54, .04), (0, 0, .74), woodm((.2, .1, .04), 'cartop'), bevel=.005)
    for x, y in ((-.3, -.28), (.3, -.28), (-.3, .28), (.3, .28)):
        cyl(.14, .03, (x, y, .14), ir, rot=(math.pi / 2, 0, 0), verts=32)
        for k in range(8): a = k * math.pi / 4; box((.012, .012, .24), (x, y, .14), gold, rot=(0, 0, 0) if False else (a, 0, 0), bevel=0)
    box((.06, .06, .9), (-.5, 0, .45), br, bevel=.004)              # the push handle
    box((.5, .04, .04), (-.5, 0, .9), br, bevel=.004)
    # the glass case
    for sx in (-1, 1):
        for sy in (-1, 1): box((.025, .025, .7), (sx * .37, sy * .22, 1.11), br, bevel=.003)
    box((.77, .47, .025), (0, 0, 1.47), br, bevel=.003)
    box((.72, .003, .66), (0, -.22, 1.11), gl, bevel=0); box((.72, .003, .66), (0, .22, 1.11), gl, bevel=0)
    box((.003, .42, .66), (-.37, 0, 1.11), gl, bevel=0); box((.003, .42, .66), (.37, 0, 1.11), gl, bevel=0)
    # roof: a shallow red hip with a gilt finial
    box((.84, .54, .05), (0, 0, 1.5), red, bevel=.006); box((.6, .36, .06), (0, 0, 1.55), red, bevel=.01)
    sph(.03, (0, 0, 1.6), gold)
    # inside: the kettle on its arm, the heap of popcorn, the warming lamp
    cyl(.1, .14, (.12, 0, 1.27), ir, verts=32); box((.02, .02, .22), (.12, 0, 1.36), ir, bevel=0)
    rng = random.Random(3); pop = mat('pop', (.95, .88, .62), rough=.9)
    for i in range(70):
        x = rng.uniform(-.33, .3); y = rng.uniform(-.19, .19); z = .78 + rng.uniform(0, .12) * (1 - abs(x) / .4)
        sph(rng.uniform(.012, .02), (x, y, z), pop, scale=(1, rng.uniform(.7, 1.2), rng.uniform(.7, 1.2)))
    P.plane(.3, .1, (0, -.221, 1.3), (math.pi / 2, 0, 0), imgmat('popsign', R.label_png('POP CORN', sub='5¢', bg=(242, 226, 150), fg=(120, 20, 20), w=300, h=100), rough=.8))
    # the warming lamp: a small bulb, glowing
    sph(.025, (-.2, 0, 1.38), mat('bulb', (1, .8, .5), rough=.3, emit=((1, .7, .4), 6.)))
    R.hot('popcorn', *[o for o in bpy.context.scene.objects if o.type == 'MESH'])
    floor_shadow(); shoot(s, S + 'popcorn.png', elev=8)

def theatrechair():
    """a low velvet armchair with a fringed skirt, for watching films in"""
    s = reset(); vel = mat('velvet', (.32, .05, .1), rough=.85, sheen=.6, tex=TX['plaster'], scale=5, amt=.15)
    dark = mat('velvetd', (.2, .03, .07), rough=.9, sheen=.4); w = woodm((.15, .07, .03), 'chairw')
    box((.7, .7, .36), (0, 0, .2), vel, bevel=.03)                 # seat box
    box((.66, .6, .1), (0, -.02, .42), vel, bevel=.04)             # cushion
    box((.7, .14, .5), (0, .28, .62), vel, bevel=.04)              # back
    for sx in (-1, 1): box((.14, .6, .3), (sx * .28, 0, .52), vel, bevel=.05)     # arms
    box((.72, .72, .02), (0, 0, .03), dark, bevel=.004)            # fringe line
    for x, y in ((-.3, -.3), (.3, -.3), (-.3, .3), (.3, .3)): cyl(.025, .06, (x, y, .03), w, verts=12)
    R.hot('chair', *[o for o in bpy.context.scene.objects if o.type == 'MESH'])
    floor_shadow(); shoot(s, S + 'theatrechair.png', elev=8)

def snacktable():
    """a small side table with a lace cloth, a dish of humbugs and two glasses of something dark"""
    s = reset(); w = woodm((.18, .09, .04), 'stable'); lace = mat('lace', (.9, .86, .78), rough=.9, tex=TX['plaster'], scale=8, amt=.2); gl = glass()
    cyl(.3, .025, (0, 0, .7), w, verts=48)
    cyl(.32, .004, (0, 0, .715), lace, verts=48)
    cyl(.03, .66, (0, 0, .35), w, verts=16)
    for k in range(3): a = k * 2 * math.pi / 3; box((.18, .05, .03), (math.cos(a) * .1, math.sin(a) * .1, .03), w, rot=(0, 0, a), bevel=.004)
    cyl(.09, .02, (-.1, .05, .73), gl, verts=40); rng = random.Random(5)
    for i in range(24): sph(.012, (-.1 + rng.uniform(-.06, .06), .05 + rng.uniform(-.06, .06), .75 + rng.uniform(0, .02)), mat('hum%d' % (i % 3), [(.1, .08, .06), (.9, .88, .8), (.5, .3, .1)][i % 3], rough=.3, coat=.5), scale=(1.6, 1, 1))
    for x in (.1, .18): cyl(.03, .1, (x, -.08, .77), gl, verts=24); cyl(.027, .06, (x, -.08, .76), mat('port', (.25, .02, .06), rough=.1, transmission=.6), verts=24)
    R.hot('snacks', *[o for o in bpy.context.scene.objects if o.type == 'MESH'])
    floor_shadow(); shoot(s, S + 'snacktable.png', elev=10)

T = dict(projector=projector, reelcase=reelcase, popcorn=popcorn, theatrechair=theatrechair, snacktable=snacktable)
if __name__ == '__main__': run(T)
