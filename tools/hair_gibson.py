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
import numpy as np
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
    mr.inputs['To Max'].default_value = float(os.environ.get('PEC_BACK_CURL', '.42'))    # (25 Dec) the bun as soft as the roll: at full strength it wound into ropes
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


def hairline_layer(body, S, mat, seed=7, band=.022, per_cm2=float(os.environ.get('PEC_HL_DENSITY', '150'))):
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
            else:
                # (Marie, 25 Dec: "shade in hair density at the hairline") neither a solid band nor thin all over: sparse fine
                # hairs right at the line, filling in steadily to full over the first centimetre and a half, in soft
                # uneven tufts as a real hairline grows
                tuft = .84 + .16 * math.sin(p.x * 520 + 1.3 * math.sin(p.x * 173)) * math.sin(p.x * 97 + .6)
                g_ = min(1., d / .015); keep = (.1 + .9 * g_ * g_ * (3 - 2 * g_)) * (tuft if d < .005 else 1.)      # uneven only at the very edge: further in, the tufts ran back over the roll as stripes
                if rnd.random() > keep: continue
            roots.append((p.copy(), f.normal.copy(), max(d, 0.)))
    roots = roots + [(Vector((-p.x, p.y, p.z)), Vector((-n.x, n.y, n.z)), d_) for p, n, d_ in roots if p.x > .0005]
    curves = []
    cc = S['cc']; Bun = Vector((0, cc.y + .060, S['top'] - .035))
    fine = []
    # (26 Dec, critique: the edge read as comb teeth, every hair straight and pointing the same way) the baby hairs of a real
    # hairline: very fine, a few millimetres long, lying every which way
    for p, nrm, dv in roots:
        if dv > .007 or rnd.random() > .55: continue
        d_ = (Bun - p); d_ = (d_ - nrm * d_.dot(nrm)).normalized(); a_ = rnd.gauss(0, .4); t2 = d_.cross(nrm)       # (Marie, 26 Dec evening) the widow's peak is where the hair is ROOTED; it is combed back, never forward onto the forehead
        d_ = (d_ * math.cos(a_) + t2 * math.sin(a_)).normalized(); L_ = rnd.uniform(.003, .008); bend = rnd.uniform(-.6, .6)
        pts = []
        for i in range(5):
            t = i / 4; q = p + (d_ + t2 * bend * t) * L_ * t; hit = tree.find_nearest(q)
            pts.append((hit[0] + hit[1] * (.0003 + .0014 * t)) if hit[0] is not None else q)
        curves.append(pts); fine.append(.45)
    for p, nrm, dv in roots:
        fine.append(.6 + .4 * min(1., dv / .008))                          # the first sparse hairs at the very edge are the finest: thick, they read as stubble
        # combed toward the bun, the way the main hair goes, hugging the skin (marched along it a step at a time)
        # long enough to go up and over the pad and lie into the sweep: ending part-way up it, they stood round her head like a crown of spikes
        # (25 Dec, found by switching this layer off) any hair that ends ON the roll shows its cut end: together they lay over
        # it like roof shingles. So these run the whole way over the pad and finish tucked under the sweep in the dip behind it.
        # (later the same night) not a set length, which still ended some on the roll: each runs until it is past the pad, however far that is from its root
        pts = [p + nrm * .0004]; q = p.copy(); step = .004; wa = rnd.uniform(-.3, .3); wb = rnd.uniform(0, 6.3); far = rnd.uniform(.008, .017); N_ = 40
        # (26 Dec, found by switching layers off one at a time: the swept hair alone is smooth and even; THIS layer was the stripes.
        # Its hairs ran the whole way over the roll in long straight steps, each with its own wander and height, and lay on the
        # sweep as boards.) Now each joins the sweep within the first centimetre or two, then runs UNDER it, close to the pad,
        # and ends there out of sight a few centimetres in
        for i in range(1, N_ + 1):
            hit = tree.find_nearest(q); nn = hit[1] if hit[0] is not None else nrm
            d_ = (Bun - q); d_ = (d_ - nn * d_.dot(nn)).normalized()
            d_ = (d_ + d_.cross(nn) * (wa * .14 + .1 * math.sin(i * .37 + wb))).normalized()      # and sharing the sweep's own soft waves      # no two quite parallel: all straight and equal, they lay as flat strips
            q = q + d_ * step
            hit = tree.find_nearest(q)
            if hit[0] is not None: q = hit[0] + hit[1] * (.0004 + .0004 * min(1., i / 5) + S['pad'](hit[0]) * .35)       # low, at the foot of the roll: the swept hair's own height wanders, and anything riding near it came through in pale patches      # up and over the pad with the rest
            pts.append(q.copy())
            if i >= 2 and (S['dhl'](q) > far or (q - Bun).length < .05): break
        # the end goes down through the sweep into the pad, out of sight: ends left at the surface, all at about the same distance
        # from the hairline, lined up into ledges across the roll
        for k_ in (.2, .1, .0):
            hit = tree.find_nearest(q); nn = hit[1] if hit[0] is not None else nrm
            d_ = (Bun - q); d_ = (d_ - nn * d_.dot(nn)).normalized(); q = q + d_ * step * .7
            hit = tree.find_nearest(q)
            if hit[0] is not None: q = hit[0] + hit[1] * (.0005 + S['pad'](hit[0]) * k_)
            pts.append(q.copy())
        curves.append(pts)
    bm.free()
    hc = bpy.data.hair_curves.new('gibson-hairline'); hc.add_curves([len(c) for c in curves])
    k = 0
    for c in curves:
        for q in c: hc.points[k].position = q; k += 1
    if 'radius' not in hc.attributes: hc.attributes.new('radius', 'FLOAT', 'POINT')
    ra = hc.attributes['radius']
    k = 0
    for c, fk in zip(curves, fine):
        for j in range(len(c)): ra.data[k].value = .00005 * fk * (1 - .7 * (j / (len(c) - 1)) ** 1.5); k += 1      # fine, and fining to nothing at the tip
    ob = bpy.data.objects.new('gibson-hairline', hc); bpy.context.collection.objects.link(ob)
    ob.parent = o if o.parent is None else o.parent; ob.matrix_parent_inverse = ob.parent.matrix_world.inverted()
    hc.materials.append(mat)
    print('hairline layer: %d hairs' % len(curves))
    return ob


