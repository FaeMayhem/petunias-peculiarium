"""Great-Aunt Celandine's astrology room, behind the séance parlor's ASTROLOGY door (22 Dec 2026, Marie: "the astrology room would be
pretty easy for you to do right off the bat"). Celandine (the medium, Petunia's mother's older sister, signs "C.", dead since 1871)
kept the family's dates here: when the planets stand in a row, the way behind the linen cupboard opens.

Ahead: a tall window onto the live sky, and Celandine's brass telescope on its tripod, aimed up through it.
Right: her writing desk, the ephemeris open with a date circled, an astrolabe, a candle, star charts pinned above, her chair with a shawl.
Left: an armillary sphere on a stand, a plan chest of star charts, the horoscope wheel framed above it, a shelf of meteorites.
Behind: the door back to the parlor. Underfoot, a brass zodiac circle let into the boards; overhead, the ceiling painted as the night sky,
gold stars joined into constellations.

Run:  python3 tools/room3d_astro.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py astro
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_furniture as PF          # 25 Dec 2026: furniture that had been plain boxes

ROOM = 'astro'
W, D, Hh = 4.4, 4.4, 3.3
EYE = (0, 0, 1.55)
ART = os.path.join(HERE, 'room3d-art')

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.05, .07, .16), rough=.85, tex=T['damask'], scale=.8, amt=.35, sheen=.3, bump=.1)      # midnight-blue paper
    wood = mat('wood', (.12, .06, .03), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.55)
    floor = mat('floor', (.14, .08, .045), rough=.35, tex=T['planks'], scale=.32, amt=.55, coat=.5, bump=.15)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    gilt = mat('gilt', (.75, .55, .22), metal=.9, rough=.3)
    ceil = mat('ceil', (.02, .03, .09), rough=.9)
    room_shell(W, D, Hh, wall, wood, floor, ceil, wood, dado=.9, rail=2.5)
    FY = D / 2; RX = W / 2; BY = -D / 2; LX = -W / 2
    rnd = random.Random(1871)
    # ------------------------------------------------------------ the painted sky overhead: gold stars, some joined into constellations
    star = mat('star', (1, .85, .5), emit=((1, .85, .5), 2.5)); line = mat('cline', (.8, .62, .3), emit=((.8, .6, .3), .6))
    stars = [(rnd.uniform(-2.1, 2.1), rnd.uniform(-2.1, 2.1)) for _ in range(190)]
    for (x, y) in stars: sph(.008 + .012 * rnd.random() ** 2, (x, y, Hh - .006), star)
    for c in range(7):                                                      # seven invented constellations, each a short chain
        cx, cy = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6); pts = [(cx, cy)]
        for k in range(rnd.randint(3, 6)): pts.append((pts[-1][0] + rnd.uniform(-.4, .4), pts[-1][1] + rnd.uniform(-.4, .4)))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); box((L, .006, .002), ((x0 + x1) / 2, (y0 + y1) / 2, Hh - .004), line, 0, rot=(0, 0, math.atan2(y1 - y0, x1 - x0)))
            sph(.02, (x1, y1, Hh - .007), star)
    # ------------------------------------------------------------ underfoot: the brass zodiac circle, twelve houses
    for r in (1.05, 1.3):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.012, major_segments=128, location=(0, 0, .002)); o = bpy.context.active_object; o.scale = (1, 1, .12); o.data.materials.append(brass)
    for k in range(12):
        a = k * math.pi / 6
        box((.25, .015, .004), (1.175 * math.cos(a), 1.175 * math.sin(a), .003), brass, 0, rot=(0, 0, a))
        b = a + math.pi / 12; cyl(.045, .006, (1.175 * math.cos(b), 1.175 * math.sin(b), .004), gilt, verts=24, bevel=.001)
    cyl(.16, .006, (0, 0, .004), gilt, verts=48)                             # the sun at the centre
    # ------------------------------------------------------------ ahead: the window and the telescope
    window(FY, 'x', 0, 1.3, 1.9, .85, wood, mat('curtain', (.18, .05, .08), rough=.8, sheen=.6), name='window')
    # an east window (Marie, 27 Dec: "Add an eastern window"; no room in the house had one, so nothing got the morning sun). The
    # astrologer's own wall for it: the rising sign comes up over the eastern horizon
    window(W / 2, 'y', 1.3, 1.0, 1.7, .95, wood, mat('curtain', (.18, .05, .08), rough=.8, sheen=.6), name='window_e')
    tx, ty = .95, FY - 1.0
    tel = []
    tb = mat('tubebrass', (.72, .5, .2), metal=1, rough=.22)              # a smooth polished tube (the scratched brass read as camouflage)
    for k in range(3):                                                      # the tripod
        a = k * 2 * math.pi / 3 + .4; fx, fy = tx + .42 * math.cos(a), ty + .42 * math.sin(a)
        mx, my, mz = (tx + fx) / 2, (ty + fy) / 2, .58; L = math.sqrt(.42 ** 2 + 1.16 ** 2)
        tel.append(cyl(.022, L, (mx, my, mz), wood, rot=(math.atan2(.42, 1.16) * math.sin(a) * -1, math.atan2(.42, 1.16) * math.cos(a), 0)))
    tel.append(cyl(.05, .08, (tx, ty, 1.18), brass))
    from mathutils import Vector
    pitch, yaw = math.radians(24), math.radians(-55)                        # aimed up and out through the glass, side-on to the room so it reads
    dv = Vector((math.sin(-yaw) * -math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))).normalized()
    rot = dv.to_track_quat('Z', 'Y').to_euler()
    c0 = Vector((tx, ty, 1.3))
    def along(t): return tuple(c0 + dv * t)
    tel.append(cyl(.07, 1.5, along(.3), tb, rot=rot, r2=.06))
    tel.append(cyl(.085, .14, along(1.05), tb, rot=rot))                    # dew cap
    tel.append(cyl(.03, .16, along(-.45), brass, rot=rot))                  # eyepiece
    tel.append(cyl(.025, .3, tuple(Vector(along(.1)) + Vector((0, 0, .1))), brass, rot=rot))   # finder
    hot('telescope', *tel)
    # ------------------------------------------------------------ right: her desk
    dx, dy = RX - .45, .55
    dk = [box((.7, 1.3, .04), (dx, dy, .78), wood, .01)]
    for sy in (-1, 1): dk.append(box((.62, .05, .74), (dx, dy + sy * .6, .38), wood, .006))
    dk.append(box((.6, 1.1, .6), (dx + .02, dy, .42), wood, .01))
    paper = mat('paper', (.88, .82, .66), rough=.8); ink = mat('ink', (.1, .05, .04), rough=.6)
    # the ephemeris, open, a red circle on the right-hand page
    for sx in (-1, 1): dk.append(box((.22, .3, .012), (dx - .08, dy + sx * .11, .808), paper, .002, rot=(0, sx * .06, 0)))
    bpy.ops.mesh.primitive_torus_add(major_radius=.025, minor_radius=.0025, location=(dx - .1, dy + .16, .816)); o = bpy.context.active_object; o.scale = (1.3, 1, .2); o.data.materials.append(mat('redink', (.6, .04, .04), rough=.6)); dk.append(o)
    dk.append(box((.25, .34, .03), (dx - .08, dy, .79), mat('leather', (.25, .06, .05), rough=.5), .006))
    dk.append(cyl(.09, .008, (dx + .05, dy - .45, .806), brass, rot=(0, 0, 0), verts=48))                                          # astrolabe
    for k in range(6): dk.append(box((.16, .004, .004), (dx + .05, dy - .45, .812), brass, 0, rot=(0, 0, k * math.pi / 6)))
    dk += [lathe([(.04, 0), (.012, .02), (.012, .1), (.03, .12)], (dx + .15, dy + .45, .8), brass), cyl(.015, .12, (dx + .15, dy + .45, .98), mat('wax', (.85, .8, .7), rough=.5)),
           sph(.008, (dx + .15, dy + .45, 1.05), mat('flame', (1, .7, .3), emit=((1, .6, .2), 30)), (1, 1, 2.2))]
    point((dx + .12, dy + .42, 1.1), 6, (1, .62, .3), .01); lamp_at('candle', (dx + .15, dy + .45, 1.05), 1)
    dk.append(cyl(.012, .1, (dx - .2, dy - .25, .85), ink)); dk.append(cyl(.002, .2, (dx - .21, dy - .26, .9), mat('quill', (.9, .88, .85), rough=.7), rot=(.3, .2, 0)))
    hot('desk', *dk)
    for k, (cy, cz) in enumerate(((-.05, 1.75), (.55, 1.95), (1.1, 1.7))):          # star charts pinned to the wall above
        hot('chart%d' % k, plane_img(PF.starchart_png('astro%d' % k, 40 + k), .46, .37, (RX - .012, cy, cz), (math.pi / 2, 0, -math.pi / 2), rough=.9),
            *[sph(.008, (RX - .016, cy + qy, cz + .165), brass) for qy in (-.2, .2)])        # drawn charts, pinned at the corners
    # her chair, with a shawl over the back
    ch = chair((dx - .6, dy, 0), -math.pi / 2, wood, mat('uph', (.12, .03, .06), rough=.8, sheen=.3), name=None)
    shm = mat('shawl', (.07, .035, .09), rough=.95, sheen=.15, tex=T['nap'], scale=5, amt=.4)
    import props_sink as PS
    sh = [PS.curtain(0, 0, 1.09, .42, .5, shm, folds=4), box((.07, .44, .03), (dx - .86, dy, 1.09), shm, .012)]      # a shawl hung over the chair back in folds
    sh[0].rotation_euler = (0, 0, math.pi / 2); sh[0].location = (dx - .895, dy, 0)
    hot('chair', *sh)
    # ------------------------------------------------------------ left: the armillary sphere, the plan chest, the wheel, the meteorites
    ax, ay = LX + .7, -.6
    arm = [lathe([(.18, 0), (.05, .06), (.03, .8), (.07, .86)], (ax, ay, 0), wood)]
    for k, (rx_, ry_) in enumerate(((0, 0), (math.pi / 2, 0), (math.pi / 2, math.pi / 2), (math.radians(23.4), 0), (math.radians(66), math.pi / 4))):
        bpy.ops.mesh.primitive_torus_add(major_radius=.3 - .012 * k, minor_radius=.008, major_segments=72, location=(ax, ay, 1.2), rotation=(rx_, ry_, 0))
        o = bpy.context.active_object; o.data.materials.append(brass); arm.append(o)
    arm.append(sph(.05, (ax, ay, 1.2), mat('earth', (.2, .35, .55), rough=.4)))
    arm.append(cyl(.006, .72, (ax, ay, 1.2), brass, rot=(math.radians(23.4), 0, 0)))
    hot('armillary', *arm)
    px, py = LX + .4, .75
    pc = [box((.75, 1.2, .9), (px, py, .45), wood, .012)]
    for k in range(5): pc += [box((.02, 1.1, .14), (px + .38, py, .12 + k * .17), wood, .004), cyl(.018, .04, (px + .4, py, .12 + k * .17), brass, rot=(0, math.pi / 2, 0))]
    hot('chest', *pc)
    hot('wheel', cyl(.42, .04, (LX + .03, py, 1.75), gilt, rot=(0, math.pi / 2, 0)), plane_img(os.path.join(ART, 'occult-zodiac.png'), .74, .66, (LX + .06, py, 1.75), (math.pi / 2, 0, -math.pi / 2)))
    ms = [box((.24, 1.0, .03), (LX + .14, -1.55, 1.35), wood, .006)]
    rock = mat('meteorite', (.12, .1, .09), rough=.6, metal=.4, tex=T['stone'], scale=6, amt=.5, bump=.4)
    for k in range(5): ms.append(sph(.04 + .015 * (k % 3), (LX + .14, -1.95 + k * .2, 1.4), rock, (1.2, 1, .8)))
    hot('meteorites', *ms)
    # ------------------------------------------------------------ behind: the door back to the parlor
    door(BY, 'x', 0, 1.0, 2.15, wood, wood, brass, 'door', plate='PARLOR', plate_m=brass, txt_m=mat('txt', (.1, .06, .03)))
    gas_sconce((-1.0, BY + .05, 1.9), (0, 1), brass, mat('glass', (.9, .9, .85), rough=.1, transmission=.8))
    gas_sconce((1.0, BY + .05, 1.9), (0, 1), brass, mat('glass2', (.9, .9, .85), rough=.1, transmission=.8))
    area((0, 0, Hh - .1), 140, 3.4, (.85, .88, 1))
    area((0, -1.0, 1.4), 45, 2.0, (1, .8, .6), rot=(math.pi / 2, 0, 0))
    point((RX - .5, .5, 1.6), 25, (1, .72, .42), .05)
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
