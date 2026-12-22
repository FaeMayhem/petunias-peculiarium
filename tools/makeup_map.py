"""A flat map of Petunia's face to paint makeup on by hand (Marie, 20 Dec 2026: "the flat map of the facial map ... so I can
colour some makeup on it by hand in Procreate").

The face map the renders use (face-albedo.png, on the 'faceuv' layout) is Blender's automatic unwrap: dozens of small islands,
fine for a renderer and no good for painting. This makes a second layout, 'paintuv': the face unrolled round the head as one
piece, like a map of a globe, front and centre, 200 degrees round from ear to ear and from below the chin to above the brows.
Her skin, as it renders (lit, translucent, through the renders' colour handling), is baked onto it, so she paints against the
colours she will see.

  python3 tools/makeup_map.py [work folder]       -> face-paintmap.png (2048 px, the face to paint over) and paintuv.npy

To use her painting: paint the makeup on its own layer, export only that layer as a PNG with transparency, at the same size,
saved as face-makeup.png in the work folder. makeup_tint() works out, for every pixel, how much her painting changes the colour
from the map (as light, not as paint on paper), and face_build.dress_head applies that change to her skin, so what she paints
over the map is what the render shows.
Like everything made from her photos, these files stay in the private face kit, not in this repo.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

SPAN = math.radians(100)      # each side of the front centre line

def _frame(body):
    """the layout's frame: the head's centre line (front to back) and the face's height range, from the eyes"""
    from mathutils import Vector
    le = sum(body.helper('l-eye'), Vector()) / len(body.helper('l-eye')); re = sum(body.helper('r-eye'), Vector()) / len(body.helper('r-eye'))
    ez = (le.z + re.z) / 2
    P = np.array([v.co[:] for v in body.obj.data.vertices])
    head = P[(P[:, 2] > ez - .05) & (P[:, 2] < ez + .05)]; cy = float((head[:, 1].min() + head[:, 1].max()) / 2)
    return cy, ez - .17, ez + .13

def _uv(p, cy, z0, z1):
    return (.5 + math.atan2(p[0], -(p[1] - cy)) / (2 * SPAN), (p[2] - z0) / (z1 - z0))

def _layout(o, mw, cy, z0, z1, tree, own_tree, name='paintuv', min_dot=-.25):
    """give mesh object o the 'paintuv' layout: every face you can see from outside the head, round toward the head's centre
    line, is laid out by where it sits; faces hidden behind others (by `tree`, the skin) are parked in a corner"""
    from mathutils import Vector
    me = o.data; uvl = me.uv_layers.get(name) or me.uv_layers.new(name=name); a = np.zeros((len(me.loops), 2), np.float32)
    nm = mw.to_3x3().inverted().transposed()
    for poly in me.polygons:
        c = mw @ Vector(poly.center); nrm = (nm @ Vector(poly.normal)).normalized()
        out = Vector((c.x, c.y - cy, 0))
        if out.length < 1e-6 or not (z0 - .01 < c.z < z1 + .01): continue
        out.normalize()
        if nrm.dot(out) < min_dot: continue                         # facing away: inside a fold, never seen
        hit = tree.ray_cast(c + out * .2, -out)
        if hit[0] is not None and (hit[0] - c).dot(out) > .0015: continue       # something nearer the outside covers it
        if own_tree is not None:
            h2 = own_tree.ray_cast(c + out * .2, -out)
            if h2[0] is not None and (h2[0] - c).dot(out) > .0015: continue
        vs = [mw @ me.vertices[i].co for i in poly.vertices]
        angs = [math.atan2(p.x, -(p.y - cy)) for p in vs]
        if max(angs) - min(angs) > math.pi: continue
        for li, p in zip(poly.loop_indices, vs): a[li] = _uv(p, cy, z0, z1)
    uvl.data.foreach_set('uv', a.ravel()); return a

def paint_uv(body):
    """the 'paintuv' layout on her skin: u round the head (front centre at .5), v up the face; saved beside the face map"""
    import bpy, bmesh
    import face_build as FB
    from mathutils.bvhtree import BVHTree
    o = body.obj; me = o.data
    if 'paintuv' in me.uv_layers: return 'paintuv'
    saved = os.path.join(FB.WD, 'paintuv.npy')
    if os.path.exists(saved):
        a = np.load(saved)
        if len(a) == len(me.loops):
            uvl = me.uv_layers.new(name='paintuv'); uvl.data.foreach_set('uv', a.ravel()); return 'paintuv'
    cy, z0, z1 = _frame(body)
    bm = bmesh.new(); bm.from_mesh(me); tree = BVHTree.FromBMesh(bm); bm.free()
    a = _layout(o, o.matrix_world, cy, z0, z1, tree, None)
    np.save(saved, a); return 'paintuv'