def tendrils(body, S, mat, seed=11):
    """loose curls escaping the updo (Marie, 25 Dec: she is a little messy, and her curls should show it).
    Ringlets by the ears, at the nape and from the bun: each a few small separate spirals hanging loosely together, not turning
    in step, thin enough that air shows between them (the full ribbons of the pass before read as stacked springs).
    Over the forehead: grown-out bangs that never quite get pulled back, a few uneven wispy curlicues of different lengths,
    nothing matching left to right (a row of matching curls read as a Roman matron)."""
    rnd = random.Random(seed)
    o = body.obj; bm = bmesh.new(); bm.from_mesh(o.data); tree = BVHTree.FromBMesh(bm)
    ez, ey, cc, top = S['ez'], S['ey'], S['cc'], S['top']
    sw = .068; locks = []
    for x, y, z, L, lean, ns in ((sw - .006, ey + .05, ez - .004, .068, .2, 3), (-(sw - .006), ey + .05, ez - .002, .05, -.3, 3),
                                 (sw - .004, ey + .045, ez + .014, .036, .35, 2), (.03, ey + .14, ez - .045, .06, .1, 3),
                                 (-.024, ey + .145, ez - .05, .042, -.1, 2), (.014, cc.y + .075, top - .012, .055, .4, 2)):
        hit = tree.find_nearest(Vector((x, y, z)))
        if hit[0] is not None: locks.append((hit[0], hit[1], L, lean, False, ns))
    # (Marie, 26 Dec: "I quite like the tiny little spiral curl at the corner of the ear. If we could have some sparser versions
    # of that here and there coming off of the sides") single small spirals, thinner and shorter than the ear ringlets, sprung
    # from the surface of the swept hair at the sides; nothing matched left to right
    small_locks = []; small_fore = []
    for x, y, z, L, lean in ((-(sw - .002), ey + .03, ez + .03, .028, -.2), (-sw, ey + .085, ez + .014, .03, .15), (-(sw - .012), ey + .112, ez - .02, .034, -.1),
                             (-(sw - .006), ey + .056, ez + .046, .022, .3), (sw - .002, ey + .036, ez + .037, .026, .25), (sw - .008, ey + .1, ez - .008, .032, -.2),
                             (sw - .002, ey + .076, ez + .03, .024, .1),
                             # (Marie, 26 Dec evening: "more of those cute little small curls escaping... hair coming loose")
                             (-(sw - .004), ey + .012, ez + .05, .024, -.3), (-(sw - .02), ey + .13, ez + .02, .026, .2), (-(sw - .03), ey + .15, ez - .04, .03, -.2), (-.03, ey + .02, ez + .1, .02, .2),
                             (sw - .004, ey + .014, ez + .055, .022, .3), (sw - .018, ey + .128, ez + .03, .028, -.1), (sw - .028, ey + .152, ez - .035, .026, .2), (.035, ey + .05, ez + .11, .02, -.3), (0.0, ey + .17, ez - .03, .028, .1)):
        hit = tree.find_nearest(Vector((x, y, z)))
        if hit[0] is not None: small_locks.append((hit[0] + hit[1] * ((S['pad'](hit[0]) if 'pad' in S else 0.) + .004), hit[1], L, lean, False, -1))
    for x, L, lean, ns in ((-.044, .04, -.5, 1), (.029, .03, .3, 1), (-.036, .02, -.2, -1), (-.012, .026, .1, -1), (.008, .018, -.1, -1), (.04, .024, .3, -1), (.054, .02, .4, -1), (-.052, .03, -.4, -1), (.02, .03, .15, -1)):      # (Marie, 26 Dec evening) small spirals along the hairline, wispy curly bangs, with two of the open wisps kept
      # one wisp each (Marie, 26 Dec: the doubled ones made a rosette)
        for k in range(90):
            z_ = ez + .1 - .001 * k
            h_ = tree.ray_cast(Vector((x, ey - .2, z_)), Vector((0, 1, 0)))
            if h_[0] is not None and not S['on_scalp'](h_[0]):
                h2 = tree.ray_cast(Vector((x, ey - .2, z_ + .004)), Vector((0, 1, 0)))
                if h2[0] is not None: (small_fore if ns < 0 else locks).append((h2[0] + h2[1] * .008, h2[1], L, lean, False, -1) if ns < 0 else (h2[0], h2[1], L, lean, True, ns))
                break
    locks += small_locks + small_fore          # after the rest, so the ringlets and forehead wisps already settled keep their shapes
    curves = []; sm = lambda v: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., v)))
    for root0, nrm, L, lean, hug, ns in locks:
        small = ns < 0; ns = abs(ns)
        for sub in range(ns):
            j = Vector((rnd.uniform(-.004, .004), rnd.uniform(-.003, .003), rnd.uniform(-.002, .002))); j -= nrm * j.dot(nrm); root = root0 + j
            if hug:
                d0 = Vector((lean * .6 + rnd.uniform(-.15, .15), 0, -1)); d0 -= nrm * d0.dot(nrm); down = d0.normalized()
                e1 = down.cross(nrm).normalized(); e2 = nrm
                R0 = rnd.uniform(.003, .0046); pitch = rnd.uniform(.012, .018); nh, tube = 20, .001; fall = rc = tn = 0.
            else:
                down = (Vector((lean * .35 + rnd.uniform(-.1, .1), .03, -1)) + nrm * .12).normalized()
                e1 = down.orthogonal().normalized(); e2 = down.cross(e1)
                R0 = rnd.uniform(.0062, .0085); pitch = rnd.uniform(.0125, .016); nh, tube = 20, .0007
                if small: R0 = rnd.uniform(.004, .0055); pitch = rnd.uniform(.012, .016); nh, tube = 9, .0009      # open round turns, a loose strand; tight and thin it read as a flat spring      # wide for its pitch, or it reads as a zigzag
            ph0 = rnd.uniform(0, 6.3); Ls = L * rnd.uniform(.62, 1.05); wf = rnd.uniform(40, 90); wp = rnd.uniform(0, 6.3); sgn = rnd.choice((-1, 1)); n = 110
            for h in range(nh):
                ro = tube * math.sqrt(rnd.random()); ra = rnd.uniform(0, 6.3); dph = rnd.uniform(-.25, .25) if hug else rnd.uniform(-.05, .05); drift = rnd.uniform(-1.5, 1.5)
                rib = 0. if hug else rnd.uniform(-.2, .2) * pitch                  # a narrow ribbon: air between one turn and the next
                Lh = Ls * rnd.uniform(.8, 1.05); pts = []
                if hug:
                    # a grown-out bang: it falls a little way in a loose wave, and its end turns up into an open curl, a "C" or
                    # a "6", each a different size. (A spiral hung down the forehead reads, from in front, as a zigzag.)
                    fall = Ls * rnd.uniform(.3, .5) if h == 0 else fall; rc = R0 * rnd.uniform(1.0, 1.6) if h == 0 else rc; tn = rnd.uniform(.5, .95) if h == 0 else tn
                    spread = rnd.gauss(0, .0011); lift_ = rnd.uniform(0, .0012); hl = rnd.uniform(.86, 1.05)
                    for i in range(n):
                        t = i / (n - 1) * hl
                        if t < .4:
                            u_ = t / .4; P = root + down * fall * u_ + e1 * sgn * (.0018 * math.sin(u_ * 3.6 + wp) * u_ + spread * u_)
                        else:
                            u_ = (t - .4) / .6; th = u_ * tn * 2 * math.pi; r_ = rc * (1 - .3 * u_) * rnd.uniform(.97, 1.03)
                            P = root + down * fall + e1 * sgn * (.0018 * math.sin(3.6 + wp) + spread + rc) + (-e1 * sgn * math.cos(th) + down * math.sin(th)) * r_ + e1 * sgn * spread * 1.5 * u_
                        hn = tree.find_nearest(P)
                        off_ = .0022 + lift_ + .004 * t + (S['pad'](hn[0]) if 'pad' in S else 0.)                 # off the skin, lifting toward the curl
                        pts.append(hn[0] + hn[1] * off_ if hn[0] is not None else P)
                    curves.append(pts); continue
                for i in range(n):
                    t = i / (n - 1); dist = Lh * t; g_ = sm(t / .12)
                    ang = ph0 + dph + sgn * 2 * math.pi * (dist / pitch + .12 * math.sin(dist * wf + wp))       # never quite regular
                    r_ = R0 * g_ * (1 - .5 * t ** 1.2) * (1 + .18 * math.sin(3.1 * t + wp))            # tightening to the tip, as a real ringlet does
                    c = root + down * dist
                    if hug:
                        hn = tree.find_nearest(c)
                        if hn[0] is not None: c = hn[0] + hn[1] * (.003 + R0 + .004 * t + (S['pad'](hn[0]) if 'pad' in S else 0.))    # clear of the forehead, never pressed to it
                    else: c = c + nrm * .001 + down * rib * g_
                    rr = ra + drift * t
                    pts.append(c + (e1 * math.cos(ang) + e2 * math.sin(ang)) * r_ + (e1 * math.cos(rr) + e2 * math.sin(rr)) * ro * g_ * (1 + .9 * t))   # loosening to a wispy tip
                curves.append(pts)
    allspots = locks
    bm.free()
    hc = bpy.data.hair_curves.new('gibson-tendrils'); hc.add_curves([len(c) for c in curves])
    k = 0
    for c in curves:
        for q in c: hc.points[k].position = q; k += 1
    if 'radius' not in hc.attributes: hc.attributes.new('radius', 'FLOAT', 'POINT')
    ra_ = hc.attributes['radius']
    for i in range(len(ra_.data)): ra_.data[i].value = .00011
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
    red = tuple(float(x) for x in os.environ.get('PEC_HAIR_RGB', '.8,.06,.008').split(','))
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


