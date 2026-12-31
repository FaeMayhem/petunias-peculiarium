"""The bin of beets, carrots, parsnips and turnips in the pantry (31 Dec 2026, Marie: "Don't forget veggies, which can also go in the pantry bins. And BEETS!"), added to the pantry as it was already baked: it is a loose
thing (roombake.loose), so only the loose things' own maps are made again. The room's walls, floor and shelves keep theirs.

    the saved scene in /home/claude/scratch/pantry-bake/scene-baked.blend (branch `scenes`: pantry-scene-baked.blend), with the room's lm-*.npy and alb-*.png beside it
    python3 tools/pantry_veg.py add        scene.blend with the bin in it
    python3 tools/pantry_veg.py bake       the loose maps, then the export (assets/pantry-baked/)
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, cv2
import pantry_bake as PB, roombake as RB, room3d as R
from roombake import *                     # noqa
import props_icefood, props_veg as PV, props_medium as PM, props_spreads as SP
B = RB.R.WORK; AT = (PB.RX - .172, -.115, 0)

def add():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B, 'scene-baked.blend')); s = bpy.context.scene; T = gen_textures(); have = {m.name for m in bpy.data.materials}
    miss = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]; assert not miss, miss
    wood = mat('binwood', (.33, .21, .115), rough=.7, tex=T['wood'], scale=1.1, amt=.5); iron = mat('biniron', (.05, .05, .054), rough=.4, metal=.7); parts = PV.pantry_bin(wood, iron); taps = json.loads(s['taps']); O = []
    for objs in parts: PM.place(objs, AT, -math.pi / 2)
    bpy.context.view_layer.update()
    for key, objs in zip(('bin', 'binbeets', 'binroots', 'binturnips'), parts):
        q = [o.matrix_world @ v.co for o in objs if o.type == 'MESH' for v in o.data.vertices]; taps[key] = [round(f(v[i] for v in q) + d, 3) for i in range(3) for f, d in ((min, -.008), (max, .008))]; O += objs
    taps['binbeets'][1] = taps['bin'][1]; s['taps'] = json.dumps(taps)
    def joined(L, name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.hide_render = False; o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o
    thin = [o for o in O if o.name.startswith(('turned-leaf', 'tube-stem')) or o in parts[0]]                    # leaves and boards are kept whole: the test for faces nobody sees tore holes in them
    whole, root = joined(thin, 'loose_keep'), joined([o for o in O if o not in thin], 'loose_bin'); RB.seen_only(root); o = joined([root, whole], 'loose_bin'); L = json.loads(s['loose']); c = [Vector(q) for q in o.bound_box]; L['bin'] = {'box': [round(f(q[i] for q in c), 3) for i in range(3) for f in (min, max)]}; s['loose'] = json.dumps(L); print('bin', L['bin'], sum(p.loop_total - 2 for p in o.data.polygons), 'triangles')
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    o.data.uv_layers.active = o.data.uv_layers.new(name='atlas'); plain = [not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) for m in o.data.materials]; o.data.polygons.active = next((p.index for p in o.data.polygons if plain[p.material_index]), 0)
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    lo_ = RB._loose_objs(); bpy.ops.object.select_all(action='DESELECT')
    for q in lo_: q.hide_set(False); q.select_set(True); q.data.uv_layers.active = q.data.uv_layers['atlas']
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for q in lo_:                                                          # what lies on the slate is looked at closer than the bin
        k = 1. if q is o else 1.7; lay = q.data.uv_layers['atlas'].data; u = np.empty(len(lay) * 2, np.float32); lay.foreach_get('uv', u); lay.foreach_set('uv', u * k)
    if True:                                                               # and the vegetables more than the boards
        lay = o.data.uv_layers['atlas'].data; w = [.6 if m.name.startswith(('binwood', 'biniron')) else 1.25 for m in o.data.materials]
        for p in o.data.polygons:
            for l in p.loop_indices: lay[l].uv *= w[p.material_index]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0024, margin_method='ADD', shape_method='AABB', rotate=False); bpy.ops.object.mode_set(mode='OBJECT')
    for m in o.data.materials:
        nt = m.node_tree
        if 'BAKE' in nt.nodes: continue
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'; n = nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; nt.links.new(u.outputs['UV'], n.inputs['Vector'])
    RB.show_loose(); bpy.ops.wm.save_as_mainfile(filepath=RB.R.BLEND); print('saved', RB.R.BLEND)

def bake():
    RB.R.GROUPS, g = {}, dict(RB.R.GROUPS); RB.albedo(); RB.R.GROUPS = g; RB.bake_light('electric', 'loose'); RB.export()

if __name__ == '__main__': {'add': add, 'bake': bake}[sys.argv[1]]()
