"""Celandine's upright ice cupboard (31 Dec 2026, Marie: "more like a traditional ice box than a pine box with a lid"), added to her kitchen of 1871 as it was already baked, the way
tools/bath_gown.py and tools/library_typewriter.py do it: into the saved scene, WITHOUT `build`, baking only itself and the bit of wall, floor and dresser round it.

What it is like: the upright refrigerators sold in Boston about then (E. S. Colton of Boston's patent of 1872, no. 130,981, may be had "in an upright or chest form", with covers on top and a door in front;
D. Mulcahy of Boston's of 1873 has a zinc-lined ice chamber). The ice goes in at the top, under a lid; the cold falls past it into a metal-lined cupboard with shelves, behind the door; what melts runs
down a pipe into a pan on the floor. It stands in the north-west corner between the dresser and the pantry's door, the side of the room away from the fire and the window.

    git show origin/scenes:celkitchen-scene-baked.blend > /home/claude/scratch/celkitchen-bake/scene-baked.blend          (the one from BEFORE the ice cupboard: commit 2cb0213 of `scenes`)
    PEC_BAKE_DIR=/home/claude/scratch/cel-tex python3 tools/celkitchen_bake.py build         only for its pictures, if the saved scene does not carry them
    python3 tools/celkitchen_icebox.py make             the scene (always from scene-baked.blend, so it can be run again)
    python3 tools/celkitchen_icebox.py look out.png     a Cycles picture of it  (PEC_CAM="x,y,z;x,y,z;lens")
    python3 tools/celkitchen_icebox.py bake             its patches, laid straight into assets/celkitchen-baked/*.webp (as they are in the last commit)
    python3 tools/celkitchen_icebox.py mesh             room.glb and room.json
Then raise the kitchen's `v` in house.json, and save scene.blend to the branch `scenes`.
"""
import sys, os, math, json, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, bmesh
from roombake import *                     # noqa
import roombake as RB
import celkitchen_bake as CB
import props_hearth as H
import props_medium as PM
import props_china as CH
import props_glass as GL
import props_vault as V
B = RB.R.WORK; DEST = RB.R.DEST
IW, ID, IH = .6, .47, 1.3                                                # 2 ft wide, 18 in deep, 4 ft 3 high
AT = (CB.RX - .012 - ID / 2, -1.74, 0)                                   # its middle, its back to the west wall

