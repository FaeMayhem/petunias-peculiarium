"""The inside of Celandine's ice cupboard, 1871 (2 Jan 2027, Marie: "The icebox is not openable in Celandine's kitchen, and it should be, with dishes appropriate to the era"): two pictures, one for each set of contents, for the
card in her 3D kitchen, and a model of each new thing to turn in your hand. It borrows the electric icebox's script (tools/props_fridge.py) for what the two have in common: nothing here has a tin lid, a bottle top or a lemon.

    python3 tools/props_icecup.py            assets/rooms/icecup-0.webp, icecup-1.webp; where each thing is goes into CUP.sets in assets/house3d/house.js by itself
    python3 tools/props_icecup.py glb        assets/3d/ice-<new thing>.glb
"""
import sys, os, math, json, re
HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE_); WANT = 'glb' in sys.argv; only = os.environ.get('PEC_SET')
src_ = open(os.path.join(HERE_, 'props_fridge.py'), encoding='utf-8').read(); src_ = src_.replace('__file__', repr(os.path.join(HERE_, 'props_fridge.py'))); exec(compile(src_[:src_.index("PE.GLB = GLB")], 'props_fridge.py', 'exec')); GLB = WANT
import props_victorian as PVI
for o in [o for v in G.values() for o in v]: bpy.data.objects.remove(o)
G.clear(); rnd = random.Random(1871) if 'random' in globals() else __import__('random').Random(1871)
red = M('redware', (.3, .095, .035), rough=.28, coat=.6, tex=T_['plaster'], scale=5, amt=.35); dkg = M('redglaze', (.12, .03, .014), rough=.2, coat=.8); salt = M('saltglaze', (.36, .33, .27), rough=.42, coat=.3, tex=T_['plaster'], scale=14, amt=.35); cob = M('cobalt', (.03, .06, .22), rough=.35, coat=.3); tin = M('oldtin', (.44, .44, .42), metal=.85, rough=.42, tex=T_['scratch'], scale=5, amt=.3); cream = M('creamskin', (.8, .74, .58), rough=.18, coat=.6); cloth_ = M('puddingcloth', (.62, .57, .45), rough=.95, sheen=.2, tex=T_['nap'], scale=6, amt=.35); ash = M('cupash', (.27, .165, .085), rough=.5, tex=H.upright_png(), scale=1.4, amt=.6, coat=.15); ashf = M('cupashflat', (.27, .165, .085), rough=.5, tex=T_['wood'], scale=1.4, amt=.6, coat=.15); zinc = M('zinclining', (.4, .41, .41), metal=.5, rough=.5, tex=T_['scratch'], scale=3, amt=.35)

def fowl():
    """half a cold roast fowl on a blue plate, one leg gone"""
    def f(P): d = SD.ell(P, (-.012, 0, .046), (.072, .05, .044)); d = SD.U(d, SD.ell(P, (-.04, 0, .058), (.045, .035, .034)), .02); d = SD.U(d, SD.cap(P, (.02, -.036, .04), (.07, -.03, .036), .024, .013), .016); d = SD.U(d, SD.cap(P, (.068, -.03, .036), (.104, -.03, .04), .0068, .0062), .004); d = SD.U(d, SD.ell(P, (.106, -.03, .04), (.01, .01, .009)), .004); d = SD.U(d, SD.cap(P, (-.05, -.045, .046), (-.01, -.052, .03), .013, .01), .01); return SD.S(d, SD.ell(P, (.055, .04, .05), (.05, .03, .04)), .008)
    def col(P, N): c = mix(C(.5, .24, .07), C(.24, .075, .02), np.clip(.3 + .6 * nz(P, 38, 1) + .35 * np.clip(N[:, 2], 0, 1), 0, 1)); meat = np.clip(1 - np.abs(SD.ell(P, (.055, .04, .05), (.05, .03, .04))) * 320, 0, 1); c = mix(c, C(.62, .46, .33), meat); return mix(c, C(.76, .66, .5), np.clip((P[:, 0] - .082) * 200, 0, 1))
    o = SP.sculpt(f, (-.1, -.07, -.002), (.125, .065, .1), SP.coloured('fowlskin', .22, 0 if GLB else .6), 9000, .0022, 'turned-fowl', col); return CH.plate((0, 0, 0), .135, w, segs=40) + PM.place([o], (-.005, 0, .016), .22) + [q for k, (x, y) in enumerate(((-.095, -.03), (-.082, -.055), (.07, -.085))) for q in IF.sprig((x, y, .018), 3 + k)]

