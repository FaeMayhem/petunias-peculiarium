"""The rooms' loose pieces in 3D (17 Dec 2026): lamps, the telephone, the lab's straps, lever and jar, the parlour's board and
crystal ball, the shackles, the tentacle, the bath jar. See props3d.py.   python3 tools/props_rooms.py [name ...] [--quick]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import sdf3d as D
from props_study import curve, wrap_label

RM = 'assets/rooms/'

def lamp_gas():
    """a gas wall lamp: brass back plate and swan neck, a frosted tulip shade, the mantle glowing"""
    s = reset(); br = brass()
    cyl(.05, .02, (0, .0, 0), br, rot=(math.pi / 2, 0, 0), verts=32)
    curve([(0, -.01, 0), (0, -.08, .02), (0, -.1, .08)], .009, br, 'neck')
    lathe([(.0, 0), (.025, 0), (.03, .015), (.02, .03), (.0, .03)], (0, -.1, .08), br, segs=24)
    sh = lathe([(.025, 0), (.04, .02), (.065, .08), (.075, .13), (.07, .14)], (0, -.1, .11), glass((.97, .94, .88), rough=.4), segs=48)
    sh.modifiers.new('s', 'SOLIDIFY').thickness = .003
    sph(.016, (0, -.1, .14), glow((1, .85, .6), 6.), scale=(1, 1, 1.4)); lamp_glow((0, -.1, .16), 1.2)
    cyl(.004, .03, (.0, -.04, -.04), br, verts=8); sph(.008, (0, -.04, -.058), br)     # the gas tap's chain pull
    shoot(s, RM + 'lamp-gas.png', elev=4, yaw=-15, anchor='bottom', drop=(3, 6, 5, .35))

def lamp_oil():
    s = reset(); br = brass(); cu = mat('copper', (.7, .32, .16), rough=.3, metal=1.)
    lathe([(.0, 0), (.07, 0), (.075, .01), (.04, .03), (.03, .07), (.04, .08), (.0, .08)], (0, 0, 0), br, segs=40)
    lathe([(.0, 0), (.04, 0), (.085, .04), (.09, .07), (.06, .11), (.025, .12), (.0, .12)], (0, 0, .08), cu, segs=48)
    lathe([(.028, 0), (.035, .02), (.025, .03)], (0, 0, .2), br, segs=24)
    ch = lathe([(.024, 0), (.034, .035), (.036, .06), (.022, .1), (.02, .17)], (0, 0, .23), glass(), segs=32)
    ch.modifiers.new('s', 'SOLIDIFY').thickness = .002
    sph(.009, (0, 0, .27), flame(), scale=(.7, .7, 1.8)); lamp_glow((0, 0, .27), .6)
    floor_shadow(); shoot(s, RM + 'lamp-oil.png', elev=6)

def hall_phone():
    """a candlestick telephone: weighted base, the column and mouthpiece, the receiver on its hook, the cord"""
    s = reset(); bk = mat('bakelite', (.02, .02, .022), rough=.25, coat=.4); nk = mat('nickel', (.7, .7, .7), rough=.2, metal=1.)
    lathe([(.0, 0), (.08, 0), (.085, .015), (.06, .03), (.02, .05), (.0, .05)], (0, 0, 0), bk, segs=40)
    cyl(.014, .26, (0, 0, .18), bk, verts=24)
    lathe([(.015, 0), (.04, .01), (.045, .03), (.03, .045), (.0, .04)], (0, -.015, .32), bk, segs=32, rot=(math.radians(-70), 0, 0))
    curve([(0, 0, .26), (.05, 0, .27), (.07, 0, .28)], .004, nk, 'hook')
    r = lathe([(.0, 0), (.025, 0), (.028, .02), (.016, .04), (.017, .12), (.022, .13), (.0, .13)], (.075, 0, .19), bk, segs=32)
    curve([(.0, .02, .03), (-.08, .03, .01), (-.1, .0, -.08), (-.06, -.03, -.12)], .003, mat('cord', (.12, .08, .05), rough=.8), 'cord')
    floor_shadow(-.13); shoot(s, RM + 'hall-phone.png', elev=6, yaw=-10)

def lab_jar():
    s = reset(); g = glass((.9, .95, .92), rough=.02)
    j = lathe([(.0, 0), (.1, 0), (.105, .01), (.105, .26), (.09, .3), (.075, .31), (.075, .33), (.0, .33)], (0, 0, 0), g, segs=48)
    j.modifiers.new('s', 'SOLIDIFY').thickness = .004
    cyl(.08, .04, (0, 0, .345), mat('cork', (.5, .34, .18), rough=.9, tex=TX['nap'], scale=8, amt=.3), verts=32)
    floor_shadow(); shoot(s, RM + 'lab-jar.png', elev=6)

def bath_jar():
    """a proper specimen jar (20 Dec, Marie: "a jar in the bath should look like a jar"): a round glass jar with shoulders and a
    neck, a ground-glass stopper, waxed string tied round the neck with a paper tag that only asks ???, green spirit, and
    something pale and round on a stalk floating inside"""
    s = reset(); g = glass((.9, .95, .92), rough=.02)
    j = lathe([(0, 0), (.085, 0), (.095, .01), (.098, .03), (.098, .2), (.09, .225), (.06, .245), (.045, .255), (.045, .28), (.052, .29), (0, .29)], (0, 0, 0), g, segs=64)
    j.modifiers.new('s', 'SOLIDIFY').thickness = .004
    lathe([(0, .006), (.09, .006), (.092, .02), (.092, .2), (.084, .22), (0, .22)], (0, 0, 0), glass((.55, .75, .45), rough=.05), segs=64)   # the spirit
    flesh = mat('flesh', (.82, .62, .55), rough=.35); flesh.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .5
    sph(.045, (0, .01, .14), flesh, scale=(1, .9, 1.1)); sph(.016, (.025, -.02, .16), flesh); sph(.012, (-.028, -.015, .12), flesh)
    cyl(.007, .1, (0, .01, .06), mat('stalk', (.85, .75, .65), rough=.5), verts=12)
    stop = glass((.85, .9, .88), rough=.25)
    lathe([(0, .27), (.04, .27), (.043, .3), (.03, .31), (.02, .33), (.028, .36), (0, .37)], (0, 0, 0), stop, segs=48)   # the stopper
    wax = mat('wax', (.45, .06, .05), rough=.4, coat=.3)
    cyl(.047, .012, (0, 0, .262), wax, verts=40)                                                            # wax seal at the neck
    string = mat('string', (.82, .76, .6), rough=.9)
    cyl(.0025, .2, (-.03, -.05, .2), string, rot=(.25, .55, 0), verts=6)                                    # the string down to the tag
    lp = R.label_png('???', bg=(236, 228, 206), fg=(60, 40, 30), w=300, h=170)
    P.plane(.075, .043, (-.07, -.1, .11), (math.pi / 2, .15, -.25), imgmat('bjl', lp, rough=.8))
    floor_shadow(); shoot(s, RM + 'bath-jar.png', elev=8, yaw=-6)

def lab_lever():
    """a knife switch: slate base, a copper blade with a black handle, thrown up"""
    s = reset(); sl = mat('slate', (.05, .05, .055), rough=.6); cu = mat('copper', (.75, .4, .2), rough=.25, metal=1.)
    box((.12, .04, .1), (0, 0, .05), sl, bevel=.006)
    for x in (-.02, .02): box((.008, .03, .04), (x, -.03, .08), cu, bevel=.002)
    box((.03, .008, .3), (0, -.035, .24), mat('blade', (.8, .8, .82), rough=.2, metal=1.), bevel=.002)
    box((.08, .05, .05), (0, -.035, .41), mat('handle', (.08, .04, .03), rough=.4, coat=.4), bevel=.012)
    shoot(s, RM + 'lab-lever.png', elev=4, anchor='center', drop=(3, 5, 4, .35))

def lab_straps():
    """four leather restraint straps across the operating table, each with a brass buckle"""
    s = reset(); lt = mat('leather', (.2, .1, .045), rough=.5, tex=TX['nap'], scale=6, amt=.3, bump=.15); br = brass()
    for k in range(4):
        z = -k * .24 + (.03 if k == 1 else 0)
        box((.62, .01, .05), (.04, 0, z), lt, bevel=.003)
        for x in (-.24, -.27): box((.006, .02, .06), (x, -.008, z), br, bevel=.001) if x == -.24 else None
        bpy.ops.mesh.primitive_torus_add(major_radius=.032, minor_radius=.005, location=(-.25, -.01, z), rotation=(math.pi / 2, 0, 0))
        t = bpy.context.active_object; t.scale = (.75, 1, 1); t.data.materials.append(br)
        box((.002, .012, .05), (-.25, -.014, z), br)
        for h in range(3): cyl(.005, .012, (.1 + h * .06, -.003, z), mat('hole', (.03, .02, .01)), rot=(math.pi / 2, 0, 0), verts=12)
    shoot(s, RM + 'lab-straps.png', elev=10, anchor='center', drop=(2, 6, 5, .4))

def parlor_ball():
    s = reset(); br = brass()
    lathe([(.0, 0), (.08, 0), (.085, .01), (.05, .03), (.04, .07), (.06, .09), (.0, .09)], (0, 0, 0), br, segs=48)
    for k in range(3):
        a = k * 2 * math.pi / 3; curve([(math.cos(a) * .05, math.sin(a) * .05, .08), (math.cos(a) * .065, math.sin(a) * .065, .12)], .006, br, 'claw')
    g = sph(.09, (0, 0, .17), glass((.85, .88, .95), rough=.01))
    sph(.05, (0, 0, .17), mat('mist', (.6, .65, .85), rough=1., emit=((.55, .6, 1.), .3), alpha=.25))
    floor_shadow(); shoot(s, RM + 'parlor-ball.png', elev=8)

def parlor_board():
    """the talking board on the parlour table: two arcs of letters, YES and NO, GOOD BYE, and the heart-shaped planchette"""
    s = reset(); w = woodm((.45, .3, .14), 'ob', coat=.5)
    px = 1200; bd = np.full((600, px, 3), (150, 196, 222), np.uint8)
    for row, (txt, y) in enumerate((('ABCDEFGHIJKLM', 230), ('NOPQRSTUVWXYZ', 330))):
        for i, ch in enumerate(txt): cv2.putText(bd, ch, (110 + i * 76, y), cv2.FONT_HERSHEY_TRIPLEX, 1.4, (40, 60, 90), 2, cv2.LINE_AA)
    cv2.putText(bd, 'YES', (90, 110), cv2.FONT_HERSHEY_TRIPLEX, 1.3, (40, 60, 90), 2, cv2.LINE_AA)
    cv2.putText(bd, 'NO', (1020, 110), cv2.FONT_HERSHEY_TRIPLEX, 1.3, (40, 60, 90), 2, cv2.LINE_AA)
    cv2.putText(bd, 'GOOD BYE', (480, 470), cv2.FONT_HERSHEY_TRIPLEX, 1.3, (40, 60, 90), 2, cv2.LINE_AA)
    for k in range(9): cv2.putText(bd, str((k + 1) % 10), (280 + k * 70, 400), cv2.FONT_HERSHEY_TRIPLEX, 1.1, (40, 60, 90), 2, cv2.LINE_AA)
    box((.6, .3, .012), (0, 0, .006), w, bevel=.006)
    P.plane(.59, .295, (0, 0, .0125), (0, 0, 0), imgmatc('board', bd, rough=.4))
    pl = mat('plan', (.12, .06, .035), rough=.35, coat=.5)
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((0, -.07, 0), (.055, .0, 0), (.03, .045, 0), (-.03, .045, 0), (-.055, .0, 0))]; bm.faces.new(vs)
    me = bpy.data.meshes.new('pl'); bm.to_mesh(me); o = bpy.data.objects.new('plan', me); bpy.context.collection.objects.link(o); o.location = (-.03, .02, .03)
    o.data.materials.append(pl); o.modifiers.new('s', 'SOLIDIFY').thickness = .01; o.modifiers.new('b', 'BEVEL').width = .003
    cyl(.016, .012, (-.03, .03, .042), glass(), verts=24)
    for (x, y) in ((0, -.05), (.03, .03), (-.03, .03)): cyl(.004, .02, (x - .03, y + .02, .019), pl, verts=8)
    floor_shadow(); shoot(s, RM + 'parlor-board.png', elev=16, target=((480, 130), (0, 4, 480, 126)))   # flatter, to sit on the table as the room sees it (17 Dec)

def shackle_velvet():
    """a single open shackle lined in red velvet, its chain lying loose"""
    import props_blender as PB
    s = reset(); m = PB.iron(); vel = cloth((.3, .01, .04), 'velvet', sheen=1.)
    PB.shackle_open(m, (.12, 0, .05), (0, math.radians(90), math.radians(-10)), R=.05, band=.04, lining=vel, open_ang=40)
    PB.chain(m, [(.06, 0, .012), (-.02, -.01, .012), (-.1, .0, .012), (-.16, .01, .012)])
    PB.wall_plate(m, (-.2, 0, .02)) if hasattr(PB, 'wall_plate') else None
    floor_shadow(); shoot(s, RM + 'shackle-velvet.png', elev=24, yaw=-6)

def shackle_wall():
    """two wall shackles on chains, hanging from iron plates"""
    import props_blender as PB
    s = reset(); m = PB.iron()
    for x in (-.14, .14):
        PB.wall_plate(m, (x, 0, 0))
        PB.ring(m, (x, -.03, -.07), R=.04, r=.009, rot=(math.radians(75), 0, 0))
        end = (x + .01, -.06, -.33)
        PB.chain(m, [(x, -.04, -.12), (x + .005, -.05, -.2), (x + .01, -.055, -.27), end])
        PB.shackle_open(m, (end[0], -.07, end[2] - .07), (math.radians(-25), math.radians(90), 0), R=.04, band=.016, open_ang=55)
    shoot(s, RM + 'shackle-wall.png', elev=2, anchor='center', drop=(4, 8, 6, .45))

TPATHS = []
def _tpaths():
    """the tentacles' centre lines: each rises, leans, and rolls its tip into a curl"""
    if TPATHS: return TPATHS
    for (x0, lean, h, curl, ph) in ((-.06, -.05, .4, 1, 0.), (0, .02, .5, -1, .5), (.06, .06, .38, -1, 1.), (-.09, -.07, .12, -1, 2.), (.09, .07, .14, 1, 3.)):
        pts = []
        for k in range(20):
            t = k / 19; z = h * t; x = x0 + lean * t * t + .015 * math.sin(t * 6 + ph)
            pts.append((x, -.01 * math.sin(t * 4 + ph), z))
        cx, cz = pts[-1][0], pts[-1][2]; r = .05 if h > .2 else .03
        for k in range(1, 14):        # the curl: a shrinking spiral at the tip
            a = k / 13 * math.pi * 1.6; rr = r * (1 - k / 18)
            pts.append((cx + curl * (rr - rr * math.cos(a)), -.005, cz + rr * math.sin(a)))
        TPATHS.append(pts)
    return TPATHS

