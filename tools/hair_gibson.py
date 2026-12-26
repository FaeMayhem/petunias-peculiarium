"""Petunia's hair: a soft Gibson girl updo of loose copper curls, groomed with Blender's own procedural hair tools.

Marie, 19 Dec 2026: the old hand-built curls (char_mh.curls) looked like a Brillo pad, came out brown, and left the sides bald.
Her curl pattern (her three-quarter photo) is the model: loose, springy curls, copper-red with lighter strands, all of it swept up
and back with fullness and loosely gathered at the top of the back of the head, curls escaping at the hairline and the nape.

How it's made, the way a 3D artist grooms hair:
  1. guides: ~150 strands shaped here in code, rooted on the head's own scalp (so it fits this head, whatever its shape), each one
     swept up and back over the skull with lift (the Gibson girl fullness) into a loose bun on the crown; a few short free curls
     at the hairline, temples and nape;
  2. Blender's procedural hair node groups (the Essentials hair assets that ship with Blender): Interpolate Hair Curves fills in
     thousands of hairs between the guides, then Clump, Curl and Frizz, and Set Hair Curve Profile tapers each hair;
  3. Blender's Principled Hair shader, coloured by melanin (copper-red), with random variation for lighter strands.
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def _assets():
    """Blender's own hair node assets file, wherever this Blender keeps its data files"""
    import glob
    c = []
    try: c.append(bpy.utils.system_resource('DATAFILES', path=os.path.join('assets', 'nodes', 'procedural_hair_node_assets.blend')))
    except Exception: pass
    for base in {os.path.dirname(bpy.__file__), os.path.dirname(os.path.dirname(bpy.__file__))} | set(glob.glob('/usr/local/lib/python3*/*-packages/bpy')):
        c += glob.glob(os.path.join(base, '*', 'datafiles', 'assets', 'nodes', 'procedural_hair_node_assets.blend'))
    for p in c:
        if p and os.path.exists(p): return p
    raise FileNotFoundError('Blender procedural hair node assets not found')
ASSETS = None
GROUPS = ['Interpolate Hair Curves', 'Clump Hair Curves', 'Curl Hair Curves', 'Frizz Hair Curves', 'Set Hair Curve Profile', 'Smooth Hair Curves', 'Hair Curves Noise']


def load_groups():
    have = [g for g in GROUPS if g in bpy.data.node_groups]
    need = [g for g in GROUPS if g not in have]
    if need:
        with bpy.data.libraries.load(ASSETS or _assets(), link=False) as (src, dst):
            dst.node_groups = need
    return {g: bpy.data.node_groups[g] for g in GROUPS}


