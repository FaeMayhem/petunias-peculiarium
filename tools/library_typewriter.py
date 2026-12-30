"""The library's typewriter (29 Dec 2026, Marie: "a typewriter in the library"), added to the room it was already baked as, the way tools/bath_gown.py does it: into the saved scene,
WITHOUT `build`, baking only the patches that change.

It stands on the reading table in front of the chair, its keys toward whoever sits there (Marie, 29 Dec: "for the person sitting at the desk to use. The book should be next to it"). The
open folio that lay there is beside it, at the left end of the table, turned round so the sitter can read it; the six overdue books from that end are on top of the card catalogue. The room's maps were
full, so the typewriter's own patch of map is the piece of the floor's that lies under the carpet, which nobody can see.

    git show origin/scenes:library-scene-baked.blend > /home/claude/scratch/library-bake/scene-baked.blend         (the one from BEFORE the typewriter: commit 75806ff of `scenes`)
    PEC_BAKE_DIR=/home/claude/scratch/lib-tex python3 tools/library_bake.py build            only for its pictures (carpet, book pages), which the saved scene does not carry
    python3 tools/library_typewriter.py make            the scene (always from scene-baked.blend, so it can be run again)
    python3 tools/library_typewriter.py look out.png    a Cycles picture of it  (PEC_CAM="x,y,z;x,y,z;lens")
    python3 tools/library_typewriter.py bake            its patches, laid straight into assets/library-baked/*.webp (as they are in the last commit), about 15 minutes
    python3 tools/library_typewriter.py mesh            room.glb and room.json
Then raise the library's `v` in house.json, and save scene.blend to the branch `scenes`.
"""
import sys, os, math, json, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, bmesh
from roombake import *                     # noqa
import roombake as RB
import library_bake as LB
import props_typewriter as TW
B = RB.R.WORK; DEST = RB.R.DEST; N = 4096
AT = (-.165, .425, .766)                                                  # on the table, in front of the chair
SQ = (330, 514, 738)                                                     # its square of the walls' and floor's map, in dots of 4096: x, y (up), side. Under the carpet
STACK = ((-.98, -.6), (.2, .62), (.772, 1.12)); TO = (3.335, 1.17, 1.202 - .766)     # the overdue books: where they were, how far they went
FOLIO = ((-.64, .04), (.08, .56), (.7605, .85)); F0 = Vector((-.3, .32, 0)); F1 = Vector((-.685, .36, 0))      # the folio: where it was, its middle, and its middle now; turned half round
MOVES = ((STACK, Matrix.Translation(TO)), (FOLIO, Matrix.Translation(F1) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-F0)))
NEAR = (((-1.1, .66), (-.2, .82), (.7, 1.1)), ((2.4, 2.86), (1.28, 1.9), (1.1, 1.63)))       # faces of the room whose light it changes: the table, the catalogue's top and the books behind


def inside(p, b): return all(lo <= p[i] <= hi for i, (lo, hi) in enumerate(b))

