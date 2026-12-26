"""Petunia, second build (17 Dec 2026, Marie: the first ones "look like inflatable balloons"). A real body under her: the CC0
MakeHuman base (tools/mh_body.py), shaped and posed in code; clothes cut from the body itself, so they fit; hair from strands;
skin from a layered shader. Reuses the hat, ribbon and hat pins from char_blender.py.

  python3 tools/char_mh.py portrait      -> /home/claude/scratch/p2-portrait.png (head and shoulders, the first test for Marie)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import room3d, mh_body as MB, char_blender as CB
import numpy as np

# ------------------------------------------------------------------------------------------------ skin
def skin_mat(body, pallor=.0):
    """layered skin: a pale base mottled with a little colour, warm flush where blood sits near the surface (cheeks, nose, ears,
    lips' edge, knuckles), fine pores, a touch shinier down the T of the face, and light that sinks into it (subsurface).
    Her stitches at the throat and wrists are drawn by the shader from the body's rest positions."""
    me = body.obj.data
    # rest positions, so the shader's maps stay put when she's posed
    rest = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); rest.data.foreach_set('vector', [c for v in me.vertices for c in v.co])
    # the flush map: distance to a few warm spots, from her own landmarks
    hz = body.joint('head').z
    le, re = body.helper('l-eye'), body.helper('r-eye')
    lc = sum(le, Vector()) / len(le); rc = sum(re, Vector()) / len(re)
    mid = (lc + rc) / 2; fy = min(v.y for v in le + re)
    spots = [(lc + Vector((.012, -.012, -.04)), .035, 1.0), (rc + Vector((-.012, -.012, -.04)), .035, 1.0),   # cheeks
             (mid + Vector((0, -.03, -.035)), .02, .8),                                                     # nose tip
             (lc + Vector((.055, .06, -.01)), .025, .7), (rc + Vector((-.055, .06, -.01)), .025, .7)]       # ears
    for side in ('L', 'R'):
        for f in range(2, 6):
            try: spots.append((body.joint('finger%d-1.%s' % (f, side)), .018, .6))
            except KeyError: pass
    try: lipc = body.joint('oris01')
    except KeyError: lipc = mid + Vector((0, -.02, -.065))
    lips = me.attributes.new('lips', 'FLOAT', 'POINT'); lids = me.attributes.new('lids', 'FLOAT', 'POINT'); lv, dv = [], []
    for v in me.vertices:
        d = v.co - lipc; lv.append(math.exp(-((d.x / .024) ** 2 + (d.z / .011) ** 2 + (max(0, d.y + .005) / .01) ** 2)))
        e = min((v.co - (c + Vector((0, 0, .008)))).length for c in (lc, rc)); dv.append(math.exp(-(e / .016) ** 2))
    lips.data.foreach_set('value', lv); lids.data.foreach_set('value', dv)
    # freckles (Marie, 17 Dec: "Yes she can have freckles!"): thick across the nose and the tops of the cheeks, a scatter over
    # the forehead, chin and ears, a light dusting down the throat and over the shoulders
    nose = mid + Vector((0, -.03, -.025))
    fk = me.attributes.new('freckle', 'FLOAT', 'POINT'); fv = []
    for v in me.vertices:
        p = v.co; a = 0
        a = max(a, math.exp(-(((p.x - nose.x) / .06) ** 2 + ((p.z - nose.z) / .022) ** 2)) * (1 if p.y < mid.y + .02 else 0))
        a = max(a, .4 * math.exp(-(((p.z - (mid.z + .045)) / .03) ** 2)) * (1 if p.y < mid.y and v.co.z > mid.z else 0))
        a = max(a, .3 * (1 if p.z > mid.z - .12 and p.z < mid.z - .04 and p.y < mid.y else 0))
        a = max(a, .22 * math.exp(-((p.z - (hz - .25)) / .12) ** 2))                          # throat, chest and shoulders
        fv.append(a)
    fk.data.foreach_set('value', fv)
    fl = me.attributes.new('flush', 'FLOAT', 'POINT'); vals = []
    for v in me.vertices:
        a = 0
        for (c, r, w) in spots: a = max(a, w * math.exp(-((v.co - c).length / r) ** 2))
        vals.append(a)
    fl.data.foreach_set('value', vals)
    m = bpy.data.materials.new('skin2'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N['Principled BSDF']
    at_r = N.new('ShaderNodeAttribute'); at_r.attribute_name = 'rest'
    at_f = N.new('ShaderNodeAttribute'); at_f.attribute_name = 'flush'
    base = (.6 - pallor, .43 - pallor, .37 - pallor)
    tp = os.path.join(os.path.dirname(os.environ.get('PEC_FACE', '/home/claude/scratch/face/face-albedo.png')), 'face-tone.json')
    if os.path.exists(tp):   # the body tinted to the face's average tone (sRGB to linear), with her faint pallor
        import json as _j; bgr = _j.load(open(tp))['tone_bgr']
        base = tuple(max(0, ((c / 255) ** 2.2) * 1.08 - pallor * .5) for c in (bgr[2], bgr[1], bgr[0]))
    mot = N.new('ShaderNodeTexNoise'); mot.inputs['Scale'].default_value = 40; mot.inputs['Detail'].default_value = 4; L(at_r.outputs['Vector'], mot.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (base[0] * .93, base[1] * .9, base[2] * .9, 1); ramp.color_ramp.elements[1].color = (base[0] * 1.03, base[1] * 1.02, base[2] * 1.04, 1)
    L(mot.outputs['Fac'], ramp.inputs['Fac'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    L(at_f.outputs['Fac'], mix.inputs['Factor']); L(ramp.outputs['Color'], mix.inputs['A']); mix.inputs['B'].default_value = (1, .62, .6, 1)
    # the stitches: a ring of short dark dashes round the throat and each wrist, in rest space
    def ring(center, axis_z, radius_hint):
        # distance from the ring's plane is |(p - c).axis|; dashes by angle round the axis
        sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; L(at_r.outputs['Vector'], sub.inputs[0]); sub.inputs[1].default_value = center
        dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(sub.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = axis_z
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(dot.outputs['Value'], ab.inputs[0])
        band = N.new('ShaderNodeMath'); band.operation = 'LESS_THAN'; L(ab.outputs[0], band.inputs[0]); band.inputs[1].default_value = .0012
        # dashes: sin of the angle round the ring
        sep = N.new('ShaderNodeSeparateXYZ'); L(sub.outputs[0], sep.inputs[0])
        at2 = N.new('ShaderNodeMath'); at2.operation = 'ARCTAN2'
        if abs(axis_z[2]) > .7: L(sep.outputs['Y'], at2.inputs[0]); L(sep.outputs['X'], at2.inputs[1])
        else: L(sep.outputs['Z'], at2.inputs[0]); L(sep.outputs['Y'], at2.inputs[1])
        mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L(at2.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = 22
        sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L(mul.outputs[0], sn.inputs[0])
        gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; L(sn.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = .2
        st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; L(band.outputs[0], st.inputs[0]); L(gt.outputs[0], st.inputs[1])
        ln_ = N.new('ShaderNodeVectorMath'); ln_.operation = 'LENGTH'; L(sub.outputs[0], ln_.inputs[0])              # only near the ring itself,
        near = N.new('ShaderNodeMath'); near.operation = 'LESS_THAN'; L(ln_.outputs['Value'], near.inputs[0]); near.inputs[1].default_value = radius_hint * 1.4   # not wherever its plane cuts the body
        st2 = N.new('ShaderNodeMath'); st2.operation = 'MULTIPLY'; L(st.outputs[0], st2.inputs[0]); L(near.outputs[0], st2.inputs[1])
        return st2
    nk = body.joint('neck02'); masks = [ring(tuple(nk - Vector((0, 0, .015))), (0, 0, 1), .05)]
    for side in ('L', 'R'):
        wj = body.joint('wrist.' + side); el = body.joint('lowerarm02.' + side); ax = (wj - el).normalized()
        masks.append(ring(tuple(wj - ax * .01), tuple(ax), .03))
    acc = masks[0]
    for mm in masks[1:]:
        mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L(acc.outputs[0], mx.inputs[0]); L(mm.outputs[0], mx.inputs[1]); acc = mx
    mix2 = N.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; L(acc.outputs[0], mix2.inputs['Factor']); L(mix.outputs['Result'], mix2.inputs['A']); mix2.inputs['B'].default_value = (.18, .05, .07, 1)
    at_l = N.new('ShaderNodeAttribute'); at_l.attribute_name = 'lips'; at_d = N.new('ShaderNodeAttribute'); at_d.attribute_name = 'lids'
    mix3 = N.new('ShaderNodeMix'); mix3.data_type = 'RGBA'; mix3.blend_type = 'MULTIPLY'; L(at_l.outputs['Fac'], mix3.inputs['Factor']); L(mix2.outputs['Result'], mix3.inputs['A']); mix3.inputs['B'].default_value = (.78, .36, .4, 1)
    mix4 = N.new('ShaderNodeMix'); mix4.data_type = 'RGBA'; mix4.blend_type = 'MULTIPLY'; L(at_d.outputs['Fac'], mix4.inputs['Factor']); L(mix3.outputs['Result'], mix4.inputs['A']); mix4.inputs['B'].default_value = (.82, .7, .74, 1)
    # the freckles themselves: small irregular spots in rest space, each a little different in size and depth of colour
    at_k = N.new('ShaderNodeAttribute'); at_k.attribute_name = 'freckle'
    vf = N.new('ShaderNodeTexVoronoi'); vf.inputs['Scale'].default_value = 260; vf.inputs['Randomness'].default_value = 1; L(at_r.outputs['Vector'], vf.inputs['Vector'])
    wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 900; L(at_r.outputs['Vector'], wn.inputs['Vector'])
    sepc = N.new('ShaderNodeSeparateColor'); L(vf.outputs['Color'], sepc.inputs['Color'])
    keep = N.new('ShaderNodeMath'); keep.operation = 'LESS_THAN'; L(sepc.outputs['Red'], keep.inputs[0]); L(at_k.outputs['Fac'], keep.inputs[1])   # how many cells carry a freckle
    size = N.new('ShaderNodeMath'); size.operation = 'MULTIPLY_ADD'; L(sepc.outputs['Green'], size.inputs[0]); size.inputs[1].default_value = .22; size.inputs[2].default_value = .1
    dd = N.new('ShaderNodeMath'); dd.operation = 'MULTIPLY_ADD'; L(wn.outputs['Fac'], dd.inputs[0]); dd.inputs[1].default_value = .12; L(vf.outputs['Distance'], dd.inputs[2])   # ragged edges
    spot = N.new('ShaderNodeMath'); spot.operation = 'LESS_THAN'; L(dd.outputs[0], spot.inputs[0]); L(size.outputs[0], spot.inputs[1])
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; L(spot.outputs[0], fm.inputs[0]); L(keep.outputs[0], fm.inputs[1])
    depth = N.new('ShaderNodeMath'); depth.operation = 'MULTIPLY_ADD'; L(sepc.outputs['Blue'], depth.inputs[0]); depth.inputs[1].default_value = .45; depth.inputs[2].default_value = .4
    fm2 = N.new('ShaderNodeMath'); fm2.operation = 'MULTIPLY'; L(fm.outputs[0], fm2.inputs[0]); L(depth.outputs[0], fm2.inputs[1])
    mix5 = N.new('ShaderNodeMix'); mix5.data_type = 'RGBA'; mix5.blend_type = 'MULTIPLY'; L(fm2.outputs[0], mix5.inputs['Factor']); L(mix4.outputs['Result'], mix5.inputs['A']); mix5.inputs['B'].default_value = (.66, .4, .28, 1)
    # Marie's face (18 Dec 2026): her photos projected onto the head and baked into the skin map (tools/face_project.py). It takes over
    # wherever it has coverage; the rest of the body keeps the layered skin, tinted to the face's average tone. The map is kept OUT of
    # the public repo (it is made from her photos): PEC_FACE points at it, default /home/claude/scratch/face/face-albedo.png.
    fp = os.environ.get('PEC_FACE', '/home/claude/scratch/face/face-albedo.png')
    if os.path.exists(fp):
        ft = N.new('ShaderNodeTexImage'); ft.image = bpy.data.images.load(fp); ft.image.colorspace_settings.name = 'sRGB'; ft.interpolation = 'Cubic'; ft.extension = 'EXTEND'   # no wrap at the map's edge
        import face_project as FP; uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = FP.add_face_uv(body); L(uvn.outputs['UV'], ft.inputs['Vector'])
        fm = N.new('ShaderNodeMix'); fm.data_type = 'RGBA'
        L(ft.outputs['Alpha'], fm.inputs['Factor']); L(mix5.outputs['Result'], fm.inputs[6]); L(ft.outputs['Color'], fm.inputs[7])
        L(fm.outputs[2], b.inputs['Base Color'])
    else:
        L(mix5.outputs['Result'], b.inputs['Base Color'])
    # pores and roughness
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 900; L(at_r.outputs['Vector'], vor.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .06; bump.inputs['Distance'].default_value = .0004; L(vor.outputs['Distance'], bump.inputs['Height'])
    L(bump.outputs['Normal'], b.inputs['Normal'])
    rr = N.new('ShaderNodeMapRange'); L(at_f.outputs['Fac'], rr.inputs['Value']); rr.inputs['To Min'].default_value = .5; rr.inputs['To Max'].default_value = .38
    L(rr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Subsurface Weight'].default_value = .5; b.inputs['Subsurface Radius'].default_value = (1, .4, .25); b.inputs['Subsurface Scale'].default_value = .004
    b.inputs['Coat Weight'].default_value = .05
    me.materials.clear(); me.materials.append(m)
    return m

# ------------------------------------------------------------------------------------------------ eyes, brows, lashes
PUPIL = .15   # pupil edge, as a fraction of the eyeball's radius (face_build sets her own)
IRIS_K = float(os.environ.get('PEC_IRIS_K', '.94'))   # the iris's size scales WITH this (it divides the ring positions); .94 makes Marie's iris span 50% of the eye opening's width, hers being 47% (19 Dec)

def eyes(body, iris=(.22, .38, .18), profile=None, offsets=None, caruncle=None):
    """profile: optional list of linear RGB colours from the iris centre to its rim (Marie's own, measured from her photo);
    offsets: optional {'L': (dx, dy, dz), 'R': ...} in metres, moving each eyeball from the base head's eye position"""
    out = []
    for side, h in (('L', 'l-eye'), ('R', 'r-eye')):
        pts = body.helper(h); c = sum(pts, Vector()) / len(pts); r = max((p - c).length for p in pts) * .945   # tucked a little under the lids, so no white shows at the waterline (18 Dec)
        m = bpy.data.materials.new('eye' + side); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
        tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep.inputs[0])
        # looking out along -y: radial distance from the front pole in x, z
        cx = N.new('ShaderNodeCombineXYZ'); L(sep.outputs['X'], cx.inputs['X']); L(sep.outputs['Z'], cx.inputs['Y'])
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(cx.outputs[0], ln.inputs[0])
        fr = N.new('ShaderNodeMath'); fr.operation = 'LESS_THAN'; L(sep.outputs['Y'], fr.inputs[0]); fr.inputs[1].default_value = 0
        rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
        # sized like a real eye (Marie, 18 Dec: the tiny irises looked hostile): the iris is about half the eyeball's radius across
        # (11.7 mm on a 12 mm ball), the pupil about a third of the iris, with a soft dark ring at the edge
        e[0].position = .0; e[0].color = (.005, .005, .005, 1); e[1].position = .5; e[1].color = (.8, .76, .73, 1)   # a soft, slightly warm white, not paper white (18 Dec audit)
        # the white goes a soft pinkish grey toward the corners, as a real eye's does, so no bright white shows at the lid line (Marie, 18 Dec)
        e.new(.66).color = (.82, .79, .76, 1); e.new(.84).color = (.6, .48, .45, 1)
        e.new(PUPIL).color = (.01, .01, .01, 1); e.new(PUPIL + .015).color = (iris[0] * .9, iris[1] * .9, iris[2] * .9, 1); e.new(.28).color = (iris[0] * 1.45, iris[1] * 1.45, iris[2] * 1.3, 1)
        e.new(.40).color = (iris[0] * .75, iris[1] * .75, iris[2] * .75, 1); e.new(.46).color = (.05, .06, .07, 1)
        if profile:   # her own iris: the measured colours laid out from the pupil to the rim, replacing the plain bands
            while True:
                rm = [el for el in e if PUPIL + .005 < el.position < .45]
                if not rm: break
                e.remove(rm[0])
            for k, col in enumerate(profile): e.new(.46 * (k + .5) / len(profile)).color = tuple(col) + (1,)
            # (Marie, 26 Dec: "add the dark rim to the iris") the limbal ring: the iris darkens over its outer tenth into a soft dark edge
            lc_ = profile[-1]; e.new(.415).color = (lc_[0] * .55, lc_[1] * .55, lc_[2] * .6, 1); e.new(.447).color = (.03, .035, .045, 1)
        mr = N.new('ShaderNodeMath'); mr.operation = 'DIVIDE'; L(ln.outputs['Value'], mr.inputs[0]); mr.inputs[1].default_value = r * IRIS_K   # IRIS_K < 1 makes the iris (and pupil) smaller
        L(mr.outputs[0], rp.inputs['Fac'])
        # fine radial fibres: a noise that changes only with the angle round the pupil (the direction, not the distance)
        nd = N.new('ShaderNodeVectorMath'); nd.operation = 'NORMALIZE'; L(cx.outputs[0], nd.inputs[0])
        fb = N.new('ShaderNodeTexNoise'); fb.inputs['Scale'].default_value = 28; fb.inputs['Detail'].default_value = 8; L(nd.outputs[0], fb.inputs['Vector'])
        fm = N.new('ShaderNodeMapRange'); L(fb.outputs['Fac'], fm.inputs['Value']); fm.inputs['To Min'].default_value = .6; fm.inputs['To Max'].default_value = 1.35
        irisband = N.new('ShaderNodeMath'); irisband.operation = 'LESS_THAN'; L(mr.outputs[0], irisband.inputs[0]); irisband.inputs[1].default_value = .45
        fmix = N.new('ShaderNodeMix'); fmix.data_type = 'FLOAT'; L(irisband.outputs[0], fmix.inputs['Factor']); fmix.inputs['A'].default_value = 1; L(fm.outputs['Result'], fmix.inputs['B'])
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
        L(rp.outputs['Color'], mul.inputs['A']); L(fmix.outputs['Result'], mul.inputs['B']); L(mul.outputs['Result'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .05; b.inputs['Coat Weight'].default_value = 0      # (26 Dec) no clear coat: round the steep rim of the cornea it darkened the iris beneath it, a dark crescent on the side toward the nose that read as a second outline. The surface's own shine gives the catchlight
        b.inputs['IOR'].default_value = 1.376; b.inputs['Coat IOR'].default_value = 1.376; b.inputs['Coat Roughness'].default_value = .02      # a cornea, not varnish: a real one mirrors about 2.5% straight on
        if offsets and side in offsets: c = c + Vector(offsets[side])
        o = sph(r, tuple(c), m, name='eye' + side)
        # the cornea: the eyeball's front swells into a clear dome over the iris, standing about 2.2 mm proud of the white as a real
        # eye's does, so from the side the eye reads as a round orb (Marie, 19 Dec: side-on the eyes looked "deflated", flat).
        # A finer sphere first, so the dome's edge is smooth; the shape is the larger of the white and the dome at each direction.
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=r); bm.to_mesh(o.data); bm.free()
        h, rc = r * (.0001 if os.environ.get('PEC_EYE_NODOME') else .18), r * .62; cy = -(r + h - rc)                      # the dome's centre, on the line looking forward (-y)
        for v in o.data.vertices:
            d = v.co.normalized(); dc = d.y * cy
            t = dc + math.sqrt(max(dc * dc - cy * cy + rc * rc, 0))      # where the ray from the centre meets the dome
            k = .0009; rr = .5 * (r + t + math.sqrt((t - r) ** 2 + k * k))   # a soft maximum, so the dome meets the white without a ridge
            v.co = d * rr
        o.data.update(); [setattr(pl, 'use_smooth', True) for pl in o.data.polygons]
        out.append(o)
        if caruncle and side in caruncle:
            # the caruncle: a small moist pink mound filling the inner corner of the eye
            cm_ = bpy.data.materials.new('caruncle' + side); cm_.use_nodes = True; cb_ = cm_.node_tree.nodes['Principled BSDF']
            cb_.inputs['Base Color'].default_value = (.52, .2, .19, 1); cb_.inputs['Roughness'].default_value = .22
            cb_.inputs['Subsurface Weight'].default_value = .3; cb_.inputs['Coat Weight'].default_value = .6
            out.append(sph(1, tuple(caruncle[side]), cm_, scale=(.0024, .0031, .0026), name='caruncle' + side))
    return out

def strands(name, curves, radius, m, tip=.25, soft_root=False):
    """a hair-curves object from a list of point lists; radius tapers to tip * radius at the end"""
    hc = bpy.data.hair_curves.new(name); hc.add_curves([len(c) for c in curves])
    flat = [x for c in curves for p in c for x in p]
    hc.attributes['position'].data.foreach_set('vector', flat)
    rad = hc.attributes.new('radius', 'FLOAT', 'POINT')
    def rf(k, n):
        t = k / max(1, n - 1); r = radius * (1 - (1 - tip) * t)
        return r * min(1, .25 + 2.5 * t) if soft_root else r                 # a soft hairline: fine at the root
    rad.data.foreach_set('value', [rf(k, len(c)) for c in curves for k in range(len(c))])
    o = bpy.data.objects.new(name, hc); bpy.context.collection.objects.link(o); hc.materials.append(m)
    return o

def hair_mat(name, melanin=.55, red=.85, rough=.3, tint=(1, 1, 1), rnd_col=.12):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    h = N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = melanin; h.inputs['Melanin Redness'].default_value = red; h.inputs['Roughness'].default_value = rough
    h.inputs['Tint'].default_value = (*tint, 1)
    try: h.inputs['Random Color'].default_value = rnd_col; h.inputs['Random Roughness'].default_value = .12
    except KeyError: pass
    nt.links.new(h.outputs[0], N['Material Output'].inputs['Surface']); return m

def brows_lashes(body, browm, lashm, lift_l=.006):
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(body.obj.data); tree = BVHTree.FromBMesh(bm)
    rnd = random.Random(3); cur = []
    for side, h in (('L', 'l-eye'), ('R', 'r-eye')):
        pts = body.helper(h); c = sum(pts, Vector()) / len(pts); r = max((p - c).length for p in pts)
        sg = 1 if side == 'L' else -1
        # brows: an arch over the eye, hairs pointing outward along it; her left one a little higher (knowing)
        for k in range(650):
            t = rnd.random(); ang = math.pi * (.15 + .75 * t)
            x = c.x + sg * (-.5 + 1.35 * t) * r * 1.4; z = c.z + r * 1.45 + rnd.uniform(-.0025, .0025) * (1 - abs(t - .4)) + .006 * math.sin(math.pi * t) + (lift_l * t if side == 'L' else 0)
            y = c.y - r * .55 + .004 * (t - .5) ** 2 * 10
            guess = Vector((x, y - .03, z))
            hit = tree.ray_cast(guess, Vector((0, 1, 0)))
            if hit[0] is None: continue
            nrm = hit[1]; root = hit[0] + nrm * .0004
            d = Vector((sg * .85, 0, .3 - .55 * t)); d = (d - nrm * d.dot(nrm)).normalized()
            cur.append([tuple(root), tuple(root + d * .004 + nrm * .0008), tuple(root + d * .008 + nrm * .0006)])
    br = strands('brows', cur, .0004, browm, .4); bm.free()
    cur = []
    for side in ('l', 'r'):
        for g, up, L in (('eyelashes-2', 1, .009), ('eyelashes-1', -1, .004)):
            pts = body.helper('%s-%s' % (side, g))
            for p in pts:
                for k in range(3 if up > 0 else 1):
                    d = Vector((0, -1, 1.1 * up)).normalized(); q = p + Vector((rnd.uniform(-.0012, .0012), 0, 0))
                    cur.append([tuple(q), tuple(q + d * L * .5), tuple(q + d * L + Vector((0, 0, .002 * up)))])
    la = strands('lashes', cur, .00022, lashm, .3) if cur else None
    return br, la

def curls(body, m, m2, seed=7):
    """Marie, 17 Dec: no ringlets at the sides, no piled-up knot. Curly all over, loosely drawn back, with bulk.
    Each hair follows a path over the skull (front hair round the temples, all of it back to a loose gather behind, then
    hanging a little past it), and coils round that path; hairs are grouped in clumps that share a coil, so the curls read as
    curls and not frizz."""
    rnd = random.Random(seed)
    from mathutils.bvhtree import BVHTree
    _bm = bmesh.new(); _bm.from_mesh(body.obj.data); tree = BVHTree.FromBMesh(_bm)
    le = sum(body.helper('l-eye'), Vector()) / len(body.helper('l-eye')); re_ = sum(body.helper('r-eye'), Vector()) / len(body.helper('r-eye'))
    ez = (le.z + re_.z) / 2; ey = (le.y + re_.y) / 2
    hv = body.obj.vertex_groups['head'].index
    cap = []
    for v in body.obj.data.vertices:
        if not any(g.group == hv and g.weight > .5 for g in v.groups): continue
        p = v.co
        if p.z > ez + .045 or (p.z > ez - .03 and p.y > ey + .075): cap.append(p.copy())
    cc = sum(cap, Vector()) / len(cap); cc.z = ez + .01
    top = max(p.z for p in cap)
    def on_scalp(p):
        front = p.y < ey + .06
        return (p - cc).length < .16 and ((front and p.z > ez + .052) or (not front and p.z > ez - .035 and p.y > ey + .07) or (not front and p.z > ez + .025))
    body.on_scalp = on_scalp; body.hair_top = top; body.hair_cc = cc.copy()
    gather = Vector((cc.x, cc.y + .1, ez - .01))
    clump = {}
    def clump_of(p):
        k = (round(p.x / .018), round(p.y / .018), round(p.z / .018))
        if k not in clump: clump[k] = (rnd.uniform(0, 2 * math.pi), rnd.uniform(.022, .034), rnd.uniform(.006, .011), rnd.choice((-1, 1)))
        return clump[k]
    curves = []
    for p in cap:
        if not on_scalp(p): continue
        for k in range(14):
            root = p + Vector((rnd.uniform(-.004, .004), rnd.uniform(-.004, .004), rnd.uniform(-.003, .003)))
            loc, nor, _i, _d = tree.find_nearest(root); q = loc + nor * .002
            sx = 1 if root.x >= 0 else -1
            wps = [Vector((sx * .1, cc.y + .075, ez + .01)), gather] if root.y < cc.y + .01 else [gather]
            path = [q.copy()]; wi = 0; s_ = 0
            for i in range(60):                                   # over the skull, standing off it more and more (the bulk)
                tgt = wps[wi]; nrm = (q - cc).normalized(); d = tgt - q; d = d - nrm * d.dot(nrm)
                if d.length < .02:
                    if wi + 1 < len(wps): wi += 1; continue
                    break
                q = q + d.normalized() * .006; s_ += .006
                loc, nor, _i, _d = tree.find_nearest(q); q = loc + nor * (.004 + min(.028, s_ * .22) + .006 * rnd.random() * 0)
                path.append(q.copy())
            hang = rnd.uniform(.08, .2) if q.y > cc.y + .06 else 0; d0 = Vector((sx * rnd.uniform(0, .02), .02, -1)).normalized()
            for i in range(int(hang / .006)):                    # and hanging loose behind
                q = q + d0 * .006 + Vector((0, .0015, 0)); path.append(q.copy())
            if len(path) < 4: continue
            ph, per, rad, hand = clump_of(root); ph += rnd.uniform(-.4, .4); rad *= rnd.uniform(.8, 1.15)
            pts = []; s_ = 0
            for i, c in enumerate(path):                          # coil round the path; the coil grows from the root out
                T = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                Nn = (c - cc); Nn = (Nn - T * Nn.dot(T)).normalized(); Bn = T.cross(Nn)
                if i: s_ += (c - path[i - 1]).length
                a = ph + hand * 2 * math.pi * s_ / per; r = rad * min(1, s_ / .03)
                pts.append(tuple(c + (Nn * math.cos(a) * .6 + Bn * math.sin(a)) * r))
            curves.append(pts)
    _bm.free()
    a = strands('hair-curls', curves, .00055, m, .5, soft_root=True)
    return [a], gather

# ------------------------------------------------------------------------------------------------ clothes cut from the body
def cut_from_body(body, name, keep, m, offset=.006, zmin=-1, zmax=9, thick=.002, smooth=0, test=None):
    """a garment that fits: a copy of the skin where the named bones carry most weight, pushed out along the normals, given a
    little thickness. It keeps the skin's weights, so it moves with her."""
    src = body.obj; me = src.data.copy(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.parent = body.arm
    names = {g.index: g.name for g in src.vertex_groups}
    for g in src.vertex_groups: o.vertex_groups.new(name=g.name)
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active
    kill = []
    for v in bm.verts:
        w = v[dl] if dl else {}
        best = max(w.items(), key=lambda kv: kv[1])[0] if w else None
        if test is not None:
            if not test(v.co): kill.append(v)
        elif best is None or not any(names[best].startswith(k) for k in keep) or not (zmin <= v.co.z <= zmax): kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * offset
    if smooth:
        # cloth over a corset, not paint on skin: smooth the garment, but never let it sink closer than `offset` to a smoothed
        # copy of the body (which has lost its small anatomy)
        from mathutils.bvhtree import BVHTree
        bb = bmesh.new(); bb.from_mesh(src.data)
        for k in range(smooth // 2): bmesh.ops.smooth_vert(bb, verts=bb.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bb.normal_update(); tree = BVHTree.FromBMesh(bb)
        br = bmesh.new(); br.from_mesh(src.data); br.normal_update(); real = BVHTree.FromBMesh(br)
        inner = [v for v in bm.verts if not v.is_boundary]
        for it in range(smooth):
            bmesh.ops.smooth_vert(bm, verts=inner, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
            if it % 4 == 3 or it == smooth - 1:
                for v in bm.verts:
                    loc, nor, i, d = tree.find_nearest(v.co)
                    if loc is not None and (v.co - loc).dot(nor) < offset: v.co = loc + nor * offset
        for v in bm.verts:                                               # and never inside the real skin
            loc, nor, i, d = real.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(nor) < offset * .6: v.co = loc + nor * offset * .6
        bb.free(); br.free()
    bm.normal_update()
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(m)
    so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 1
    md = o.modifiers.new('arm', 'ARMATURE'); md.object = body.arm
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = 1
    return o

def frill(center, r0, r1, z0, z1, m, n=26, amp=.25, segs=96, name='frill'):
    """a gathered ruffle: a flared band whose edge waves"""
    bm = bmesh.new(); rings = []
    for k in range(6):
        t = k / 5; r = r0 + (r1 - r0) * t; z = z0 + (z1 - z0) * t
        rings.append([bm.verts.new((center.x + r * (1 + amp * t * math.sin(n * 2 * math.pi * i / segs)) * math.cos(2 * math.pi * i / segs),
                                    center.y + r * (1 + amp * t * math.sin(n * 2 * math.pi * i / segs)) * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs): bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .0015
    return o

def bone_parent(o, body, bone):
    mw = o.matrix_world.copy(); o.parent = body.arm; o.parent_type = 'BONE'; o.parent_bone = bone; bpy.context.view_layer.update(); o.matrix_world = mw

def corset(body, n=25):
    """what a corset does: smooth the chest (the body never shows there), so the bodice over it is smooth"""
    me = body.obj.data; gi = {g.name: g.index for g in body.obj.vertex_groups}
    want = {gi[k] for k in ('breast.L', 'breast.R') if k in gi}
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active
    vs = [v for v in bm.verts if any(g in want and w > .05 for g, w in v[dl].items())]
    for k in range(n): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free()

# ------------------------------------------------------------------------------------------------ Petunia
def petunia2():
    body = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': 1,
                          'female-young-averagemuscle-averageweight-idealproportions': .6, 'female-young-averagemuscle-averageweight-maxcup-averagefirmness': .25,
                          'head-oval': .3},
                         expression={'mouth-corner-puller': .55, 'mouth-compression': .25, 'eyebrows-left-extern-up': .7, 'eye-left-slit': .15, 'eye-right-slit': .3},
                         side_weights={'mouth-corner-puller': 'L'})
    corset(body)
    M = CB.mats(); skin_mat(body, pallor=.03)
    E = eyes(body)
    browm = hair_mat('brow', .45, .95, .35); lashm = hair_mat('lash', .95, .2, .3)
    br, la = brows_lashes(body, browm, lashm)
    hm = hair_mat('copper', .36, 1.0, .26, tint=(1, .9, .85), rnd_col=.18); hm2 = hm
    hair, bun = curls(body, hm, hm2)
    capm = mat('scalpcap', (.22, .06, .02), rough=.7, sheen=.3)
    cap = cut_from_body(body, 'scalp', [], capm, offset=.0012, thick=.0008, test=lambda p: body.on_scalp(p + Vector((0, -.012, -.012))) and body.on_scalp(p + Vector((0, .0, -.014))))
    for o in E + [br, la] + hair:
        if o: bone_parent(o, body, 'head')
    # her clothes: a fitted bodice with long sleeves, cut from the body; a high frilled lace neckline, the choker with jet
    gown = mat('gown2', (.075, .006, .015), rough=.5, sheen=.35, coat=.1, tex=gen_textures()['damask'], scale=14, amt=.2)
    bod = cut_from_body(body, 'bodice', ['spine', 'pelvis', 'clavicle', 'breast', 'upperarm', 'lowerarm', 'shoulder', 'neck01'], gown, offset=.01, smooth=40)
    nk = body.joint('neck02'); nk1 = body.joint('neck01')
    ring_pts = [v.co for v in body.obj.data.vertices if abs(v.co.z - (nk.z - .004)) < .006]
    ncx = sum((p.x for p in ring_pts)) / len(ring_pts); ncy = sum((p.y for p in ring_pts)) / len(ring_pts)
    nr = sum(((p.x - ncx) ** 2 + (p.y - ncy) ** 2) ** .5 for p in ring_pts) / len(ring_pts)
    # the high collar of the bodice, close round the throat, a narrow lace frill at its top edge, a jet brooch at the front
    ruff = lathe([(nr + .013, nk1.z - .07), (nr + .008, nk1.z - .035), (nr + .006, nk1.z - .005), (nr + .0055, nk.z - .01), (nr + .006, nk.z + .022)], (ncx, ncy, 0), gown, segs=64)
    chok = None
    jet = sph(1, (ncx, ncy - nr - .009, nk.z), M['jet'], (.008, .004, .01))
    for o in (ruff, jet): bone_parent(o, body, 'neck01')
    # the small black top hat, tilted, with the ribbon and her hat pins
    hx, hy = -.015, body.hair_cc.y - .025                               # where the hat sits: a little forward of the crown
    hpos = [p.position for o in hair for p in o.data.points]
    near = [p[2] for p in hpos if (p[0] - hx) ** 2 + (p[1] - hy) ** 2 < .035 ** 2]
    hat_z = (sorted(near)[int(len(near) * .85)] if near else body.hair_top + .02) - .006
    F = CB.Fig('hatfig'); CB.petunia_tophat(F, M, hat_z + .02, tilt=-.28); F.root.location = (hx - .03, hy - .02, 0)
    bpy.context.view_layer.update(); bone_parent(F.root, body, 'head')
    # spectacles: round brass rims with amber lenses, on her nose
    le = sum(body.helper('l-eye'), Vector()) / len(body.helper('l-eye')); re = sum(body.helper('r-eye'), Vector()) / len(body.helper('r-eye'))
    sp = []
    for c in (le, re):
        bpy.ops.mesh.primitive_torus_add(major_radius=.019, minor_radius=.0012, major_segments=48, location=(c.x, c.y - .022, c.z - .002)); t = bpy.context.active_object
        t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(M['brass']); sp.append(t)
        sp.append(cyl(.0185, .0012, (c.x, c.y - .022, c.z - .002), M['amber'], rot=(math.pi / 2, 0, 0)))
        sx = 1 if c.x > 0 else -1
        sp.append(CB.tube([(c.x + sx * .019, c.y - .02, c.z), (c.x + sx * .03, c.y - .005, c.z + .002), (c.x + sx * .035, c.y + .07, c.z - .005)], .0009, M['brass'], 'temple'))
    sp.append(CB.tube([(le.x - .019, le.y - .022, le.z), (0, le.y - .028, le.z + .004), (re.x + .019, re.y - .022, re.z)], .001, M['brass'], 'bridge'))
    for o in sp: bone_parent(o, body, 'head')
    return body

def look(body, pose_name='portrait'):
    if pose_name == 'portrait':
        MB.pose(body, {'upperarm01.L': (0, 0, 52), 'upperarm01.R': (0, 0, -52), 'head': (6, 0, -8), 'neck02': (0, 0, -4)}, {'head': 1.05})

def render_portrait(out='/home/claude/scratch/p2-portrait.png', samples=64, res=(900, 1100), close=False):
    s = reset()
    body = petunia2(); look(body)
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.05, .035, .04, 1); w.inputs[1].default_value = 1
    area((-1.5, -1.0, 2.1), 42, 1.0, (1, .8, .62), rot=(.95, 0, -.95)); area((.6, -1.4, 1.5), 6, 1.5, (.85, .85, 1), rot=(1.3, 0, .4)); area((1.3, -.6, 1.7), 14, .8, (.65, .7, 1), rot=(1.2, 0, 1.0))
    area((0, 1.2, 1.9), 40, 1, (1, .7, .5), rot=(-1.2, 0, 0))                                 # a rim from behind
    hz = body.joint('head').z
    cd = bpy.data.cameras.new('c'); cd.lens = 85; c = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(c)
    c.location = (-.3, -1.15, hz + .03) if not close else (-.12, -.62, hz + .07)
    c.rotation_euler = (Vector((0, -.02, hz + (.04 if close else -.03))) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
    s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = samples
    s.render.filepath = out; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    if 'face' in sys.argv: render_portrait('/home/claude/scratch/p2-face.png', samples=24 if '--quick' in sys.argv else 64, res=(700, 800), close=True)
    if 'portrait' in sys.argv: render_portrait(samples=16 if '--quick' in sys.argv else 64, res=(450, 550) if '--quick' in sys.argv else (900, 1100))
