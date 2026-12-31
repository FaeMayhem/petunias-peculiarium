"""The inside of the electric icebox (31 Dec 2026; Marie chose an electric one of about 1930, and wants what is in it to change "a couple of times a week"): three pictures, one for each set of contents, for the 3D kitchen's
icebox card, and a real 3D model of each new thing to turn in your hand. The things that were in the oak icebox come from tools/props_icebox.py, whose script is run here up to its own picture.

    python3 tools/props_fridge.py            assets/rooms/icebox-electric-0.webp, -1, -2, and where each thing is in them (printed; it goes into KITCHEN.ice in assets/house3d/house.js by itself)
    python3 tools/props_fridge.py glb        assets/3d/ice-<new thing>.glb
The heart is always on the second shelf: the sampler says so.
"""
import sys, os, math, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE)
GLB = 'glb' in sys.argv; sys.argv = sys.argv[:1]; os.environ.pop('PEC_ICE_GLB', None)
src = open(os.path.join(HERE, 'props_icebox.py'), encoding='utf-8').read(); exec(compile(src[:src.index("lamp_glow((0")], 'props_icebox.py', 'exec'))
import bpy, numpy as np, mathutils
from mathutils import Vector, Matrix
import roombake as RB, props_spreads as SP, props_china as CH, props_glass as GL, props_medium as PM, props_hearth as H, sdf3d as SD, props_eyes as PE, props_icefood as IF
os.makedirs(RB.TEX if hasattr(RB, 'TEX') else '/tmp/room3d-tex', exist_ok=True)

# ---- the old things, each as a group; the oak and the zinc go
SKIP = {'zinc', 'rack', 'oak', 'water'}; G = {k: [] for k in ITEMS}; bpy.context.view_layer.update()
for o in list(bpy.context.scene.objects):
    if o.type not in ('MESH', 'CURVE', 'FONT') or getattr(o, 'is_shadow_catcher', False): continue
    c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
    if any(ms.material and ms.material.name.split('.')[0] in SKIP for ms in o.material_slots) or c.z > 1.2 or abs(c.x) > W / 2 - .01: bpy.data.objects.remove(o); continue
    G[min(ITEMS, key=lambda n: (Vector(ITEMS[n]) - c).length)].append(o)
for o in G.pop('ice'): bpy.data.objects.remove(o)
FLOOR = {'milk': (.18, 0, .86), 'butter': (.3, -.04, .84), 'heart': (-.24, -.06, .432), 'cheese': (-.05, .08, .432), 'eggs': (.07, 0, .432), 'oysters': (.24, 0, .432), 'brain': (-.22, 0, .01), 'eyes': (0, 0, .01), 'hand': (.17, .0, .012), 'lemon': (.31, -.05, .01)}      # what each stands on

# ---- the new ones, made at the origin
T_ = SP.gen_textures(); w = CH.ware(); M = lambda n, c, **k: bpy.data.materials.get(n) or R.mat(n, c, **k); flesh = SP.coloured('coldflesh', .32, .5); C, mix, nz = SP.C, SP.mix, SP.nz
en = M('fridgewhite', (.86, .87, .85), rough=.14, coat=.8); navy = M('enamelblue', (.03, .06, .2), rough=.2, coat=.7); alu = M('alutray', (.6, .61, .62), metal=.95, rough=.34, tex=T_['scratch'], scale=5, amt=.2); icem = M('icecube', (.8, .9, .94), rough=.12, coat=1.); muslin = M('footmuslin', (.8, .75, .62), rough=.95, sheen=.3, tex=T_['nap'], scale=9, amt=.3); twine = M('stringm', (.55, .44, .26), rough=.95)
def trays():
    o = []
    for k in range(2): o += SP.tray((0, 0, .062 * k), 0, .24, .2, alu, .036) + [box((.05, .012, .014), (0, -.108, .062 * k + .022), alu, .003)] + [box((.034, .036, .026), (-.095 + .038 * i, -.066 + .044 * j, .062 * k + .02), icem, .005) for i in range(6) for j in range(4)]
    return o