def bake(px=2048, samples=96):
    """her face as she renders, laid out flat: her skin lit evenly from all round (so no one side is in shadow), with its
    translucency, and saved through the renders' own colour handling (the same view transform), so the colours on the map are
    the colours she shows on screen (Marie, 20 Dec: "otherwise, how am I going to get the coloration right?"). The mesh is
    smoothed for the bake so the lids' edges come out as clean curves, and the eyeballs are baked into the openings."""
    import bpy, bmesh
    import face_build as FB, costume_tour as T
    from mathutils.bvhtree import BVHTree
    s, body = FB.blender_body(T.her_targets())
    FB.dress_head(s, body)
    o = body.obj; me = o.data
    for k in [k for k in me.uv_layers.keys() if k == 'paintuv']: me.uv_layers.remove(me.uv_layers[k])
    sv = os.path.join(FB.WD, 'paintuv.npy')
    if os.path.exists(sv): os.remove(sv)
    uvn = paint_uv(body)
    cy, z0, z1 = _frame(body)
    bm = bmesh.new(); bm.from_mesh(me); skin_tree = BVHTree.FromBMesh(bm); bm.free()
    eyes = [ob for ob in bpy.context.scene.objects if ob.type == 'MESH' and ob.name.startswith('eye')]
    for e in eyes:     # the whole front of each eyeball laid out the same way; the skin, baked over it, cuts it at the lids' edges
        _layout(e, e.matrix_world, cy, z0, z1, BVHTree.FromPolygons([], []), None, min_dot=.55)   # its front only
        e.data.uv_layers.active = e.data.uv_layers['paintuv']
    sd = o.modifiers.new('bake_smooth', 'SUBSURF'); sd.levels = sd.render_levels = 2; sd.uv_smooth = 'PRESERVE_BOUNDARIES'
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (1, .97, .94, 1); w.inputs[1].default_value = float(os.environ.get('PEC_MAP_LIGHT', '1.0'))
    img = bpy.data.images.new('paintmap', px, px, alpha=False, float_buffer=True)
    eimg = bpy.data.images.new('eyemap', px, px, alpha=False, float_buffer=True)
    def target(objs, im):
        for ob in objs:
            for m in ob.data.materials:
                N = m.node_tree.nodes; tn = N.get('bake_target') or N.new('ShaderNodeTexImage'); tn.name = 'bake_target'; tn.image = im
                for n in N: n.select = False
                tn.select = True; N.active = tn
    me.uv_layers.active = me.uv_layers[uvn]
    s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.render.bake.margin = 0
    for ob in bpy.context.scene.objects: ob.select_set(False)
    # the skin as lit, on its own image
    target([o], img); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='COMBINED', use_clear=True); o.select_set(False)
    # the eyeballs' fronts in their own colours, unlit (deep in their sockets they catch almost no light: baked as lit they came
    # out black), on a second image; laid in below only where the skin leaves its opening, so the lids' edges set the outline
    if eyes:
        target(eyes, eimg)
        for e in eyes: e.select_set(True)
        bpy.context.view_layer.objects.active = eyes[0]
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True)
        for e in eyes: e.select_set(False)
    out = os.path.join(FB.WD, 'face-paintmap.png')
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'
    s.view_settings.exposure = float(os.environ.get('PEC_MAP_EV', '1.0'))   # the even light up to her renders' brightness
    img.save_render(out, scene=s)
    import cv2
    if eyes:
        ep = out.replace('.png', '-eyes.png'); eimg.save_render(ep, scene=s)
        A = cv2.imread(out); E = cv2.imread(ep); os.remove(ep)
        hole = (A.sum(2) < 12) & (E.sum(2) > 12)
        hole = cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0       # a pixel's overlap under the lid's edge
        A[hole & (E.sum(2) > 12)] = E[hole & (E.sum(2) > 12)]; cv2.imwrite(out, A)
    # any pixel left unbaked inside the face (a sliver at a lid's rim) is filled in from around it
    im = cv2.imread(out); hole = (im.sum(2) < 12).astype(np.uint8) * 255
    hole[:int(px * .05)] = 0; hole[int(px * .95):] = 0
    hole = cv2.morphologyEx(hole, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    im = cv2.inpaint(im, hole, 5, cv2.INPAINT_TELEA)
    big = (cv2.imread(out).sum(2) < 12).astype(np.uint8)                 # and the empty edges of the map, from the nearest skin
    big[int(px * .05):int(px * .95)] = 0
    if big.any(): im = cv2.inpaint(im, big * 255, 9, cv2.INPAINT_TELEA)
    cv2.imwrite(out, im); print('saved', out)
    return out

def _lin(c):
    c = c / 255.; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def makeup_tint(wd):
    """face-makeup-tint.png: per pixel, the painted colour over the map divided by the map's own colour (in light terms), so
    the skin is multiplied by exactly the change she painted; stored as 16-bit, divided by 4 (a change up to 4x)"""
    import cv2
    mk = os.path.join(wd, 'face-makeup.png'); mp = os.path.join(wd, 'face-paintmap.png'); out = os.path.join(wd, 'face-makeup-tint.png')
    if not (os.path.exists(mk) and os.path.exists(mp)): return None
    if os.path.exists(out) and os.path.getmtime(out) > max(os.path.getmtime(mk), os.path.getmtime(mp)): return out
    M = cv2.imread(mp).astype(float); P = cv2.imread(mk, cv2.IMREAD_UNCHANGED).astype(float)
    if P.shape[:2] != M.shape[:2]: P = cv2.resize(P, (M.shape[1], M.shape[0]), interpolation=cv2.INTER_AREA)
    a = P[:, :, 3:4] / 255. if P.shape[2] == 4 else np.ones(M.shape[:2] + (1,))
    C = M * (1 - a) + P[:, :, :3] * a
    t = np.clip(_lin(C) / np.maximum(_lin(M), 1e-3), 0, 4)
    t[a[:, :, 0] < 1 / 255.] = 1
    cv2.imwrite(out, (t / 4 * 65535).astype(np.uint16)); return out

if __name__ == '__main__':
    sys.argv = [sys.argv[0], 'look'] + sys.argv[1:]
    bake()