def _guides(body, S, rnd, n=420, style='gibson'):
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
        if any((p - q).length < (.011 if ch else .0085) for q, _ in roots): continue
        roots.append((p, hit[1]))
    # (Marie, 25 Dec) THE RAT. The roll was only each strand's own bump, so the hair climbed from the hairline like a wall to a
    # flat top: a helmet. A real pompadour is hair smoothed over a pad (a "rat") laid round the front and sides of the head.
    # So there is now one pad shape on the head itself, a soft sausage 1 to 4 cm behind the hairline, fullest in front, less
    # at the sides, almost nothing at the nape, sinking again before the bun (the donut); every strand rides over it.
    from mathutils.kdtree import KDTree
    edge = []
    for _ in range(16000):
        u = rnd.random(); v_ = rnd.random(); th = 2 * math.pi * u; ph = math.acos(1 - 2 * v_)
        d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        hit = tree.ray_cast(cc + d * .2, -d)
        if hit[0] is not None and not S['on_scalp'](hit[0]): edge.append(hit[0].copy())
    kd = KDTree(len(edge))
    for i, q in enumerate(edge): kd.insert(q, i)
    kd.balance()
    sm = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x)))
    def pad(q):
        """how far the pad stands off the skin at this point of the scalp (m)"""
        if ch: return 0.
        d_ = kd.find(q)[2]
        f_ = max(0., min(1., (ey + .1 - q.y) / .1)); hz = sm((q.z - (ez - .02)) / .06)
        # (26 Dec, critique: "a bowl cut, not a pompadour": widest at ear level, flat on top) the pad is now a pompadour's: tall
        # over the forehead, where the hair goes up and back, easing round the upper sides, and next to nothing by the ears
        hz = sm((q.z - (ez + .008)) / .065)
        H = (.0055 + .0245 * f_ ** 1.3 * (1 - .4 * min(1., abs(q.x) / .07) ** 2) + .0075 * (1 - f_)) * hz + .002      # domed: highest at the centre front, easing toward the temples
        # (26 Dec: from the front the roll was one smooth even dome, a mushroom cap) a messy updo is not the same height all
        # the way round: fuller here, flatter there, and not the same on both sides
        # (Marie, 26 Dec evening) the back of the head under the bun, down toward the nape, rounder and fuller
        H += .018 * sm((q.y - (ey + .1)) / .05) * sm((q.z - (ez - .055)) / .045)
        az = math.atan2(q.x, -(q.y - cc.y)); H *= 1 + .05 * math.sin(2.3 * az + 1.1) + .04 * math.sin(5.2 * az + 2.6) + .03 * math.sin(9.1 * az + .4)
        # (Marie, 26 Dec evening) the roll rose to full height within two centimetres of the hairline and stood forward of the forehead
        # like a visor: it now rises over twice that, going up and BACK. And it stays fuller over the top in front of the bun,
        # rounding into it: a soft ring round the head, the bun pinned close in its middle
        return H * sm((d_ - .001) / .034) * (1 - .3 * sm((d_ - .05) / .05))
    S['pad'] = pad; S['dhl'] = lambda q: kd.find(q)[2]
    # the bun: a loose knot sitting a little above and behind the crown; every swept strand arrives at its rim from its own side
    # (so the hair rounds over into it, not to a point) and wraps once or so round it, rising and tucking in
    B = Vector((0, cc.y + .065, top - .03)) if ch else Vector((0, cc.y + .060, top - .035)); bun_axis = (B - cc).normalized()       # (26 Dec, after an outside critique) lower, on the back of the crown: set on the very top it read as a separate pom-pom
    if not ch:
        # (Marie, 26 Dec evening: a Gibson bun is pinned close to the skull) seated on the head itself: found on the scalp along
        # the bun's own direction, a centimetre and a bit proud of it, wide and low, so the hair rounds over into it
        hB = tree.ray_cast(cc + bun_axis * .3, -bun_axis)
        if hB[0] is not None: B = hB[0] + bun_axis * float(os.environ.get('PEC_BUN_OFF', '.009'))
        S['bunB'] = B.copy()
    e1 = bun_axis.orthogonal().normalized(); e2 = bun_axis.cross(e1)
    Rb = .036 if ch else .037                                               # (25 Dec) a looser, softer coil, low and wide: hair a big hat can perch on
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
        ang0 = math.atan2(hd.dot(e2), hd.dot(e1)) + (rnd.uniform(-.25, .25) if ch else rnd.uniform(-.1, .1))
        rim = lambda aa, rr: B + (e1 * math.cos(aa) + e2 * math.sin(aa)) * rr
        T = rim(ang0, Rb * rnd.uniform(.9, 1.15)) - bun_axis * rnd.uniform(.004, .012)
        front = max(0., min(1., (ey + .1 - p.y) / .1)); side = min(1., abs(p.x) / .06)
        lift_max = (.01 + .016 * max(front * .8, side)) * rnd.uniform(.85, 1.15)
        if ch: lift_max = (.002 + .003 * front) * rnd.uniform(.8, 1.2)          # smooth to the head, only a soft front
        a = (p - cc).normalized(); b = (T - cc).normalized(); rT = (T - cc).length
        ang = max(a.angle(b), 1e-4)
        sw_a = rnd.uniform(.001, .003) if ch else rnd.uniform(.005, .008) * float(os.environ.get('PEC_WAVE', '.55')); sw_f = rnd.uniform(1, 2.2); sw_p = rnd.uniform(0, 6.3)
        if not ch and not os.environ.get('PEC_NO_WAVES'):
            # (25 Dec: the front read as a helmet, every strand combed dead straight) soft waves that neighbouring strands share,
            # so the sweep undulates together as waved hair does, instead of each strand wandering on its own
            sw_f = 2.6 + rnd.uniform(-.15, .15); sw_p = 34. * abs(p.x) + 22. * p.z + rnd.uniform(-.35, .35)
        pts = []; padk = rnd.uniform(*[float(x) for x in os.environ.get('PEC_PADK', '.99,1.03').split(',')])      # (26 Dec) every strand rides the pad at nearly the same height: at .9 to 1.16 each guide carried its own sheet of hair up to 4 mm above or below its neighbour's, and the sheets' edges were the stripes
        steps = 22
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
            if not ch and hit[0] is not None: lift = pad(hit[0]) * padk
            base = sr + .0015 + lift
            r_ = base + (rT - base) * t ** (3 if ch else 6)                # staying on the head till the last: bridging early, strands stood up as flat boards
            #                              # and up to the bun's rim at the end
            side_dir = dirn.cross(b - a if (b - a).length > 1e-6 else Vector((1, 0, 0))).normalized()
            pts.append(cc + dirn * r_ + side_dir * sw_a * math.sin(t * math.pi * sw_f + sw_p) * math.sin(math.pi * t))
        # round the bun, rising and narrowing, the tip tucked toward its middle
        turns = rnd.uniform(1.2, 1.8) if ch else rnd.uniform(1.25, 1.9); sgn = (1 if rnd.random() < .5 else -1) if ch else 1     # one coil, wound one way: strands going both ways round split the hair into flat strips
        for i in range(1, 15):
            t = i / 14; aa = ang0 + sgn * t * turns * 2 * math.pi
            q = rim(aa, Rb * (1 - (.45 if ch else .93) * t) * rnd.uniform(.86, 1.14)) + bun_axis * (.022 * t if ch else .011 * math.sin(t * 1.57))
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
        at.data[v.index].value = min(1., float(os.environ.get('PEC_EDGE', '.4')) + S['dhl'](q) / .008) if S['on_scalp'](q) else 0.   # (26 Dec) a short ramp over the first few millimetres, so the forehead edge is not a cut line; the hairline layer fills the rest. Was   # full density right to the hairline (a feather read as thinning)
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
    add('Clump Hair Curves', **{'Factor': ('attr', 'curl_w'), 'Shape': float(os.environ.get('PEC_CLUMP_SHAPE', '.45')), 'Tip Spread': .0015, 'Guide Distance': .0045,       # (Marie, 26 Dec: bands from forehead to bun, thin between) clumps a centimetre wide WERE the stripes; half that keeps the texture without the bands
                               
                                'Existing Guide Map': False, 'Guide Mask': .3, 'Seed': seed + 1})   # small bunches that curl together
    add('Curl Hair Curves', **{'Factor': ('attr', 'curl_w'), 'Subdivision': 1, 'Curl Start': float(os.environ.get('PEC_CURL_START', '.3')), 'Radius': float(os.environ.get('PEC_CURL_R', '.005')), 'Frequency': float(os.environ.get('PEC_CURL_FREQ', '13')),
                               'Random Offset': 0., 'Factor Start': 0., 'Factor End': 1.0, 'Guide Distance': float(os.environ.get('PEC_CURL_GROUP', '.01')),
                               'Existing Guide Map': False, 'Guide Mask': .35, 'Seed': seed})
    add('Hair Curves Noise', **{'Cumulative Offset': False, 'Factor': .8, 'Distance': float(os.environ.get('PEC_NOISE_D', '.0068')), 'Shape': .5, 'Scale': 13., 'Scale along Curve': 1.0, 'Offset per Curve': 0., 'Seed': seed})   # coherent waves
    add('Frizz Hair Curves', **{'Factor': float(os.environ.get('PEC_FRIZZ', '.15')), 'Distance': .0012,       # (25 Dec) no hair product: a soft haze, not wires
                                'Shape': .5, 'Seed': seed})
    add('Set Hair Curve Profile', **{'Radius': .00016, 'Shape': .5, 'Factor Min': 1.0, 'Factor Max': .45})   # thick at the root, fine at the tip (the default taper ran the other way: wispy hairline)
    for md in ob.modifiers:                                                # for checking: PEC_HAIR_OFF=Curl,Frizz,... turns steps off
        if any(k.strip() and k.strip().lower() in md.name.lower() for k in os.environ.get('PEC_HAIR_OFF', '').split(',')):
            md.show_viewport = md.show_render = False
    m = mat or hair_material()
    if style != 'chignon' and not os.environ.get('PEC_NO_RAT'):
        # the pad itself, as an object: the scalp's own surface raised to the pad's height, a little under the hair, in a dark
        # hair colour (rats were made of the wearer's own combings), so nothing pale shows between strands
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        hs = {v.index: S['pad'](v.co) if S['on_scalp'](v.co) else 0. for v in bm.verts}
        # and (26 Dec) carried on thinly over the rest of the scalp, well inside the hairline, as an undercoat: pink scalp showed
        # through the gaps under the bun and at the nape
        inn = {v.index: S['on_scalp'](v.co) and S['dhl'](v.co) > .024 for v in bm.verts}
        for _ in range(2):          # the pad's height read at single points of a coarse mesh is peaky: one high point stood up through the hair as a spike. Each point now takes no more than its neighbours' average
            hs = {v.index: min(hs[v.index], sum(hs[e.other_vert(v).index] for e in v.link_edges) / max(1, len(v.link_edges)) * 1.05) if hs[v.index] > 0 else 0. for v in bm.verts}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(hs[v.index] for v in f.verts) < .0045 and not all(inn[v.index] for v in f.verts)], context='FACES')
        bm.normal_update(); cR = S['cc']
        for v in bm.verts:
            rad = (v.co - cR).normalized(); nv = v.normal if v.normal.dot(rad) > .6 else rad          # a vertex with a stray normal stood up through the hair as a spike
            v.co = v.co + nv * max(.00015 if inn[v.index] else 0., min(.015, hs[v.index] * .5) - .0012)      # well under the hair: the pad's coarse crest stood up through the sweep as a spike
        print('rat: highest %.1f mm' % (max(hs.values()) * 1000))
        for v in sorted(bm.verts, key=lambda v: -v.co.z)[:4]: print('rat top vertex', [round(x, 4) for x in v.co], 'pad %.4f' % hs[v.index], inn[v.index], len(v.link_faces))      # close under the hair: further down, daylight showed through the thin top edge of the roll
        pm = bpy.data.meshes.new('hair-rat'); bm.to_mesh(pm); bm.free()
        po = bpy.data.objects.new('hair-rat', pm); bpy.context.collection.objects.link(po)
        po.parent = ob.parent; po.matrix_parent_inverse = po.parent.matrix_world.inverted()
        rm = bpy.data.materials.new('hair-rat'); rm.use_nodes = True; rb = rm.node_tree.nodes['Principled BSDF']
        rb.inputs['Base Color'].default_value = (.42, .13, .025, 1)       # nearer the hair's own colour, so the little that shows is not a dark line; rb.inputs['Roughness'].default_value = .9
        pm.materials.append(rm)          # (no smoothing modifier: rounding the patch's edges pushed a disc of it out through the hair behind the ear)
        for pl in pm.polygons: pl.use_smooth = True
        print('rat: %d faces' % len(pm.polygons))
        # (Marie, 26 Dec: the swept bands still read as stripes; "fill in some of the air that seems to be under them... teasing the
        # hair underneath to fill in the space, or hair rats") TEASING. Between the pad and the smooth top hair there was only
        # air and a dark pad, so every thin place in the sweep showed as a dark stripe. Now the pad wears a layer of back-combed
        # hair of her own colour: short, crinkled, standing a few millimetres proud, lying roughly with the sweep. Thin places
        # in the top hair now show more hair, not shadow.
        if not os.environ.get('PEC_NO_TEASE'):
            trs = random.Random(seed + 7); tris = []; areas = []
            pm.calc_loop_triangles()
            for lt in pm.loop_triangles:
                a_, b_, c_ = (pm.vertices[i].co.copy() for i in lt.vertices)
                if S['pad']((a_ + b_ + c_) / 3) < .008: continue          # teasing only on the pad itself: on the thin undercoat at the back and nape it showed as a carpet of fuzz
                tris.append((a_, b_, c_, lt.normal.copy())); areas.append(lt.area)
            tot = sum(areas); nT = int(tot * float(os.environ.get('PEC_TEASE', '5.5e6'))); acc = np.cumsum(areas) / tot
            BunT = Vector((0, S['cc'].y + .060, S['top'] - .035)); tcur = []
            for _ in range(nT):
                a_, b_, c_, n_ = tris[int(np.searchsorted(acc, trs.random()))]; u = trs.random(); v = trs.random()
                if u + v > 1: u, v = 1 - u, 1 - v
                p0 = a_ + (b_ - a_) * u + (c_ - a_) * v
                d_ = BunT - p0; d_ = d_ - n_ * d_.dot(n_)
                if d_.length < 1e-6: continue
                d_.normalize(); t2 = d_.cross(n_); ang = trs.gauss(0, .7); d_ = (d_ * math.cos(ang) + t2 * math.sin(ang)).normalized(); t2 = d_.cross(n_)
                L_ = trs.uniform(.008, .02); hgt = trs.uniform(.0005, .002); ph = trs.uniform(0, 6.3); fq = trs.uniform(5, 9); pts = []
                for i in range(9):
                    t = i / 8
                    pts.append(p0 + d_ * L_ * t + n_ * (hgt * math.sin(t * 2.2) + .0007 * math.sin(fq * t * 3 + ph)) + t2 * .0011 * math.sin(fq * t * 2.3 + ph * 1.7))
                tcur.append(pts)
            th = bpy.data.hair_curves.new('gibson-tease'); th.add_curves([9] * len(tcur))
            th.attributes['position'].data.foreach_set('vector', [x for c in tcur for q in c for x in q])
            tr_ = th.attributes.new('radius', 'FLOAT', 'POINT')
            tr_.data.foreach_set('value', [.00012 * (1 - .5 * (k % 9) / 8) for k in range(len(tcur) * 9)])
            to = bpy.data.objects.new('gibson-tease', th); bpy.context.collection.objects.link(to); th.materials.append(m)
            to.parent = ob.parent; to.matrix_parent_inverse = to.parent.matrix_world.inverted()
            print('teasing: %d hairs' % len(tcur))
            # (Marie, 26 Dec: "slight little curl ends or curlicues escaping from the fuzzy areas... how actual hair that is roughly
            # pulled back would work") small locks that have worked loose: each lifts a little off the head and ends in a
            # curl of her own pattern. Mostly on the crown and at the temples, where the hair is pulled hardest; few elsewhere
            if not os.environ.get('PEC_NO_ESCAPES'):
                ers = random.Random(seed + 13); ecur = []; tries = 0; nE = int(os.environ.get('PEC_ESCAPES', '150'))
                while len(ecur) < nE * 3 and tries < 60000:
                    tries += 1
                    a_, b_, c_, n_ = tris[int(np.searchsorted(acc, ers.random()))]; u = ers.random(); v = ers.random()
                    if u + v > 1: u, v = 1 - u, 1 - v
                    p0 = a_ + (b_ - a_) * u + (c_ - a_) * v
                    crown = p0.z > S['top'] - .04; temple = abs(p0.x) > .05 and p0.y < S['ey'] + .06
                    if ers.random() > (1. if crown else .7 if temple else .08): continue
                    d_ = Vector((ers.gauss(0, 1), ers.gauss(0, 1), ers.gauss(0, 1))); d_ = d_ - n_ * d_.dot(n_)
                    if d_.length < 1e-6: continue
                    d_.normalize(); L_ = ers.uniform(.006, .016); hgt = ers.uniform(.006, .013); r_ = ers.uniform(.0022, .0042); turns = ers.uniform(.8, 1.6); sd = ers.choice((-1, 1))
                    side = d_.cross(n_)
                    for hk in range(3):
                        off = side * ers.gauss(0, .0005) + d_ * ers.gauss(0, .0005); pts = []
                        for i in range(16):
                            t = i / 15; q = p0 + off + n_ * (hgt * t ** .7) + d_ * (L_ * t)
                            if t > .4:
                                an = (t - .4) / .6 * turns * 2 * math.pi
                                q = q + d_ * (r_ * math.sin(an)) + n_ * (r_ * (1 - math.cos(an))) + side * (sd * .0012 * an / 6.3)
                            pts.append(q)
                        ecur.append(pts)
                eh = bpy.data.hair_curves.new('gibson-escapes'); eh.add_curves([16] * len(ecur))
                eh.attributes['position'].data.foreach_set('vector', [x for c in ecur for q in c for x in q])
                er_ = eh.attributes.new('radius', 'FLOAT', 'POINT')
                er_.data.foreach_set('value', [.0001 * (1 - .6 * (k % 16) / 15) for k in range(len(ecur) * 16)])
                eo = bpy.data.objects.new('gibson-escapes', eh); bpy.context.collection.objects.link(eo); eh.materials.append(m)
                eo.parent = ob.parent; eo.matrix_parent_inverse = eo.parent.matrix_world.inverted()
                print('escaped curls: %d locks' % (len(ecur) // 3))
        # and a small soft form inside the bun, the same stuff, so the coil has a middle and no scalp shows down its centre
        cc_ = S['cc']; B_ = Vector((0, cc_.y + .060, S['top'] - .035)); ax = (B_ - cc_).normalized(); B_ = S.get('bunB', B_)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1., location=B_ - ax * .004)
        bf = bpy.context.active_object; bf.name = 'hair-bun-form'; bf.scale = (.032, .032, .010)
        bf.rotation_euler = ax.to_track_quat('Z', 'Y').to_euler(); bf.data.materials.append(rm)
        for pl in bf.data.polygons: pl.use_smooth = True
        bf.parent = ob.parent; bf.matrix_parent_inverse = bf.parent.matrix_world.inverted()
    red = tuple(float(x) for x in os.environ.get('PEC_HAIR_RGB', '.86,.115,.01').split(','))
    tint_scalp(body, S, (.2, .045, .028))
    if not os.environ.get('PEC_NO_HAIRLINE'): hairline_layer(body, S, m)
    if not os.environ.get('PEC_NO_TENDRILS'): tendrils(body, S, m)   # a deep, muted red-brown, like the shadow at real roots (a brighter red glowed pink)
    hc.materials.append(m)
    print('hair: %d guides, density %.0f' % (len(guides), density))
    return ob
