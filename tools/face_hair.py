"""Petunia's lashes and brows as real hairs (25 Dec 2026).

The earlier face chat's lash and brow code was never saved to either repo, so the standard look had none. Rebuilt here to
Marie's brief of 25 Dec: feathery lashes, as though mascara has been applied, and fuller brows, both kept in her red.
What the earlier rounds taught is in "Character mesh checklist - what to check before showing Marie" and is followed here:
lash roots on the true lash line (where the lid meets the eyeball, not on the face points, which sit above it), running the whole
lid out to the outer corner, evenly spaced in small mascara clumps; brows low on the brow bone, soft rounded head, fullest at
the head and body, a fine tail, hairs upward at the head, up-and-out below the middle and down-and-out above it.

Her photos and the files made from them (marks.json, lidedge_*.npy, fit.json) are read from the private work folder only.
"""
import os, json, math, random
import numpy as np
import bpy
from mathutils import Vector

LASH_RGB = (.17, .024, .006)        # copper-red mascara, after Marie's reference photos (25 Dec)        # a deep red-brown: mascara over red lashes
BROW_RGB = (.46, .085, .014)      # her hair's red, a little deeper so the brows read on pale skin

def _mat(name, rgb, rough=.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = .12
    except Exception: pass
    return m

def _curves(name, strands, mat, r0):
    """strands: list of (points, taper) with points an (n, 3) array; each becomes a tapering round hair"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r0; cu.bevel_resolution = 1; cu.use_fill_caps = True
    for pts, tip in strands:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for k, p in enumerate(pts):
            sp.points[k].co = (*p, 1); t = k / (len(pts) - 1); sp.points[k].radius = 1 - (1 - tip) * t ** 1.3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(mat); return o

def _bez(p0, p1, p2, n=7):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2

def _lid_points(px, F_, c, r, rot, ortho_inv=None):
    """front-photo pixels of a lid edge -> points on the eyeball's front surface (the lash line), in head coordinates"""
    yaw, pitch, roll, ls, tx, ty = F_['poses']['front']; s_ = math.exp(ls); R = rot(yaw, pitch, roll); piv = np.array(F_['pivot'])
    out = []
    for x, y in px:
        a = np.array(((x - tx) / s_, 0., -(y - ty) / s_)); d = np.array((0., 1., 0.))          # the point for depth 0, and the way depth runs, in the photo's frame
        A = piv + a @ R; D = d @ R                                                             # back to head coordinates (Q - piv = Qr @ R)
        oc = A - c; b_ = 2 * oc.dot(D); cc = oc.dot(oc) - (r * 1.012) ** 2; disc = b_ * b_ - 4 * cc
        t = (-b_ - math.sqrt(disc)) / 2 if disc > 0 else -b_ / 2                              # the nearer crossing (the front of the eye); off the ball's edge, the nearest point
        out.append(A + D * t)
    return np.array(out)

def lid_edges(bvh, eye, c, r, lat, n=64):
    """the model's own lid edges, found by looking: for each step across the eye, rays straight in from the front find where the
    lid's skin is in front of the eye that is really there (its own mesh: measured against an ideal ball, the line stopped short
    of one outer corner and left slivers of eye showing above the lashes). Returns (upper, lower), each from the inner corner to
    the point where the two lids meet at the outer one, on the front of the lid at its very rim."""
    st = .00008; Y = Vector((0, 1, 0))
    def hit(t, x, z):
        loc, _, _, _ = t.ray_cast(Vector((x, c[1] - .2, z)), Y); return loc.y if loc is not None else 1e9
    def opening(x):
        zs = [z for z in np.arange(c[2] - r * 1.1, c[2] + r * 1.1, st) if hit(eye, x, z) < hit(bvh, x, z)]
        if len(zs) < 2: return None
        m = min(range(len(zs)), key=lambda i: abs(zs[i] - (zs[0] + zs[-1]) / 2)); i = j = m          # the one unbroken opening, not a stray glint elsewhere
        while j + 1 < len(zs) and zs[j + 1] - zs[j] < st * 2.5: j += 1
        while i > 0 and zs[i] - zs[i - 1] < st * 2.5: i -= 1
        return zs[i], zs[j]
    rows = []
    for x in c[0] + lat * np.linspace(-1.25, 1.25, n) * r:
        o = opening(x)
        if o: rows.append((x, *o))
    while abs(rows[-1][0] - c[0]) < 1.4 * r:                                     # creep out to the true corner
        x = rows[-1][0] + lat * .0001; o = opening(x)
        if not o: break
        if len(rows) > 1 and abs(rows[-1][0] - rows[-2][0]) < .0003: rows[-1] = (x, *o)
        else: rows.append((x, *o))
    A = np.array(rows); zc = (A[-1, 1] + A[-1, 2]) / 2; out = []
    for col, dz in ((2, 1), (1, -1)):
        z = A[:, col].copy(); z[-1] = zc; sm = z.copy()
        for _ in range(3): sm[1:-1] = (sm[:-2] + 2 * sm[1:-1] + sm[2:]) / 4      # an even flow, not the mesh's steps...
        z = (np.maximum(z, sm) if dz > 0 else np.minimum(z, sm)) + dz * st       # ...but never back inside the opening
        pts = []
        for x_, z_ in zip(A[:, 0], z):
            ys = [y for y in (hit(bvh, x_, z_ + dz * st * k) for k in range(3)) if y < 1e8]
            pts.append((x_, min(min(ys) if ys else 1e9, hit(eye, x_, z_)) - .00012, z_))
        P = np.array(pts); y = P[:, 1].copy()
        for _ in range(3): y[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
        P[:, 1] = np.minimum(P[:, 1], y); out.append(P)
    return out

def lashes(body, WD, es, rot, seed=5):
    """feathery lashes in small mascara clumps, rooted on the model's own lid edges, with a fine dark line along each edge that
    joins the lashes to the lid and carries the upper and lower lines to meet at the outer corner (Marie, 25 Dec)"""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(body.obj, bpy.context.evaluated_depsgraph_get())
    strands = [[], [], [], [], []]; liner = []; up = np.array((0, 0, 1.))
    # copper mascara in two shades for the upper lashes; the lower ones finer and a darker brown, as in her reference
    # (Marie, 26 Dec: darker) a deep red-brown, still red in the light
    mats = [_mat('lash0', (.19, .036, .009), .45), _mat('lash1', (.27, .062, .014), .45), _mat('lash2', (.2, .045, .012), .5), _mat('lashbase', (.035, .009, .005), .5), _mat('lashmid', (.09, .02, .007), .5)]
    for side, hp in (('L', 'l-eye'), ('R', 'r-eye')):
        pts = body.helper(hp); c0 = sum(pts, Vector()) / len(pts); r = max((p - c0).length for p in pts) * .945
        c = np.array(c0) + np.array(es['offsets'].get(side, (0, 0, 0))); lat = 1. if side == 'L' else -1.     # which way is toward the temple
        M_ = bpy.data.objects['eye' + side].matrix_world
        ev = bpy.data.objects['eye' + side].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        eye = BVHTree.FromPolygons([M_ @ v.co for v in ev.vertices], [tuple(f.vertices) for f in ev.polygons])
        upper, lower = lid_edges(bvh, eye, c, r, lat)
        print('lash line', side, 'points', len(upper), 'outer corner gap mm %.2f' % (np.linalg.norm(upper[-1] - lower[-1]) * 1000), 'width mm %.1f' % (abs(upper[-1][0] - upper[0][0]) * 1000))
        if os.environ.get('PEC_LASHDEBUG'):                                      # show only where the lashes would root: a bright line along each lid, to check against the eye opening
            gm = bpy.data.materials.new('dbg'); gm.use_nodes = True; e_ = gm.node_tree.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value = (0, 1, 0, 1); e_.inputs[1].default_value = 3
            gm.node_tree.links.new(e_.outputs[0], gm.node_tree.nodes['Material Output'].inputs[0])
            _curves('dbg', [(upper + np.array((0, -.0003, 0)), 1.), (lower + np.array((0, -.0003, 0)), 1.)], gm, .00007); continue
        liner.append((upper[int(len(upper) * .14):], .25, 1.0))        # (Marie, 26 Dec: a double line at the inner corner) not by the tear duct, where no lashes grow and the line ran beside the lid's own edge                                           # the upper lid only: a line under the lower lashes read as drawn on
        # (Marie, 25 Dec, after her reference photos) rebuilt. What was wrong: pairs drawn to shared tips crossed one another;
        # aiming each lash off the eyeball made a thatch that piled up at the outer corner; straight sticks, tips fading out.
        # Now every lash stands alone, aimed off the face (forward), turned by a steady amount from the inner corner to the
        # outer, and curled: out first, then up. Three rows deep, the same on both eyes (the same numbers, mirrored).
        rs = random.Random(seed); fwd = np.array((0, -1., 0)); out_ = np.array((lat, 0, 0))
        for which, line in (('upper', upper), ('lower', lower)):
            seg = np.linalg.norm(np.diff(line, axis=0), axis=1); acc = np.concatenate([[0], np.cumsum(seg)]); Ltot = acc[-1]
            def at(u): return np.array([np.interp(u * Ltot, acc, line[:, k]) for k in range(3)])
            # (Marie, 25 Dec, the main point of her second reference) mascara GATHERS lashes: several hairs, rooted side by side
            # along the lid, run together into one point, with skin showing between one point and the next. Every hair of a
            # cluster follows the cluster's own curve and only its sideways offset shrinks toward the tip, so none can cross.
            ups = which == 'upper'; n_ = 25 if ups else 13
            # (Marie, 25 Dec) the arc sits toward the outer corner: clear of the tear duct, right to where the two waterlines meet
            u0, u1 = (.17, 1.) if ups else (.3, 1.)
            gaps = np.array([rs.uniform(.72, 1.28) if ups else rs.uniform(.6, 1.45) for _ in range(n_)])     # uneven spacing, as on a real lid
            edges = np.concatenate([[0], np.cumsum(gaps)]) / gaps.sum()
            for i in range(n_):
                t_ = (edges[i] + edges[i + 1]) / 2; pw = .8 if ups else .9
                ua, ub = (u0 + (u1 - u0) * edges[i + k] ** pw for k in (0, 1)); u = (ua + ub) / 2; half = (ub - ua) / 2
                root = at(u); ang = math.radians(-30 + 100 * u + rs.uniform(-5, 5))          # leaning to the nose at the inner corner, to the temple at the outer
                side = out_ * math.sin(ang)
                bell = (.38 + .62 * min(1., t_ / .5) ** .9) * (1 + .2 * max(0., (t_ - .55) / .45))      # an outward sweep: short at the inner corner, longest and fullest at the outer
                if ups:
                    # lashes stand OUT from the lid with a slight downward tilt as they leave it, and only the outer part turns up
                    Lh = .0066 * bell * rs.uniform(.88, 1.06); nh = rs.choice((2, 3)) if t_ < .25 else rs.choice((3, 4))
                    spine = _bez(root, root + (fwd * .8 + side * .4 - up * .24) * Lh, root + (fwd * 1.06 + side * .9 + up * .4) * Lh, 41); spread = .95 - .4 * max(0., (t_ - .45) / .55); keep = rs.uniform(.1, .3)      # some points tight, some looser
                else:
                    Lh = .003 * (.55 + .45 * bell) * rs.uniform(.8, 1.12); nh = rs.choice((2, 3, 3, 4))
                    spine = _bez(root, root + (fwd * .7 + side * .3 - up * .2) * Lh, root + (fwd * 1. + side * .65 - up * .6) * Lh, 41); spread = min(.8, .0005 / Ltot / half); keep = .06
                def hair(o, reach, gather, n=12):
                    """one hair of the cluster: o is its place across the root (-1..1), reach how far along the curve it runs"""
                    r0 = at(min(1., max(0., u + o * half * spread))); pts = []
                    for k in range(n):
                        t = reach * k / (n - 1); e = min(1., t / gather); e = e ** 1.5          # gathering slowly all the way up: merged too soon, a cluster read as one thorn
                        j = t * 40; j0 = min(39, int(j)); q = spine[j0] * (1 - (j - j0)) + spine[j0 + 1] * (j - j0)
                        pts.append(q + (r0 - root) * (1 - (1 - keep) * e))
                    return np.array(pts)
                for h in range(nh):
                    o = -1 + 2 * (h + .5) / nh + rs.uniform(-.1, .1)
                    pts = hair(o, 1. - (.3 if ups else .16) * abs(o) * rs.uniform(.2, 1.2), 1. if ups else .95)
                    if ups:
                        strands[0 if rs.random() < .7 else 1].append((pts, .3))
                        # a darker base: deep red-brown at the root, a mid tone above it, the copper showing toward the point
                        nb = 4 if t_ < .5 else 3; strands[3].append((pts[:nb], .78)); strands[4].append((pts[:nb + 3], .62))       # sleeves that thin with the hair, so no step shows where they end
                    else: strands[2].append((pts, .32))
                if ups and t_ > .12 and rs.random() < .85:                                       # a few loose short hairs the brush missed, between points
                    r_ = at(min(1., ub)); l_ = Lh * rs.uniform(.55, .9)
                    pts = _bez(r_, r_ + (fwd * .8 + side * .4 - up * .24) * l_, r_ + (fwd * 1.06 + side * .9 + up * .4) * l_, 9)
                    strands[1].append((pts, .25)); strands[3].append((pts[:3], .75))
    out = [_curves('lashes%d' % k, st, m_, r_) for k, (st, m_, r_) in enumerate(zip(strands, mats, (.000088, .000088, .000068, .000096, .000092))) if st]
    # the lash line itself: a soft dark seam along the lid edge, fullest over the middle and outer part, fine at the inner corner
    lm = _mat('lashline', (.1, .03, .012), .7)
    for k, (ln, tip, wgt) in enumerate(liner):
        cu = bpy.data.curves.new('lashline', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00026 * wgt; cu.bevel_resolution = 2; cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); sp.points.add(len(ln) - 1)
        for i, q in enumerate(ln):
            t = i / (len(ln) - 1); sp.points[i].co = (*q, 1); sp.points[i].radius = max(.15, min(1., .25 + 2.2 * t) * (1. if t < .92 else 1 - (t - .92) / .08 * .6))
        o = bpy.data.objects.new('lashline', cu); bpy.context.collection.objects.link(o); o.data.materials.append(lm); out.append(o)
    return out

def skin_from_photo(body, WD, rot):
    """returns f(x, y) -> (point on her skin, outward normal) for a pixel of her front photo: a ray straight into the head from in
    front, as the fit placed that photo. The face points' own skin vertices can't be trusted for this (a few were matched to the
    wrong vertex, one at the back of the head), so anything placed from her photo goes through here."""
    from mathutils.bvhtree import BVHTree
    F_ = json.load(open(os.path.join(WD, 'fit.json'))); yaw, pitch, roll, ls, tx, ty = F_['poses']['front']; s_ = math.exp(ls); R = rot(yaw, pitch, roll); piv = np.array(F_['pivot'])
    bvh = BVHTree.FromObject(body.obj, bpy.context.evaluated_depsgraph_get()); D = np.array((0., 1., 0.)) @ R
    def f(x, y):
        A = piv + np.array(((x - tx) / s_, 0., -(y - ty) / s_)) @ R
        loc, nrm, _, _ = bvh.ray_cast(Vector(tuple(A - D * .6)), Vector(tuple(D)))
        if loc is None: return None, None
        n_ = np.array(nrm); return np.array(loc), (n_ if n_.dot(D) < 0 else -n_)
    f.scale = s_; return f

def brows(body, WD, rot, seed=9):
    """each brow is laid out on her front photo, between the face points along its top and bottom edges, and every point of
    every hair is then dropped onto her skin. (Marie, 25 Dec: the first read as painted on with a sumi-e brush: one dense,
    even, single-coloured stroke.) So: fewer and finer hairs with skin showing between them, three shades of her red, uneven
    lengths, a loose scatter of strays past the edges, and no hard outline."""
    M = json.load(open(os.path.join(WD, 'marks.json'))); fp = np.array(M['front_photo']); rnd = random.Random(seed)
    mats = [_mat('brow%d' % k, c_, .65) for k, c_ in enumerate(((.36, .13, .05), (.27, .095, .04), (.45, .18, .07), (.6, .33, .22)))]          # cinnamon: a light brown with red in it (Marie, 25 Dec)
    skin = skin_from_photo(body, WD, rot); mm = skin.scale / 1000.; strands = [[], [], [], []]          # pixels per millimetre
    for side, upper, lower in (('R', [107, 66, 105, 63, 70], [55, 65, 52, 53, 46]), ('L', [336, 296, 334, 293, 300], [285, 295, 282, 283, 276])):   # each from the head (by the nose) to the tail
        U = fp[upper].astype(float); Lw = fp[lower].astype(float); ts = np.linspace(0, 1, 5)
        # (Marie, 26 Dec: "my eyebrows look perpetually surprised": bring them down by the brow's own full height, so the top edge
        # sits where the bottom edge was) one even drop for the whole brow, so its shape is unchanged
        drop = float(os.environ.get('PEC_BROW_DROP', .2)) * np.array([0., float(np.mean(Lw[:, 1] - U[:, 1]))]); U = U + drop; Lw = Lw + drop
        def cu(A, s): return np.array([np.interp(s, ts, A[:, k]) for k in range(2)])
        for h in range(1150):
            fuzz = h >= 400      # (Marie, 26 Dec: skin showing between the hairs read as patches, "it just looks like thin hair") a tint under the brow: short, very fine, pale hairs lying flat, following the same density
            s = rnd.random() ** 1.1 * .98 + .01
            width = 1. if s < .5 else 1 - .8 * ((s - .5) / .5) ** 1.2              # full through the head and body, fining to the tail
            if s < .1 and rnd.random() > .45 + .55 * s / .1: continue               # the head end soft and rounded, not cut off square
            if rnd.random() > .5 + .5 * width: continue
            if rnd.random() > np.interp(s, (0, .33, .6, .72, .85, 1), (1., .85, .55, .22, .1, .04)): continue     # (Marie, 26 Dec) fullest at the inner end, lessening steadily outward; the outer third of her own brows is very sparse, almost invisible
            v = .5 + (rnd.random() - .5) * width * (1.02 if rnd.random() < .03 else .8)     # hardly any strays: tidied (Marie, 25 Dec)
            lo, hi = cu(Lw, s), cu(U, s); root = lo + (hi - lo) * v
            upv = hi - lo; upv /= max(np.linalg.norm(upv), 1e-9)
            tan = cu(U, min(1, s + .05)) + cu(Lw, min(1, s + .05)) - cu(U, max(0, s - .05)) - cu(Lw, max(0, s - .05)); tan /= max(np.linalg.norm(tan), 1e-9)
            w = min(1., s / .32); w = w * w * (3 - 2 * w)                            # from the rising hairs at the head to the flat sweep of the body, by degrees: a sudden change made a tuft
            d = (upv * .62 + tan * .72) * (1 - w) + (tan * .92 + upv * (.34 - .68 * v)) * w
            d /= np.linalg.norm(d); a_ = rnd.gauss(0, .045); d = np.array((d[0] * math.cos(a_) - d[1] * math.sin(a_), d[0] * math.sin(a_) + d[1] * math.cos(a_)))   # no two hairs quite parallel
            Lh = (5.4 if s < .1 else 7. if s < .6 else 7. - 4.2 * (s - .6) / .4) * rnd.uniform(.6, 1.05) * mm * (.38 if fuzz else 1)
            H = np.linalg.norm(hi - lo); rise = d.dot(upv) * Lh * .7 / H
            if v + rise > 1.04: Lh *= max(.45, (1.04 - v) / rise)                    # no hair stands up out of the brow's top edge
            if v + rise < -.04: Lh *= max(.45, (v + .04) / -rise)
            pts = []; q2 = root.copy()
            for k in range(8):
                q, n_ = skin(*q2)
                if q is None: break
                pts.append(q + n_ * (.0001 + .00045 * math.sin(math.pi * .5 * k / 7)))        # lying flat, combed along the brow
                dk = d * (1 - .6 * k / 7) + tan * (.6 * k / 7); q2 = q2 + dk / np.linalg.norm(dk) * Lh / 7       # each hair bends over toward the tail
            if len(pts) == 8: strands[3 if fuzz else rnd.choice((0, 0, 1, 1, 2))].append((np.array(pts), .08))
    return [_curves('brows%d' % k, st, mats[k], .000036 if k == 3 else .000042) for k, st in enumerate(strands)]
