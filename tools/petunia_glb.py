"""The 3D Petunia as a real-time model for the site (27 Dec 2026).

Marie: "I do eventually want something animated, so we can do a full render of her in 3D later and put it in one of the
private rooms for experiments." And: she is fine with her face MODEL being public; her photos and the fitting files stay in
the private face kit, read here from the work folder. This writes, into assets/petunia3d/:

  head.glb       her head and neck (the fitted mesh, subdivided once), the dust sheet and its ribbon, the hair pad and bun form
  skin.webp      her skin, baked from the render material onto the head's own layout
  hair.bin       her hair, brows and lashes as strand centre lines (16-bit), a few thousand of the render's strands; the page
                 builds flat ribbons or thin tubes from them, so the download stays about a megabyte
  petunia.json   where her eyes sit, their colour, the neck pivot, and how to read hair.bin

A phone cannot draw the render's half a million hairs, so this is a different, lighter hair: fewer, wider strands over the
solid pad. Everything is in the page's axes (x right, y up, z toward the viewer).

  python3 tools/petunia_glb.py
"""
import sys, os, math, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0], 'look']
import numpy as np
import face_build as FB
import bpy, bmesh
from mathutils import Vector
import parlor_petunia as PP
import cv2

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'petunia3d'); os.makedirs(OUT, exist_ok=True)
Y = lambda p: [round(float(p[0]), 5), round(float(p[2]), 5), round(float(-p[1]), 5)]      # Blender (z up, facing -y) to the page (y up, facing +z)
# how each kind of hair is drawn: [name starts with, strands kept, spacing of points (m), ribbon or tube, width (m), colours (sRGB)]
KINDS = [('gibson-tease', 0, 0, '', 0, None), ('gibson-escapes', 600, .004, 'tube', .0011, ['#d2551f', '#c2471a', '#e0702c']),
         ('gibson-hairline', 2600, .007, 'ribbon', .0034, ['#c9501e', '#b94418', '#d8652a']), ('gibson-tendrils', 900, .004, 'tube', .0013, ['#d2551f', '#c2471a', '#e0702c']),
         ('gibson-hair', 6000, .013, 'ribbon', .0056, ['#c44a1a', '#b23e15', '#d35d24', '#a83a14']),
         ('brows3', 500, .002, 'tube', .0005, ['#c08a68']), ('brows', 500, .002, 'tube', .0007, ['#8a4a26', '#7a3f20', '#9c5a30']),
         ('lashline', 10, .0015, 'tube', .0011, ['#2a130d']), ('lashes', 900, .0015, 'tube', .0006, ['#3a1c12', '#4a2416', '#57301c'])]

def strands_of(ob, dg):
    """the finished strands of a hair object, after its grooming modifiers: (points, first point of each strand)"""
    M = np.array(ob.matrix_world)
    if ob.type == 'CURVE':                      # brows and lashes are drawn curves, one spline a hair
        pts = []; off = [0]
        for sp in ob.data.splines:
            q = [tuple(b.co) for b in sp.bezier_points] if sp.type == 'BEZIER' else [tuple(p.co)[:3] for p in sp.points]
            if len(q) > 1: pts += q; off.append(len(pts))
        if len(off) < 2: return None, None
        P = np.array(pts, np.float32); return P @ M[:3, :3].T + M[:3, 3], np.array(off, np.int32)
    geo = ob.evaluated_get(dg).evaluated_geometry(); cu = geo.curves
    if cu is None: return None, None
    n = len(cu.curves); off = np.zeros(n + 1, np.int32); cu.curve_offset_data.foreach_get('value', off)
    P = np.zeros(len(cu.points) * 3, np.float32); cu.attributes['position'].data.foreach_get('vector', P); P = P.reshape(-1, 3)
    P = P @ M[:3, :3].T + M[:3, 3]
    return P, off