def saltpork():
    """a stoneware crock, a blue bird on it, and a slab of salt pork standing out of the brine"""
    o = [GL.turn([(0, 0, 1), (.07, 0, 1), (.078, .008), (.083, .06), (.08, .115), (.076, .13), (.084, .136), (.084, .15, 1), (.074, .15, 1), (.07, .13), (.072, .1), (0, .095, 1)], (0, 0, 0), salt, 44, 3, 'turned-crock'), cyl(.0715, .002, (0, 0, .118), M('brinewater', (.25, .2, .12), rough=.06, coat=1.), verts=40, bevel=0)] + [PM.torus(.011, .005, (s * .088, 0, .1), salt, rot=(PI_ / 2, 0, 0), seg=14, minor=6) for s in (-1, 1)]
    a = lambda t, z, r=.0838: (r * math.sin(t), -r * math.cos(t), z); o += [CH.tube(CH.smooth([a(*p) for p in P], 6), [.0019, .0026, .0013], cob, 5, 'tube-bird') for P in (((-.5, .05), (-.25, .075), (.05, .078), (.28, .1)), ((-.5, .05), (-.2, .045), (.08, .055), (.28, .1)), ((.28, .1), (.36, .096), (.28, .09)), ((-.25, .066), (-.05, .09), (.05, .07)), ((-.5, .05), (-.7, .062), (-.74, .045), (-.5, .05)), ((0, .05), (.02, .03), (.2, .024), (.5, .03)))]
    def slab(P): return np.maximum(SD.box(P, (0, 0, .0), (.045, .02, .05)) if hasattr(SD, 'box') else np.maximum(np.maximum(np.abs(P[..., 0]) - .045, np.abs(P[..., 1]) - .02), np.abs(P[..., 2]) - .05), -9) + .0015 * np.sin(P[..., 0] * 120 + P[..., 2] * 60)
    def col(P, N): t = (P[:, 1] + .02) / .04; c = mix(C(.72, .58, .47), C(.5, .16, .12), np.clip(np.sin(t * 19 + P[:, 0] * 14 + nz(P, 30, 2)) * 1.5, 0, 1)); return mix(c, C(.5, .33, .18), (t < .1) * 1.)
    return o + PM.place([SP.sculpt(slab, (-.06, -.035, -.065), (.06, .035, .065), SP.coloured('saltporkmeat', .3, 0 if GLB else .5), 1600, .003, 'turned-pork', col)], (-.004, .004, .13), 1.25, (.12, .1, 0))

def milkpan():
    """a redware pan of milk with the cream risen on it, and a tin skimmer"""
    o = [GL.turn([(0, 0, 1), (.075, 0, 1), (.08, .004), (.115, .05), (.121, .055), (.12, .062, 1), (.112, .06, 1), (.078, .014), (0, .01, 1)], (0, 0, 0), red, 52, 2, 'turned-pan'), SP.radial([lambda a: (.002 + 0 * a, .0496), lambda a: (.06 + .004 * np.sin(4 * a), .0505), lambda a: (.098 + .002 * np.sin(7 * a + 1), .0502), lambda a: (.1065 + 0 * a, .0485)], 60, cream, 'turned-cream')]
    for k in range(5): a = k * 1.3; o.append(SP.radial([lambda q: (.002 + 0 * q, .0522), lambda q: (.012 + .003 * np.sin(3 * q + k), .0512)], 20, cream, 'turned-clot')); o[-1].location = (.06 * math.cos(a), .06 * math.sin(a), 0)
    sk = [GL.turn([(.0, 0, 1), (.03, .003), (.038, .009, 1), (.037, .01, 1), (.029, .0045), (0, .0015, 1)], (0, 0, 0), tin, 30, 2, 'turned-skimmer'), box((.014, .11, .0022), (0, .084, .016), tin, .0006, rot=(.18, 0, 0))] + [cyl(.0016, .0012, (.02 * math.cos(a) * q, .02 * math.sin(a) * q, .0038), M('hole', (.02, .02, .02), rough=1), verts=8, bevel=0) for q in (.5, 1.) for a in np.linspace(0, 6.28, 9)[:-1]]
    return o + PM.place(sk, (.03, .01, .056), -1.1, (.1, .05, 0))

