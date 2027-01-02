"""From the dressed still-picture figure to a figure a phone can draw and a skeleton can move (2 Jan 2027).

Called by petunia_dressed.py glb. Reads the private dressed.blend (costume_tour's gown, hung as cloth) and writes, into
assets/petunia3d/dressed/:

  gown.glb       her body below the collar (only what shows: hands, the base of the neck), every garment, and the skeleton.
                 Each garment keeps its own name, so it can be hidden or swapped. Shade between the layers is stored in the
                 points' colours, because the page casts no shadows.
  dressed.json   cloth colours, what was kept and how many triangles each piece has

What "lighter" means here. The stills drew 2.4 million triangles: every cloth doubled to give it thickness, then smoothed to four
times the count. Here each cloth is the single sheet that was actually hung (its folds are real, from the simulation), thinned
again to a budget in BUDGET. Nothing is re-modelled or faked: the shapes are the hung cloth's own.

Her head is not in this file. The page keeps the head it already has (head.glb, from face_build's fit alone), so nothing here
can change her face. The body here stops inside the gown's high collar.

The skeleton is MakeHuman's (CC0), with the bones of the face, tongue and toes left out (their weights folded into the head and
feet), and her standing pose made its rest pose, since the cloth was hung in that pose.
"""
import os, sys, json, math
import numpy as np
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'assets', 'petunia3d', 'dressed')
NECK_TOP = 1.372          # her body here ends at this height; head.glb's own neck comes down to 1.34 inside the collar
# triangles allowed for each piece (None: leave as the single hung sheet). Names are the still gown's own.
# (the tiers are left as hung: thinning them by collapse broke their folds into a fringe. Their hidden upper halves can go later)
BUDGET = {'tier1': None, 'tier2': None, 'tier3': None, 'tier4': None, 'tier5': None, 'skirt': 14000, 'cuirass': 16000, 'plastron': 1500,
          'jet': 6000, 'collar_jet': 3500, 'chemisette': 1800, 'collar_frill': 2304, 'flounce_L': 2700, 'flounce_R': 2700, 'lace_L': 2700, 'lace_R': 2700,
          'gloves': 2800, 'boots': 2200, 'boot_heels_laces': 900, 'bow_loop_big': 1400, 'bow_loop_small': 1400, 'bow_copper_l': 1000, 'bow_copper_r': 1000,
          'bow_tail_0': 500, 'bow_tail_1': 500, 'bow_tail_2': 500, 'bow_knot': 400, 'bow_rose': 1400, 'vent_ruffle': 450, 'vent_ruffle.001': 450,
          'pet_under': 3500, 'pet_hem_0': 1800, 'pet_hem_1': 1800}
DROP = ('petticoat', 'floorcol', 'petticoat_pad', 'pet_ruffle_', 'legs_form')       # never seen: the hidden forms, and the petticoat's upper ruffles
# pieces that hang from the waist move with the pelvis for now (skirt bones for sway come with the animation work)
FROM_WAIST = ('tier', 'skirt', 'pet_', 'vent_ruffle', 'bow_', 'hem_piping')
RIGID = {'flounce_L': 'lowerarm02.L', 'lace_L': 'lowerarm02.L', 'flounce_R': 'lowerarm02.R', 'lace_R': 'lowerarm02.R'}
FOLD = (('toe', 'foot'), ('finger', None), ('metacarpal', None))       # (bones whose name starts so, fold into) ; None = keep
FACE_BONES = ('eye.', 'jaw', 'levator', 'oculi', 'orbicularis', 'oris', 'risorius', 'special', 'temporalis', 'tongue')

def log(*a): print('  ', *a, flush=True)

def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)

def single_sheet(o, dg_scene):
    """the piece as it was hung: without the thickness and the smoothing that the stills add"""
    off = [m for m in o.modifiers if m.type in ('SOLIDIFY', 'SUBSURF', 'BEVEL', 'WEIGHTED_NORMAL') and not (o.name.startswith('boot_heels') )]
    for m in off: m.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    if o.type == 'CURVE': o.data.bevel_resolution = 0; o.data.resolution_u = 3
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    me.transform(o.matrix_world); n = bpy.data.objects.new('g_' + o.name, me); bpy.context.scene.collection.objects.link(n)
    return n

