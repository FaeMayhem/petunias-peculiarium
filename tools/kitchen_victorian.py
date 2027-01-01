"""The cookbooks and the weird Victorian food (31 Dec 2026, Marie), added to Petunia's kitchen and her pantry as they were already baked. Everything here is a loose thing (roombake.loose), so only the loose
things' own maps are made again: the rooms' walls, floor and furniture keep theirs. The pattern is tools/pantry_veg.py, for more than one thing.

    the saved scene in /home/claude/scratch/<room>-bake/scene.blend (branch `scenes`), with the room's lm-*.npy and alb-*.png beside it
    python3 tools/kitchen_victorian.py kitchen|pantry add        scene.blend with the new things in it
    python3 tools/kitchen_victorian.py kitchen|pantry bake       the loose maps (about 50 minutes for the kitchen, 5 for the pantry), then the export
    then `git checkout` the lm-shell-*, lm-things-*, alb-shell and alb-things files, which come out the same
"""
import sys, os, json, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ROOM = sys.argv[1] if len(sys.argv) > 2 else 'kitchen'
import numpy as np, bpy, shutil
os.environ.setdefault('PEC_ALB_PX', '6144' if ROOM == 'kitchen' else '4096'); os.environ.setdefault('PEC_LM_PX', '1280' if ROOM == 'kitchen' else '1024')
RM = importlib.import_module(ROOM + '_bake'); import roombake as RB, room3d as R; KEEP = {k: getattr(RB.R, k) for k in ('WORK', 'BLEND', 'DEST', 'W', 'D') if hasattr(RB.R, k)}
from roombake import *                     # noqa
import props_icefood, props_victorian as VI, props_cookbooks as CB, props_medium as PM, props_china as CH
[setattr(RB.R, k, v) for k, v in KEEP.items()]; WHOLE = ('turned-leaf', 'label', 'spine-end', 'tube-toe', 'tube-claw', 'tube-shank', 'turned-parsley', 'page', 'edge', 'turned-calfhead', 'turned-pigface')

def new_things():
    """{key: (parts, alt, first)} in the room's own place; and boxes for the taps"""
    if ROOM == 'pantry':
        w = CH.ware(); cx1, FY = .53, RM.FY; at = (cx1 - .36, FY - .27, .891); return {'slate-%d' % (3 + k): (PM.place(o, at, 0), 'slate') for k, o in enumerate(VI.slate(w))}, {}
    w = CH.ware(); out = {'spread-' + k: (PM.place(o, (RM.TX, RM.TY, RM.T0), math.pi / 2), 'spread') for k, o in VI.table(w).items()}
    s = PM.place(CB.shelf(mat('tealshelf', (.07, .19, .18), rough=.45, coat=.3, tex=gen_textures()['woodv'], scale=1.2, amt=.4)), (RM.LX + .003, 1.03, 1.31), math.pi / 2); out['cookbooks'] = (s, None); return out, {'cookbooks': s}

def add():
    bpy.ops.wm.open_mainfile(filepath=RB.R.BLEND); s = bpy.context.scene; taps = json.loads(s['taps']); L = json.loads(s['loose']); was = {o.name for o in bpy.data.objects}; T, tapped = new_things(); mine = {o.name for v, _ in T.values() for o in v}; stray = [o.name for o in bpy.data.objects if o.name not in was | mine]; assert not stray, stray[:9]; bpy.context.view_layer.update()
    for key, objs in tapped.items(): q = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]; taps[key] = [round(f(v[i] for v in q) + d, 3) for i in range(3) for f, d in ((min, -.008), (max, .008))]
    s['taps'] = json.dumps(taps); new = []
    def joined(P, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in P: o.hide_render = False; o.select_set(True)
        bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o
    for key, (objs, alt) in T.items():
        assert not L.get(key), key + ' is there already'; thin = [o for o in objs if o.name.startswith(WHOLE)]; rest = [o for o in objs if o not in thin]; o = joined(rest, 'loose_' + key); RB.seen_only(o)
        if thin: o = joined([o, joined(thin, 'loose_keep')], 'loose_' + key)
        c = [Vector(q) for q in o.bound_box]; L[key] = {'box': [round(f(q[i] for q in c), 3) for i in range(3) for f in (min, max)], **({'alt': alt} if alt else {})}
        me = o.data; plain = [not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) for m in me.materials]
        if not me.uv_layers: me.uv_layers.new(name='UVMap')
        me.uv_layers.active = me.uv_layers.new(name='atlas'); me.polygons.active = next((p.index for p in me.polygons if plain[p.material_index]), 0)
        only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); new.append(o); print(key, L[key]['box'], sum(p.loop_total - 2 for p in me.polygons), 'triangles')
    s['loose'] = json.dumps(L); every = RB._loose_objs(); bpy.ops.object.select_all(action='DESELECT')
    for q in every: q.hide_set(False); q.select_set(True); q.data.uv_layers.active = q.data.uv_layers['atlas']
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # how closely each stuff is looked at: lettering most, boards and undersides least (after average_islands_scale everything has the same density)
    F = (('label-cookspines', 4.5), ('label', 2.4), ('page', 1.6), ('teal', .5), ('book-', .55), ('cookpages', .5), ('bin', .7), ('kheat', 1.5), ('vesaliusfur', .8), ('mortar', .7), ('graniteware', .8))
    for o in every:
        lay = o.data.uv_layers['atlas'].data; w = np.array([next((k for n, k in F if m.name.startswith(n)), 1.) for m in o.data.materials]) * (1.3 if o.name.startswith('loose_slate') else .7 if o.name == 'loose_bin' else 1.)
        for p in o.data.polygons:
            for l in p.loop_indices: lay[l].uv *= w[p.material_index]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0009 if ROOM == 'kitchen' else .0024, margin_method='ADD', shape_method='AABB', rotate=False); bpy.ops.object.mode_set(mode='OBJECT')
    ar = {}; tot = 0
    for o in every:
        me = o.data; me.calc_loop_triangles(); lay = me.uv_layers['atlas'].data; a = sum(abs((lay[t.loops[1]].uv - lay[t.loops[0]].uv).cross(lay[t.loops[2]].uv - lay[t.loops[0]].uv)) / 2 for t in me.loop_triangles); ar[o.name[6:]] = round(100 * a, 1); tot += a
        for m in me.materials:
            nt = m.node_tree
            if 'BAKE' in nt.nodes: continue
            u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs['UV'], n.inputs['Vector'])
    print('the map: %.0f%% used' % (100 * tot), ar); RB.show_loose(); shutil.copy2(RB.R.BLEND, RB.R.BLEND.replace('scene.blend', 'scene-before-victorian.blend')); bpy.ops.wm.save_as_mainfile(filepath=RB.R.BLEND); print('saved', RB.R.BLEND)

def bake():
    RB.R.GROUPS, g = {}, dict(RB.R.GROUPS); RB.albedo(); RB.R.GROUPS = g
    for s in RB.R.SOURCES: RB.bake_light(s, 'loose')
    if ROOM == 'kitchen':
        f = os.path.join(RB.R.WORK, 'lm-loose-sun.npy')
        if os.path.exists(f): os.remove(f)
        assert not os.system('%s %s kitchen bounce' % (sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room_sun.py')))
    RB.export()

if __name__ == '__main__': {'add': add, 'bake': bake}[sys.argv[2]]()
