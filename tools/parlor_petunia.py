"""The 3D Petunia standing in the front parlor, as a picture with a clear background (27 Dec 2026).

Marie: "move 3D Petunia into the room. If she's missing clothes, I honestly do not care, but you could put whatever on her...
She's a mannequin, so just let it be weird." Her gown is not fitted to the new head yet, so she stands under a linen dust
sheet tied at the throat with a black ribbon, the way a dress form waits between gowns.

Her body, head and Gibson hair are built as in face_build.py and costume_tour.py; the sheet is lofted round her posed body,
slice by slice, so it clears her everywhere. The picture goes to assets/experiment/petunia-parlor.webp and stands in the
parlor as a card that turns to face the visitor (lush.js). Only the picture goes in this repo: her photos, face maps and the
fitted face stay in the private face kit, read here from the work folder.

  python3 tools/parlor_petunia.py [--quick]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
QUICK = '--quick' in sys.argv
sys.argv = [sys.argv[0], 'look']
import numpy as np
import face_build as FB
import bpy, bmesh
from mathutils import Vector
from room3d import mat, area
import char_mh as CM
import body_fit as BF
import cv2

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'experiment', 'petunia-parlor')
STANCE = None

def targets():
    t = FB.fitted_targets()
    for k, w in BF.body_targets(FB.WD).items(): t[k] = t.get(k, 0) + w
    return t

def sheet(body):
    """a linen dust sheet lofted round her: for each slice of height, an oval a little larger than she is there"""
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.obj.evaluated_get(dg); me = ev.to_mesh()
    P = np.array([tuple(body.obj.matrix_world @ v.co) for v in me.vertices]); ev.to_mesh_clear()
    # the throat: just under the chin, found as the narrowest slice between the shoulders and the head
    zs = np.arange(1.2, P[:, 2].max() - .12, .005); wd = np.array([np.ptp(P[np.abs(P[:, 2] - z) < .006][:, 0]) if (np.abs(P[:, 2] - z) < .006).sum() > 4 else 9 for z in zs])
    top = float(zs[int(np.argmin(wd))]) - .012
    hs = np.concatenate([np.linspace(0.012, top, 64)]); rings = []
    for z in hs:
        m = np.abs(P[:, 2] - z) < .02; q = P[m]
        if len(q) < 4: rings.append(rings[-1] if rings else (.2, .12, 0.)); continue
        rings.append((np.abs(q[:, 0]).max(), (q[:, 1].max() - q[:, 1].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2))
    R = np.array(rings)
    # cloth hangs: below any slice it is at least as wide as the widest slice above, easing out toward the hem
    for i in range(len(R) - 2, -1, -1): R[i, 0] = max(R[i, 0], R[i + 1, 0] * .996); R[i, 1] = max(R[i, 1], R[i + 1, 1] * .996); R[i, 2] = .7 * R[i, 2] + .3 * R[i + 1, 2] if R[i, 1] > R[i + 1, 1] else R[i + 1, 2] * .5 + R[i, 2] * .5
    for _ in range(3): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    bm = bmesh.new(); n = 96; rows = []
    for i, z in enumerate(hs):
        rx, ry, cy = R[i]; t = 1 - (z - hs[0]) / (top - hs[0])                      # 0 at the throat, 1 at the floor
        fl = 1 + .1 * max(0, t - .5) ** 1.3                                        # the hem stands out a little
        row = []
        for j in range(n):
            a = j / n * 2 * math.pi
            fold = 1 + (.01 + .085 * t ** 1.3) * math.sin(a * 9 + 1.6 * math.sin(a * 2 + .7)) + .028 * t * math.sin(a * 21 + 2)   # folds, deeper toward the hem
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
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8, location=(sx * .032, fy, top - .004)); b = bpy.context.active_object
        b.scale = (.03, .008, .016); b.rotation_euler = (0, sx * -.3, 0); b.data.materials.append(rib)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * .018, fy - .002, top - .07)); t_ = bpy.context.active_object
        t_.scale = (.016, .003, .12); t_.rotation_euler = (0, sx * .12, 0); t_.data.materials.append(rib)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.009, segments=12, ring_count=8, location=(0, fy - .003, top - .004)); bpy.context.active_object.data.materials.append(rib)
    return top

def main():
    s, body = FB.blender_body(targets())
    md = body.obj.modifiers.new('arm', 'ARMATURE'); md.object = body.arm
    import costume_tour as CT
    CT.stance(body)
    FB.dress_head(s, body, hair='gibson')
    bpy.context.view_layer.update()
    sheet(body)
    s.render.film_transparent = True
    w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.2, .16, .16, 1); w.inputs[1].default_value = .5
    # firelight from her left and low, the lamp's warmth from the front, a cool edge from the window behind
    area((1.6, -1.6, .7), 110, 1.4, (1, .62, .32), rot=(1.35, 0, .8)); area((-1.2, -2.4, 2.2), 80, 1.6, (1, .93, .84), rot=(.95, 0, -.45)); area((-1.4, 2.0, 2.0), 90, 1.4, (.75, .82, 1), rot=(-1.0, 0, -.6))
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            try: o.visible_glossy = True
            except Exception: pass
    cd = bpy.data.cameras.new('c'); cd.lens = 85; c = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(c); s.camera = c
    tgt = Vector((0, 0, .87)); d = Vector((-.12, -1, .04)).normalized(); c.location = tgt + d * 5.6; c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = (360, 900) if QUICK else (760, 1900); s.cycles.samples = 16 if QUICK else int(os.environ.get('PEC_SAMPLES', '56'))
    png = '/home/claude/scratch/petunia-parlor%s.png' % ('-quick' if QUICK else ''); s.render.filepath = png; bpy.ops.render.render(write_still=True)
    im = cv2.imread(png, cv2.IMREAD_UNCHANGED); a = im[..., 3]; ys, xs = np.where(a > 8)
    x0, x1, y0, y1 = max(0, xs.min() - 6), min(im.shape[1], xs.max() + 7), max(0, ys.min() - 6), min(im.shape[0], ys.max() + 3)
    im = im[y0:y1, x0:x1]; print('figure', im.shape[1], 'x', im.shape[0], 'px; aspect %.4f' % (im.shape[1] / im.shape[0]))
    if not QUICK:
        cv2.imwrite(OUT + '.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 90]); print('wrote', OUT + '.webp', os.path.getsize(OUT + '.webp') // 1024, 'KB')
    else: cv2.imwrite(png, im)

if __name__ == '__main__':
    main()