def curl_weight_group(y0, y1):
    """a small geometry-nodes step of our own: stores 'curl_w' on every hair point, 0 at the front of the head (y < y0) rising
    smoothly to 1 at the back (y > y1), from where each hair grows; Clump and Curl read it, so the front stays a smooth roll"""
    name = 'pec-curl-weight'
    if name in bpy.data.node_groups: bpy.data.node_groups.remove(bpy.data.node_groups[name])
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; L = g.links.new
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    # each hair's root position, evaluated on the curve domain then read by every point of that hair
    pos = N.new('GeometryNodeInputPosition')
    root = N.new('GeometryNodeCurveEndpointSelection'); root.inputs['End Size'].default_value = 0; root.inputs['Start Size'].default_value = 1
    smp = N.new('GeometryNodeSampleIndex'); smp.data_type = 'FLOAT_VECTOR'; smp.domain = 'POINT'
    firsts = N.new('GeometryNodeCurveOfPoint')            # the curve index of each point
    offs = N.new('GeometryNodeOffsetPointInCurve'); offs.inputs['Point Index'].default_value = 0
    # simpler and robust: the point index of this hair's first point = Points of Curve(curve index, sort 0)
    poc = N.new('GeometryNodePointsOfCurve')
    L(firsts.outputs['Curve Index'], poc.inputs['Curve Index'])
    L(gi.outputs[0], smp.inputs['Geometry']); L(pos.outputs[0], smp.inputs['Value']); L(poc.outputs['Point Index'], smp.inputs['Index'])
    sep = N.new('ShaderNodeSeparateXYZ'); L(smp.outputs[0], sep.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = y0; mr.inputs['From Max'].default_value = y1
    mr.inputs['To Min'].default_value = float(os.environ.get('PEC_FRONT_CURL', '.3'))   # a light curl even at the front
    L(sep.outputs['Y'], mr.inputs['Value'])
    st = N.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT'; st.domain = 'POINT'; st.inputs['Name'].default_value = 'curl_w'
    L(gi.outputs[0], st.inputs['Geometry']); L(mr.outputs['Result'], st.inputs['Value']); L(st.outputs[0], go.inputs[0])
    N.remove(root); N.remove(offs)
    return g


def tint_scalp(body, S, rgb, strength=.92):
    """tints the skin under the hair toward the hair's colour, strongest at the crown and fading out toward the hairline, so pale
    scalp doesn't show through between the strands (Marie, 19 Dec: "that looks balding")"""
    me = body.obj.data
    if 'scalp_tint' in me.attributes: me.attributes.remove(me.attributes['scalp_tint'])
    at = me.attributes.new('scalp_tint', 'FLOAT', 'POINT')
    for v in me.vertices:
        q = v.co
        # how far inside the hairline: the share of steps down and forward from here that are still on the scalp
        deep = sum(1. for k in range(1, 7) if S['on_scalp'](q + Vector((0, -.0012 * k, -.002 * k)))) / 6
        at.data[v.index].value = strength * (.25 + .75 * deep ** .6) if S['on_scalp'](q) else 0.   # up to strength within ~1 cm
    for slot in body.obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes: continue
        nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf: continue
        bc = bsdf.inputs['Base Color']
        att = nt.nodes.new('ShaderNodeAttribute'); att.attribute_name = 'scalp_tint'; att.attribute_type = 'GEOMETRY'
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
        mix.inputs['B'].default_value = (*rgb, 1)
        if bc.is_linked:
            src = bc.links[0].from_socket; nt.links.new(src, mix.inputs['A'])
        else:
            mix.inputs['A'].default_value = bc.default_value
        nt.links.new(att.outputs['Fac'], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], bc)