def active(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o

def thin(o, want):
    n = tris(o.data)
    if want and n > want * 1.05:
        active(o); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = want / n; bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    return n, tris(o.data)

def box_uv(o, size=1.):
    """a layout by the cloth's own position (1 m = 1), so a small picture of the weave can repeat over it at its true size"""
    me = o.data; uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    co = np.array([v.co[:] for v in me.vertices]); nr = np.array([p.normal[:] for p in me.polygons])
    for p in me.polygons:
        a = int(np.argmax(np.abs(nr[p.index]))); u, v = [(1, 2), (0, 2), (0, 1)][a]
        for li in p.loop_indices:
            c = co[me.loops[li].vertex_index]; uv.data[li].uv = (c[u] / size, c[v] / size)

def main(blend, extra):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=blend)
    s = bpy.context.scene; body = bpy.data.objects['body']; arm = bpy.data.objects['body-rig']
    dg = bpy.context.evaluated_depsgraph_get()
    # ---- every piece as a plain mesh, where it hangs now (her standing pose)
    root = bpy.data.collections['tour_gown']; src = []
    for c in root.children:
        for o in c.objects:
            if o.name.startswith(DROP) and not o.name.startswith('petticoat_x'): continue
            if o.name in ('petticoat',): continue
            src.append((c.name[5:], o))
    pieces = []
    for cname, o in src:
        n = single_sheet(o, dg); n['garment'] = cname; n['piece'] = o.name; pieces.append(n)
    # the piping along the hems: seven thin cords, joined into one piece
    pip = [p for p in pieces if p['piece'].startswith('hem_piping')]
    if pip:
        pieces = [p for p in pieces if p not in pip]
        active(pip[0]); [p.select_set(True) for p in pip]; bpy.ops.object.join(); pip[0]['piece'] = 'hem_piping'; pip[0].name = 'g_hem_piping'
        pieces.append(pip[0])
    bm_ = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); bm_.transform(body.matrix_world)
    skin = bpy.data.objects.new('g_body', bm_); s.collection.objects.link(skin)
    for g in body.vertex_groups: skin.vertex_groups.new(name=g.name)          # (new_from_object keeps the weights' numbers; the names live on the object)
    # ---- her standing pose becomes the skeleton's rest pose
    keep_objs = set(pieces) | {skin, arm}
    for o in list(bpy.data.objects):
        if o not in keep_objs: bpy.data.objects.remove(o, do_unlink=True)
    active(arm); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
    # ---- thin each piece
    rep = {}
    for p in pieces:
        a, b = thin(p, BUDGET.get(p['piece'])); rep[p['piece']] = [a, b]; log('%-18s %7d -> %6d' % (p['piece'], a, b))
    # ---- bind: weights from her own skin, nearest point; the sleeves' cuffs to the forearm; what hangs from the waist to the pelvis
    for p in pieces:
        nm = p['piece']
        if nm in RIGID or nm.startswith(FROM_WAIST):
            g = p.vertex_groups.new(name=RIGID.get(nm, 'spine05')); g.add(list(range(len(p.data.vertices))), 1., 'REPLACE')
        else:
            active(p); md = p.modifiers.new('dt', 'DATA_TRANSFER'); md.object = skin; md.use_vert_data = True; md.data_types_verts = {'VGROUP_WEIGHTS'}
            md.vert_mapping = 'POLYINTERP_NEAREST'; md.layers_vgroup_select_src = 'ALL'; md.layers_vgroup_select_dst = 'NAME'
            bpy.ops.object.datalayout_transfer(modifier='dt'); bpy.ops.object.modifier_apply(modifier='dt')
    # ---- her skin: only what shows. Hands and wrists, and the base of her neck inside the collar
    gi = {g.index: g.name for g in skin.vertex_groups}; me = skin.data; show = np.zeros(len(me.vertices), bool)
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if gi[g.group].startswith(('finger', 'metacarpal', 'wrist', 'lowerarm02')))
        show[v.index] = w > .25 or (1.30 < v.co.z < NECK_TOP + .012 and abs(v.co.x) < .09)
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[v for v in b.verts if not show[v.index]], context='VERTS')
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth = True
    for l in [l for l in me.uv_layers if l.name != 'UVMap']: me.uv_layers.remove(l)
    skin['garment'] = 'body'; skin['piece'] = 'skin'; rep['skin'] = [13380 * 2, tris(me)]
    allm = pieces + [skin]
    # ---- the skeleton without the face, tongue and toes; their weights go to the head and the feet
    def fold(o):
        names = {g.index: g.name for g in o.vertex_groups}
        def to(nm):
            if nm.startswith('toe'): return 'foot' + nm[-2:]
            if nm.startswith(FACE_BONES): return 'head'
            return None
        for v in o.data.vertices:
            add = {}
            for g in v.groups:
                t = to(names[g.group])
                if t: add[t] = add.get(t, 0) + g.weight
            for t, w in add.items():
                vg = o.vertex_groups.get(t) or o.vertex_groups.new(name=t)
                try: w0 = vg.weight(v.index)
                except RuntimeError: w0 = 0
                vg.add([v.index], w0 + w, 'REPLACE')
        for g in [g for g in o.vertex_groups if to(g.name)]: o.vertex_groups.remove(g)
    for o in allm: fold(o)
    active(arm); bpy.ops.object.mode_set(mode='EDIT')
    for e in [e for e in arm.data.edit_bones if e.name.startswith('toe') or e.name.startswith(FACE_BONES)]: arm.data.edit_bones.remove(e)
    bpy.ops.object.mode_set(mode='OBJECT'); log('bones kept', len(arm.data.bones))
    # ---- plain named materials (the page gives each its cloth), a layout for the weave, and the shade between the layers
    names = {}
    for o in allm:
        mn = o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else 'crepe'
        if o is skin: mn = 'skin'
        names[o['piece']] = mn
        m = bpy.data.materials.get('x_' + mn)
        if not m: m = bpy.data.materials.new('x_' + mn); m.use_nodes = True
        o.data.materials.clear(); o.data.materials.append(m)
        if o is not skin: box_uv(o)
    s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.device = 'CPU'; s.render.bake.target = 'VERTEX_COLORS'
    if s.world is None: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = .09
    fl = bpy.data.meshes.new('fl'); fl.from_pydata([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)], [], [(0, 1, 2, 3)]); flo = bpy.data.objects.new('fl', fl); s.collection.objects.link(flo)
    if '--noao' not in extra:
        for o in allm:
            ca = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); o.data.color_attributes.active_color = ca; o.data.color_attributes.render_color_index = 0
            # a hung sheet has two sides and the bake only looks out from one: look from both and keep the lighter, which is the
            # side that faces out (the other looks at the petticoat an inch away and comes back black)
            me = o.data; li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); best = None
            for turn in (0, 1):
                if turn:
                    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.loops.foreach_get('vertex_index', li)
                    ca = me.color_attributes['Col']
                active(o)
                try: bpy.ops.object.bake(type='AO')
                except RuntimeError as e: log('no shade baked for', o.name, str(e)[:80]); break
                c = np.zeros(len(ca.data) * 4, np.float32); ca.data.foreach_get('color', c); c = c.reshape(-1, 4)[:, 0]
                pv = np.bincount(li, c, len(me.vertices)) / np.maximum(1, np.bincount(li, minlength=len(me.vertices)))
                if o is skin or o['piece'] in ('jet', 'collar_jet', 'boots', 'boot_heels_laces'): best = pv; break      # closed shapes: one side only
                if best is None: best = pv; first = pv.mean()
                else:
                    if pv.mean() < first:                                                        # it faced out to begin with: turn it back
                        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.loops.foreach_get('vertex_index', li); ca = me.color_attributes['Col']
                    best = np.maximum(best, pv)
            if best is None: continue
            a = np.clip((best - .04) / .80, 0, 1) ** .8; a = (.30 + .70 * a)[li]                 # never to black: cloth in a fold still takes light from the room
            c = np.ones((len(li), 4), np.float32); c[:, 0] = c[:, 1] = c[:, 2] = a; ca.data.foreach_set('color', c.ravel()); log('shade', o['piece'], round(float(a.mean()), 2))
    bpy.data.objects.remove(flo, do_unlink=True)
    for o in allm:
        o.name = o['piece'].replace('.', '_'); o.data.name = o.name; o.parent = arm
        md = o.modifiers.new('arm', 'ARMATURE'); md.object = arm
    arm.name = 'petunia-rig'
    for x in bpy.context.selected_objects: x.select_set(False)
    arm.select_set(True); [o.select_set(True) for o in allm]
    kw = dict(filepath=os.path.join(OUT, 'gown.glb'), export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_materials='EXPORT',
              export_image_format='NONE', export_animations=False, export_skins=True, export_def_bones=False, export_tangents=False)
    try: bpy.ops.export_scene.gltf(export_vertex_color='ACTIVE', export_all_vertex_colors=False, **kw)
    except TypeError: bpy.ops.export_scene.gltf(**kw)
    lin = lambda c: '#%02x%02x%02x' % tuple(int(round(255 * max(0, min(1, v)) ** (1 / 2.2))) for v in c)
    cloth = {'crepe': lin((.11, .005, .021)), 'tier': lin((.055, .0028, .0105)), 'copper': lin((.085, .013, .012)), 'rose': lin((.075, .0035, .014)),
             'blackcrepe': lin((.009, .008, .009)), 'petticoat': lin((.012, .01, .011)), 'lace': lin((.008, .007, .008)), 'jet': lin((.012, .006, .008)), 'leather': lin((.012, .010, .010))}
    info = {'made': '2 Jan 2027', 'neckTop': NECK_TOP, 'cloth': cloth, 'material': names, 'triangles': {k: v[1] for k, v in rep.items()}, 'total': sum(v[1] for v in rep.values()),
            'bones': len(arm.data.bones)}
    json.dump(info, open(os.path.join(OUT, 'dressed.json'), 'w'), indent=1)
    log('total triangles', info['total'], '; gown.glb', os.path.getsize(kw['filepath']) // 1024, 'KB')
    if '--keep' in extra: bpy.ops.wm.save_as_mainfile(filepath='/home/claude/scratch/dressed-light.blend')
