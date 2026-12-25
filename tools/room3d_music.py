"""The music room, rebuilt in 3D (16 Dec 2026). Off the hall.

Ahead: the upright player piano (the roll window is the site's own piece, a-roll), two candlesticks on top, sheet music.
Right: the gramophone with its great brass horn on the record cabinet. Behind: the door to the hall, the pedal harp.
Left: three family portraits (the ghost portraits Marie's site already uses: P.P., A.N., C.P.), two shelves of instruments,
each one modelled and each one playable on the site (violin, flute, French horn, concertina; banjo, tambourine, musical saw,
ocarina), the cello leaning on the wall, a music stand. Teal paper with a lyre-and-clef motif (damask texture, tinted).

Run:  python3 tools/room3d_music.py [face ...] [--quick] [--hot-only]   then   python3 tools/rooms_finish.py music
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import props_furniture as PF          # 25 Dec 2026: furniture that had been plain boxes
import house_props2 as HP                  # 23 Dec 2026: the last primitive props remade (Marie: scan the house for anything that escaped)
QUICK = '--quick' in sys.argv

ROOM = 'music'
W, D, Hh = 4.8, 4.8, 3.3
EYE = (0, 0, 1.55)
ST = os.path.join(ROOT, 'assets', 'stickers')

def anchor(key, size, loc):
    o = box(size, loc, None, 0); o.hide_render = True; hot(key, o); return o
def violin(loc, s_, m_body, m_neck, rot=(0, 0, 0)):
    """a violin (or, scaled up, a cello) facing +x: a waisted, arched body with f-holes, fingerboard, bridge, strings and scroll"""
    e = bpy.data.objects.new('violin', None); bpy.context.collection.objects.link(e); parts = []
    # the outline: upper and lower bouts with a waist (the C-bouts), sampled down the body's height
    def half_w(v):                                     # v from 0 (bottom) to 1 (top) -> half width
        lower = .105 * math.sqrt(max(0, 1 - ((v - .27) / .29) ** 2)); upper = .085 * math.sqrt(max(0, 1 - ((v - .76) / .25) ** 2))
        return max(lower, upper, .058 if .42 < v < .62 else 0)
    Hb = .36; n = 40; bm = bmesh.new(); ring = []
    for i in range(n + 1):
        v = i / n; ring.append((half_w(v), v * Hb))
    pts = [(w, h) for (w, h) in ring] + [(-w, h) for (w, h) in reversed(ring)]
    for depth, arch in ((.0, 0), (.025, 1)):
        pass
    vb = [bm.verts.new((-.022, w, h)) for (w, h) in pts]; vf = [bm.verts.new((.022 + .012 * (1 - (abs(w) / .11) ** 2), w, h)) for (w, h) in pts]
    bm.faces.new(vb[::-1]); bm.faces.new(vf)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((vb[i], vb[j], vf[j], vf[i]))
    me = bpy.data.meshes.new('vbody'); bm.to_mesh(me); body = bpy.data.objects.new('vbody', me); bpy.context.collection.objects.link(body)
    body.data.materials.append(m_body); sd = body.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = 1
    for pl in body.data.polygons: pl.use_smooth = True
    parts.append(body)
    parts.append(box((.012, .045, .27), (.036, 0, Hb + .06), m_neck, .004))                    # neck and fingerboard
    parts.append(box((.008, .04, .2), (.045, 0, Hb - .06), m_neck, .002))
    parts.append(cyl(.02, .02, (.035, 0, Hb + .2), m_neck, rot=(0, math.pi / 2, 0)))           # the scroll
    parts.append(box((.03, .03, .04), (.03, 0, Hb + .175), m_neck, .006))
    hole = mat('fhole', (.01, .005, .003), rough=.9)
    for sy in (-1, 1): parts.append(box((.004, .006, .07), (.035, sy * .04, Hb * .47), hole, .002, rot=(.15 * sy, 0, 0)))
    parts.append(box((.012, .05, .02), (.042, 0, Hb * .42), mat('bridge', (.85, .75, .55), rough=.6), .002))
    for k in range(4): parts.append(cyl(.0008, Hb * .75, (.05, -.0075 + .005 * k, Hb * .55), mat('string', (.85, .85, .8), metal=1, rough=.3), verts=6))
    parts.append(box((.012, .045, .07), (.033, 0, Hb * .12), m_neck, .004))                    # the tailpiece
    for o in parts: o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = (s_, s_, s_)
    return parts

def build():
    s = reset(); T = gen_textures()
    wall = mat('wall', (.08, .22, .22), rough=.8, tex=T['damask'], scale=.75, amt=.45, sheen=.35, bump=.12)
    wood = mat('wood', (.18, .09, .05), rough=.35, tex=T['woodv'], scale=.9, amt=.45, coat=.55)
    trim = mat('trim', (.12, .06, .03), rough=.35, tex=T['woodv'], scale=1.2, amt=.4, coat=.5)
    floor = mat('floor', (.2, .11, .05), rough=.3, tex=T['planks'], scale=.32, amt=.55, coat=.6, bump=.15)
    ceil = mat('ceil', (.7, .68, .6), rough=.9, tex=T['plaster'], scale=.5, amt=.2)
    brass = mat('brass', (.75, .52, .2), metal=1, rough=.25, tex=T['scratch'], scale=3, amt=.15)
    spruce = mat('spruce', (.55, .25, .08), rough=.25, coat=.8); ebony = mat('ebony', (.03, .02, .02), rough=.3, coat=.6)
    ivory = mat('ivory', (.92, .9, .82), rough=.3, coat=.4); black = mat('black', (.02, .02, .02), rough=.3, coat=.6)
    rug = mat('rug', (.12, .28, .3), rough=.95, sheen=.5, tex=T['nap'], scale=1.2, amt=.35)
    wax = mat('wax', (.9, .86, .74), rough=.5); flame = mat('flame', (1, .7, .3), emit=((1, .6, .2), 30))
    room_shell(W, D, Hh, wall, wood, floor, ceil, trim, dado=1.0, rail=2.5)
    box((2.6, 2.4, .016), (0, 0, .008), rug, 0)
    # ---------------------------------------------------------------- ahead: the player piano
    FY = D / 2
    pn = [box((1.5, .6, 1.3), (0, FY - .32, .65), wood, .02), box((1.6, .65, .05), (0, FY - .32, 1.32), wood, .02), box((1.4, .35, .08), (0, FY - .72, .72), wood, .01)]
    for k in range(36): pn.append(box((.034, .14, .02), (-.63 + k * .036, FY - .8, .77), ivory, .002))
    for k in range(36):
        if k % 7 in (0, 3): continue
        pn.append(box((.02, .09, .03), (-.615 + k * .036, FY - .76, .79), ebony, .002))
    pn.append(box((.75, .02, .35), (0, FY - .63, 1.05), mat('rollglass', (.85, .85, .8), rough=.1, transmission=.5), .004))
    for sx in (-1, 1):                                                  # 25 Dec 2026: a cabinet upright, not a crate
        pn.append(lathe([(.05, 0), (.06, .03), (.035, .08), (.05, .2), (.03, .32), (.045, .5), (.04, .62), (.055, .66)], (sx * .68, FY - .86, 0), wood, segs=16))   # turned console legs
        pn.append(box((.06, .36, .14), (sx * .73, FY - .72, .8), wood, .015))                                   # cheek blocks at the ends of the keys
        pn += PF.panel_case((.3, .02, .42), (sx * .55, FY - .63, .86), 0, wood, cols=1, rows=1, cornice=0, plinth=0)[1:]     # raised panels either side of the roll window
        pn.append(cyl(.012, .16, (sx * .55, FY - .72, 1.0), brass, rot=(math.pi / 2, 0, 0)))                   # swing-arm candle sconces
        pn.append(lathe([(.03, 0), (.012, .02), (.012, .05)], (sx * .55, FY - .8, .99), brass, segs=12)); pn.append(cyl(.011, .12, (sx * .55, FY - .8, 1.1), ivory, verts=10))
    pn += PF.panel_case((1.3, .02, .5), (0, FY - .63, .14), 0, wood, cols=3, rows=1, cornice=0, plinth=0)[1:]               # the lower front, in three panels
    pn.append(box((1.56, .7, .1), (0, FY - .34, .05), wood, .015))                                                # the plinth
    pn.append(box((1.5, .05, .2), (0, FY - .66, .97), wood, .01, rot=(-.25, 0, 0)))                               # the fallboard, folded back over the keys
    pn.append(box((.7, .02, .28), (0, FY - .69, 1.0), wood, .006, rot=(-.2, 0, 0)))                               # the music desk
    for q in (-.1, 0, .1): pn.append(box((.035, .14, .015), (q, FY - .72, .06), brass, .006, rot=(.15, 0, 0)))    # three pedals
    hot('piano', *pn); anchor('a-roll', (.7, .02, .3), (0, FY - .65, 1.05))
    hot('sheet', box((.45, .02, .3), (0, FY - .58, 1.45), mat('sheetm', (.92, .9, .84), rough=.9), .002, rot=(.2, 0, 0)))
    for k, sx in enumerate((-.6, .6)):
        cs = [lathe([(.05, 0), (.04, .02), (.012, .05), (.012, .22), (.03, .24)], (sx, FY - .3, 1.345), brass), cyl(.012, .16, (sx, FY - .3, 1.66), wax), sph(.009, (sx, FY - .3, 1.76), flame, (1, 1, 2.2))]
        point((sx, FY - .32, 1.78), 3, (1, .6, .28), .01); lamp_at('candle', (sx, FY - .3, 1.76), 1); hot('candle%d' % (k + 1), *cs)
    hot('stool', *HP.piano_stool(0, FY - 1.15, mat('stoolv', (.3, .05, .08), rough=.85, sheen=.8, tex=T['nap'], scale=4, amt=.3), wood, brass))
    # ---------------------------------------------------------------- right: the gramophone on the record cabinet
    RX = W / 2
    rc = [box((.55, .9, .85), (RX - .3, -.2, .43), wood, .02)]
    for k in range(10): rc.append(box((.4, .012, .3), (RX - .35, -.55 + k * .075, .55), black, .001))
    hot('records', *rc)
    gr = [box((.45, .45, .2), (RX - .3, -.2, .97), wood, .02), cyl(.18, .01, (RX - .3, -.2, 1.08), black), cyl(.012, .3, (RX - .2, -.1, 1.18), brass, rot=(0, .6, 0))]
    gr.append(cyl(.03, .5, (RX - .25, -.2, 1.35), brass, rot=(0, -.5, 0), r2=.08)); gr.append(lathe([(.035, 0), (.06, .2), (.13, .42), (.28, .58), (.34, .62), (.35, .63)], (RX - .38, -.2, 1.42), horn_brass(), rot=(1.05, 0, -.85)))   # the horn opens into the room at three-quarters, tipped up, so you see into the bell and its flare (21 Dec 2026, Marie: it faced the wall)
    hot('gramophone', *gr)
    # ---------------------------------------------------------------- behind: the door, the pedal harp
    BY = -D / 2
    door(BY, 'x', 0, .95, 2.2, wood, trim, brass, 'door')
    # a concert pedal harp (21 Dec 2026, Marie: the old one read as nothing like a harp, almost upside down). Seen side on: the column stands
    # straight up at the front; the soundbox leans from the foot of the column up and back to meet the neck; the neck curves along the top
    # from the column's crown to the soundbox; strings run straight down from the neck to the soundboard, longest by the column (the bass)
    gold = mat('gold', (.78, .58, .24), metal=1, rough=.22); hy = BY + .55; x0 = -1.78
    hp = [box((.5, .3, .14), (x0 + .25, hy, .07), wood, .02)]                                    # the pedestal, pedals along its front
    for k in range(7): hp.append(box((.025, .06, .012), (x0 + .04 + k * .07, hy - .17, .03), gold, .003))
    hp.append(cyl(.035, 1.6, (x0, hy, .14 + .8), gold, verts=24))                                 # the column
    hp.append(lathe([(.06, 0), (.07, .04), (.05, .1), (.075, .16), (.0, .2)], (x0, hy, 1.72), gold, segs=24))   # its crown
    # the soundbox: a tapered box from the column's foot up to the neck, leaning back
    import math as _m
    sb0, sb1 = Vector((x0 + .06, hy, .2)), Vector((x0 + .7, hy, 1.46)); L_ = (sb1 - sb0).length; ang = _m.atan2(sb1.x - sb0.x, sb1.z - sb0.z)
    bpy.ops.mesh.primitive_cone_add(radius1=.17, radius2=.045, depth=L_, vertices=4, location=(sb0 + sb1) / 2, rotation=(0, ang, _m.pi / 4))
    sbx = bpy.context.active_object; sbx.rotation_mode = 'ZYX'; sbx.rotation_euler = (0, ang, _m.pi / 4)   # spin the square section first, then lean it
    sbx.scale = (1, .6, 1); sbx.data.materials.append(wood); hp.append(sbx)
    # the neck: a swept S from the crown down, up over a crest, and down onto the top of the soundbox
    pts = [(x0, 1.66), (x0 + .14, 1.56), (x0 + .32, 1.66), (x0 + .5, 1.62), (x0 + .66, 1.52), (x0 + .72, 1.45)]
    cu = bpy.data.curves.new('neck', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .03; cu.bevel_resolution = 3
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for q, (x, z) in zip(sp.points, pts): q.co = (x, hy, z, 1)
    sp.order_u = 4; sp.use_endpoint_u = True
    nk = bpy.data.objects.new('neck', cu); bpy.context.collection.objects.link(nk); nk.data.materials.append(gold); hp.append(nk)
    def neck_z(x):
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            if xa <= x <= xb: return za + (zb - za) * (x - xa) / (xb - xa)
        return pts[-1][1]
    gut, red, blue = mat('gut', (.86, .8, .66), rough=.35), mat('sred', (.6, .06, .06), rough=.3), mat('sblue', (.08, .12, .45), rough=.3)
    for k in range(30):
        x = x0 + .07 + k * .02; zb = sb0.z + (x - sb0.x) / (sb1.x - sb0.x) * (sb1.z - sb0.z) + .04; zt = neck_z(x) - .03
        if zt - zb < .06: continue
        hp.append(cyl(.0022, zt - zb, (x, hy, (zb + zt) / 2), red if k % 7 == 0 else blue if k % 7 == 3 else gut, verts=6, bevel=0))
    hot('harp', *hp)
    # ---------------------------------------------------------------- left: the portraits, the instrument shelves, the cello, the stand
    LX = -W / 2
    gilt = mat('gilt', (.7, .5, .2), metal=.9, rough=.3)
    for k, (yc, f, n) in enumerate(((-1.3, 'ghost-petunia-normal.png', 'pp'), (0, 'ghost-atticus-tip.png', 'an'), (1.3, 'ghost-petunia-sleepy.png', 'cp'))):
        p = os.path.join(HERE, 'music-portrait-%s.png' % n)      # Marie's ghost portraits, as the room already had them (tools/rooms_art7.py)
        frame_pic(p, .42, .53, (LX + .03, yc, 2.45), (math.pi / 2, 0, math.pi / 2), gilt, name='por-' + n, border=.05)
    for z in (1.6, 1.05):
        box((.3, 2.6, .03), (LX + .15, 0, z), wood, .006)
        for sy in (-1.2, 1.2): box((.25, .03, .12), (LX + .13, sy, z - .07), brass, .004)
    hot('violin', *violin((LX + .16, -1.05, 1.62), 1.0, spruce, ebony, rot=(0, 0, 0)))
    import props_instruments as PI           # 25 Dec 2026: the wall of instruments modelled properly (Marie: the horn didn't read as one)
    silver = mat('silver', (.8, .8, .82), metal=1, rough=.15); nickel = mat('nickel', (.72, .72, .7), metal=1, rough=.22)
    vellum = mat('vellum', (.88, .82, .68), rough=.7, bump=.4); pearl = mat('pearl', (.9, .88, .84), rough=.15, coat=.8)
    gut = mat('gut', (.85, .8, .7), metal=.3, rough=.3); leather = mat('leather', (.1, .05, .03), rough=.6)
    cpaper = mat('cpaper', (.45, .05, .06), rough=.55); steel = mat('steel', (.7, .72, .74), metal=1, rough=.2)
    clay = mat('terracotta', (.6, .32, .2), rough=.5, coat=.3); ribbon = mat('ribbon', (.5, .05, .1), rough=.5, sheen=.6)
    hot('flute', *PI.flute(-.78, -.12, LX + .03, 1.72, silver), *[cyl(.006, .05, (LX + .025, yy, 1.715), wood, rot=(0, math.pi / 2, 0)) for yy in (-.65, -.25)])
    hot('horn', *PI.french_horn((LX, .3, 1.84), brass, nickel, wood))
    hot('concertina', *PI.concertina((LX + .17, .95, 1.615), wood, leather, cpaper, ivory, black, nickel))
    hot('banjo', *PI.banjo((LX, -1.08, 1.29), wood, nickel, vellum, ebony, pearl, gut))
    hot('tambourine', *PI.tambourine((LX, -.6, 1.31), wood, vellum, brass, ribbon))
    hot('saw', *PI.saw((LX + .05, .3, 1.065), steel, spruce, mat('hair', (.9, .88, .8), rough=.6)))
    hot('ocarina', *PI.ocarina((LX + .17, 1.0, 1.065), clay, black, None))
    hot('cello', *violin((LX + .32, -.3, .12), 2.4, spruce, ebony, rot=(0, -.12, 0)))
    ms = [lathe([(.15, 0), (.02, .05), (.015, 1.2)], (LX + .7, 1.9, 0), black), box((.03, .45, .32), (LX + .7, 1.9, 1.3), black, .005, rot=(0, -.3, 0)),
          box((.01, .38, .26), (LX + .71, 1.9, 1.32), mat('score', (.92, .9, .84), rough=.9), 0, rot=(0, -.3, 0))]
    hot('stand', *ms)
    area((0, 0, Hh - .1), 140, 3.8, (1, .82, .64))
    gas_sconce((RX - .02, 1.3, 2.0), (-1, 0), brass, mat('globe', (.95, .92, .85), rough=.25, transmission=.7, emit=((1, .8, .55), 4)))
    s.render.use_freestyle = False
    return s

if __name__ == '__main__':
    quick = '--quick' in sys.argv; faces = [a for a in sys.argv[1:] if a in FACES] or None
    s = build()
    if quick:
        import room3d; room3d.OUT = '/home/claude/scratch/q'; os.makedirs(room3d.OUT, exist_ok=True); room3d.FACE = 412; s.render.resolution_x = s.render.resolution_y = 412
    if '--hot-only' in sys.argv: hot_only(ROOM, EYE)
    else: render_room(ROOM, EYE, faces, samples=16 if quick else 40)