def bundle():
    """something in a cloth, tied at the top. She says it is cheese"""
    def f(u, v):
        a = u * 2 * PI_; z = v; t = min(1, z / .6); r = .063 * math.sqrt(max(.0, 1 - ((t - .4) / .64) ** 2)) + .0 if z < .6 else (.021 - .009 * math.sin(min(1, (z - .6) / .14) * PI_ / 2) if z < .74 else .012 + .024 * ((z - .74) / .26) ** .8); r = max(r, .048 if z < .08 else 0); k = 1 + (.02 + .09 * max(0, z - .35)) * math.sin(a * 10 + 3 * z) + .03 * math.sin(a * 2 + 1); h = t * .082 if z < .6 else .082 + (z - .6) / .14 * .012 if z < .74 else .094 + (z - .74) / .26 * .036; return Vector((r * k * math.cos(a), r * k * math.sin(a) * .94, h + .002 + (.008 * math.sin(a * 3) * (z - .74) / .26 if z > .74 else 0)))
    o = [PC_._grid('turned-bundle', 70, 30, f, cloth_, thick=.0015, out=(0, 0, 0)), PM.torus(.0145, .0022, (0, 0, .092), twine, seg=22, minor=6)]; return o + [CH.tube([(.014, -.004, .092), (.03, -.02, .084), (.05, -.034, .066)], [.0012] * 3, twine, 5, 'tube-tie')]

def plumpudding():
    """a boiled pudding, cold, a wedge cut out of it"""
    import random as R_; r_ = R_.Random(5); cut = lambda x, y: abs(x - .008) * .876 + (y + .006) * .482 < 0
    def f(P): d = np.maximum(SD.ell(P, (0, 0, .03), (.068, .068, .066)), -P[..., 2]) + .0012 * np.sin(np.arctan2(P[..., 1], P[..., 0]) * 7); return np.maximum(d, -(np.abs(P[..., 0] - .008) * .876 + (P[..., 1] + .006) * .482))
    def col(P, N): return mix(C(.095, .036, .014), C(.05, .016, .007), np.clip(.5 + nz(P, 60, 1) * 1.4, 0, 1))
    o = [SP.sculpt(f, (-.08, -.08, -.004), (.08, .08, .106), SP.coloured('puddingdark', .8, 0), 6000, .0028, 'turned-pudding', col)]; rai, peel = M('raisin', (.018, .008, .01), rough=.35, coat=0 if GLB else .4), M('candiedpeel', (.5, .24, .04), rough=.3, coat=0 if GLB else .4)
    for k in range(120):                                                    # raisins and peel, standing out of the outside and the two cut faces
        a, t = r_.uniform(0, 6.283), r_.uniform(0, 1.45); x, y, z = .0675 * math.cos(a) * math.cos(t), .0675 * math.sin(a) * math.cos(t), .03 + .0655 * math.sin(t)
        if not cut(x, y): o.append(PM.ico(r_.uniform(.0032, .0052), (x, y, z), peel if k % 6 == 0 else rai, 1, (1, .8, .7), .4, k))
        h_ = r_.uniform(.004, .06); s_ = 1 if k % 2 else -1; z2 = r_.uniform(.004, .085); x2, y2 = .008 + s_ * h_ * .482, -.006 - h_ * .876
        if (x2 / .066) ** 2 + (y2 / .066) ** 2 + ((z2 - .03) / .064) ** 2 < .9: o.append(PM.ico(r_.uniform(.003, .005), (x2, y2, z2), peel if k % 5 == 0 else rai, 1, (1, .8, .7), .4, k))
    return CH.plate((0, 0, 0), .11, w, segs=40) + PM.place(o, (0, 0, .013), .3)

def cranberries():
    b = M('cranberry', (.3, .008, .018), rough=.16, coat=.8); o = [GL.turn([(0, 0, 1), (.04, 0, 1), (.043, .006), (.072, .045), (.08, .058, 1), (.076, .059, 1), (.068, .045), (.03, .01), (0, .009, 1)], (0, 0, 0), M('yellowware', (.5, .33, .12), rough=.25, coat=.6), 44, 3, 'turned-bowl')]; n = 0
    for ring, (r, z, k) in enumerate(((.058, .048, 24), (.042, .056, 18), (.026, .062, 11), (.01, .066, 5))): o += [PM.ico(.0088, (r * math.cos(i * 6.283 / k + ring), r * math.sin(i * 6.283 / k + ring), z + .004 * math.sin(i * 5.1)), b, 2, (1, .92, 1.08)) for i in range(k)]
    return o

