"""The 3D Petunia standing in the front parlor, as a picture with a clear background (27 Dec 2026).

Marie: "move 3D Petunia into the room. If she's missing clothes, I honestly do not care, but you could put whatever on her...
She's a mannequin, so just let it be weird." Her gown is not fitted to the new head yet, so she stands under a linen dust
sheet tied at the throat with a black ribbon, the way a dress form waits between gowns.

Her body, head and Gibson hair are built as in face_build.py and costume_tour.py; the sheet is lofted round her posed body,
slice by slice, so it clears her everywhere. The picture went to assets/experiment/petunia-parlor.webp (gone since 28 Dec) and stands in the
parlor as a card (lush.js).

27 Dec 2026, Marie: "why don't we try your suggested model where you have several renderings as you walk around her?" She is
now rendered from 36 sides, ten degrees apart, into assets/rooms/petunia-turn/00.webp to 35.webp; the parlor shows the
one that matches where the visitor stands. 00 is her front; the numbers go round toward her left hand. Her photos and the
fitting files stay in the private face kit. (Marie, same day: she doesn't mind her face MODEL being public, and a full 3D,
animated Petunia is wanted later, in one of the private rooms.)

  python3 tools/parlor_petunia.py [--quick] [--views 0,9,18]      views already on disk are kept unless named; delete them to redo
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
QUICK = '--quick' in sys.argv
VIEWS = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--views'), None)
sys.argv = [sys.argv[0], 'look']
import numpy as np
import face_build as FB
import bpy, bmesh
from mathutils import Vector
from room3d import mat, area
import char_mh as CM
import body_fit as BF
import cv2

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'rooms', 'petunia-parlor')
STANCE = None

def targets():
    # (27 Dec) her approved head only. The body-fit shapes (body_fit.py) are for her figure, but they also fatten the face by up to
    # 5 mm at the lids, which sinks her eyeballs and sets them too close: she looked cross-eyed. Under a dust sheet her figure
    # doesn't show, so they are simply left off. A dressed Petunia will need them kept off her head.
    return FB.fitted_targets()

def sheet(body):
    """a linen dust sheet lofted round her: for each slice of height, an oval a little larger than she is there"""
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.obj.evaluated_get(dg); me = ev.to_mesh()
    P = np.array([tuple(body.obj.matrix_world @ v.co) for v in me.vertices]); ev.to_mesh_clear()
    # the throat: the narrowest slice, side to side and front to back together, between the shoulders and the head
    def slab(z, t=.008): return P[np.abs(P[:, 2] - z) < t]
    zs = np.arange(1.2, P[:, 2].max() - .12, .005); wd = np.array([np.ptp(slab(z)[:, 0]) + np.ptp(slab(z)[:, 1]) if len(slab(z)) > 8 else 9 for z in zs])
    top = float(zs[int(np.argmin(wd))]) - .015
    hs = np.linspace(.012, top, 72)
    # her shoulders and trunk, down to the armpits, are what holds the sheet up; from there it simply hangs. Her arms and hands
    # are masked away underneath, so they don't push it out (they made a bulge and a wavering line in profile)
    neck = slab(top, .012); nrx = np.abs(neck[:, 0]).max(); nry = np.ptp(neck[:, 1]) / 2; ncy = (neck[:, 1].max() + neck[:, 1].min()) / 2
    zt = np.arange(top - .30, top, .01); sh = np.array([np.abs(slab(z)[:, 0]).max() for z in zt]); zsh = float(zt[int(np.argmax(sh > .97 * sh[:22].max()))]) if len(sh) else top - .1
    zsh = max(zsh, top - .17); srx = np.abs(slab(zsh)[:, 0]).max()
    tr = P[(np.abs(P[:, 0]) < .13) & (P[:, 2] > top - .34) & (P[:, 2] < top - .08)]; sry = np.ptp(tr[:, 1]) / 2; scy = (tr[:, 1].max() + tr[:, 1].min()) / 2
    R = np.zeros((len(hs), 3))
    for i, z in enumerate(hs):
        if z >= zsh: u = (z - zsh) / (top - zsh); e = math.sqrt(max(0, 1 - u ** 2.0)); R[i] = (nrx + (srx - nrx) * e, nry + (sry - nry) * (1 - u) ** .8, ncy + (scy - ncy) * (1 - u) ** .8)
        else: t = (zsh - z) / zsh; R[i] = (srx * (1 + .10 * t ** 1.2), sry * (1 + .75 * t ** 1.1), scy + .015 * t)
    for _ in range(4): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    print('sheet: throat %.3f, shoulders %.3f, half width %.3f, half depth %.3f' % (top, zsh, srx, sry))
    bm = bmesh.new(); n = 96; rows = []
    for i, z in enumerate(hs):
        rx, ry, cy = R[i]; t = 1 - (z - hs[0]) / (top - hs[0])                      # 0 at the throat, 1 at the floor
        fl = 1                                        # the hem stands out a little
        row = []
        for j in range(n):
            a = j / n * 2 * math.pi
            fold = 1 + (.125 * max(0, t - .1) ** .9) * math.sin(a * 9 + 1.6 * math.sin(a * 2 + .7)) + .028 * t * math.sin(a * 21 + 2)   # folds, deeper toward the hem
            se = (abs(math.cos(a)) ** 3 + abs(math.sin(a)) ** 3) ** (-1 / 3)      # a squarer oval, so her hands and elbows at the corners stay under it
            x = math.cos(a) * se * (rx * 1.04 + .025) * fl * fold; y = cy + math.sin(a) * se * (ry * 1.1 + .025) * fl * fold
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for j in range(n): bm.faces.new((rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j]))
    m = bpy.data.meshes.new('dust-sheet'); bm.to_mesh(m); bm.free()
    for p in m.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('dust-sheet', m); bpy.context.collection.objects.link(ob)
    ob.modifiers.new('s', 'SUBSURF').levels = 1; sd = ob.modifiers.new('t', 'SOLIDIFY'); sd.thickness = .002
    linen = mat('linen', (.78, .74, .66), rough=.9); ob.data.materials.append(linen)
    try:
        nt = linen.node_tree; bs = nt.nodes['Principled BSDF']; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25
        nt.links.new(nz.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal'])
    except Exception as e: print('linen weave skipped', e)
    # a black ribbon at the throat, tied in a bow with two tails
    rx, ry, cy = R[-1]; rib = mat('ribbon', (.02, .015, .02), rough=.35)
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.09, major_segments=48, minor_segments=8, location=(0, cy, top - .004))
    tr = bpy.context.active_object; tr.scale = (rx * 1.16 + .022, ry * 1.18 + .024, .11); tr.data.materials.append(rib)
    fy = cy - (ry * 1.18 + .03)
    front = lambda z: min(v.co.y for row in [min(range(len(hs)), key=lambda q: abs(hs[q] - z))] for v in m.vertices[row * n:(row + 1) * n] if abs(v.co.x) < .05) - .008
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8, location=(sx * .032, fy, top - .004)); b = bpy.context.active_object
        b.scale = (.03, .008, .016); b.rotation_euler = (0, sx * -.3, 0); b.data.materials.append(rib)
        # each tail is a ribbon laid on the cloth, following it down
        tm = bpy.data.meshes.new('tail'); tb = bmesh.new(); pr = None
        for q in range(9):
            z = top - .012 - q * .018; x = sx * (.010 + q * .0035); y = min(front(z), front(z + .02)); pair = [tb.verts.new((x - .008, y, z)), tb.verts.new((x + .008, y, z))]
            if pr: tb.faces.new((pr[0], pr[1], pair[1], pair[0]))
            pr = pair
        tb.to_mesh(tm); tb.free(); t_ = bpy.data.objects.new('tail', tm); bpy.context.collection.objects.link(t_); t_.modifiers.new('k', 'SOLIDIFY').thickness = .002; tm.materials.append(rib)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.009, segments=12, ring_count=8, location=(0, fy - .003, top - .004)); bpy.context.active_object.data.materials.append(rib)
    return top

def main():
    s, body = FB.blender_body(targets())
    md = body.obj.modifiers.new('arm', 'ARMATURE'); md.object = body.arm
    import costume_tour as CT
    CT.stance(body)
    FB.dress_head(s, body, hair='gibson')
    bpy.context.view_layer.update()
    top = sheet(body)
    # nothing of her under the sheet is wanted: every bit of body below the ribbon is masked away, so no fingertip comes through
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.obj.evaluated_get(dg); me = ev.to_mesh()
    zc = [(body.obj.matrix_world @ v.co).z for v in me.vertices]; ok = len(zc) == len(body.obj.data.vertices); ev.to_mesh_clear()
    if ok:
        vg = body.obj.vertex_groups.new(name='above-sheet'); vg.add([k for k, z in enumerate(zc) if z > top - .05], 1., 'REPLACE')
        mk = body.obj.modifiers.new('sheet-mask', 'MASK'); mk.vertex_group = 'above-sheet'
    else: print('mask skipped: the mesh changes its points', len(zc), len(body.obj.data.vertices))
    s.render.film_transparent = True
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.2, .16, .16, 1); w.inputs[1].default_value = .5
    # the lights stay where they are in the parlor while the camera goes round her: the hall lamp through the transom before
    # her, the gasolier high behind, the fire low behind, the window's cool light from her right
    AX = Vector((0, 0, .87))
    def lit(loc, e, size, col):
        o = area(loc, e, size, col); o.rotation_euler = (Vector((0, 0, 1.1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = True
    lit((.5, -2.6, 2.3), 95, 1.6, (1, .9, .78)); lit((.3, 2.0, 2.5), 80, 1.4, (1, .86, .66)); lit((.4, 2.6, .6), 60, 1.4, (1, .55, .26)); lit((-2.4, .8, 1.7), 60, 1.5, (.72, .8, 1)); lit((2.2, -.6, 1.7), 35, 1.4, (1, .66, .42))
    cd = bpy.data.cameras.new('c'); cd.lens = 85; c = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(c); s.camera = c
    W, Hh = (300, 540) if QUICK else (600, 1080)
    s.render.resolution_x, s.render.resolution_y = W, Hh; s.cycles.samples = 12 if QUICK else int(os.environ.get('PEC_SAMPLES', '36'))
    s.render.use_persistent_data = True                  # the hair is built once, not once for every side
    out = '/home/claude/scratch/petunia-turn-quick' if QUICK else os.path.join(os.path.dirname(OUT), 'petunia-turn'); os.makedirs(out, exist_ok=True)
    cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 24 * 5.6 / 1.88      # 1.88 m of height fills the frame, centred .87 m up (lush.js stands the card to match)
    for k in ([int(x) for x in VIEWS.split(',')] if VIEWS else range(36)):
        fp = os.path.join(out, '%02d.webp' % k)
        if not VIEWS and os.path.exists(fp): continue
        a = math.radians(k * 10); tgt = Vector((0, 0, .87)); d = Vector((math.sin(a), -math.cos(a), .1)).normalized()
        c.location = tgt + d * 5.6; c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler()
        png = '/home/claude/scratch/petunia-turn.png'; s.render.filepath = png; bpy.ops.render.render(write_still=True)
        cv2.imwrite(fp, cv2.imread(png, cv2.IMREAD_UNCHANGED), [cv2.IMWRITE_WEBP_QUALITY, 86]); print('side', k, os.path.getsize(fp) // 1024, 'KB', flush=True)

if __name__ == '__main__':
    main()