def ice_cupboard():
    """built facing -y at the origin, then turned to face the room (-x)"""
    T = gen_textures(); up = H.upright_png(); w, d, h = IW, ID, IH
    ash = mat('iceboxash', (.27, .165, .085), rough=.5, tex=up, scale=1.4, amt=.6, bump=.25, coat=.15); ashf = mat('iceboxflat', (.27, .165, .085), rough=.5, tex=T['wood'], scale=1.4, amt=.6, bump=.25, coat=.15); pan = mat('iceboxpanel', (.215, .125, .062), rough=.5, tex=up, scale=1.5, amt=.6, coat=.15)
    iron = mat('iceboxiron', (.05, .047, .044), rough=.5, metal=.7, tex=T['scratch'], scale=3, amt=.3); brass = mat('iceboxbrass', (.6, .43, .18), rough=.3, metal=.95, tex=T['scratch'], scale=4, amt=.2); lead = mat('iceboxlead', (.3, .31, .3), rough=.5, metal=.6); red = mat('iceboxpan', (.3, .105, .045), rough=.3, coat=.55, tex=T['plaster'], scale=5, amt=.35); wool = mat('iceboxflannel', (.6, .55, .44), rough=1., sheen=.5, tex=T['nap'], scale=7, amt=.35); dark = mat('iceboxdark', (.012, .01, .008), rough=1.)
    z0 = .13; f = -d / 2; o = [box((w, d, h - z0 - .05), (0, 0, z0 + (h - z0 - .05) / 2), ash, .004)]
    # a bracket base, cut away in front so the pan can be drawn out
    o += [H.extrude([(-w / 2 - .012, 0), (-w / 2 + .085, 0), (-w / 2 + .1, .05), (-w / 2 + .15, .085), (w / 2 - .15, .085), (w / 2 - .1, .05), (w / 2 - .085, 0), (w / 2 + .012, 0), (w / 2 + .012, z0 + .012), (-w / 2 - .012, z0 + .012)], .022, ashf, (0, f - .004, 0), 'xz', 'icebase', .003)]
    o += [H.extrude([(-d / 2, 0), (-d / 2 + .08, 0), (-d / 2 + .1, .06), (d / 2 - .1, .06), (d / 2 - .08, 0), (d / 2, 0), (d / 2, z0 + .012), (-d / 2, z0 + .012)], .02, ashf, (s * (w / 2 + .004), 0, 0), 'yz', 'iceside', .003) for s in (-1, 1)] + [box((w, .016, z0), (0, d / 2 - .02, z0 / 2), dark, 0)]
    # the front: the ice's own panel above, the cupboard door below, framed and raised
    def framed(u0, u1, v0, v1, st, out, door):
        q = []; y = f - out / 2
        q += [box((st, out, v1 - v0), (x, y, (v0 + v1) / 2), ash, .004) for x in (u0 + st / 2, u1 - st / 2)] + [box((u1 - u0 - 2 * st + .002, out - .002, st), (0, y, z), ashf, .004) for z in (v0 + st / 2, v1 - st / 2)]
        q += [box((u1 - u0 - 2 * st - .004, .008, v1 - v0 - 2 * st - .004), (0, f - .003, (v0 + v1) / 2), pan, .002), box((u1 - u0 - 2 * st - .07, out * .8, v1 - v0 - 2 * st - .07), (0, f - out * .4, (v0 + v1) / 2), pan, .011)]; return q
    zd = .845; o += framed(-w / 2 + .012, w / 2 - .012, z0 + .02, zd, .062, .026, True) + framed(-w / 2 + .012, w / 2 - .012, zd + .03, h - .062, .052, .018, False)
    for z in (z0 + .11, zd - .09): o += [box((.17, .006, .034), (w / 2 - .1, f - .0285, z), iron, .002), PM.rod((w / 2 - .008, f - .03, z - .034), (w / 2 - .008, f - .03, z + .034), .009, iron, 10)] + [PM.ico(.0068, (w / 2 - .045 - .05 * k, f - .032, z), iron, 1) for k in range(3)]
    lx = -w / 2 + .045; zl = (z0 + zd) / 2 + .05; o += [box((.042, .008, .13), (lx, f - .03, zl), brass, .003), cyl(.015, .012, (lx, f - .038, zl), brass, rot=(math.pi / 2, 0, 0), verts=16, bevel=.002), CH.tube(CH.smooth([(lx, f - .046, zl), (lx + .03, f - .054, zl - .012), (lx + .066, f - .05, zl - .04)], 4), [.0075, .006, .0085], brass, 8, 'lever'), box((.012, .02, .05), (-w / 2 + .006, f - .02, zl), brass, .002)]
    # the lid over the ice, its hinges, a ring to lift it by; the maker's plate
    zt = h - .05; o += [box((w + .02, d + .016, .02), (0, 0, zt + .006), ash, .005), box((w + .05, d + .035, .034), (0, -.004, zt + .034), ashf, .011)]; top = zt + .051
    o += [cyl(.02, .004, (0, f + .05, top + .001), brass, verts=18, bevel=.001), PM.torus(.021, .0032, (0, f + .036, top + .0045), brass, seg=22, minor=6)] + [box((.05, .11, .004), (s * .2, d / 2 - .06, top + .001), iron, .001) for s in (-1, 1)]
    from PIL import ImageDraw
    bp = Image.new('RGB', (900, 300), (134, 104, 54)); dr = ImageDraw.Draw(bp); ink = (46, 28, 10); dr.rounded_rectangle((12, 12, 888, 288), 34, outline=ink, width=6); dr.text((450, 98), 'REFRIGERATOR', font=GL.FELL('c', 92), fill=ink, anchor='mm'); dr.text((450, 212), 'Boston, Mass.', font=GL.FELL('i', 84), fill=ink, anchor='mm')
    zp = (zd + .03 + h - .062) / 2; o += [box((.21, .003, .07), (0, f - .0165, zp), brass, .001), plane_img(H.put(bp, 'iceplate'), .204, .068, (0, f - .0185, zp), (math.pi / 2, 0, 0), name='iceplate', rough=.35)]
    # the drip: a lead pipe under the floor of it, and a redware pan
    o += [PM.rod((.05, .0, z0), (.05, .0, .072), .009, lead, 9), GL.turn([(0, 0, 1), (.105, 0, 1), (.112, .006), (.135, .044), (.139, .05, 1), (.131, .05, 1), (.107, .01), (0, .008, 1)], (.05, -.1, .001), red, 32, 2, 'drippan'), cyl(.122, .002, (.05, -.1, .03), mat('iceboxwater', (.06, .05, .04), rough=.05, coat=1.), verts=28, bevel=0)]
    # on the lid: the flannel the ice is wrapped in, and the tongs
    o += V.folded(-.13, .07, top + .001, .24, .19, 3, wool, .12, .015); tz = top + .009; c = (.12, .0)
    for s in (-1, 1): o += [CH.tube(CH.smooth([(c[0] + s * .012, c[1] + .15, tz), (c[0] + s * .05, c[1] + .1, tz), (c[0] + s * .012, c[1] + .012, tz + .001 * s), (c[0] - s * .055, c[1] - .05, tz + .002 * s), (c[0] - s * .07, c[1] - .11, tz), (c[0] - s * .035, c[1] - .15, tz - .002)], 5), [.0055, .0055, .0065, .006, .005, .0022], iron, 7, 'tongs')]
    o += [cyl(.011, .012, (c[0], c[1], tz + .001), iron, verts=12, bevel=.002), PM.torus(.02, .0045, (c[0], c[1] + .163, tz), iron, seg=18, minor=6)]
    return PM.place(o, AT, -math.pi / 2)

