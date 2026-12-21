"""The house's creatures in 3D (17 Dec 2026): Vesalius the cat (lying in the kitchen, watching from the study sill, asleep,
and his tail, which the site swishes separately), the crows and the raven, the spider, the moth and the pinned frog.
Sculpted as signed-distance shapes (sdf3d.py). See props3d.py.   python3 tools/props_creatures.py [name ...] [--quick]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import sdf3d as D
from props_study import curve

RM = 'assets/rooms/'; SC = 'assets/scene/'; S = 'assets/society/'

def fur(col=(.008, .008, .01)):
    m = mat('fur', col, rough=.6, sheen=.18, tex=TX['nap'], scale=30, amt=.3, bump=.25)
    m.node_tree.nodes['Principled BSDF'].inputs['Sheen Roughness'].default_value = .5
    m.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value = (.6, .6, .75, 1)
    return m
def feathers():
    m = mat('feathers', (.012, .012, .016), rough=.3, coat=.5, sheen=.6, tex=TX['nap'], scale=18, amt=.35, bump=.3)
    m.node_tree.nodes['Principled BSDF'].inputs['Coat Tint'].default_value = (.7, .75, 1, 1); return m
def eye_m(col=(.85, .7, .1)): return mat('eye', col, rough=.05, coat=1., emit=(col, .4))

def sculpt(fn, lo, hi, m, step=.004, name='body'):
    v, f = D.mesh(fn, lo, hi, step); o = D.to_blender(v, f, name); o.data.materials.append(m); return o

def ear(P, base, tip, r=.022):
    return D.cap(P, base, tip, r, .003)

def cat_head(P, c, look=(0, -1, 0), tilt=0.):
    """a cat's head at c: round skull, cheeks, muzzle and two ears, looking along `look`"""
    cx, cy, cz = c; lx, ly = look[0], look[1]
    d = D.ell(P, c, (.06, .055, .052))
    d = D.U(d, D.ell(P, (cx + lx * .035, cy + ly * .035, cz - .018), (.032, .03, .024)), .015)       # muzzle
    for sx in (-1, 1):
        px, py = -ly * sx, lx * sx                                                                     # sideways from the look
        d = D.U(d, D.ell(P, (cx + px * .03 + lx * .01, cy + py * .03 + ly * .01, cz - .015), (.03, .03, .025)), .015)   # cheeks
        d = D.U(d, ear(P, (cx + px * .035 - lx * .005, cy + py * .035 - ly * .005, cz + .03), (cx + px * .045 + lx * .0, cy + py * .045 + ly * .0, cz + .085)), .008)
    return d

def head_details(c, look, eyes_open=True, eye_col=(.85, .7, .1)):
    cx, cy, cz = c; lx, ly = look[0], look[1]
    pink = mat('nose', (.25, .12, .13), rough=.4)
    for sx in (-1, 1):
        px, py = -ly * sx, lx * sx
        e = (cx + px * .024 + lx * .045, cy + py * .024 + ly * .045, cz + .006)
        if eyes_open:
            sph(.011, e, eye_m(eye_col), scale=(1, 1, .85)); sph(.0045, (e[0] + lx * .009, e[1] + ly * .009, e[2]), mat('pupil', (0, 0, 0), rough=.1), scale=(.45, .45, 1.6))
        else:
            curve([(e[0] - px * .01, e[1] - py * .01, e[2]), (e[0] + lx * .006, e[1] + ly * .006, e[2] - .004), (e[0] + px * .01, e[1] + py * .01, e[2])], .0012, mat('lid', (.1, .1, .1)), 'lid')
        ie = (cx + px * .043 + lx * .002, cy + py * .043 + ly * .002, cz + .07)        # inner ear
        sph(.012, ie, mat('inner', (.12, .06, .07), rough=.6), scale=(.5, .5, 1.6))
    sph(.006, (cx + lx * .066, cy + ly * .066, cz - .006), pink, scale=(1.2, .8, .7))
    wh = mat('whisker', (.75, .75, .75), rough=.3)
    for sx in (-1, 1):
        px, py = -ly * sx, lx * sx
        for k in range(3):
            o = (cx + px * .02 + lx * .06, cy + py * .02 + ly * .06, cz - .014)
            curve([o, (o[0] + px * .07 + lx * .01, o[1] + py * .07 + ly * .01, o[2] + .01 - k * .012)], .0006, wh, 'wh')