def hairline_layer(body, S, mat, seed=7, band=.022, per_cm2=float(os.environ.get('PEC_HL_DENSITY', '230'))):
    """a dense layer of short hairs along the front hairline (Marie, 19 Dec: the band above the hairline was sparse and patchy,
    with uneven wisps): rooted in a strip just inside the hairline, combed flat up and back along the skin into the main mass.
    Solid above the hairline; below it, only a feather of ~2 mm, made symmetric by mirroring every root left to right"""
    rnd = random.Random(seed)
    o = body.obj; me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    tree = BVHTree.FromBMesh(bm)
    ez, ey = S['ez'], S['ey']
    def inside(p):                                          # how far inside the hairline (m), measured down-and-forward steps
        if not S['on_scalp'](p): return -1.
        for k in range(1, 15):
            if not S['on_scalp'](p + Vector((0, -.001 * k, -.0016 * k))): return .0019 * k
        return 1.
    roots = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.x < -.001 or c.y > ey + .09: continue          # one side only (mirrored below); front and temples only
        d0 = inside(c)
        near = d0 >= 0 and d0 < band + .004
        below = d0 < 0 and S['on_scalp'](c + Vector((0, .003, .005)))
        if not (near or below): continue
        n = int(f.calc_area() * 1e4 * per_cm2 + rnd.random())
        vs = [v.co for v in f.verts]
        for _ in range(n):
            a, b = rnd.random(), rnd.random()
            if a + b > 1: a, b = 1 - a, 1 - b
            p = vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b
            if p.x < 0: continue
            d = inside(p)
            if d < 0:
                # the feather below the line: a thin scatter within ~2 mm, fading out
                below_by = 0.
                for k in range(1, 4):
                    if S['on_scalp'](p + Vector((0, .0007 * k, .0011 * k))): below_by = .0013 * k; break
                if below_by == 0. or rnd.random() > (1 - below_by / .004) * .35: continue
            elif d > band: continue
            roots.append((p.copy(), f.normal.copy()))
    roots = roots + [(Vector((-p.x, p.y, p.z)), Vector((-n.x, n.y, n.z))) for p, n in roots if p.x > .0005]
    curves = []
    cc = S['cc']; Bun = Vector((0, cc.y + .05, S['top'] - .012))
    for p, nrm in roots:
        # combed toward the bun, the way the main hair goes, hugging the skin (marched along it a step at a time)
        L = rnd.uniform(.02, .034); pts = [p + nrm * .0004]; q = p.copy(); step = L / 7
        for i in range(1, 8):
            hit = tree.find_nearest(q); nn = hit[1] if hit[0] is not None else nrm
            d_ = (Bun - q); d_ = (d_ - nn * d_.dot(nn)).normalized()
            q = q + d_ * step
            hit = tree.find_nearest(q)
            if hit[0] is not None: q = hit[0] + hit[1] * (.0005 + .0012 * (i / 7))
            pts.append(q.copy())
        curves.append(pts)
    bm.free()
    hc = bpy.data.hair_curves.new('gibson-hairline'); hc.add_curves([len(c) for c in curves])
    k = 0
    for c in curves:
        for q in c: hc.points[k].position = q; k += 1
    if 'radius' not in hc.attributes: hc.attributes.new('radius', 'FLOAT', 'POINT')
    ra = hc.attributes['radius']
    for i in range(len(ra.data)): ra.data[i].value = .00008
    ob = bpy.data.objects.new('gibson-hairline', hc); bpy.context.collection.objects.link(ob)
    ob.parent = o if o.parent is None else o.parent; ob.matrix_parent_inverse = ob.parent.matrix_world.inverted()
    hc.materials.append(mat)
    print('hairline layer: %d hairs' % len(curves))
    return ob