def test():
    """the cupboard set down in the saved scene, nothing joined: for the first look"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-baked.blend')); miss = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    print('missing pictures:', miss[:6], len(miss)); O = ice_cupboard(); print(sum(sum(p.loop_total - 2 for p in o.data.polygons) for o in O if o.type == 'MESH'), 'triangles'); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, 'scene-icetest.blend'))

N = 1024                                                                 # the cupboard has a small map of its own (the page's third kind, `loose`): the walls' had no room left for it at a decent size
NEAR, FAR = .3, .85                                                      # how far round it the room's light is baked again: all of it within the first, fading to none at the second (metres)
def away(P):
    """how far points are from the cupboard's own box"""
    lo = np.array([AT[0] - ID / 2, AT[1] - IW / 2, 0]); hi = np.array([AT[0] + ID / 2, AT[1] + IW / 2, IH]); return np.linalg.norm(np.maximum(0, np.maximum(lo - P, P - hi)), axis=-1)

def make():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-baked.blend')); D = bpy.data.objects
    miss = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    if miss: raise SystemExit('these pictures are missing (see the top of this file): %s' % miss[:4])
    O = ice_cupboard(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.active_object; o.name = 'loose_icebox'; me = o.data
    # faces nobody can see come out: its back, its underside, what lies against something
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); eyes = [Vector((AT[0] - ID / 2 - r * math.cos(a), AT[1] + r * math.sin(a), z)) for r in (.35, .8, 1.6) for a in np.linspace(-1.45, 1.45, 13) for z in (.25, .8, 1.25, 1.52, 1.75)] + [Vector((AT[0] + dx, AT[1] + dy, 1.75)) for dx in (-.2, .15) for dy in (-.5, 0, .5)]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); gone = []
    for f in bm.faces:
        q = f.calc_center_median(); ok = False
        for p in [q] + [q.lerp(v.co, .85) for v in f.verts]:
            p = p + f.normal * .0006
            if any((e - p).dot(f.normal) > 0 and tree.ray_cast(p, (e - p).normalized(), (e - p).length)[0] is None for e in eyes): ok = True; break
        if not ok: gone.append(f)
    print('ice cupboard:', len(gone), 'of', len(bm.faces), 'faces never seen'); bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free()
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers.new(name='atlas'); me.uv_layers.active = me.uv_layers['atlas']
    for m in me.materials: assert m
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    k = np.array([{'iceplate-m': 2.4}.get(m.name.split('.')[0], 1.) for m in me.materials]); lay = me.uv_layers['atlas'].data
    for p in me.polygons:
        if k[p.material_index] != 1:
            for l in p.loop_indices: lay[l].uv *= k[p.material_index]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.003, margin_method='ADD', shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); lay = me.uv_layers['atlas'].data
    u = np.empty(len(lay) * 2, np.float32); lay.foreach_get('uv', u); u = u.reshape(-1, 2); u -= u.min(0); u = .003 + u * .994 / float(u.max()); lay.foreach_set('uv', u.astype(np.float32).ravel())
    print('ice cupboard', sum(p.loop_total - 2 for p in me.polygons), 'triangles,', [m.name for m in me.materials])
    for m in me.materials:
        nt = m.node_tree
        if 'BAKE' in nt.nodes: continue
        a = nt.nodes.new('ShaderNodeUVMap'); a.uv_map = 'atlas'; t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'BAKE'; nt.links.new(a.outputs['UV'], t.inputs['Vector'])
    P = np.array([tuple(v.co) for v in me.vertices]); taps = json.loads(bpy.context.scene.get('taps', '{}')); taps['icebox'] = [round(float(v), 3) for i in range(3) for v in (P[:, i].min() - .01, P[:, i].max() + .01)]; bpy.context.scene['taps'] = json.dumps(taps); print(taps['icebox'])
    bpy.context.scene['loose'] = json.dumps({'icebox': {'box': taps['icebox']}}); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, 'scene.blend')); print('saved')