def make():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-baked.blend')); D = bpy.data.objects
    miss = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    if miss: raise SystemExit('these pictures are missing (see the top of this file): %s' % miss)
    for n in ('things', 'hidden'):                                       # the books, to the catalogue: whole pieces only
        me = D[n].data; bm = bmesh.new(); bm.from_mesh(me)
        for box_, mx in MOVES:
            vs = []; done = set()
            for v0 in bm.verts:                                          # a piece moves only if all of it lies in the box
                if v0 in done or not inside(v0.co, box_): continue
                comp, q = {v0}, [v0]
                while q:
                    for e in q.pop().link_edges:
                        for w in e.verts:
                            if w not in comp: comp.add(w); q.append(w)
                done |= comp
                if all(inside(w.co, box_) for w in comp): vs += comp
            for v in vs: v.co = mx @ v.co
            print(n, 'moved', len(vs), 'corners')
        bm.to_mesh(me); bm.free()
    O = TW.typewriter(AT, math.pi, name='STANDARD'); dg = bpy.context.evaluated_depsgraph_get()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.active_object; o.name = 'typewriter'; me = o.data
    # faces nobody can see come out
    from mathutils.bvhtree import BVHTree
    V = [v.co.copy() for v in me.vertices]; tree = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons]); c0 = Vector((AT[0], AT[1], AT[2] + .12)); eyes = [c0 + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * r for a in np.linspace(0, 2 * math.pi, 28, endpoint=False) for e in (.12, .5, .95, 1.35) for r in (.75, 1.6)]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); gone = []
    for f in bm.faces:
        q = f.calc_center_median(); P = [q] + [q.lerp(v.co, .8) for v in f.verts]; ok = False
        for p in P:
            p = p + f.normal * .0006
            if any((e - p).dot(f.normal) > 0 and tree.ray_cast(p, (e - p).normalized(), (e - p).length)[0] is None for e in eyes): ok = True; break
        if not ok: gone.append(f)
    print('typewriter:', len(gone), 'of', len(bm.faces), 'faces never seen'); bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free()
    # its map: laid out by itself, the lettered things larger, then put in its square
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers.new(name='atlas'); me.uv_layers.active = me.uv_layers['atlas']; only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    big = {'twkeys-m': 3.4, 'twplate-m': 3., 'twpage3-m': 1.5, 'twsteel': .6, 'twrubber': .8}; k = np.array([big.get(m.name.split('.')[0], 1.) for m in me.materials]); n = len(me.polygons); mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi); tot = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', tot)
    lay = me.uv_layers['atlas']; u = np.empty(len(lay.data) * 2, np.float32); lay.data.foreach_get('uv', u); lay.data.foreach_set('uv', (u.reshape(-1, 2) * np.repeat(k[mi], tot)[:, None]).ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.004, margin_method='ADD', shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    lay = me.uv_layers['atlas']; lay.data.foreach_get('uv', u); q = u.reshape(-1, 2); q = q / max(1., float(q.max())); x, y, s = SQ; lay.data.foreach_set('uv', ((q * s + (x, y)) / N).astype(np.float32).ravel())
    print('typewriter', sum(p.loop_total - 2 for p in me.polygons), 'triangles,', len(me.materials), 'materials', [m.name for m in me.materials])
    for m in me.materials:
        nt = m.node_tree
        if 'BAKE' in nt.nodes: continue
        a = nt.nodes.new('ShaderNodeUVMap'); a.uv_map = 'atlas'; t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'BAKE'; nt.links.new(a.outputs['UV'], t.inputs['Vector'])
    P = np.array([tuple(v.co) for v in me.vertices]); taps = json.loads(bpy.context.scene.get('taps', '{}')); g = lambda P, d=.012: [round(float(v), 3) for i in range(3) for v in (P[:, i].min() - d, P[:, i].max() + d)]; taps['typewriter'] = g(P)
    S = np.array([tuple(v.co) for v in D['things'].data.vertices if inside(v.co - Vector(TO), STACK)]); taps['stack'] = g(S); inv = MOVES[1][1].inverted(); P2 = np.array([tuple(v.co) for v in D['things'].data.vertices if inside(inv @ v.co, FOLIO) and v.co.z > .7705]); taps['folio'] = g(P2); print({k: taps[k] for k in ('typewriter', 'stack', 'folio')}); bpy.context.scene['taps'] = json.dumps(taps)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, 'scene-typewriter.blend'))                         # still by itself: what `look` and `bake` use
    sh = D['shell']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); sh.select_set(True); bpy.context.view_layer.objects.active = sh; bpy.ops.object.join(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, 'scene.blend')); print('saved')

def look(out):
    RB.R.BLEND = os.path.join(B, 'scene-typewriter.blend'); os.environ.setdefault('PEC_CAM', '.42,1.62,1.72;-.32,.3,.8;44'); os.environ.setdefault('PEC_SAMPLES', '32'); os.environ.setdefault('PEC_REF', 'gas,sconce,lamp'); RB.ref()
    os.replace(bpy.context.scene.render.filepath, out)