def tentacle_sdf(P):
    d = None
    for path in _tpaths():
        n = len(path) - 1
        for i in range(n):
            r0 = .034 * (1 - i / n) ** 1.2 + .004; r1 = .034 * (1 - (i + 1) / n) ** 1.2 + .004
            c = D.cap(P, path[i], path[i + 1], r0, r1); d = c if d is None else D.U(d, c, .012)
    return d

def glass_tentacle():
    """purple tentacles rising out of the water, curling at the tips, pale suckers down their fronts"""
    s = reset(); sk = mat('tent', (.3, .08, .34), rough=.35, coat=.4); sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .3
    v, f = D.mesh(tentacle_sdf, (-.3, -.08, -.05), (.3, .08, .52), .0035); o = D.to_blender(v, f, 'tent'); o.data.materials.append(sk)
    su = mat('sucker', (.86, .66, .8), rough=.3); rim = mat('srim', (.55, .32, .55), rough=.35)
    for path in _tpaths():
        n = len(path) - 1
        for i in range(1, n, 1):
            r = .034 * (1 - i / n) ** 1.2 + .004
            p0 = Vector(path[i]); tng = (Vector(path[min(i + 1, n)]) - Vector(path[i - 1])).normalized()
            side = tng.cross(Vector((0, 1, 0))).normalized()
            for sgn in ((-1, 1) if r > .02 else (1,)):
                c = p0 + Vector((0, -r * .92, 0)) + side * sgn * r * .35
                sz = r * .32
                bpy.ops.mesh.primitive_torus_add(major_radius=sz, minor_radius=sz * .35, location=tuple(c), rotation=(math.pi / 2, 0, 0))
                t = bpy.context.active_object; t.data.materials.append(rim)
                cyl(sz * .8, sz * .3, tuple(c + Vector((0, .0005, 0))), su, rot=(math.pi / 2, 0, 0), verts=12)
    shoot(s, RM + 'glass-tentacle.png', elev=4, anchor='bottom')

