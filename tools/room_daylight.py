"""Daylight for a rendered room (27 Dec 2026).

Marie: "apply that same logic to every window in the house. Don't forget to also take into account where the sun rises in
relation to the windows. I am really interested in making this a semi-realistic virtual space."

The rooms are pictures rendered once, by lamplight. This adds what their windows let in, so the page can follow Boston's real
sky hour by hour (assets/rooms.js, daylightFor):

  1. the sky's light: each face of the room rendered once more, lit only by its window, white. The page lays that picture over
     the wall, tinted and dimmed by the real sun's height and the real cloud.
  2. the sun itself: no picture at all. For each face, a small map of where every pixel is in the room and which way it faces
     (found by casting rays, not rendering). From the maps and the real sun's direction the page works out, each minute, which
     pixels the sun reaches through the window's panes, so the patch of sun slides over floor, wall and furniture as the day goes
     and is never there at an hour when the sun is on the other side of the house.

    python3 tools/room_daylight.py library            both parts (the sky pictures take about a minute a face)
    python3 tools/room_daylight.py library --maps     the maps and the window's place only

Writes assets/rooms/day/<room>-sky-<face>.webp (and -sky1- for a second window), <room>-pos-<face>.png, <room>-nrm-<face>.png,
<room>-vox.png (what stands in the room, for shadows) and <room>.json.
A room's windows must be made with room3d.window(..., name='window'), a second one with a name that begins 'window' (e.g. 'window_e').
"""
import sys, os, json, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import room3d
from room3d import *                       # noqa
from PIL import Image

DAY = os.path.join(ROOT, 'assets', 'rooms', 'day'); N = 206; SKY_PX = 412