def creamjug():
    o = [GL.turn([(0, 0, 1), (.036, 0, 1), (.04, .006), (.055, .04), (.05, .075), (.034, .1), (.04, .122, 1), (.037, .122, 1), (.031, .1), (.046, .07), (.05, .04), (0, .012, 1)], (0, 0, 0), red, 40, 3, 'turned-jug'), cyl(.0325, .002, (0, 0, .098), cream, verts=36, bevel=0), CH.tube(CH.smooth([(.038, 0, .112), (.072, 0, .104), (.076, 0, .07), (.053, 0, .045)], 6), [.0065, .0075, .006], red, 9, 'tube-handle')]; bpy.context.view_layer.update()
    for v in o[0].data.vertices:
        if v.co.z > .1 and v.co.x < -.02 and abs(v.co.y) < .02: v.co.x -= .012 * (v.co.z - .1) / .022 * (1 - abs(v.co.y) / .02)
    return PM.place(o, (0, 0, 0), .5)

PI_ = math.pi; import props_cosy as PC_
OWN = {k.__name__: k for k in (fowl, saltpork, milkpan, bundle, plumpudding, cranberries, creamjug)}; BOR = {'cod': cod, 'tongue': tongue, 'foot': foot, 'eels': PVI.jelliedeels, 'pigeonpie': PVI.pigeonpie}
if GLB:
    for k in (os.environ['PEC_ONE'].split(',') if os.environ.get('PEC_ONE') else OWN):
        objs = OWN[k](); others = [o for o in bpy.data.objects if o not in objs and o.type in ('MESH', 'CURVE', 'FONT')]
        for o in others: o.hide_render = True
        export_glb('assets/3d/ice-%s.png' % k); [bpy.data.objects.remove(o) for o in objs]; import subprocess; subprocess.run([sys.executable, 'tools/glb_slim.py', '512', 'assets/3d/ice-%s.glb' % k])
    sys.exit()
for k, f in {**OWN, **BOR}.items(): r_ = f(); G[k] = [o for o in (r_ if isinstance(r_, (list, tuple)) else [r_]) if o]
# ---- the cupboard: an ash frame, the ice's own chamber above, a zinc lining, two slatted shelves, the pipe the melt runs down
L, Dp = .72, Dp if 'Dp' in globals() else .36; case = [box((L + .04, .02, 1.3), (0, Dp / 2 + .01, .62), zinc, .004), box((.02, Dp, 1.3), (-L / 2 - .01, 0, .62), zinc, .004), box((.02, Dp, 1.3), (L / 2 + .01, 0, .62), zinc, .004), box((L, Dp, .02), (0, 0, -.01), zinc, .004), box((L, Dp, .02), (0, 0, 1.25), zinc, .004)]
for (a, b, x, z, m) in ((.085, 1.42, -L / 2 - .045, .62, ash), (.085, 1.42, L / 2 + .045, .62, ash), (L + .02, .085, 0, 1.293, ashf), (L + .02, .085, 0, -.053, ashf), (L + .01, .06, 0, .865, ashf)): case += [box((a, .05, b), (x, -Dp / 2 - .02, z), m, .008)]
case += [box((L, Dp, .016), (0, 0, .9), zinc, .003)] + [cyl(.0045, L - .02, (0, -Dp / 2 + .05 + .045 * k, .912), tin, rot=(0, PI_ / 2, 0), verts=8, bevel=0) for k in range(7)] + [PM.rod((L / 2 - .025, Dp / 2 - .03, .9), (L / 2 - .025, Dp / 2 - .03, 0), .0095, tin, 12)]
for z in (.44,): case += [box((L - .008, .034, .014), (0, -Dp / 2 + .025 + .0445 * k, z - .007), ashf, .003) for k in range(8)] + [box((.02, Dp - .01, .02), (s_ * (L / 2 - .012), 0, z - .024), ash, .003) for s_ in (-1, 1)]
for z in (.08, .78): case += [box((.03, .006, .1), (L / 2 + .045, -Dp / 2 - .047, z), M('cupbrass', (.5, .36, .15), metal=.9, rough=.4), .002)]
iceb = M('iceblock', (.78, .88, .92), rough=.08, coat=1., transmission=.82); bl = box((.4, .24, .2), (-.03, .0, 1.02), iceb, .022); [setattr(v, 'co', v.co + Vector((.006 * math.sin(v.co.z * 31 + v.co.y * 20), .006 * math.sin(v.co.x * 27), .004 * math.sin(v.co.x * 19 + v.co.y * 31)))) for v in bl.data.vertices]; case += [bl, box((.15, .17, .12), (.245, .02, .98), iceb, .02, rot=(0, .1, .3))]; wool = M('iceflannel', (.3, .045, .04), rough=1., sheen=.35, tex=T_['nap'], scale=5, amt=.4)
case.append(PC_._grid('turned-flannel', 50, 22, lambda u, v: (lambda x, y: Vector((-.03 + x + .006 * math.sin(y * 40), -.137 - .006 * math.sin(x * 33) if y < 0 else -.13 + y, 1.132 + .006 * math.sin(x * 25) + (y * 1.0 if y < 0 else 0))))((u - .5) * .43, -.075 + .28 * v), wool, thick=.006, out=(0, -1, .5)))
T1, B0 = .441, .001; SETS = [
    {'fowl': (-.2, -.02, T1), 'creamjug': (.03, .02, T1), 'cranberries': (.215, -.01, T1), 'milkpan': (-.2, .0, B0), 'bundle': (.01, -.03, B0), 'saltpork': (.225, .02, B0)},
    {'pigeonpie': (-.21, .0, T1), 'plumpudding': (.04, -.01, T1), 'creamjug': (.25, .02, T1), 'cod': (-.215, -.02, B0), 'foot': (.05, -.05, B0), 'saltpork': (.24, .03, B0)}]