def look(out):
    RB.R.BLEND = os.path.join(B, 'scene-icetest.blend' if os.environ.get('PEC_TEST') else 'scene.blend'); os.environ.setdefault('PEC_CAM', '.55,-1.35,1.5;2.1,-1.72,.78;52'); os.environ.setdefault('PEC_SAMPLES', '32'); os.environ.setdefault('PEC_REF', 'fire,lamp,candle,sky'); RB.ref()
    os.replace(bpy.context.scene.render.filepath, out)

def near(name):
    """the room's faces round it, and how much of the new light each dot of their map takes: a smooth fall from all to none"""
    me = bpy.data.objects[name].data; u = me.uv_layers['atlas'].data; W_ = np.zeros((1024, 1024), np.float32); F = []; me.calc_loop_triangles(); keep = set()
    P = np.array([tuple(v.co) for v in me.vertices])
    for t in me.loop_triangles:
        p = P[list(t.vertices)]; lo, hi = p.min(0), p.max(0); b0 = np.array([AT[0] - ID / 2, AT[1] - IW / 2, 0]) - FAR; b1 = np.array([AT[0] + ID / 2, AT[1] + IW / 2, IH]) + FAR
        if (lo > b1).any() or (hi < b0).any(): continue
        q = np.array([tuple(u[l].uv) for l in t.loops]) * 1024; x0, y0 = np.floor(q.min(0) - 1.5).astype(int); x1, y1 = np.ceil(q.max(0) + 1.5).astype(int); x0, y0 = max(x0, 0), max(y0, 0); X, Y_ = np.meshgrid(np.arange(x0, min(x1, 1024)) + .5, np.arange(y0, min(y1, 1024)) + .5)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-9 or not X.size: continue
        b = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y_ - q[0, 1])) / d; c = ((q[1, 0] - q[0, 0]) * (Y_ - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d; a = 1 - b - c; tol = 1.3 / max(math.sqrt(abs(d)), 1.); inn = (a > -tol) & (b > -tol) & (c > -tol)
        w = away(a[..., None] * p[0] + b[..., None] * p[1] + c[..., None] * p[2]); w = np.clip((FAR - w) / (FAR - NEAR), 0, 1); w = w * w * (3 - 2 * w) * inn
        if w.max() > .01: S_ = W_[y0:y0 + X.shape[0], x0:x0 + X.shape[1]]; np.maximum(S_, w, out=S_); keep.add(t.polygon_index)
    return W_[::-1].copy(), keep

def was(name): return Image.open(io.BytesIO(subprocess.run(['git', '-C', RB.ROOT, 'show', os.environ.get('PEC_FROM', 'e141c1a') + ':assets/celkitchen-baked/' + name], capture_output=True, check=True).stdout))

def bake():
    sys.argv = ['room_sun.py', 'celkitchen']; import room_sun as RS
    info = json.load(open(os.path.join(DEST, 'room.json'))); sun = json.load(open(os.path.join(RB.ROOT, 'assets/house3d/house.json')))['rooms']['celkitchen']['sun']; smp = int(os.environ.get('PEC_ICE_SAMPLES', 128))
    f = os.path.join(B, 'scene.blend'); op = lambda: (bpy.ops.wm.open_mainfile(filepath=f), bpy.context.scene)[1]; RB.opened = op
    s = op(); s.cycles.samples = 8; s.cycles.use_denoising = False; o = bpy.data.objects['loose_icebox']
    for m in o.data.materials:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); src = b.inputs['Base Color']
        if src.is_linked: nt.links.new(src.links[0].from_socket, e.inputs['Color'])
        else: e.inputs['Color'].default_value = src.default_value
        nt.links.new(e.outputs[0], out.inputs['Surface'])
    img = bpy.data.images.new('alb', N, N, alpha=True); img.generated_color = (0, 0, 0, 0); RB.aim(o, img); RB.only(o); bpy.ops.object.bake(type='EMIT', margin=3, use_clear=True); a = RB.pixels(img); Image.fromarray((np.clip(a[::1][..., :3], 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(DEST, 'alb-loose.webp'), quality=84, method=6); T_ = {'tops': {}, 'sun': 0}
    df = os.path.join(B, 'icebox-done.json'); done = []                          # what is finished, so a stopped run goes on where it was (a new `make` starts over)
    if os.path.exists(df) and os.path.getmtime(df) > os.path.getmtime(f): done, T_ = json.load(open(df))
    for src in ('fire', 'lamp', 'candle', 'sky', 'sun'):
        for name, group in (('loose_icebox', 'loose'), ('shell', 'shell'), ('things', 'things')):
            if [src, name] in done: continue
            if done or T_['tops']: json.dump([done, T_], open(df, 'w'))
            done.append([src, name])
            s = op(); t = bpy.data.objects[name]
            px = 1024
            if name == 'loose_icebox': px = 512
            else:
                mk, keep = near(name); me = t.data; RB.only(t); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
                for p in me.polygons: p.select = p.index in keep
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); t = next(q for q in bpy.context.selected_objects if q.name != name); t.data.uv_layers.active = t.data.uv_layers['atlas']
            s.cycles.samples = smp; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.sample_clamp_indirect = 1. if src in ('sky', 'sun') else 8.
            if src == 'sun': RB.sources(s, ()); RS.add_sun(40., 15., 1.)
            else: RB.sources(s, (src,))
            RS.matt(); img = bpy.data.images.new('lm', px, px, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; RB.aim(t, img); RB.only(t)
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'} if src == 'sun' else {'DIRECT', 'INDIRECT'}, margin=2, use_clear=True); a = np.nan_to_num(RB.pixels(img)[..., :3].astype(np.float32))
            if name == 'loose_icebox':
                top = float(np.percentile(a.max(axis=2)[a.max(axis=2) > 0], 99.8)); T_['sun' if src == 'sun' else 'tops'] = round(top, 5) if src == 'sun' else {**T_['tops'], src: round(top, 5)}; e = cv2.bilateralFilter(cv2.medianBlur(np.cbrt(np.clip(a / top, 0, 1)).astype(np.float32), 3), 5, .05, 1.6) * 255
                Image.fromarray(np.clip(e + .5, 0, 255).astype(np.uint8)).save(os.path.join(DEST, 'lm-loose-%s.webp' % src), quality=92, method=6); print(src, name, top, flush=True); continue
            top = sun['tops'][group] if src == 'sun' else info['tops'][group][src]
            fn = os.path.join(DEST, 'lm-%s-%s.webp' % (group, src)); old = np.array(was(os.path.basename(fn)).convert('RGB')).astype(np.float32); e = np.cbrt(np.clip(a / top, 0, 1)).astype(np.float32); e = cv2.bilateralFilter(cv2.medianBlur(e, 3), 5, .05, 1.6) * 255
            hot_ = mk > .9; print(src, name, 'before %.1f, now %.1f' % (old[hot_].mean(), e[hot_].mean()), flush=True); q = mk[..., None]; old = old * (1 - q) + e * q; Image.fromarray(np.clip(old + .5, 0, 255).astype(np.uint8)).save(fn, quality=94, method=6)
    json.dump(T_, open(os.path.join(B, 'icebox-tops.json'), 'w'))

def mesh():
    """room.glb and room.json, as roombake.export() writes them, without touching the maps"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene.blend')); s = bpy.context.scene; j = os.path.join(DEST, 'room.json'); info = json.load(open(j)); info['taps'] = {**json.loads(s['taps']), **RB.R.TAPS}; info['solid'] = RB.R.SOLID; T_ = json.load(open(os.path.join(B, 'icebox-tops.json'))); info['tops']['loose'] = T_['tops']; info['loose'] = json.loads(s['loose'])
    h = os.path.join(RB.ROOT, 'assets/house3d/house.json'); t = open(h).read(); d = json.loads(t); d['rooms']['celkitchen']['sun']['tops']['loose'] = T_['sun']; json.dump(d, open(h, 'w'), indent=1, ensure_ascii=False); print('sun, loose:', T_['sun'])
    for m in bpy.data.materials:
        if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        b = m.node_tree.nodes['Principled BSDF']
        if m.name not in info['mats']: info['mats'][m.name] = {k: round(b.inputs[i].default_value, 3) for k, i in (('rough', 'Roughness'), ('metal', 'Metallic'), ('coat', 'Coat Weight'), ('sheen', 'Sheen Weight'))}; print('new material', m.name)
    thrift(info)
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in list(m.node_tree.nodes):
                if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): m.node_tree.nodes.remove(n)
    for n in ('shell', 'things', 'loose_icebox'):
        o = bpy.data.objects[n]
        for l in [l.name for l in o.data.uv_layers if l.name != 'atlas']: o.data.uv_layers.remove(o.data.uv_layers[l])
    bpy.ops.object.select_all(action='DESELECT')
    for n in ('shell', 'things', 'mirror', 'glows', 'loose_icebox'):
        if n in bpy.data.objects and len(bpy.data.objects[n].data.vertices): bpy.data.objects[n].select_set(True)
    raw = os.path.join(B, 'room-raw.glb'); bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_tangents=False, export_animations=False)
    subprocess.run([os.environ.get('PEC_GLTFPACK', '/home/claude/scratch/three170/node_modules/.bin/gltfpack'), '-i', raw, '-o', os.path.join(DEST, 'room.glb'), '-cc', '-kn', '-km', '-kv', '-vtf', '-vp', '15'], check=True); json.dump(info, open(j, 'w'), indent=1); print('written', os.path.getsize(os.path.join(DEST, 'room.glb')))

if __name__ == '__main__': {'test': test, 'look': lambda: look(sys.argv[2]), 'make': make, 'bake': bake, 'mesh': mesh}[sys.argv[1]]()
