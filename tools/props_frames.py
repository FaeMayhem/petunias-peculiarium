"""Framed pictures and pinned papers in 3D (17 Dec 2026): the pictures themselves are kept (they're Marie's paintings and
the site's drawn portraits), cropped from inside their old drawn frames and set in modelled frames, gilt or black, oval or
square, with glass where a frame would have it; the fantasy maps become paper pinned up with brass tacks.
See props3d.py.   python3 tools/props_frames.py [name ...] [--quick]"""
import sys, os, math, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
import sdf3d as D

def original(rel):
    """the drawing as it was before the 3D pass (from git), so a rerun crops the picture, not a render"""
    keep = os.path.join(HERE, 'room3d-art', 'sprites-2d', rel)
    if not os.path.exists(keep):
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        data = subprocess.check_output(['git', '-C', ROOT, 'show', 'HEAD:' + rel]); open(keep, 'wb').write(data)
    return Image.open(keep).convert('RGB')

def gilt(col=(.62, .42, .14), name='gilt'):
    m = mat(name, col, rough=.32, metal=1., tex=TX['scratch'], scale=4, amt=.15, bump=.05); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .015
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.18, .1, .04, 1)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    nt.links.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs['A']); nt.links.new(ao.outputs['AO'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

def frame_sdf(W, H, border, oval, depth):
    """a moulded frame in the x-z plane (front at -y): a rounded outer edge, a raised bead, a slope down to the picture"""
    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        if oval:
            q = np.sqrt((x / (W / 2)) ** 2 + (z / (H / 2)) ** 2); r_out = 1.; r_in = 1 - border / (min(W, H) / 2)
            t = (q - r_in) / (r_out - r_in)                                      # 0 at the opening, 1 at the outside
            s2 = (min(W, H) / 2)
            ring = np.maximum((q - r_out) * s2, (r_in - q) * s2)
        else:
            tx = np.abs(x) - (W / 2 - border); tz = np.abs(z) - (H / 2 - border)
            t = np.clip(np.maximum(tx, tz) / border, -1, 2)
            ring = np.maximum(np.maximum(np.abs(x) - W / 2, np.abs(z) - H / 2), -np.maximum(tx, tz))
        tt = np.clip(t, 0, 1)
        prof = depth * (.35 + .65 * np.clip(np.sin(np.pi * np.clip(tt * 1.15, 0, 1)), 0, 1) ** .7 + .12 * np.cos(tt * 18) * (tt > .2))   # height of the moulding
        face = -y - prof                       # front surface at y = -prof
        back = y - .004
        return np.maximum(np.maximum(ring, face), back)
    return f

def framed(out, crop_inset, oval=False, frame_col=(.62, .42, .14), black=False, depth=None, glass_on=True, elev=0, plate=None):
    def fn():
        s = reset()
        (W0, H0), bb = target_box(os.path.join(ROOT, out))
        im = original(out); w, h = im.size; i = crop_inset
        pic = im.crop((i, i, w - i, h - i)); pp = os.path.join(R.TEX, 'pic-' + os.path.basename(out)); pic.save(pp)
        W = w / 1000.; H = h / 1000.; border = i / 1000. + .004; dp = depth or border * .35
        fm = mat('ebony', (.015, .012, .012), rough=.25, coat=.6) if black else gilt(frame_col)
        v, f = D.mesh(frame_sdf(W, H, border, oval, dp), (-W / 2 - .01, -dp - .01, -H / 2 - .01), (W / 2 + .01, .01, H / 2 + .01), min(W, H) / 220)
        o = D.to_blender(v, f, 'frame'); o.data.materials.append(fm)
        pw, ph = W - 2 * i / 1000., H - 2 * i / 1000.
        if oval:
            for (yy, mm, k) in ((-.001, imgmat('pic', pp, rough=.7), 1.02), (-.003, glass(rough=.02), 1.)):
                if yy == -.003 and not glass_on: continue
                bm = bmesh.new(); c = bm.verts.new((0, yy, 0)); N = 64
                ring = [bm.verts.new((pw / 2 * k * math.cos(2 * math.pi * a / N), yy, ph / 2 * k * math.sin(2 * math.pi * a / N))) for a in range(N)]
                uvl = bm.loops.layers.uv.new()
                for a in range(N):
                    fc = bm.faces.new((c, ring[(a + 1) % N], ring[a]))
                    for l in fc.loops: l[uvl].uv = (l.vert.co.x / (pw * k) + .5, l.vert.co.z / (ph * k) + .5)
                me = bpy.data.meshes.new('oval'); bm.to_mesh(me); ob = bpy.data.objects.new('oval', me); bpy.context.collection.objects.link(ob); ob.data.materials.append(mm)
        else:
            P.plane(pw + .004, ph + .004, (0, -.001, 0), (math.pi / 2, 0, 0), imgmat('pic', pp, rough=.7))
            if glass_on: P.plane(pw, ph, (0, -.003, 0), (math.pi / 2, 0, 0), glass(rough=.02))
        if plate:
            box((W * .32, .006, H * .045), (0, -dp - .002, -H / 2 + H * .02), brass(), bevel=.002)
            t = text(plate, (0, -dp - .0055, -H / 2 + H * .02), (math.pi / 2, 0, 0), H * .028, mat('engr', (.06, .04, .02), rough=.5), extrude=.0003)
        shoot(s, out, elev=elev, anchor='center', drop=(3, 6, 6, .45), key=1.35)
    return fn

def pinned(out, inset=6):
    """a sheet of paper pinned to the wall with four brass tacks, its edges lifting a little"""
    def fn():
        s = reset(); im = original(out); w, h = im.size
        pic = im.crop((inset, inset, w - inset, h - inset)); pp = os.path.join(R.TEX, 'pin-' + os.path.basename(out)); pic.save(pp)
        W = w / 1000.; H = h / 1000.
        bm = bmesh.new(); N = 24; vs = {}
        for a in range(N + 1):
            for b in range(N + 1):
                u, v = a / N, b / N; x = (u - .5) * W; z = (v - .5) * H
                lift = .006 * ((abs(u - .5) * 2) ** 3 + (abs(v - .5) * 2) ** 3) * (1 - .8 * ((u < .1 or u > .9) and (v < .1 or v > .9)))
                vs[a, b] = bm.verts.new((x, -lift, z))
        uvl = bm.loops.layers.uv.new()
        for a in range(N):
            for b in range(N):
                fc = bm.faces.new((vs[a, b], vs[a + 1, b], vs[a + 1, b + 1], vs[a, b + 1]))
                for l, (uu, vv) in zip(fc.loops, ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))): l[uvl].uv = (uu / N, vv / N)
        me = bpy.data.meshes.new('paper'); bm.to_mesh(me); o = bpy.data.objects.new('paper', me); bpy.context.collection.objects.link(o)
        o.data.materials.append(imgmat('paper', pp, rough=.85))
        for p_ in o.data.polygons: p_.use_smooth = True
        br = brass()
        for sx in (-1, 1):
            for sz in (-1, 1): sph(W * .025, (sx * (W / 2 - W * .05), -.004, sz * (H / 2 - W * .05)), br, scale=(1, .45, 1))
        shoot(s, out, elev=0, anchor='center', drop=(3, 6, 6, .4))
    return fn

T = {'seascape-calm': framed('assets/house/seascape-calm.png', 28), 'seascape-empty': framed('assets/house/seascape-empty.png', 28),
     'seascape-ship': framed('assets/house/seascape-ship.png', 28), 'seascape-storm': framed('assets/house/seascape-storm.png', 28),
     'portrait-mortimer': framed('assets/house/portrait-mortimer.png', 36, oval=True, plate='MORTIMER'),
     'sil-p': framed('assets/scene/sil-p.png', 8, oval=True, depth=.004), 'sil-a': framed('assets/scene/sil-a.png', 8, oval=True, depth=.004),
     'c-cameo': framed('assets/society/c-cameo.png', 28, oval=True),
     'hall-rules': framed('assets/rooms/hall-rules.png', 14, frame_col=(.3, .17, .07)),
     'fantasymap': pinned('assets/society/fantasymap.png'), 'fantasymap-big': pinned('assets/society/fantasymap-big.png', 10)}
if __name__ == '__main__': run(T)