def kitchen_cat():
    """Vesalius lying along the kitchen bench, front paws out, head up and turned to look at you"""
    s = reset()
    def body(P):
        d = D.ell(P, (0, 0, .08), (.17, .1, .078))
        d = D.U(d, D.ell(P, (-.12, .0, .075), (.09, .1, .075)), .03)                  # haunch
        d = D.U(d, D.ell(P, (.13, -.01, .09), (.075, .07, .075)), .03)                  # chest
        for y in (-.04, .03): d = D.U(d, D.cap(P, (.16, y, .03), (.27, y - .01, .018), .022, .018), .015)   # front paws
        d = D.U(d, D.cap(P, (.2, -.02, .12), (.19, -.03, .17), .04), .03)               # neck
        d = D.U(d, cat_head(P, (.19, -.035, .2), (.2, -1, 0), ), .02)
        tail = [(-.22, .02, .05), (-.3, -.02, .025), (-.3, -.1, .02), (-.22, -.13, .02), (-.12, -.12, .02)]
        for a, b in zip(tail, tail[1:]): d = D.U(d, D.cap(P, a, b, .022, .018), .01)
        return d
    sculpt(body, (-.36, -.18, -.01), (.32, .14, .32), fur())
    head_details((.19, -.035, .2), Vector((.2, -1, 0)).normalized())
    floor_shadow(); shoot(s, RM + 'kitchen-cat.png', elev=8)

def cat_sit():
    """Vesalius sitting on the study sill with his back to you, watching the street; his tail is a separate piece"""
    s = reset()
    def body(P):
        d = D.ell(P, (0, 0, .085), (.11, .09, .09))
        d = D.U(d, D.ell(P, (0, .01, .045), (.13, .1, .05)), .03)                      # haunches
        d = D.U(d, D.ell(P, (0, .02, .17), (.065, .06, .065)), .04)                    # shoulders
        d = D.U(d, cat_head(P, (0, .02, .25), (0, 1, 0)), .03)                         # looking away from us, out of the window
        return d
    sculpt(body, (-.14, -.12, -.01), (.14, .14, .38), fur())
    for sx in (-1, 1): sph(.012, (sx * .043, .02, .32), mat('inner', (.12, .06, .07), rough=.6), scale=(.5, .5, 1.6))
    floor_shadow(); shoot(s, SC + 'cat-sit.png', elev=6)

def cat_tail():
    """the tail alone, lying from his rump along the sill and curling up at the end (the site swings it from its base)"""
    s = reset()
    path = [(0, 0, .02), (.08, -.01, .015), (.16, -.015, .02), (.22, -.01, .05), (.25, 0, .1)]
    def tail(P):
        d = None
        for a, b in zip(path, path[1:]):
            c = D.cap(P, a, b, .022, .019); d = c if d is None else D.U(d, c, .015)
        return d
    sculpt(tail, (-.03, -.05, -.01), (.3, .05, .14), fur())
    shoot(s, SC + 'cat-tail.png', elev=6, anchor='bottom')

def cat_curl():
    """Vesalius asleep, curled into a loaf with his tail round his nose"""
    s = reset()
    def body(P):
        d = D.ell(P, (0, 0, .06), (.15, .11, .06))
        d = D.U(d, D.ell(P, (-.05, .02, .08), (.1, .09, .055)), .03)
        d = D.U(d, cat_head(P, (.1, -.03, .09), (.3, -1, 0)), .025)
        tail = [(-.14, .06, .03), (-.12, -.08, .025), (.0, -.11, .03), (.09, -.08, .05)]
        for a, b in zip(tail, tail[1:]): d = D.U(d, D.cap(P, a, b, .022, .018), .01)
        return d
    sculpt(body, (-.2, -.16, -.01), (.2, .16, .22), fur())
    head_details((.1, -.03, .09), Vector((.3, -1, 0)).normalized(), eyes_open=False)
    floor_shadow(); shoot(s, SC + 'cat-curl.png', elev=12)