def tendrils(body, S, mat, seed=11):
    """a few loose spiral tendrils escaping the updo (Marie, 19 Dec): at the temples, in front of the ears, at the nape and from the
    bun. Each is a defined ringlet like her curls: a bunch of ~30 hairs wound round one hanging spiral, narrowing to the tip"""
    rnd = random.Random(seed)
    o = body.obj; bm = bmesh.new(); bm.from_mesh(o.data); tree = BVHTree.FromBMesh(bm)
    ez, ey, cc, top = S['ez'], S['ey'], S['cc'], S['top']
    sw = .068
    # (x, y, z) near where each grows, how long, and which way it falls (sideways lean)
    spots = [(sw - .004, ey + .045, ez + .012, .055, .3), (sw - .006, ey + .07, ez - .006, .075, .2),
             (.03, ey + .14, ez - .045, .06, .1), (-.012, ey + .145, ez - .05, .05, -.05),
             (.012, cc.y + .07, top - .01, .07, .4)]
    spots = spots + [(-x, y, z, L, -lean) for x, y, z, L, lean in spots if abs(x) > .02]
    # short tendrils along the upper (front) hairline too (Marie, 19 Dec), found where the hair starts at each point across
    fronts = []
    for x, L, lean, fwd in ((.014, .03, .15, .5), (.032, .034, .3, .4), (.048, .028, .45, .3)):
        for sx in (1, -1):
            zh = None
            for k in range(90):
                z_ = ez + .1 - .001 * k
                h_ = tree.ray_cast(Vector((sx * x, ey - .2, z_)), Vector((0, 1, 0)))
                if h_[0] is not None and not S['on_scalp'](h_[0]): zh = z_ + .003; break
            if zh is not None: fronts.append((sx * x, None, zh, L, sx * lean, fwd))
    curves = []
    allspots = [(x, y, z, L, lean, 0.) for x, y, z, L, lean in spots] + fronts
    for x, y, z, L, lean, fwd in allspots:
        if y is None:
            hit = tree.ray_cast(Vector((x, ey - .2, z)), Vector((0, 1, 0)))
        else:
            hit = tree.find_nearest(Vector((x, y, z)))
        if hit[0] is None: continue
        root, nrm = hit[0], hit[1]
        front = fwd > 0
        if front:
            # front-hairline curls lie down along the brow (Marie, 19 Dec: "corkscrews sticking out"): they fall along the skin,
            # and their curl is a flat S-wave on the skin, not a spiral standing out from it; fewer, finer, looser hairs
            d0 = Vector((lean * .6, 0, -1)); d0 -= nrm * d0.dot(nrm); down = d0.normalized()
            e1 = down.cross(nrm).normalized(); e2 = nrm
            # (25 Dec: two other forehead curls were tried and dropped, pending Marie's choice: the same curl wound tighter, which
            # read as a squiggle, and a flat spit curl coiled on the skin, which read as a stamped coin)
            R0 = rnd.uniform(.0038, .0048); pitch = rnd.uniform(.019, .024); ph0 = rnd.uniform(0, 6.3)
            nh, tube, n = 30, .0018, 130
        else:
            # (25 Dec) a ringlet, not a spring: seen from the side, a spiral 7 mm wide that only turns every 2.5 cm is a zigzag.
            # A ringlet is a flat ribbon of hair wound round a finger, each turn lying against the last: about 1.8 cm across,
            # turning every 1.2 cm, the ribbon nearly as wide as the turn so the coils close up. It hangs straight down.
            down = (Vector((lean * .35, .03, -1)) + nrm * .12).normalized()
            e1 = down.orthogonal().normalized(); e2 = down.cross(e1)
            R0 = rnd.uniform(.0082, .0096); pitch = rnd.uniform(.0115, .0135); ph0 = rnd.uniform(0, 6.3)
            nh, tube, n = 190, .0009, 230
        for h in range(nh):
            ro = tube * math.sqrt(rnd.random()); ra = rnd.uniform(0, 6.3); dph = rnd.uniform(-.35, .35) if front else rnd.uniform(-.06, .06); drift = rnd.uniform(-1.5, 1.5)
            rib = rnd.uniform(-.4, .4) * pitch                                  # where this hair lies across the ribbon's width
            pts = []; Lh = L * rnd.uniform(.75 if front else .8, 1.05)
            for i in range(n):
                t = i / (n - 1); dist = Lh * t
                ang = ph0 + dph + dist / pitch * 2 * math.pi
                r_ = R0 * min(1, t / .15) * (1 - .35 * t)
                c = root + down * dist
                if front:
                    # follow the brow's curve, sitting just off the skin
                    hn = tree.find_nearest(c)
                    if hn[0] is not None: c = hn[0] + hn[1] * (.0022 + .005 * t)   # leaves the skin a little toward the tip
                    w = math.cos(ang) * r_; lift = (.5 + .5 * math.sin(ang)) * r_ * .75   # a real round curl, only a little flattened toward the skin
                    rr = ra + drift * t; spread = ro * (.6 + 1.4 * t)                    # hairs fan out toward the wispy tip
                    off = e1 * w + e2 * lift + (e1 * math.cos(rr) + e2 * .25 * abs(math.sin(rr))) * spread
                else:
                    g_ = min(1, t / .1); g_ = g_ * g_ * (3 - 2 * g_)                # the ribbon opens out of one lock at the root, and fines to a point
                    c = c + nrm * .001 + down * rib * g_ * (1 - .75 * max(0., (t - .8) / .2))
                    rr = ra + drift * t
                    off = (e1 * math.cos(ang) + e2 * math.sin(ang)) * (R0 * g_ * (1 - .3 * t) + ro * math.cos(rr)) + down * ro * math.sin(rr)
                pts.append(c + off)
            curves.append(pts)
    bm.free()
    hc = bpy.data.hair_curves.new('gibson-tendrils'); hc.add_curves([len(c) for c in curves])
    k = 0
    for c in curves:
        for q in c: hc.points[k].position = q; k += 1
    if 'radius' not in hc.attributes: hc.attributes.new('radius', 'FLOAT', 'POINT')
    ra_ = hc.attributes['radius']
    for i in range(len(ra_.data)): ra_.data[i].value = .0001
    ob = bpy.data.objects.new('gibson-tendrils', hc); bpy.context.collection.objects.link(ob)
    ob.parent = o if o.parent is None else o.parent; ob.matrix_parent_inverse = ob.parent.matrix_world.inverted()
    hc.materials.append(mat)
    print('tendrils: %d, %d hairs' % (len(allspots), len(curves)))
    return ob


