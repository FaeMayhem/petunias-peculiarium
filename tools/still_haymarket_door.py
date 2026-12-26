"""A still for Marie (23 Dec 2026): the door at the back of the abandoned Haymarket platform, Atticus's front door.

Real anchor: Haymarket's Green Line station has abandoned platforms that the live tracks curve around (the original 1898 station had
four tracks on two island platforms). Here: the disused platform, dusty and unlit, the live track past the columns, and in the
glazed-tile back wall an iron door with warm light under it, leading east toward the North End.

Run: python3 tools/still_haymarket_door.py [--quick]   ->  /home/claude/scratch/haymarket-door.png (not part of the site yet)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import cv2, numpy as np

def tile_wall_png(path, grime=True, seed=1898):
    r = np.random.default_rng(seed); W, H = 1024, 1024; im = np.zeros((H, W, 3), np.uint8)
    th, tw, g = 28, 84, 3
    for row in range(H // th):
        off = (row % 2) * tw // 2
        for c in range(-1, W // tw + 1):
            x0 = c * tw + off; y0 = row * th; v = int(214 + r.integers(-10, 8))
            col = (v - 8, v - 3, v)
            cv2.rectangle(im, (x0 + g, y0 + g), (x0 + tw - g, y0 + th - g), col, -1)
            cv2.rectangle(im, (x0 + g, y0 + g), (x0 + tw - g, y0 + g + 6), (min(255, v + 18),) * 3, -1)
            if r.random() < .06: cv2.line(im, (x0 + int(r.integers(10, tw - 10)), y0 + g), (x0 + int(r.integers(10, tw - 10)), y0 + th - g), (120, 120, 118), 1)
    im[im.sum(2) == 0] = (78, 82, 84)
    if grime:
        yy = np.linspace(0, 1, H)[:, None, None]; grm = (yy ** 2.2) * .55 + .12
        n = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0, 0), 25)[:, :, None]; n = (n - n.min()) / (n.max() - n.min())
        im = (im * (1 - grm * (.6 + .6 * n)) + np.array([30, 40, 48]) * grm * (.6 + .6 * n)).clip(0, 255).astype(np.uint8)
    cv2.imwrite(path, im); return path

def build():
    """rebuilt 23 Dec from Marie's references: Haymarket 1898 (girders, diagonal braces, picket fences, hung lamps), Park Street 1901
    (boxed pale columns with a dark worn band, white glazed brick, board floor, black signs, benches with pipe rails, booths),
    the 1897 tunnel under the Common, the Haymarket movable platform, and the East Boston tunnel postcard (warm light, globes)"""
    s = reset(); T = gen_textures(); rnd = random.Random(1897)
    brick = img_wall_mat(tile_wall_png('/home/claude/scratch/hay-brick.png', grime=False), 3.0, rough=.3, coat=.15)
    boards = mat('boards', (.46, .42, .36), rough=.85, tex=T['planks'], scale=.3, amt=.55, bump=.3)
    conc = mat('concrete', (.62, .6, .55), rough=.9, tex=T['plaster'], scale=2, amt=.45, bump=.25)
    girder = mat('girder', (.16, .16, .15), rough=.5, metal=.5, tex=T['scratch'], scale=3, amt=.3)
    casing = mat('casing', (.72, .69, .6), rough=.7, tex=T['plaster'], scale=2, amt=.35)
    band = mat('band', (.08, .075, .07), rough=.5, coat=.2)
    iron = mat('iron', (.07, .07, .07), rough=.55, metal=.6, tex=T['scratch'], scale=3, amt=.3)
    rail = mat('rail', (.6, .6, .62), rough=.2, metal=1)
    ballast = mat('ballast', (.2, .19, .17), rough=1, tex=T['stone'], scale=8, amt=.7, bump=.8)
    green = mat('doorgreen', (.07, .16, .12), rough=.55, metal=.4, tex=T['scratch'], scale=2, amt=.5)
    brass = mat('brass', (.75, .55, .25), rough=.3, metal=1)
    black = mat('signblack', (.02, .02, .02), rough=.4, coat=.3); white = mat('white', (.9, .88, .82), rough=.3)
    oak = mat('oak', (.3, .19, .1), rough=.6, tex=T['woodv'], scale=1, amt=.5)
    globe_dead = mat('globedead', (.75, .73, .68), rough=.15, transmission=.3)
    globe_lit = mat('globelit', (1, .85, .6), emit=((1, .78, .5), 14))
    BY = 2.0; EDGE = -1.0; TZ = -1.0; H = 3.1; L = 40
    def sign(txt, loc, w, rot=(math.pi / 2, 0, 0), size=.16):
        box((w, .02, size * 1.9), loc, black, .005); text(txt, (loc[0], loc[1] - .015, loc[2] - size * .35), rot, size, white)
    # the dead platform: boards under dust, white glazed brick behind
    box((L, BY - EDGE, .3), (0, (BY + EDGE) / 2, -.15), boards, .005)
    box((L, .2, H + .4), (0, BY + .1, H / 2 - .2), brick, 0)
    box((L, .04, .25), (0, BY - .02, .125), band, .003)                                   # dark skirting where mops and boots wore it
    # the door, under the station's own sign
    dx = 1.6
    box((1.1, .12, 2.15), (dx, BY - .04, 1.075), iron, .01)
    box((.95, .06, 2.05), (dx, BY - .1, 1.025), green, .01)
    for zz in (.2, .55, .9, 1.25, 1.6, 1.95):
        for xx in (-.42, .42): sph(.012, (dx + xx, BY - .135, zz), iron)
    for zz in (.35, 1.0, 1.7): box((.95, .02, .06), (dx, BY - .14, zz), iron, .004)
    cyl(.03, .08, (dx + .36, BY - .17, 1.05), brass, rot=(math.pi / 2, 0, 0)); box((.06, .02, .14), (dx + .36, BY - .14, .95), brass, .004)
    box((.22, .01, .07), (dx, BY - .145, 1.55), brass, .003)
    box((.9, .02, .012), (dx, BY - .16, .006), mat('slit', (1, .7, .35), emit=((1, .6, .25), 30)), 0)
    point((dx, BY - .4, .03), 6, (1, .62, .3), .05)
    sign('THIS IS NOT AN EXIT', (dx, BY - .03, 2.45), 1.5, size=.12)
    sign('HAYMARKET', (6.2, BY - .03, 2.3), 2.2, size=.2)
    # columns: boxed and painted pale, dark where hands wore them; diagonal braces up to the girders (Haymarket, 1898)
    for x in np.arange(-13.5, 14, 2.7):
        for y, z0 in ((EDGE + .45, 0), (-4.3, TZ)):
            box((.34, .34, H - z0), (x, y, (H + z0) / 2), casing, .01)
            box((.36, .36, 1.0), (x, y, z0 + .5), band, .01)
            for sx in (-1, 1):
                b = box((.08, .08, 1.1), (x + sx * .45, y, H - .45), girder, .005); b.rotation_euler = (0, sx * .75, 0)
    # ceiling: riveted girders across, shallow concrete arches between them, girders along over the columns
    for x in np.arange(-20, 20.1, 1.35):
        box((.14, 10, .3), (x, -2.5, H - .15), girder, .005)
        for yy in np.arange(-7, 2.6, .9): sph(.01, (x + .071, yy, H - .05), girder)
    for x in np.arange(-20, 20, 1.35):
        a = cyl(.68, 10, (x + .675, -2.5, H - .05), conc, rot=(math.pi / 2, 0, 0), verts=48); a.scale = (1, .25, 1)
    for y in (EDGE + .45, -4.3): box((L, .2, .4), (0, y, H - .2), girder, .005)
    box((L, 10, .3), (0, -2.5, H + .2), conc, 0)
    # lamps on drop wires: dead over this platform, one still burning by the door; lit over the live track
    for x in np.arange(-12, 14, 3):
        live = x == 1.5
        cyl(.004, .7, (x + .1, .6, H - .35), iron); sph(.08, (x + .1, .6, H - .76), globe_lit if live else globe_dead)
        if live: point((x + .1, .6, H - .9), 30, (1, .76, .45), .06)
        cyl(.004, .7, (x, -3.3, H - .35), iron); sph(.08, (x, -3.3, H - .76), globe_lit); point((x, -3.3, H - .9), 45, (1, .8, .55), .06)
    # the iron picket fence along the platform edge, and the movable-platform gate rusted shut
    for x in np.arange(-L / 2, L / 2, .12):
        if abs(x - 3.5) < .8: continue
        cyl(.008, 1.05, (x, EDGE + .08, .52), iron, verts=8)
    for z in (.1, .95): box((L, .03, .03), (0, EDGE + .08, z), iron, .002)
    gate = mat('rust', (.3, .14, .07), rough=.8, metal=.4, tex=T['stone'], scale=6, amt=.6, bump=.5)
    for x in np.arange(2.75, 4.26, .1): cyl(.009, 1.0, (x, EDGE + .1, .52), gate, verts=8)
    for z in (.12, .5, .92): box((1.55, .035, .035), (3.5, EDGE + .1, z), gate, .002)
    box((.2, .02, .14), (3.5, EDGE + .08, .55), black, .003)                                       # a chained padlock plate
    # a bench with pipe rails and a boarded-up booth
    for k in range(4): box((1.5, .1, .03), (-1.0, 1.35 + k * .11, .45), oak, .005)
    for sx in (-.7, .7):
        cyl(.015, .45, (-1.0 + sx, 1.3, .22), iron); cyl(.015, .45, (-1.0 + sx, 1.75, .22), iron)
        b = cyl(.015, .5, (-1.0 + sx, 1.53, .62), iron, rot=(math.pi / 2, 0, 0))
    box((1.1, .9, 2.1), (8.5, 1.3, 1.05), oak, .01)
    for k in range(5): box((.95, .02, .14), (8.5, .84, .5 + k * .3), mat('plank', (.42, .32, .2), rough=.8), .004, rot=(0, rnd.uniform(-.06, .06), 0))
    # the live side: trackbed, rails, the trolley wire, far white wall
    box((L, 6, .1), (0, -4, TZ - .05), ballast, 0)
    for ty in (-2.2, -3.6, -5.0, -6.4):
        for o in (-.72, .72): box((L, .07, .14), (0, ty + o * .5, TZ + .07), rail, .005)
        cyl(.006, L, (0, ty, H - .6), iron, rot=(0, math.pi / 2, 0), verts=8)
    for x in np.arange(-20, 20, .6):
        for ty in (-2.9, -5.7): box((.22, 1.8, .1), (x, ty, TZ + .02), mat('tie', (.15, .11, .08), rough=.9), .005)
    box((L, .2, H - TZ), (0, -7.0, (H + TZ) / 2), brick, 0)
    box((L, .2, 1.0), (0, EDGE - .1, TZ + .5), conc, .01)
    # footprints through the dust to the door, and a newspaper
    for i in range(14):
        t = i / 13; x = -2.0 + t * (dx + 2.0); y = -.2 + t * (BY - .6 + .2) + (.08 if i % 2 else -.08)
        box((.09, .24, .003), (x, y, .002), mat('print', (.16, .13, .1), rough=1), 0, rot=(0, 0, math.atan2(BY - .4, dx + 2) - math.pi / 2))
    box((.4, .3, .004), (-.6, .2, .004), mat('news', (.7, .66, .55), rough=1), 0, rot=(0, 0, .5))
    area((0, -1.5, H - .3), 30, 6, (1, .85, .65))
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv
    s = build()
    cd = bpy.data.cameras.new('cam'); cd.lens = 22; cd.clip_start = .02; c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c)
    c.location = (-2.1, -.45, 1.55); tgt = Vector((3.0, .9, 1.0)); c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera = c; s.render.resolution_x, s.render.resolution_y = (800, 500) if quick else (1600, 1000); s.cycles.samples = 16 if quick else 64
    s.render.filepath = '/home/claude/scratch/haymarket-door.png'; bpy.ops.render.render(write_still=True); print('done')
