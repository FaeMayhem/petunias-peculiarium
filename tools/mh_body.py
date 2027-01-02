"""A real body under the characters (17 Dec 2026): the MakeHuman base mesh (CC0, tools/mh-assets) shaped by its targets, with its
default skeleton and weights, built into Blender as a skinned mesh you can pose bone by bone.

  body = build_body({'universal-female-young-averagemuscle-averageweight': 1, ...})
  body.obj (the skin mesh), body.arm (the armature), body.joint('head') (a joint position), body.helper('l-eye') (helper vertices)

MakeHuman's units are decimetres with y up; here everything is metres with z up, feet at z = 0, facing -y.
"""
import os, json, math
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

MH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mh-assets')

def _load_obj():
    V, VT, F, G = [], [], [], []
    g = None
    for ln in open(os.path.join(MH, 'base.obj')):
        if ln.startswith('v '): x, y, z = map(float, ln.split()[1:4]); V.append([x, y, z])
        elif ln.startswith('vt '): VT.append(tuple(map(float, ln.split()[1:3])))
        elif ln.startswith('g '): g = ln.split()[1]
        elif ln.startswith('f '):
            idx = [p.split('/') for p in ln.split()[1:]]
            F.append(([int(a[0]) - 1 for a in idx], [int(a[1]) - 1 if len(a) > 1 and a[1] else -1 for a in idx])); G.append(g)
    return V, VT, F, G

def _target(name):
    p = os.path.join(MH, 'targets', name if name.endswith('.target') else name + '.target')
    out = []
    for ln in open(p):
        if ln.startswith('#') or not ln.strip(): continue
        a = ln.split(); out.append((int(a[0]), float(a[1]), float(a[2]), float(a[3])))
    return out

def _conv(v): return Vector((v[0] * .1, -v[2] * .1, v[1] * .1))     # decimetres, y up -> metres, z up, facing -y

class Body:
    pass

def build_body(targets, name='body', expression=None, side_weights=None):
    """targets: {target name: weight}. expression: {unit name: weight} from targets/expression (caucasian units).
    side_weights: {unit name: 'L' or 'R'} to apply an expression unit to one side only (a lopsided smile)."""
    V, VT, F, G = _load_obj()
    V = [list(v) for v in V]
    for t, w in targets.items():
        for (i, dx, dy, dz) in _target(t): V[i][0] += w * dx; V[i][1] += w * dy; V[i][2] += w * dz
    for t, w in (expression or {}).items():
        side = (side_weights or {}).get(t)
        for (i, dx, dy, dz) in _target(os.path.join('expression', t)):
            if side == 'L' and V[i][0] < 0: continue          # MakeHuman's +x is the figure's left
            if side == 'R' and V[i][0] > 0: continue
            V[i][0] += w * dx; V[i][1] += w * dy; V[i][2] += w * dz
    P = [_conv(v) for v in V]
    floor = min(p.z for i, p in enumerate(P))
    # the skin: only the body group; keep a map from MakeHuman vertex index to ours
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); vmap = {}
    for (fv, ft), g in zip(F, G):
        if g != 'body': continue
        for i in fv:
            if i not in vmap: vmap[i] = bm.verts.new(P[i] - Vector((0, 0, floor)))
    bm.verts.ensure_lookup_table()
    for (fv, ft), g in zip(F, G):
        if g != 'body': continue
        try: f = bm.faces.new([vmap[i] for i in fv])
        except ValueError: continue
        for lp, ti in zip(f.loops, ft):
            if ti >= 0: lp[uvl].uv = VT[ti]
    bm.verts.index_update(); vmap = {i: v.index for i, v in vmap.items()}
    me = bpy.data.meshes.new(name); bm.to_mesh(me); obj = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(obj)
    for p in obj.data.polygons: p.use_smooth = True
    b = Body(); b.obj = obj; b.vmap = vmap; b.P = [p - Vector((0, 0, floor)) for p in P]; b.G = G; b.F = F
    def helper(gname):
        idx = set()
        for (fv, ft), g in zip(F, G):
            if g == 'helper-' + gname: idx.update(fv)
        return [b.P[i] for i in idx]
    b.helper = helper
    # the skeleton: joint positions are the mean of their vertices
    sk = json.load(open(os.path.join(MH, 'default.mhskel')))
    def jpos(j):
        ids = sk['joints'][j]; return sum((b.P[i] for i in ids), Vector()) / len(ids)
    b.joint = lambda bone: jpos(bone + '____head')
    ad = bpy.data.armatures.new(name + '-rig'); arm = bpy.data.objects.new(name + '-rig', ad); bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, bd in sk['bones'].items():
        e = ad.edit_bones.new(bn); e.head = jpos(bd['head']); e.tail = jpos(bd['tail'])
        if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, .01))
        eb[bn] = e
    for bn, bd in sk['bones'].items():
        if bd['parent']: eb[bn].parent = eb[bd['parent']]
    # rolls from MakeHuman's rotation planes: the bone's local z points along the plane normal
    for bn, bd in sk['bones'].items():
        pl = sk['planes'].get(bd.get('rotation_plane') or '', None)
        if pl and len(pl) == 3:
            a, c, d = (jpos(x) for x in pl); n = (c - a).cross(d - c)
            if n.length > 1e-6: eb[bn].align_roll(n.normalized())
    bpy.ops.object.mode_set(mode='OBJECT')
    # the weights
    W = json.load(open(os.path.join(MH, 'default_weights.mhw')))['weights']
    for bn, lst in W.items():
        vg = obj.vertex_groups.new(name=bn)
        for (i, w) in lst:
            if i in vmap: vg.add([vmap[i]], w, 'REPLACE')
    obj.parent = arm; md = obj.modifiers.new('arm', 'ARMATURE'); md.object = arm
    b.arm = arm
    return b

def pose(body, rots, scales=None):
    """rots: {bone: (x, y, z) degrees, in the bone's own axes}; scales: {bone: s}"""
    for bn, r in rots.items():
        pb = body.arm.pose.bones[bn]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = Euler([math.radians(a) for a in r], 'XYZ')
    for bn, s in (scales or {}).items():
        body.arm.pose.bones[bn].scale = (s, s, s)
    bpy.context.view_layer.update()