def hair_material(name='copper-curls', melanin=.16, redness=1.0, rough=.32, rnd_col=.2, rnd_rough=.15):
    """Blender's Principled Hair BSDF, coloured by melanin: copper-red with lighter strands mixed through"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    h = N.new('ShaderNodeBsdfHairPrincipled')
    # bright red (Marie, 19 Dec): set by colour directly; by melanin, less pigment only made it blonder
    red = tuple(float(x) for x in os.environ.get('PEC_HAIR_RGB', '.86,.115,.01').split(','))
    try: h.parametrization = 'COLOR'
    except Exception: pass
    if 'Color' in h.inputs: h.inputs['Color'].default_value = (*red, 1)
    def setin(k, v):
        if k in h.inputs: h.inputs[k].default_value = v
    setin('Melanin', melanin); setin('Melanin Redness', redness); setin('Roughness', rough); setin('Radial Roughness', .35)
    setin('Coat', .12); setin('IOR', 1.55); setin('Random Color', rnd_col); setin('Random Roughness', rnd_rough)
    setin('Tint', (1, .32, .2, 1))   # bright red (Marie, 19 Dec)
    nt.links.new(h.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def _scalp(body):
    """the head's scalp (where hair grows) and the reference points the style is built round, from the head itself"""
    o = body.obj
    le = sum(body.helper('l-eye'), Vector()) / len(body.helper('l-eye')); re_ = sum(body.helper('r-eye'), Vector()) / len(body.helper('r-eye'))
    ez = (le.z + re_.z) / 2; ey = (le.y + re_.y) / 2
    hv = o.vertex_groups['head'].index
    head = [v.co.copy() for v in o.data.vertices if any(g.group == hv and g.weight > .5 for g in v.groups)]
    top = max(p.z for p in head)
    cc = Vector((0, ey + .085, ez + .01))                                   # roughly the middle of the skull
    # the skull's half-width just above the ears, so the ears themselves stay clear of hair
    band = [abs(p.x) for p in head if ez + .035 < p.z < ez + .05 and p.y > ey + .03]
    skull_w = sorted(band)[int(len(band) * .95)] if band else .075
    def on_scalp(p):
        if (p - cc).length > .15: return False
        # her hairline: high at the forehead (~6 cm above the eye line), with a slight widow's peak at the centre (Marie, 19 Dec)
        peak = .007 * max(0., 1 - abs(p.x) / .016) ** 1.4
        drop = float(os.environ.get('PEC_HAIRLINE_DROP', '.015'))         # the whole hairline lowered (Marie, 19 Dec: so she doesn't look balding)
        # either side of the peak the hairline rounds up and back down toward the temples, like the top of a heart (Marie, 19 Dec)
        ax = abs(p.x); arch = float(os.environ.get('PEC_HAIRLINE_ARCH', '.008')) * math.sin(math.pi * min(1., ax / .056)) ** .9 if p.y < ey + .05 else 0.
        if p.z > ez + .06 - drop - peak + arch: return True
        ear = abs(p.x) > skull_w + .003 and p.z < ez + .035
        if ear: return False
        # temples and in front of the ears: lower than before (Marie, 19 Dec), down toward the eye line at the temple and to about
        # the middle of the ear in front of it, easing from the forehead corner
        if p.y > ey + .022 and p.z > ez + .012 - drop * .6 - .03 * min(1., max(0., (p.y - (ey + .022)) / .05)): return True
        if p.y > ey + .1 and p.z > ez - .05: return True                   # behind the ears, down to the nape
        return False
    return dict(ez=ez, ey=ey, top=top, cc=cc, on_scalp=on_scalp)