def crow(out, facing=1, eye=(.02, .02, .02), big=False, perch=False, elev=6):
    """a crow side on: glossy black body, wedge tail, folded wings, stout beak, bead eye, thin legs"""
    def fn():
        s = reset(); f = facing
        def body(P):
            d = D.cap(P, (-f * .045, 0, .19), (f * .04, 0, .235), .08, .088)               # body, chest high
            d = D.U(d, D.ell(P, (f * .1, 0, .31), (.058, .052, .056)), .05)                # head on a thick neck
            d = D.U(d, D.cap(P, (f * .14, 0, .31), (f * .22, 0, .292), .024, .003), .01)  # stout beak
            d = D.U(d, D.cap(P, (-f * .08, 0, .17), (-f * .19, 0, .12), .032, .026), .02)    # tail
            for sy in (-1, 1): d = D.U(d, D.cap(P, (f * .04, sy * .062, .235), (-f * .14, sy * .04, .15), .035, .014), .015)   # folded wings
            return d
        sculpt(body, (-.26, -.12, .05), (.26, .12, .38), feathers(), step=.003)
        bk = mat('beak', (.03, .03, .03), rough=.3)
        sph(.009 if not big else .012, (f * .128, -.04, .322), eye_m(eye) if big else mat('bead', (.01, .01, .01), rough=.05, coat=1.))
        sph(.009 if not big else .012, (f * .128, .04, .322), mat('bead', (.01, .01, .01), rough=.05, coat=1.))
        for (lx, sy) in ((-f * .012, -.018), (f * .018, .018)):
            cyl(.0045, .11, (lx, sy, .1), bk, verts=8)
            for k in (-1, 0, 1): cyl(.0025, .035, (lx + f * .014, sy + k * .01, .048), bk, rot=(0, math.radians(80) * f, k * .5), verts=6)
        floor_shadow(.05); shoot(s, out, elev=elev)
    return fn

def crow_flying(out, facing=1):
    """the yard crow in flight (21 Dec 2026, Marie: he came down without flying, feet still gripping the perch): side on, wings raised
    high on the upstroke with the long primaries fanned like fingers, tail spread, feet tucked up under the body"""
    def fn():
        s = reset(); f = facing
        def body(P):
            d = D.cap(P, (-f * .05, 0, .2), (f * .05, 0, .22), .07, .078)
            d = D.U(d, D.ell(P, (f * .11, 0, .245), (.052, .048, .05)), .04)
            d = D.U(d, D.cap(P, (f * .15, 0, .245), (f * .225, 0, .232), .022, .003), .01)
            d = D.U(d, D.ell(P, (-f * .15, 0, .195), (.075, .045, .014)), .03)          # tail, spread flat
            for sy in (-1, 1):                                                                  # wings spread wide, gliding, a little dihedral
                d = D.U(d, D.ell(P, (-f * .005, sy * .15, .245), (.075, .13, .013)), .03)        # the arm of the wing
                d = D.U(d, D.ell(P, (-f * .03, sy * .31, .265), (.058, .1, .011)), .025)         # the hand of the wing
                for k in range(5):
                    x0 = -f * (-.02 + k * .022)
                    d = D.U(d, D.cap(P, (x0, sy * .37, .27), (x0 - f * .012, sy * (.45 - abs(k - 2) * .015), .285), .01, .004), .006)
            return d
        sculpt(body, (-.3, -.5, .1), (.3, .5, .45), feathers(), step=.003)
        sph(.009, (f * .135, -.038, .257), mat('bead', (.01, .01, .01), rough=.05, coat=1.)); sph(.009, (f * .135, .038, .257), mat('bead', (.01, .01, .01), rough=.05, coat=1.))
        shoot(s, out, elev=-22, yaw=-35, anchor='center', target=((200, 150), (4, 4, 196, 146)))   # from a little below and ahead: both wings show
    return fn

def spider():
    """a small black spider letting itself down on its thread"""
    s = reset(); bk = mat('spider', (.04, .02, .02), rough=.35, coat=.4)
    def body(P):
        return D.U(D.ell(P, (0, 0, 0), (.018, .016, .022)), D.ell(P, (0, 0, .025), (.011, .01, .011)), .004)
    sculpt(body, (-.03, -.03, -.03), (.03, .03, .045), bk, step=.0012)
    for sx in (-1, 1):
        for k in range(4):
            a = math.radians(-50 + k * 35)
            j1 = (sx * .03 * math.cos(a * .3), .02 * math.sin(a), .025 + .015 * (1 - abs(k - 1.5) / 2)); j0 = (sx * .008, .0, .024)
            j2 = (sx * .05, .03 * math.sin(a) * 1.4, -.015)
            curve([j0, j1, j2], .0016, bk, 'leg')
    curve([(0, 0, .036), (0, 0, .09)], .0004, mat('silk', (.85, .85, .85), rough=.3), 'thread')
    sph(.003, (-.006, -.012, .03), mat('eye', (.4, .05, .05), rough=.1)); sph(.003, (.006, -.012, .03), mat('eye', (.4, .05, .05), rough=.1))
    shoot(s, SC + 'spider.png', elev=0, anchor='bottom')