s = bpy.context.scene; s.render.film_transparent = True; allo = [o for v in G.values() for o in v]; bpy.context.view_layer.update()
for o in allo:
    if o.parent: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
base = {o: o.matrix_world.copy() for o in allo}; lamp_glow((0, -.5, .7), 4, (1., .9, .72), .3); OUT = []; from bpy_extras.object_utils import world_to_camera_view as wc
for n, st in enumerate(SETS):
    if only and str(n) != only: continue
    for o in allo:
        if o.name in bpy.context.collection.objects: bpy.context.collection.objects.unlink(o)
    for k in st:
        for o in G[k]: bpy.context.collection.objects.link(o); o.hide_render = False; o.matrix_world = Matrix.Translation(Vector(st[k])) @ base[o]
    bpy.context.view_layer.update(); s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 64)); f = 'assets/rooms/icecup-%d.png' % n; shoot(s, os.path.join(ROOT, f), elev=4, anchor='center', target=((900, 1300), (12, 12, 888, 1288)), key=1.25); rows = []
    for k in st:
        dg = bpy.context.evaluated_depsgraph_get(); P_ = []
        for o in G[k]: ev = o.evaluated_get(dg); me = ev.to_mesh(); P_ += [wc(s, s.camera, o.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
        x = [p.x * 900 for p in P_]; y = [(1 - p.y) * 1300 for p in P_]; pad = 6; rows.append([k, [round(min(x) - pad), round(min(y) - pad), round(max(x) + pad), round(max(y) + pad)]])
    a = [wc(s, s.camera, bl.matrix_world @ v.co) for v in bl.data.vertices]; rows.append(['ice', [round(min(p.x for p in a) * 900), round((1 - max(p.y for p in a)) * 1300), round(max(p.x for p in a) * 900), round((1 - min(p.y for p in a)) * 1300)]]); OUT.append(rows)
    for l in [o for o in s.objects if o.type == 'CAMERA' or getattr(o, 'is_shadow_catcher', False)]: bpy.data.objects.remove(l)
    im = Image.open(os.path.join(ROOT, f)).convert('RGBA'); bg = Image.new('RGBA', im.size, (239, 228, 204, 255)); bg.alpha_composite(im); bg.convert('RGB').save(os.path.join(ROOT, f[:-4] + '.webp'), quality=86, method=6); os.remove(os.path.join(ROOT, f)); print('CUP', json.dumps(rows), flush=True)
if not only:
    p = os.path.join(ROOT, 'assets/house3d/house.js'); t = open(p, encoding='utf-8').read(); t2 = re.sub(r"  sets: \[.*?\]\n\};", lambda m: '  sets: [\n' + ',\n'.join('    ' + json.dumps(r).replace('"', "'") for r in OUT) + ']\n};', t, count=1, flags=re.S); open(p, 'w', encoding='utf-8').write(t2)