def cod():
    def f(P):
        d = SD.ell(P, (0, 0, .045), (.095, .042, .045)); d = SD.U(d, SD.ell(P, (-.07, 0, .036), (.045, .026, .024)), .03); d = SD.S(d, SD.ell(P, (-.105, 0, .034), (.034, .03, .0065)), .004); d = SD.S(d, SD.ell(P, (.02, -.043, .05), (.012, .006, .03)), .008); d = SD.U(d, SD.cap(P, (-.07, 0, .012), (-.075, 0, -.004), .004, .002), .004); return np.maximum(d, P[..., 0] - .055)
    def col(P, N): c = mix(C(.33, .3, .19), C(.7, .67, .56), np.clip((.05 - P[:, 2]) * 28 + .3 * nz(P, 40, 1), 0, 1)); c = mix(c, C(.16, .14, .08), np.clip(nz(P, 75, 4) * 4 - .8, 0, .7) * (P[:, 2] > .05)); return mix(c, C(.5, .1, .08), (P[:, 0] > .0515) * .9)
    o = SP.sculpt(f, (-.13, -.055, -.012), (.065, .055, .1), flesh, 2600, .0035, 'turned-cod', col); e = [PM.ico(.0125, (-.047, s * .031, .062), M('codeye', (.75, .72, .5), rough=.1, coat=1.), 2, (1, .5, 1)) for s in (-1, 1)] + [PM.ico(.0062, (-.049, s * .037, .063), M('codpupil', (.01, .01, .01), rough=.08, coat=1.), 2, (1, .5, 1)) for s in (-1, 1)]
    return CH.plate((0, 0, 0), .125, w, segs=36) + PM.place([o] + e, (.01, 0, .017), .35)
def beets():
    out = [(0, 0, 1), (.05, 0, 1), (.056, .007), (.056, .125), (.045, .143), (.043, .152), (.048, .16, 1), (.045, .16, 1)]; o = [GL.turn(out, (0, 0, 0), SP.GL.glass_m('clearglass-jar', (.8, .87, .85)), 32, 3, 'turned-jar'), GL.drink(out, .13, (0, 0, 0), M('beetbrine', (.13, .004, .03), rough=.12, coat=.6), .005, .008, 3, 32), GL.turn([(.049, .154, 1), (.05, .158), (.05, .172), (.04, .176, 1), (0, .176, 1)], (0, 0, 0), M('jarlid', (.5, .38, .14), metal=.7, rough=.35), 28, 1, 'turned-lid')]
    for k in range(10): a = k * .7; o += PM.place([GL.turn([(0, 0, 1), (.018, 0, 1), (.0185, .002), (0, .003, 1)], (0, 0, 0), M('pickleface', (.3, .012, .07), rough=.15, coat=.7), 12, 1, 'turned-pickle')], (.0497 * math.cos(a), .0497 * math.sin(a), .03 + .0095 * k), a, (0, math.pi / 2 - .15, 0))
    return o
def foot():
    def f(P):
        d = SD.cap(P, (.07, 0, .035), (-.045, .004, .026), .032, .03); d = SD.U(d, SD.ell(P, (-.06, .004, .022), (.045, .036, .021)), .025); d = SD.U(d, SD.cap(P, (.075, 0, .03), (.082, 0, .095), .03, .031), .022)
        for k, (y, r) in enumerate(((-.02, .0135), (-.004, .0105), (.009, .0095), (.02, .009), (.03, .008))): d = SD.U(d, SD.cap(P, (-.085, y, .018), (-.108 + .006 * k, y, .015), r, r * .92), .008)
        return d + .0016 * np.sin(P[..., 0] * 210 + P[..., 2] * 260 + P[..., 1] * 60)
    o = SP.sculpt(f, (-.14, -.055, -.01), (.13, .06, .14), muslin, 3000, .0035, 'turned-foot'); return [o, PM.torus(.033, .0024, (.081, 0, .108), twine, seg=28, minor=6), plane_('THURSDAY')]
def plane_(t):
    p = R.label_png(t, bg=(232, 224, 200), fg=(50, 40, 30), w=300, h=90); return R.plane_img(p, .075, .024, (.0, -.034, .066), (math.radians(38), 0, 0), name='thu', rough=.85)
