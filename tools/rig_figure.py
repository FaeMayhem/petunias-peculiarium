"""Make the dressed 3D Petunia move as one: her clothes, eyes and hair follow her skeleton, and she can blink (21 Dec 2026).

Marie, 21 Dec: "we should attach the dress with the skeleton, so if she moves, the dress moves with her. Same with her
eyeballs." and "please give her eyelids."

The gown is simulated with her standing still, so each garment is a settled shape with no tie to her bones. Here:
  1. the pose she was dressed in becomes her rest pose (her arms as they hang, her feet together), so every garment already
     matches the skeleton at rest;
  2. each garment takes its bone weights from the skin under it (an average of the nearest few points of her body). Skirts,
     petticoats and the bow take them from her hips, not her legs, so a skirt moves with her pelvis as a skirt does;
  3. her eyes ride on the head bone; the hair rides on the head too;
  4. her eyelids: MakeHuman's own eye-closure shapes (CC0) become two shape keys on her body, blink_L and blink_R.
"""
import os, math
import bpy, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
import mh_body as MB

HIPS = ('skirt', 'tier', 'pet_', 'vent', 'bow', 'hem_piping')        # hang from the hips, not the legs

def _apply_armature(o):
    for m in list(o.modifiers):
        if m.type == 'ARMATURE':
            with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                bpy.ops.object.modifier_apply(modifier=m.name)

def _add_armature(o, arm):
    m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm
    while o.modifiers[0] != m:
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_move_up(modifier=m.name)

def _vmap():
    """the order mh_body gives her skin's vertices: MakeHuman index -> ours"""
    V, VT, F, G = MB._load_obj(); vmap = {}; n = 0
    for (fv, ft), g in zip(F, G):
        if g != 'body': continue
        for i in fv:
            if i not in vmap: vmap[i] = n; n += 1
    return vmap

def add_eyelids(body):
    """blink_L / blink_R from MakeHuman's eye-closure targets (their +x is her left)"""
    vmap = _vmap(); me = body.data
    if len(vmap) != len(me.vertices):
        print('  eyelids: vertex count differs (%d vs %d), skipped' % (len(vmap), len(me.vertices))); return
    if not me.shape_keys: body.shape_key_add(name='Basis', from_mix=False)
    for side, tgt in (('L', 'eye-left-closure'), ('R', 'eye-right-closure')):
        k = body.shape_key_add(name='blink_' + side, from_mix=False)
        for (i, dx, dy, dz) in MB._target(os.path.join('expression', tgt)):
            if i in vmap:
                j = vmap[i]; k.data[j].co = k.data[j].co + Vector((dx * .1, -dz * .1, dy * .1))
    print('  eyelids: blink_L, blink_R')

def rig(parts):
    arm = next(o for o in parts if o.type == 'ARMATURE')
    body = next(o for o in parts if o.name == 'body')
    # 1. the pose she was dressed in becomes her rest pose
    skinned = [o for o in parts if any(m.type == 'ARMATURE' for m in o.modifiers)]
    for o in skinned: _apply_armature(o)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects: o.select_set(o == arm)
    with bpy.context.temp_override(active_object=arm, object=arm, selected_objects=[arm]):
        bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
    for o in skinned: _add_armature(o, arm)
    # 2. every other garment takes its weights from the skin under it
    bw = body.matrix_world
    BP = np.array([bw @ v.co for v in body.data.vertices]); kd = KDTree(len(BP))
    for i, p in enumerate(BP): kd.insert(p, i)
    kd.balance()
    names = [g.name for g in body.vertex_groups]
    W = np.zeros((len(BP), len(names)), np.float32)
    for v in body.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    hipz = .87
    dg = bpy.context.evaluated_depsgraph_get()
    for i_, o in enumerate(list(parts)):
        if o.type == 'CURVE':                                     # piping: made a mesh so it can bend with her
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name + '_m', me)
            for m_ in o.data.materials: me.materials.append(m_)
            bpy.context.scene.collection.objects.link(n); n.matrix_world = o.matrix_world.copy()
            bpy.data.objects.remove(o, do_unlink=True); parts[i_] = n
    for o in parts:
        if o in skinned or o.type != 'MESH' or o.name.startswith(('eye', 'caruncle')): continue
        mw = o.matrix_world
        hips = o.name.startswith(HIPS)
        for g in list(o.vertex_groups): o.vertex_groups.remove(g)
        groups = {}
        for v in o.data.vertices:
            p = mw @ v.co
            if hips and p.z < hipz: p = Vector((p.x * .8, p.y * .8, hipz))   # a skirt hangs from her hips
            near = kd.find_n(p, 6)
            ws = np.array([1 / (d + 1e-4) for _, _, d in near]); ws /= ws.sum()
            row = sum(W[i] * w for (_, i, _), w in zip(near, ws))
            for gi in np.nonzero(row > .02)[0]:
                groups.setdefault(gi, []).append((v.index, float(row[gi])))
        for gi, lst in groups.items():
            vg = o.vertex_groups.new(name=names[gi])
            for vi, w in lst: vg.add([vi], w, 'REPLACE')
        _add_armature(o, arm)
        mwk = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'OBJECT'; o.matrix_world = mwk
    # 3. eyes and hair ride on the head
    for o in parts:
        if o.name.startswith(('eye', 'caruncle', 'gibson')) and o.type in ('MESH', 'CURVES'):
            mwk = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'
            bpy.context.view_layer.update(); o.matrix_world = mwk
    # 4. eyelids
    add_eyelids(body)
    print('  rigged: %d garments follow her skeleton' % sum(1 for o in parts if o.vertex_groups and o not in skinned))
    return arm, body