def mask(px):
    """what is laid into the maps: {object: dots}. Rows run down, the maps run up"""
    out = {}; x, y, s = [v * px / N for v in SQ]; m = np.zeros((px, px), np.uint8); cv2.rectangle(m, (int(x) - 1, int(y) - 1), (int(x + s) + 1, int(y + s) + 1), 1, -1); out['typewriter'] = m[::-1] > 0
    me = bpy.data.objects['things'].data; u = me.uv_layers['atlas'].data; m = np.zeros((px, px), np.uint8); n = 0
    for p in me.polygons:
        if any(inside(p.center, b) for b in NEAR) or (abs(p.center.z - .762) < .02 and abs(p.center.x - LB.TX) < .85 and abs(p.center.y - LB.TY) < .5 and p.area > .2):
            q = np.array([tuple(u[l].uv) for l in p.loop_indices]) * px; cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1); cv2.polylines(m, [np.round(q).astype(np.int32)], True, 1, max(1, px // 1024)); n += 1
    out['things'] = m[::-1] > 0; print('patch:', n, 'faces of the room,', int(m.sum()), 'dots of', px); return out

def was(name): return Image.open(io.BytesIO(subprocess.run(['git', '-C', RB.ROOT, 'show', os.environ.get('PEC_FROM', 'HEAD') + ':assets/library-baked/' + name], capture_output=True, check=True).stdout))

def bake():
    sys.argv = ['room_sun.py', 'library']; import room_sun as RS
    info = json.load(open(os.path.join(DEST, 'room.json'))); sun = json.load(open(os.path.join(RB.ROOT, 'assets/house3d/house.json')))['rooms']['library']['sun']
    f = os.path.join(B, 'scene-typewriter.blend'); op = lambda: (bpy.ops.wm.open_mainfile(filepath=f), bpy.context.scene)[1]; RB.opened = op
    # the colour
    s = op(); s.cycles.samples = 8; s.cycles.use_denoising = False; o = bpy.data.objects['typewriter']
    for m in o.data.materials:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); src = b.inputs['Base Color']
        if src.is_linked: nt.links.new(src.links[0].from_socket, e.inputs['Color'])
        else: e.inputs['Color'].default_value = src.default_value
        nt.links.new(e.outputs[0], out.inputs['Surface'])
    img = bpy.data.images.new('alb', N, N, alpha=True); img.generated_color = (0, 0, 0, 0); RB.aim(o, img); RB.only(o); bpy.ops.object.bake(type='EMIT', margin=10, use_clear=True); a = RB.pixels(img); M_ = mask(N)['typewriter']; im = np.array(was('alb-shell.webp').convert('RGB')); im[M_] = (np.clip(a[M_][:, :3], 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(im).save(os.path.join(DEST, 'alb-shell.webp'), quality=90, method=6); print('colour laid in')
    # the light of each lamp, the sky, and the sun's bounce
    for src in ('gas', 'sconce', 'lamp', 'sky', 'sun'):
        for name, group in (('typewriter', 'shell'), ('things', 'things')):
            s = op(); mk = mask(1024)[name]; t = bpy.data.objects[name]
            if name == 'things':                                              # only the faces that change are baked: the rest of the room is there, but costs nothing
                me = t.data; keep = [any(inside(p.center, b) for b in NEAR) or (abs(p.center.z - .762) < .02 and abs(p.center.x - LB.TX) < .85 and abs(p.center.y - LB.TY) < .5 and p.area > .2) for p in me.polygons]; RB.only(t); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
                for p, k in zip(me.polygons, keep): p.select = k
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); t = next(q for q in bpy.context.selected_objects if q.name != 'things')
                t.data.uv_layers.active = t.data.uv_layers['atlas']                # a piece separated off forgets which layout was the active one, and would bake on the pictures' own
            s.cycles.samples = 320; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.sample_clamp_indirect = 8.
            if src == 'sun': RB.sources(s, ()); RS.add_sun(40., 15., 1.)
            else: RB.sources(s, (src,))
            RS.matt(); img = bpy.data.images.new('lm', 1024, 1024, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; RB.aim(t, img); RB.only(t)
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'} if src == 'sun' else {'DIRECT', 'INDIRECT'}, margin=6, use_clear=True); a = np.nan_to_num(RB.pixels(img)[..., :3].astype(np.float32)); top = sun['tops'][group] if src == 'sun' else info['tops'][group][src]
            fn = os.path.join(DEST, 'lm-%s-%s.webp' % (group, src)); old = np.array((Image.open(fn) if name == 'things' and group == 'shell' else was(os.path.basename(fn))).convert('RGB')).astype(np.float32); e = np.cbrt(np.clip(a / top, 0, 1)).astype(np.float32); e = cv2.bilateralFilter(cv2.medianBlur(e, 3), 5, .05, 1.6) * 255
            print(src, name, 'before %.1f, now %.1f' % (old[mk].mean(), e[mk].mean())); old[mk] = e[mk]; Image.fromarray(np.clip(old + .5, 0, 255).astype(np.uint8)).save(fn, quality=94, method=6)

def mesh():
    """room.glb and room.json, as roombake.export() writes them, without touching the maps"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene.blend')); s = bpy.context.scene; j = os.path.join(DEST, 'room.json'); info = json.load(open(j)); info['taps'] = {**json.loads(s['taps']), **RB.R.TAPS}
    for m in bpy.data.materials:
        if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        b = m.node_tree.nodes['Principled BSDF']
        if m.name not in info['mats']: info['mats'][m.name] = {k: round(b.inputs[i].default_value, 3) for k, i in (('rough', 'Roughness'), ('metal', 'Metallic'), ('coat', 'Coat Weight'), ('sheen', 'Sheen Weight'))}; print('new material', m.name)
        for n in list(m.node_tree.nodes):
            if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): m.node_tree.nodes.remove(n)
    for n in ('shell', 'things'):
        o = bpy.data.objects[n]
        for l in [l.name for l in o.data.uv_layers if l.name != 'atlas']: o.data.uv_layers.remove(o.data.uv_layers[l])
    bpy.ops.object.select_all(action='DESELECT')
    for n in ('shell', 'things', 'mirror', 'glows'):
        if n in bpy.data.objects and len(bpy.data.objects[n].data.vertices): bpy.data.objects[n].select_set(True)
    raw = os.path.join(B, 'room-raw.glb'); bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_tangents=False, export_animations=False)
    subprocess.run([os.environ.get('PEC_GLTFPACK', '/home/claude/scratch/three170/node_modules/.bin/gltfpack'), '-i', raw, '-o', os.path.join(DEST, 'room.glb'), '-cc', '-kn', '-km', '-kv', '-vtf', '-vp', '15'], check=True); json.dump(info, open(j, 'w'), indent=1); print('written', os.path.getsize(os.path.join(DEST, 'room.glb')))

if __name__ == '__main__': {'make': make, 'look': lambda: look(sys.argv[2]), 'bake': bake, 'mesh': mesh}[sys.argv[1]]()