def resample(p, gap, lo=4, hi=30):
    d = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(d)])
    if L[-1] < 1e-5: return None
    k = int(min(hi, max(lo, math.ceil(L[-1] / gap) + 1))); t = np.linspace(0, L[-1], k)
    return np.stack([np.interp(t, L, p[:, a]) for a in range(3)], 1)

def main():
    # her head as she approved it (face_build's own fit). The body-fit shapes are left out here: they are for her figure, and they
    # also fatten the face by up to 5 mm at the lids, which left her eyeballs sunk and too close together: she looked cross-eyed
    s, body = FB.blender_body(FB.fitted_targets())
    md = body.obj.modifiers.new('arm', 'ARMATURE'); md.object = body.arm
    import costume_tour as CT
    CT.stance(body)                                    # arms down, as she stands in the parlor, so her shoulders sit under the sheet
    FB.dress_head(s, body, hair='gibson')
    bpy.context.view_layer.update()
    before = set(bpy.data.objects); top = PP.sheet(body); trim = [o for o in bpy.data.objects if o not in before]
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects: print('  have', o.type, o.name, len(o.data.vertices) if o.type == 'MESH' else '')

    # ---- her head and neck: the fitted mesh above the ribbon, subdivided once
    ev = body.obj.evaluated_get(dg); hm = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    head = bpy.data.objects.new('head', hm); bpy.context.collection.objects.link(head); head.matrix_world = body.obj.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(hm); MW = head.matrix_world
    # her lid corners and middles on this very mesh: the fit's own landmark points, each moved to the nearest point of the head
    MK = json.load(open(os.path.join(FB.WD, 'marks.json'))); mv = MK['mesh_verts']; FP = FB.fitted_points()[1]; HV = np.array([tuple(MW @ v.co) for v in hm.vertices]); LID = {}
    for k in (263, 362, 386, 374, 33, 133, 159, 145):
        d = np.linalg.norm(HV - FP[mv[k]], axis=1); LID[k] = Vector(HV[int(np.argmin(d))]); print('  landmark %d sits %.1f mm from the head' % (k, d.min() * 1000))
    W_ = [MW @ v.co for v in bm.verts]; nk_ = [w for w in W_ if abs(w.z - top) < .012]; ncy = (max(w.y for w in nk_ if abs(w.x) < .07) + min(w.y for w in nk_ if abs(w.x) < .07)) / 2
    # only her head and the column of her neck: the shoulders stay behind, under the sheet
    bmesh.ops.delete(bm, geom=[v for v, w in zip(bm.verts, W_) if w.z < top - .06 or (w.z < top + .012 and math.hypot(w.x, w.y - ncy) > .075)], context='VERTS')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(hm); bm.free()
    for o in bpy.context.selected_objects: o.select_set(False)
    head.select_set(True); bpy.context.view_layer.objects.active = head
    head.modifiers.new('s', 'SUBSURF').levels = 1; bpy.ops.object.modifier_apply(modifier='s')
    for p in hm.polygons: p.use_smooth = True
    # baked onto the face map's own layout (face_build.face_uv): head and neck only, nothing overlapping, and her photo's detail
    # lands texel for texel
    bk = hm.uv_layers['faceuv']; hm.uv_layers.active = bk; bk.active_render = True      # (renamed only after the bake: the skin reads this layer by name)
    img = bpy.data.images.new('skin-bake', 2048, 2048, alpha=False)
    for sl in head.material_slots:
        m = sl.material
        if not m or not m.use_nodes: continue
        N = m.node_tree.nodes; L = m.node_tree.links.new; b = N.get('Principled BSDF'); mo = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        em = N.new('ShaderNodeEmission')
        if b and b.inputs['Base Color'].links: L(b.inputs['Base Color'].links[0].from_socket, em.inputs['Color'])
        elif b: em.inputs['Color'].default_value = b.inputs['Base Color'].default_value
        L(em.outputs[0], mo.inputs['Surface'])
        tn = N.new('ShaderNodeTexImage'); tn.image = img; N.active = tn
    s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.render.bake.margin = 8
    bpy.ops.object.bake(type='EMIT')
    png = '/home/claude/scratch/petunia-skin-bake.png'; img.filepath_raw = png; img.file_format = 'PNG'; img.save()
    # the page has no shadows of its own, so the shade that lives in her nostrils, between her lips, round her eyes and in her
    # ears is baked in: how much open sky each point sees within three centimetres, laid over the skin as a warm darkening
    ao = bpy.data.images.new('skin-ao', 1024, 1024, alpha=False)
    for sl in head.material_slots:
        if sl.material and sl.material.use_nodes: N = sl.material.node_tree.nodes; tn = N.new('ShaderNodeTexImage'); tn.image = ao; N.active = tn
    hid = [o for o in bpy.data.objects if o is not head and not o.name.startswith(('eye', 'caruncle')) and not o.hide_render]      # her own first mesh lies exactly on this one, and hair would blotch her brow
    for o in hid: o.hide_render = True
    s.world.light_settings.distance = .03; s.cycles.samples = 48
    bpy.ops.object.bake(type='AO')
    for o in hid: o.hide_render = False
    apng = '/home/claude/scratch/petunia-skin-ao.png'; ao.filepath_raw = apng; ao.file_format = 'PNG'; ao.save()
    raw = cv2.imread(png)
    tex = raw.astype(np.float32); a = cv2.resize(cv2.imread(apng, cv2.IMREAD_GRAYSCALE), tex.shape[1::-1], interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    a = np.clip((cv2.GaussianBlur(a, (0, 0), 1.5) - .12) / .78, 0, 1)[..., None]; shade = np.array([.20, .24, .46], np.float32)      # b, g, r: shadow in skin is warm
    tex = np.clip(tex * (shade + (1 - shade) * a), 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, 'skin.webp'), tex, [cv2.IMWRITE_WEBP_QUALITY, 92])
    for l in [l for l in hm.uv_layers if l.name != 'faceuv']: hm.uv_layers.remove(l)
    hm.uv_layers['faceuv'].name = 'bake'
    plain = bpy.data.materials.new('skin-export'); hm.materials.clear(); hm.materials.append(plain)

    # ---- where her eyes are, as the render places them
    es = json.load(open(os.path.join(FB.WD, 'eyes.json'))); eyes = {}
    for side, h in (('L', 'l-eye'), ('R', 'r-eye')):
        pts = body.helper(h); c = sum(pts, Vector()) / len(pts); r = max((p - c).length for p in pts) * .945; c = c + Vector(es['offsets'].get(side, (0, 0, 0)))
        a_, b_, u_, l_ = (263, 362, 386, 374) if side == 'L' else (33, 133, 159, 145)
        print('  eye %s: ball x %.4f, opening %.4f to %.4f (middle %.4f); ball z %.4f, opening middle %.4f; ball front y %.4f, lids y %.4f' % (side, c.x, LID[a_].x, LID[b_].x, (LID[a_].x + LID[b_].x) / 2, c.z, (LID[u_].z + LID[l_].z) / 2, c.y - r, (LID[u_].y + LID[l_].y) / 2))
        # the colour of her lid, read from the baked skin just above the eye, for the blink
        kd = min(range(len(hm.vertices)), key=lambda i: ((MW @ hm.vertices[i].co) - (c + Vector((0, -r * .8, r * 1.45)))).length_squared)
        lp = next(l for l in hm.loops if l.vertex_index == kd); u, v = hm.uv_layers['bake'].data[lp.index].uv
        px = raw[int((1 - v) * (raw.shape[0] - 1)), int(u * (raw.shape[1] - 1))].astype(float) * .93      # from the unshaded skin, a touch darker, as a lowered lid is
        eyes[side] = {'c': Y(c), 'r': round(r, 5), 'lid': [int(px[2]), int(px[1]), int(px[0])], 'caruncle': Y(es['caruncle'][side])}
    mid = (Vector(body.helper('l-eye')[0]) + Vector(body.helper('r-eye')[0])) / 2

    # ---- hair, brows and lashes: a share of the render's strands, as centre lines
    rng = np.random.default_rng(19); allp = []; kinds = []
    for ob in [o for o in bpy.data.objects if o.type in ('CURVES', 'CURVE')]:
        kind = next((k for k in KINDS if ob.name.startswith(k[0])), None)
        if not kind: print('  hair not exported:', ob.name); continue
        if not kind[1]: continue
        P, off = strands_of(ob, dg)
        if P is None: print('  no strands in', ob.name); continue
        n = len(off) - 1; pick = np.sort(rng.choice(n, min(n, kind[1]), replace=False)); got = []
        for i in pick:
            q = resample(P[off[i]:off[i + 1]], kind[2])
            if q is not None: got.append(q)
        print('  %s: %d of %d strands, %d points' % (ob.name, len(got), n, sum(len(g) for g in got)))
        ex = next((k for k in kinds if k['name'] == kind[0]), None)
        if ex: ex['strands'] += got
        else: kinds.append({'name': kind[0], 'draw': kind[3], 'width': kind[4], 'colors': kind[5], 'strands': got})
        allp += got
    A = np.concatenate(allp); A = np.stack([A[:, 0], A[:, 2], -A[:, 1]], 1); lo3, hi3 = A.min(0), A.max(0)
    blob = b''; man = []
    for k in kinds:
        cnt = np.array([len(g) for g in k['strands']], np.uint8); pts = np.concatenate(k['strands']); pts = np.stack([pts[:, 0], pts[:, 2], -pts[:, 1]], 1)
        q = np.round((pts - lo3) / (hi3 - lo3) * 65535 - 32768).astype('<i2')
        pad = (-len(blob) - len(cnt)) % 2
        man.append({'name': k['name'], 'draw': k['draw'], 'width': k['width'], 'colors': k['colors'], 'strands': len(cnt), 'points': len(pts), 'counts': len(blob), 'at': len(blob) + len(cnt) + pad})
        blob += cnt.tobytes() + b'\0' * pad + q.tobytes()
    open(os.path.join(OUT, 'hair.bin'), 'wb').write(blob)

    # ---- the sheet, its ribbon, the hair pad and the bun's middle, with the head, in one file
    sheet = bpy.data.objects['dust-sheet']
    for md in list(sheet.modifiers): sheet.modifiers.remove(md)
    k = 0; send = [head, sheet]
    for o in trim:
        if o.type == 'MESH':
            for pl in o.data.polygons: pl.use_smooth = True
    for o in trim:
        if o is sheet or o.type != 'MESH': continue
        o.name = 'ribbon-%d' % k; k += 1; send.append(o)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith('hair-') and o not in send: send.append(o)
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in send:
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.hide_render = False; o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'head.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_skins=False)
    neck = np.array([tuple(MW @ v.co) for v in hm.vertices]); nk = neck[np.abs(neck[:, 2] - top) < .012]
    info = {'made': '27 Dec 2026', 'top': round(top, 4), 'pivot': Y((0, (nk[:, 1].max() + nk[:, 1].min()) / 2, top - .01)), 'skull': Y((0, mid.y + .085, mid.z + .035)),
            'eyes': eyes, 'iris': [round(c, 4) for c in es['iris']], 'hair': {'lo': [round(float(x), 5) for x in lo3], 'hi': [round(float(x), 5) for x in hi3], 'kinds': man}}
    json.dump(info, open(os.path.join(OUT, 'petunia.json'), 'w'))
    for f in sorted(os.listdir(OUT)): print('  wrote', f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')

if __name__ == '__main__':
    main()