def moth():
    """a pale moth, wings spread"""
    s = reset(); px = 512; img = np.full((px, px, 3), (150, 182, 200), np.uint8)
    cv2.circle(img, (160, 240), 26, (80, 100, 120), -1, cv2.LINE_AA); cv2.circle(img, (160, 240), 12, (180, 205, 220), -1, cv2.LINE_AA)
    for k in range(6): cv2.line(img, (0, 120 + k * 40), (px, 80 + k * 50), (120, 150, 170), 4, cv2.LINE_AA)
    wm = imgmatc('mothwing', img, rough=.8)
    for sx in (-1, 1):
        for (pts, z0) in (([(0, 0), (.04, .02), (.07, .02), (.075, -.01), (.03, -.02)], 0), ([(0, -.01), (.04, -.02), (.05, -.045), (.02, -.04)], -.001)):
            bm = bmesh.new(); vs = [bm.verts.new((sx * x, z0, y)) for (x, y) in pts]
            f = bm.faces.new(vs if sx > 0 else list(reversed(vs))); uv = bm.loops.layers.uv.new()
            for l in f.loops: l[uv].uv = (abs(l.vert.co.x) / .08, (l.vert.co.z + .05) / .08)
            me = bpy.data.meshes.new('w'); bm.to_mesh(me); o = bpy.data.objects.new('wing', me); bpy.context.collection.objects.link(o); o.data.materials.append(wm)
    sph(.007, (0, -.002, -.01), mat('mothbody', (.35, .28, .2), rough=.9, sheen=1.), scale=(.8, .8, 3))
    for sx in (-1, 1): curve([(sx * .002, -.002, .012), (sx * .015, -.004, .035)], .0006, mat('ant', (.3, .25, .2)), 'ant')
    shoot(s, SC + 'moth.png', elev=0, anchor='center')

def frog():
    """a dissected frog pinned out in a wax tray, red-headed pins, a scalpel and the label Rana"""
    s = reset(); tin = mat('tray', (.45, .45, .47), rough=.3, metal=1.); wax = mat('wax', (.06, .06, .05), rough=.6)
    box((.4, .2, .03), (0, 0, .015), tin, bevel=.008); box((.37, .17, .02), (0, 0, .022), wax, bevel=.004)
    skin = mat('frogskin', (.22, .45, .12), rough=.35, coat=.5); skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .3
    def body(P):
        d = D.ell(P, (0, 0, .045), (.05, .045, .014))
        d = D.U(d, D.ell(P, (0, .055, .045), (.035, .03, .012)), .01)
        for sx in (-1, 1):
            for (a, b, c) in (((sx * .03, .03, .045), (sx * .07, .05, .045), (sx * .1, .08, .045)), ((sx * .035, -.035, .045), (sx * .09, -.05, .045), (sx * .13, -.02, .045))):
                d = D.U(d, D.cap(P, a, b, .011, .008), .006); d = D.U(d, D.cap(P, b, c, .008, .005), .004)
        return d
    sculpt(body, (-.16, -.08, .02), (.16, .11, .07), skin, step=.002)
    sph(.025, (0, .0, .053), mat('opened', (.6, .2, .2), rough=.3, coat=.6), scale=(1, 1.2, .25))
    for sx in (-1, 1): sph(.008, (sx * .015, .07, .052), mat('feye', (.1, .1, .05), rough=.1, coat=1.))
    red = mat('pinhead', (.7, .03, .04), rough=.2, coat=.6); steel = mat('steel', (.8, .8, .8), rough=.2, metal=1.)
    for (x, y) in ((-.1, .08), (.1, .08), (-.13, -.02), (.13, -.02), (-.05, .0), (.05, .0)):
        cyl(.0012, .05, (x, y, .06), steel, rot=(math.radians(15), 0, 0), verts=6); sph(.006, (x, y - .006, .085), red)
    lbl = R.label_png('Rana', bg=(236, 228, 206), fg=(50, 40, 30), w=220, h=80)
    P.plane(.06, .022, (-.15, -.08, .0331), (0, 0, 0), imgmat('rana', lbl, rough=.8))
    cyl(.004, .14, (.09, .11, .04), steel, rot=(0, math.pi / 2, .2), verts=8); box((.06, .012, .006), (.02, .095, .04), mat('handle', (.3, .2, .1)), rot=(0, 0, .2))
    floor_shadow(); shoot(s, SC + 'frog.png', elev=55)

T = {'kitchen-cat': kitchen_cat, 'cat-sit': cat_sit, 'cat-tail': cat_tail, 'cat-curl': cat_curl,
     'yard-crow': crow(RM + 'yard-crow.png', facing=1), 'yard-crow-fly': crow_flying(RM + 'yard-crow-fly.png', facing=1), 'raven': crow(SC + 'raven.png', facing=-1, elev=8),
     'c-raven': crow(S + 'c-raven.png', facing=1, eye=(.85, .75, .3), big=True), 'spider': spider, 'moth': moth, 'frog': frog}
if __name__ == '__main__': run(T)