def main(room, maps_only):
    os.makedirs(DAY, exist_ok=True)
    mod = importlib.import_module('room3d_' + room); s = mod.build(); eye = mod.EYE
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    # every window: room3d.window(..., name='window'), and 'window_e' and so on for a second one
    panes = [o for k in sorted(room3d.HOT) if k.startswith('window') for o in room3d.HOT[k] if o.data.materials and o.data.materials[0].name.startswith('holdout')]
    if not panes: raise SystemExit('no window named "window" in ' + room)
    pnames = set(o.name for o in panes); wins = []; geo = []
    for pane in panes:
        bb = [pane.matrix_world @ Vector(c) for c in pane.bound_box]
        lo = Vector([min(c[i] for c in bb) for i in range(3)]); hi = Vector([max(c[i] for c in bb) for i in range(3)])
        axis = 0 if hi.x - lo.x < hi.y - lo.y else 1                                    # the wall the window is in: the pane's thin side
        mid = (lo[axis] + hi[axis]) / 2; inward = -1 if mid > 0 else 1; other = 1 - axis # which way is into the room
        wins.append({'axis': 'xy'[axis], 'at': round(mid, 3), 'in': inward, 'u': [round(lo[other], 3), round(hi[other], 3)], 'z': [round(lo.z, 3), round(hi.z, 3)]})
        geo.append((lo, hi, axis, other, mid, inward))
    blo = (-mod.W / 2 - .4, -mod.D / 2 - .4, -.2); bhi = (mod.W / 2 + .4, mod.D / 2 + .4, mod.Hh + .2)
    info = {'room': room, 'n': N, 'wins': wins, 'lo': blo, 'hi': bhi, 'faces': list(room3d.FACES)}
    # ---------------------------------------------------------------- what stands in the room, as a block of small cubes (5 cm): the page
    # walks a line from each sunlit spot toward the window through it, so furniture throws its shadow into the patch of sun
    VOX = .05; dims = [int(math.ceil((bhi[k] - blo[k]) / VOX)) for k in range(3)]; occ = np.zeros(dims, np.uint8); lo3 = np.array(blo)
    def mark(P):
        I = np.floor((P - lo3) / VOX).astype(int); ok = np.all((I >= 0) & (I < np.array(dims)), axis=1); I = I[ok]; occ[I[:, 0], I[:, 1], I[:, 2]] = 255
    for ob in dg.objects:
        if ob.type != 'MESH' or ob.hide_render or ob.name in pnames: continue
        me = ob.to_mesh()
        if not me or not me.polygons: ob.to_mesh_clear(); continue
        me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); M = np.array(ob.matrix_world)
        V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; T = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', T); T = V[T.reshape(-1, 3)]
        ob.to_mesh_clear()
        edge = np.max(np.linalg.norm(T - np.roll(T, 1, axis=1), axis=2), axis=1)
        for nsub in (1, 2, 4, 8, 16, 32, 64, 128):                                        # big triangles are sampled on a finer grid, so no gaps
            sel = T[(edge > VOX * .5 * (nsub / 2 if nsub > 1 else 0)) & (edge <= VOX * .5 * nsub)] if nsub < 128 else T[edge > VOX * .5 * 32]
            if not len(sel): continue
            k = nsub + 1; ii, jj = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m = ii + jj <= k; a_ = (ii[m] / k)[None, :, None]; b_ = (jj[m] / k)[None, :, None]
            for c0 in range(0, len(sel), 20000):
                t3 = sel[c0:c0 + 20000]; mark((t3[:, None, 0] * (1 - a_ - b_) + t3[:, None, 1] * a_ + t3[:, None, 2] * b_).reshape(-1, 3))
    Image.fromarray(occ.transpose(2, 1, 0).reshape(dims[2] * dims[1], dims[0])).save(os.path.join(DAY, room + '-vox.png'), optimize=True)   # rows: z, then y; columns: x
    info['vox'] = {'n': dims, 'size': VOX}; print('cubes', dims, '%.1f%% filled' % (100 * (occ > 0).mean()), flush=True)
    # ---------------------------------------------------------------- the maps: where each pixel is, and which way it faces
    for face in room3d.FACES:
        cam = face_cam(eye, face); R = cam.matrix_world.to_3x3(); pos = np.zeros((N, N * 2, 4), np.uint8); nrm = np.zeros((N, N, 4), np.uint8)
        for j in range(N):
            for i in range(N):
                d = (R @ Vector(((i + .5) / N * 2 - 1, 1 - (j + .5) / N * 2, -1))).normalized(); o = Vector(eye)
                for _ in range(6):
                    hit, loc, nor, idx, ob, mw = s.ray_cast(dg, o, d)
                    if not hit: break
                    if ob.hide_render: o = loc + d * 1e-3; continue                       # an unseen anchor box: go on through it
                    break
                if not hit or ob.name in pnames: continue                                 # a pane itself: the sky is drawn there
                q16 = [max(0, min(65535, round((loc[k] - blo[k]) / (bhi[k] - blo[k]) * 65535))) for k in range(3)]   # 16 bits: the left half holds the high bytes, the right half the low
                pos[j, i] = [v >> 8 for v in q16] + [255]; pos[j, i + N] = [v & 255 for v in q16] + [255]
                nrm[j, i] = [round((nor[k] * .5 + .5) * 255) for k in range(3)] + [255]
        Image.fromarray(pos).save(os.path.join(DAY, '%s-pos-%s.png' % (room, face)), optimize=True)
        Image.fromarray(nrm).save(os.path.join(DAY, '%s-nrm-%s.png' % (room, face)), optimize=True)
        print('map', room, face, flush=True)
    json.dump(info, open(os.path.join(DAY, room + '.json'), 'w'))
    if maps_only: return
    # ---------------------------------------------------------------- the sky's light: every lamp out, a sheet of white light at the panes
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = True
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                for l in list(n.inputs['Emission Strength'].links): m.node_tree.links.remove(l)
                n.inputs['Emission Strength'].default_value = 0.
            elif n.type == 'EMISSION':
                for l in list(n.inputs['Strength'].links): m.node_tree.links.remove(l)
                n.inputs['Strength'].default_value = 0.
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0.
    s.cycles.samples = int(os.environ.get('PEC_SAMPLES', 48)); s.cycles.use_denoising = True; s.render.resolution_x = s.render.resolution_y = SKY_PX
    s.render.film_transparent = False; lamps = []
    for (lo, hi, axis, other, mid, inward) in geo:                                          # a sheet of white light just inside each frame
        wu, wz = hi[other] - lo[other], hi.z - lo.z
        ld = bpy.data.lights.new('L_sky', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = wz; ld.size_y = wu; ld.energy = 150 * wu * wz; ld.color = (1, 1, 1)
        lt = bpy.data.objects.new('L_sky', ld); bpy.context.collection.objects.link(lt)
        p = [0, 0, (lo.z + hi.z) / 2]; p[axis] = mid + inward * .16; p[other] = (lo[other] + hi[other]) / 2; lt.location = p
        nrm_in = Vector((inward, 0, 0)) if axis == 0 else Vector((0, inward, 0))
        lt.rotation_euler = nrm_in.to_track_quat('-Z', 'Y').to_euler(); lt.visible_camera = False; lamps.append(lt)
    for k, lt in enumerate(lamps):                                                          # each window's light by itself: the page weighs them apart
        for q_, o in enumerate(lamps): o.hide_render = q_ != k
        for face in room3d.FACES:
            s.camera = face_cam(eye, face); tmp = '/tmp/day-%s-%s.png' % (room, face); s.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            im = Image.open(tmp).convert('RGBA'); bg = Image.new('RGBA', im.size, (0, 0, 0, 255)); bg.alpha_composite(im)
            bg.convert('RGB').save(os.path.join(DAY, '%s-sky%s-%s.webp' % (room, k or '', face)), quality=82, method=6)
            print('sky', room, k, face, flush=True)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args: print(__doc__)
    else: main(args[0], '--maps' in sys.argv)