def jelly():
    m = M('redjelly', (.42, .02, .03), rough=.05, coat=1., transmission=.35); f = lambda a, k: 1 + k * np.abs(np.cos(a * 6)) ** .7; s = lambda r, z, k: (lambda a: (r * f(a, k), z)); o = SP.radial([s(.012, .1, 0), s(.03, .1, .05), s(.042, .095, .12), s(.05, .06, .14), s(.054, .055, .04), s(.062, .05, .13), s(.07, .008, .14), s(.069, .0, .14)], 72, m, 'turned-jelly'); return CH.plate((0, 0, 0), .115, w, segs=36) + PM.place([o], (0, 0, .0085))
def tongue():
    f = lambda P: SD.U(SD.U(SD.cap(P, (.08, 0, .036), (.0, 0, .042), .036, .034), SD.cap(P, (0, 0, .042), (-.085, .012, .024), .034, .018), .02), SD.ell(P, (.09, 0, .03), (.03, .04, .028)), .015)
    o = SP.sculpt(f, (-.12, -.05, -.004), (.13, .055, .09), flesh, 2400, .004, 'turned-tongue', lambda P, N: mix(mix(C(.55, .23, .2), C(.36, .11, .1), .4 + nz(P, 42, 2)), C(.68, .46, .4), np.clip(nz(P, 210, 5) * 2.4, 0, .6) * (N[:, 2] > .2))); return CH.plate((0, 0, 0), .145, w, segs=36) + PM.place([o], (.0, 0, .012), .25)
def kidneys():
    f = lambda P: SD.S(SD.ell(P, (0, 0, .0), (.036, .023, .019)), SD.ell(P, (0, -.028, 0), (.014, .014, .03)), .01); o = SP.dish((0, 0, 0), .095, .055, en, navy, .6, 34)
    for k, (x, y, z, a) in enumerate(((-.03, -.018, .03, .4), (.034, -.012, .03, 2.2), (0, .034, .031, 1.2), (.004, -.004, .054, 3.6))): o += PM.place([SP.sculpt(f, (-.045, -.03, -.025), (.045, .03, .025), flesh, 420, .004, 'turned-kidney', lambda P, N, k=k: mix(C(.24, .06, .045), C(.12, .025, .025), .45 + nz(P, 50, k)))], (x, y, z), a, (.2 * (k % 2), .15, 0))
    return o
def soup():
    gran = M('graniteware2', (.1, .17, .27), rough=.25, coat=.6, tex=T_['plaster'], scale=9, amt=.7); r, h = .105, .125; o = SP.pot((0, 0, 0), r, h, gran, en, M('soupbroth', (.34, .15, .04), rough=.12), .1)
    return o + [GL.turn([(r * 1.05, h + .004, 1), (r * 1.06, h + .01), (r * .7, h + .028), (.016, h + .036, 1), (.013, h + .046), (.022, h + .058), (0, h + .063, 1)], (0, 0, 0), gran, 36, 2, 'turned-lid')]
def bottle():
    P_ = [(0, 0, 1), (.034, 0, 1), (.037, .006), (.037, .15), (.03, .185), (.0145, .215), (.0135, .255), (.0165, .258), (.0165, .272, 1), (.011, .272, 1)]; g = GL.glass_m('greenglass-beer', (.1, .3, .13)); o = [GL.turn(P_, (0, 0, 0), g, 32, 3, 'turned-bottle'), GL.drink(P_, .19, (0, 0, 0), M('gingerbeer', (.3, .26, .08), rough=.1, coat=.5), .004, .008, 3, 30), GL.cork(.0105, (0, 0, .272), M('corkm', (.42, .26, .13), rough=.9), .014)]
    return o + [CH.tube([(-.0165, 0, .25), (-.014, 0, .28), (0, 0, .2885), (.014, 0, .28), (.0165, 0, .25)], [.0012] * 2, twine, 5, 'tube-tie'), CH.tube([(0, -.0165, .25), (0, -.014, .28), (0, 0, .2888), (0, .014, .28), (0, .0165, .25)], [.0012] * 2, twine, 5, 'tube-tie'), PM.torus(.0168, .0014, (0, 0, .25), twine, seg=20, minor=5)]