T = {'lamp-gas': lamp_gas, 'lamp-oil': lamp_oil, 'lab-jar': lab_jar, 'bath-jar': bath_jar, 'lab-lever': lab_lever,
     'lab-straps': lab_straps, 'parlor-ball': parlor_ball, 'parlor-board': parlor_board, 
     'glass-tentacle': glass_tentacle}

def kitchen_tentacle(out='kitchen-tentacle.png', water_on=True):
    """the Lodger's arm, one great tentacle up out of the kitchen sink's plughole (17 Dec, Marie: "a large and singular
    tentacle is preferred"): thick at the drain, an S up past the window, the tip rolled into a curl, suckers down its front,
    a dark ring of water where it comes up"""
    s = reset()
    pts = []
    for k in range(26):
        t = k / 25; z = .9 * t; x = .09 * math.sin(t * 3.4) - .04 * t
        pts.append((x, -.02 * math.sin(t * 5), z))
    cx, cz = pts[-1][0], pts[-1][2]
    for k in range(1, 18):
        a = k / 17 * math.pi * 1.75; rr = .12 * (1 - k / 22)
        pts.append((cx + rr - rr * math.cos(a), -.01, cz + rr * math.sin(a)))
    n = len(pts) - 1
    def rad(i): return .075 * (1 - i / n) ** 1.1 + .007
    def f(P):
        d = None
        for i in range(n):
            c = D.cap(P, pts[i], pts[i + 1], rad(i), rad(i + 1)); d = c if d is None else D.U(d, c, .02)
        return np.maximum(d, -P[..., 2])          # cut flat at the water
    sk = mat('tent', (.28, .07, .32), rough=.25, coat=.6); sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .3
    v, fc = D.mesh(f, (-.2, -.12, -.01), (.35, .12, 1.25), .005); o = D.to_blender(v, fc, 'tent'); o.data.materials.append(sk)
    su = mat('sucker', (.86, .66, .8), rough=.3); rim = mat('srim', (.55, .32, .55), rough=.35)
    for i in range(2, n - 2):
        r = rad(i); p0 = Vector(pts[i]); tng = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        side = tng.cross(Vector((0, 1, 0))).normalized()
        for sgn in ((-1, 1) if r > .03 else (1,)):
            c = p0 + Vector((0, -r * 1.0, 0)) + side * sgn * r * .38; sz = r * .3
            bpy.ops.mesh.primitive_torus_add(major_radius=sz, minor_radius=sz * .35, location=tuple(c), rotation=(math.pi / 2, 0, 0))
            bpy.context.active_object.data.materials.append(rim)
            cyl(sz * .8, sz * .3, tuple(c + Vector((0, .0005, 0))), su, rot=(math.pi / 2, 0, 0), verts=12)
    # the water it comes up through: a dark disc with ripples
    if water_on:
        water = mat('sinkwater', (.05, .07, .07), rough=.05, coat=1.)
        cyl(.16, .004, (0, 0, .002), water, verts=48)
        for k, r in enumerate((.1, .13, .155)):
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.003, location=(0, 0, .005)); bpy.context.active_object.data.materials.append(water)
    else:   # planted: a mound of dark earth heaped round its base
        sph(.12, (0, 0, 0), mat('earth', (.05, .035, .025), rough=1, tex=TX['nap'], scale=12, amt=.5, bump=.5), scale=(1, .8, .3))
    shoot(s, RM + out, elev=8, anchor='bottom', target=((300, 640), (8, 8, 292, 632)))

T['kitchen-tentacle'] = kitchen_tentacle
T['glass-tentacle'] = lambda: kitchen_tentacle('glass-tentacle.png', False)

if __name__ == '__main__': run(T)