def _guides(body, S, rnd, n=260, style='gibson'):
    """the groom: guide strands rooted on the scalp, swept up and back with lift into a loose bun on the crown; or (style
    'chignon', 20 Dec) drawn back close and smooth to a neat, tight knot high at the back of the head, as worn with the high
    collars of the 1870s and 1880s"""
    ch = style == 'chignon'
    o = body.obj
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm)
    cc, ez, ey, top = S['cc'], S['ez'], S['ey'], S['top']
    # roots: spread evenly over the scalp (a jittered grid on the sphere round the skull's middle, pushed onto the skin)
    roots = []
    k = 0
    while len(roots) < n and k < n * 40:
        k += 1
        u = rnd.random(); v_ = rnd.random(); th = 2 * math.pi * u; ph = math.acos(1 - 2 * v_)
        d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        hit = tree.ray_cast(cc + d * .2, -d)
        if hit[0] is None: continue
        p = hit[0]
        if not S['on_scalp'](p): continue
        if any((p - q).length < .011 for q, _ in roots): continue
        roots.append((p, hit[1]))
    # the bun: a loose knot sitting a little above and behind the crown; every swept strand arrives at its rim from its own side
    # (so the hair rounds over into it, not to a point) and wraps once or so round it, rising and tucking in
    B = Vector((0, cc.y + .065, top - .03)) if ch else Vector((0, cc.y + .05, top - .012)); bun_axis = (B - cc).normalized()
    e1 = bun_axis.orthogonal().normalized(); e2 = bun_axis.cross(e1)
    Rb = .036 if ch else .046
    out = []
    for p, nor in roots:
        hairline = (p.z < ez + .065 and p.y < ey + .06) or (p.y > ey + .03 and p.z < ez + .045) or (p.y > ey + .1 and p.z < ez + .0)
        if hairline and rnd.random() < float(os.environ.get('PEC_ESCAPE', '0')):
            L = rnd.uniform(.028, .048); dn = (Vector((0, -.1 if p.y < ey + .06 else .1, -.6)) + nor * 1.0).normalized()
            pts = [p + nor * .001]
            for i in range(1, 12):
                t = i / 11; pts.append(p + nor * (.002 + .006 * t) + dn * L * t)
            out.append(pts); continue
        # where this strand meets the bun: on the rim, on the root's side
        hd = (p - B); hd = hd - bun_axis * hd.dot(bun_axis); hd = hd.normalized() if hd.length > 1e-6 else e1
        ang0 = math.atan2(hd.dot(e2), hd.dot(e1)) + rnd.uniform(-.25, .25)
        rim = lambda aa, rr: B + (e1 * math.cos(aa) + e2 * math.sin(aa)) * rr
        T = rim(ang0, Rb * rnd.uniform(.9, 1.15)) - bun_axis * rnd.uniform(.004, .012)
        front = max(0., min(1., (ey + .1 - p.y) / .1)); side = min(1., abs(p.x) / .06)
        lift_max = (.01 + .016 * max(front * .8, side)) * rnd.uniform(.85, 1.15)
        if ch: lift_max = (.002 + .003 * front) * rnd.uniform(.8, 1.2)          # smooth to the head, only a soft front
        a = (p - cc).normalized(); b = (T - cc).normalized(); rT = (T - cc).length
        ang = max(a.angle(b), 1e-4)
        sw_a = rnd.uniform(.001, .003) if ch else rnd.uniform(.005, .008); sw_f = rnd.uniform(1, 2.2); sw_p = rnd.uniform(0, 6.3)
        if not ch and not os.environ.get('PEC_NO_WAVES'):
            # (25 Dec: the front read as a helmet, every strand combed dead straight) soft waves that neighbouring strands share,
            # so the sweep undulates together as waved hair does, instead of each strand wandering on its own
            sw_f = 2.6 + rnd.uniform(-.15, .15); sw_p = 34. * abs(p.x) + 22. * p.z + rnd.uniform(-.35, .35)
        pts = []
        steps = 16
        for i in range(steps + 1):
            t = i / steps
            dirn = (a * math.sin((1 - t) * ang) / math.sin(ang) + b * math.sin(t * ang) / math.sin(ang)).normalized()
            hit = tree.ray_cast(cc + dirn * .2, -dirn)
            sr = (hit[0] - cc).length if hit[0] is not None else (p - cc).length
            # the pouf: up off the skin quickly near the root, held over the head, then easing down into the bun
            # the Gibson roll: combed along the skin, swelling out into a full roll round the head, then tucked back in toward the
            # scalp under the bun (a donut, not a cone)
            u_ = max(0., min(1., (t - .04) / .45)); u_ = u_ * u_ * (3 - 2 * u_)
            w_ = max(0., min(1., (t - .5) / .45)); w_ = w_ * w_ * (3 - 2 * w_)
            lift = lift_max * u_ * (1 - .85 * w_)
            base = sr + .0015 + lift
            r_ = base + (rT - base) * t ** 3                               # and up to the bun's rim at the end
            side_dir = dirn.cross(b - a if (b - a).length > 1e-6 else Vector((1, 0, 0))).normalized()
            pts.append(cc + dirn * r_ + side_dir * sw_a * math.sin(t * math.pi * sw_f + sw_p) * math.sin(math.pi * t))
        # round the bun, rising and narrowing, the tip tucked toward its middle
        turns = rnd.uniform(1.2, 1.8) if ch else rnd.uniform(.8, 1.4); sgn = 1 if rnd.random() < .5 else -1
        for i in range(1, 11):
            t = i / 10; aa = ang0 + sgn * t * turns * 2 * math.pi
            q = rim(aa, Rb * (1 - .45 * t) * rnd.uniform(.95, 1.05)) + bun_axis * ((.022 if ch else .014) * t)
            pts.append(q)
        out.append(pts)
    bm.free()
    return out