NEW = {f.__name__: f for f in (trays, cod, beets, foot, jelly, tongue, kidneys, soup, bottle)}
PE.GLB = GLB
for o in [o for o in G['oysters'] if any(m.material and m.material.name.split('.')[0] == 'oyster' for m in o.material_slots)]: G['oysters'].remove(o); bpy.data.objects.remove(o)
G['oysters'] += PE.oysters((.24, 0, .436))
for o in G['oysters']:                                # the oysters' jar had the same murky brine
    for ms in o.material_slots:
        k = ms.material.name.split('.')[0] if ms.material else ''
        if k == 'brine': ms.material = PE.clear('oysterbrine', (.42, .45, .33), .2)
        elif k == 'glass': ms.material = PE.glass()
for o in G['eyes']: bpy.data.objects.remove(o)      # the old jar of eyes (31 Dec: "don't look right"): made again in props_eyes.py
NEW['eyes'] = PE.jar_of_eyes
for k, f in NEW.items(): G[k] = f(); FLOOR[k] = (0, 0, 0)
for k in ('heart', 'brain', 'hand'):                  # made again (Marie, 31 Dec: "Heart, brain and hand could use work"); their models come from props_icefood.py glb
    for o in G[k]: bpy.data.objects.remove(o)
    G[k] = [] if GLB else IF.SPECIMENS[k](); FLOOR[k] = (0, 0, 0)
bpy.context.view_layer.update()
allo = {o for v in G.values() for o in v}
if GLB:
    for k in (os.environ['PEC_ONE'].split(',') if os.environ.get('PEC_ONE') else [*NEW, 'oysters']):
        for o in allo: o.hide_render = o not in G[k]
        export_glb('assets/3d/ice-%s.png' % k)
    sys.exit()

# ---- the box: white enamel, a freezing box hung at the top left, wire shelves
gask = M('gasket', (.03, .03, .03), rough=.7); wire = M('wireshelf', (.6, .61, .62), metal=1., rough=.25); L = .72; case = [box((L + .04, .02, 1.3), (0, Dp / 2 + .01, .62), en, .004), box((.02, Dp, 1.3), (-L / 2 - .01, 0, .62), en, .004), box((.02, Dp, 1.3), (L / 2 + .01, 0, .62), en, .004), box((L, Dp, .02), (0, 0, -.01), en, .004), box((L, Dp, .02), (0, 0, 1.25), en, .004)]
for (a, b, x, z) in ((.075, 1.42, -L / 2 - .045, .62), (.075, 1.42, L / 2 + .045, .62), (L + .1, .075, 0, 1.293), (L + .1, .075, 0, -.053)): case += [box((a, .05, b), (x, -Dp / 2 - .02, z), en, .016)]
for (a, b, x, z) in ((.016, 1.27, -L / 2 - .004, .62), (.016, 1.27, L / 2 + .004, .62), (L, .016, 0, 1.252), (L, .016, 0, -.012)): case.append(box((a, .02, b), (x, -Dp / 2 - .05, z), gask, .006))
for z in (.42, .82):
    case += [R.cyl(.0032, L - .01, (0, -Dp / 2 + .012 + k * .0415, z), wire, rot=(0, math.pi / 2, 0), verts=8, bevel=0) for k in range(11)] + [R.cyl(.005, Dp - .02, (x, 0, z - .007), wire, rot=(math.pi / 2, 0, 0), verts=8, bevel=0) for x in (-L / 2 + .012, 0, L / 2 - .012)] + [R.cyl(.0055, L - .01, (0, -Dp / 2 + .012, z + .012), wire, rot=(0, math.pi / 2, 0), verts=8, bevel=0)]
ex, ez = -.175, 1.03; case += [box((.33, .34, .012), (ex, .02, ez), en, .004), box((.33, .34, .012), (ex, .02, ez + .19), en, .004), box((.012, .34, .19), (ex - .16, .02, ez + .095), en, .004), box((.012, .34, .19), (ex + .16, .02, ez + .095), en, .004), box((.33, .01, .19), (ex, .19, ez + .095), en, .002)] + [box((.004, .32, .17), (ex + .169, .02, ez + .095), M('frost', (.9, .94, .96), rough=.9), .001)] + [R.cyl(.007, .32, (ex, .02 - .165, ez + .006 + .18 * k), en, rot=(0, math.pi / 2, 0), verts=10, bevel=0) for k in (0, 1)]
T1, S2, B0 = .828, .428, .001; SETS = [                          # the left of the top shelf stays empty in all three: the page stands the leftovers there (props_icefood.py)
    {'trays': (ex, .0, ez + .008), 'milk': (.06, .02, T1), 'butter': (.25, -.02, T1), 'heart': (-.225, -.04, S2), 'cheese': (-.04, .06, S2), 'eggs': (.09, .0, S2), 'oysters': (.27, .0, S2), 'brain': (-.235, 0, B0), 'eyes': (-.05, 0, B0), 'hand': (.17, .05, B0), 'lemon': (.29, -.12, B0)},
    {'trays': (ex, .0, ez + .008), 'beets': (.09, .02, T1), 'milk': (.26, .0, T1), 'heart': (-.225, -.04, S2), 'cod': (.07, .0, S2), 'lemon': (.28, -.06, S2), 'soup': (-.225, .02, B0), 'tongue': (.025, -.03, B0), 'foot': (.232, .03, B0)},
    {'trays': (ex, .0, ez + .008), 'bottle': (.05, .02, T1), 'milk': (.27, .02, T1), 'heart': (-.225, -.04, S2), 'jelly': (.03, .0, S2), 'kidneys': (.255, .0, S2), 'eyes': (-.28, 0, B0), 'brain': (-.095, 0, B0), 'hand': (.18, .0, B0)}]
s = bpy.context.scene; base = {o: o.matrix_world.copy() for o in allo}
for o in allo:
    if o.parent: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
lamp_glow((0, -.45, .9), 3, (.9, .95, 1.), .3); OUT = []; only = os.environ.get('PEC_SET')
for n, st in enumerate(SETS):
    if only and str(n) != only: continue
    for k, objs in G.items():
        for o in objs:
            o.hide_render = k not in st
            if k in st: o.matrix_world = Matrix.Translation(Vector(st[k]) - Vector(FLOOR[k])) @ base[o]
    bpy.context.view_layer.update(); s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 64)); f = 'assets/rooms/icebox-electric-%d.png' % n
    hid = [o for o in allo if o.hide_render]
    for o in hid: bpy.context.collection.objects.unlink(o) if o.name in bpy.context.collection.objects else None
    shoot(s, os.path.join(ROOT, f), elev=4, anchor='center', target=((900, 1300), (12, 12, 888, 1288)), key=1.5)
    from bpy_extras.object_utils import world_to_camera_view as wc
    rows = []
    for k in st:
        dg = bpy.context.evaluated_depsgraph_get(); P_ = []
        for o in G[k]: ev = o.evaluated_get(dg); me = ev.to_mesh(); P_ += [wc(s, s.camera, o.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
        x = [p.x * 900 for p in P_]; y = [(1 - p.y) * 1300 for p in P_]; pad = 6; rows.append([k, [round(min(x) - pad), round(min(y) - pad), round(max(x) + pad), round(max(y) + pad)]])
    OUT.append(rows)
    for o in hid:
        if o.name not in bpy.context.collection.objects: bpy.context.collection.objects.link(o)
    for l in [o for o in s.objects if o.type == 'CAMERA' or getattr(o, 'is_shadow_catcher', False)]: bpy.data.objects.remove(l)
    im = Image.open(os.path.join(ROOT, f)).convert('RGBA'); bg = Image.new('RGBA', im.size, (239, 228, 204, 255)); bg.alpha_composite(im); bg.convert('RGB').save(os.path.join(ROOT, f[:-4] + '.webp'), quality=86, method=6); os.remove(os.path.join(ROOT, f)); print('ICE', json.dumps(rows), flush=True)
if not only:
    p = os.path.join(ROOT, 'assets/house3d/house.js'); t = open(p, encoding='utf-8').read(); t2 = re.sub(r"  ice: \[.*?\]\n\};", lambda m: '  ice: [\n' + ',\n'.join('    ' + json.dumps(r).replace('"', "'") for r in OUT) + ']\n};', t, count=1, flags=re.S); assert t2 != t or 'ice: [\n' in t; open(p, 'w', encoding='utf-8').write(t2)