def gibson(body, seed=19, density=float(os.environ.get('PEC_HAIR_DENSITY', '560000')), mat=None, style='gibson'):
    rnd = random.Random(seed)
    S = _scalp(body)
    guides = _guides(body, S, rnd, style=style)
    hc = bpy.data.hair_curves.new('gibson-guides'); hc.add_curves([len(g) for g in guides])
    k = 0
    for g in guides:
        for p in g: hc.points[k].position = p; k += 1
    ob = bpy.data.objects.new('gibson-hair', hc); bpy.context.collection.objects.link(ob)
    ob.parent = body.obj if body.obj.parent is None else body.obj.parent
    ob.matrix_parent_inverse = ob.parent.matrix_world.inverted()
    # attach the guides to the scalp, as Blender's interpolation expects (surface + where each root sits on it)
    hc.surface = body.obj
    uvs = body.obj.data.uv_layers
    if len(uvs): hc.surface_uv_map = uvs[0].name
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        try: bpy.ops.curves.snap_curves_to_surface(attach_mode='NEAREST')
        except Exception as e: print('hair: snap to surface failed:', e)
    # where hair may grow: a mask on the body (Interpolate spreads hairs over the whole surface it's given, otherwise)
    me = body.obj.data
    if 'hair_scalp' in me.attributes: me.attributes.remove(me.attributes['hair_scalp'])
    at = me.attributes.new('hair_scalp', 'FLOAT', 'POINT')
    # the mask is read from the head's fairly coarse mesh and fades across each face, so it's drawn ~1.5 cm generous: the hair then
    # reaches the real hairline (the guides' roots, which define the hairline's shape, are unaffected)
    # feathered: the hair thins out over the last centimetre or so at the hairline instead of starting at a hard line
    for v in me.vertices:
        q = v.co
        at.data[v.index].value = 1. if S['on_scalp'](q) else 0.   # full density right to the hairline (a feather read as thinning)
    G = load_groups()
    def add(name, **vals):
        md = ob.modifiers.new(name, 'NODES'); md.node_group = G[name]
        ids = {i.name: i.identifier for i in G[name].interface.items_tree if getattr(i, 'in_out', None) == 'INPUT'}
        for k_, v in vals.items():
            if k_ in ids:
                try:
                    inp = getattr(md.properties.inputs, ids[k_])             # Blender 5: inputs live on md.properties.inputs
                    if isinstance(v, tuple) and v and v[0] == 'attr': inp.type = 'ATTRIBUTE'; inp.attribute_name = v[1]
                    else: inp.value = v
                except Exception:
                    try: md[ids[k_]] = v                                      # older Blender
                    except Exception as e: print('hair: could not set', name, k_, e)
        return md
    add('Interpolate Hair Curves', **{'Resting Surface': bool(os.environ.get('PEC_REST')), 'Density': density, 'Density Mask': ('attr', 'hair_scalp'), 'Interpolation Guides': 6, 'Follow Surface Normal': False, 'Part by Mesh Islands': False, 'Seed': seed})
    cw = ob.modifiers.new('curl weight', 'NODES'); cw.node_group = curl_weight_group(S['ey'] + float(os.environ.get('PEC_CW0', '.02')), S['ey'] + float(os.environ.get('PEC_CW1', '.11')))
    add('Clump Hair Curves', **{'Factor': ('attr', 'curl_w'), 'Shape': float(os.environ.get('PEC_CLUMP_SHAPE', '.95')), 'Tip Spread': .001, 'Guide Distance': .009,
                                'Existing Guide Map': False, 'Guide Mask': .3, 'Seed': seed + 1})   # small bunches that curl together
    add('Curl Hair Curves', **{'Factor': ('attr', 'curl_w'), 'Subdivision': 1, 'Curl Start': float(os.environ.get('PEC_CURL_START', '.3')), 'Radius': .009, 'Frequency': float(os.environ.get('PEC_CURL_FREQ', '24')),
                               'Random Offset': 0., 'Factor Start': 0., 'Factor End': 1.0, 'Guide Distance': float(os.environ.get('PEC_CURL_GROUP', '.01')),
                               'Existing Guide Map': False, 'Guide Mask': .35, 'Seed': seed})
    add('Hair Curves Noise', **{'Cumulative Offset': False, 'Factor': .8, 'Distance': float(os.environ.get('PEC_NOISE_D', '.0038')), 'Shape': .5, 'Scale': 16., 'Scale along Curve': 1.0, 'Offset per Curve': 0., 'Seed': seed})   # coherent waves
    add('Frizz Hair Curves', **{'Factor': 0., 'Distance': .001, 'Shape': .5, 'Seed': seed})
    add('Set Hair Curve Profile', **{'Radius': .00013, 'Shape': .5, 'Factor Min': 1.0, 'Factor Max': .45})   # thick at the root, fine at the tip (the default taper ran the other way: wispy hairline)
    for md in ob.modifiers:                                                # for checking: PEC_HAIR_OFF=Curl,Frizz,... turns steps off
        if any(k.strip() and k.strip().lower() in md.name.lower() for k in os.environ.get('PEC_HAIR_OFF', '').split(',')):
            md.show_viewport = md.show_render = False
    m = mat or hair_material()
    red = tuple(float(x) for x in os.environ.get('PEC_HAIR_RGB', '.86,.115,.01').split(','))
    tint_scalp(body, S, (.2, .045, .028))
    if not os.environ.get('PEC_NO_HAIRLINE'): hairline_layer(body, S, m)
    if not os.environ.get('PEC_NO_TENDRILS'): tendrils(body, S, m)   # a deep, muted red-brown, like the shadow at real roots (a brighter red glowed pink)
    hc.materials.append(m)
    print('hair: %d guides, density %.0f' % (len(guides), density))
    return ob
