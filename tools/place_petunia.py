"""The 3D Petunia (MakeHuman body, her face, the burgundy tour gown) placed in a room of Pickman House (21 Dec 2026).

Marie, 21 Dec: put the new Petunia in the library, in place of the old cartoon figure. The dressed figure is built by
costume_tour.py (--save=...) into the PRIVATE work folder, because it carries her fitted face; this script only reads it from
there. What it writes to the site is a rendered picture of her standing in the room, cut out to sit on the room's wall image,
the same way the old figure did (assets/rooms/chars/<who>-<room>.png and chars.json).

Run:  python3 tools/place_petunia.py /path/to/petunia-tour-gown.blend library [--quick] [--anim=N]
  --anim=N  also renders an idle loop of N frames (breathing, a slow turn of the head) as an animated WebP
"""
import sys, os, json, math, importlib
import bpy
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import char_blender as CB
import rig_figure as RF

# where she stands in each room (the old figure's spot), which way she turns, and which wall picture she belongs to
SPOTS = {'library': ((2.3, .45, 0), -1.05, 'right')}
SKIP = ('petticoat', 'floorcol', 'floor')          # the hidden stand-in, the pad and the collision floor stay behind

def append_figure(path):
    """bring every visible piece of the dressed figure into this scene; return them and a root that moves them all"""
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new('petunia_root', None); bpy.context.scene.collection.objects.link(root)
    parts = []
    for o in dst.objects:
        if o is None: continue
        if o.type in ('CAMERA', 'LIGHT') or o.name.startswith(SKIP): continue
        if o.type != 'ARMATURE' and o.hide_render: continue
        bpy.context.scene.collection.objects.link(o)
        for m in list(o.modifiers):                  # cloth and collision are finished with: what stays is the settled shape
            if m.type in ('CLOTH', 'COLLISION'): o.modifiers.remove(m)
        parts.append(o)
    arm = next((o for o in parts if o.type == 'ARMATURE'), None)
    for o in parts:
        # her eyes are separate pieces, not skinned: they ride on the head bone, or they stay put when she turns her head
        if arm and o.parent is None and o.name.startswith(('eye', 'caruncle')):
            mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'
            bpy.context.view_layer.update(); o.matrix_world = mw
        if o.parent is None: o.parent = root
    return root, parts

def set_blink(body, v):
    ks = body.data.shape_keys
    if ks:
        for k in ('blink_L', 'blink_R'):
            if k in ks.key_blocks: ks.key_blocks[k].value = v

def idle_pose(arm, t, body=None):
    """a resting idle at phase t (0..1): she breathes (two slow breaths), her head turns a little toward the room and back,
    and she blinks once, a little after the turn"""
    pb = arm.pose.bones
    def rot(name, x=0., y=0., z=0.):
        if name in pb: b = pb[name]; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
    w = math.sin(2 * math.pi * t); br = math.sin(4 * math.pi * t)
    rot('head', x=.75 * br, y=0, z=6 * w)
    rot('neck01', z=3 * w)
    rot('spine03', x=-.9 * br); rot('spine02', x=-.5 * br)            # the chest rises and falls
    rot('clavicle.L', z=.6 * br); rot('clavicle.R', z=-.6 * br)
    if body is not None:
        d = abs(t - .62) * 48                                          # one blink, about a tenth of a second shut
        set_blink(body, max(0., 1 - d) if d < 1 else 0.)

def main():
    path, room = sys.argv[1], sys.argv[2]; quick = '--quick' in sys.argv
    anim = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--anim=')), '0'))
    RM = importlib.import_module('room3d_' + room); RM.build()
    root, parts = append_figure(path)
    arm, body = RF.rig(parts)
    if '--pose-test' in sys.argv:                       # check that the gown follows her: an arm raised, eyes shut
        pb = arm.pose.bones; pb['upperarm01.L'].rotation_mode = 'XYZ'; pb['upperarm01.L'].rotation_euler = (math.radians(-40), 0, 0)
        pb['lowerarm01.L'].rotation_mode = 'XYZ'; pb['lowerarm01.L'].rotation_euler = (0, 0, math.radians(30))
        set_blink(body, 1.)
    loc, turn, face = SPOTS[room]
    root.location = loc; root.rotation_euler = (0, 0, turn)
    bpy.context.view_layer.update()

    class F: pass
    F.parts = parts; F.root = root
    F.place = lambda l, t: None
    out_dir = CB.CH if not quick else '/home/claude/scratch/q'; os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'petunia-%s.png' % room)
    bx = CB.render_in(RM, F, loc, turn, face, out, quick)
    if not quick:
        jp = os.path.join(CB.CH, 'chars.json'); J = json.load(open(jp)) if os.path.exists(jp) else {}
        J.setdefault(room, {})['petunia'] = dict({'face': face, 'box': bx}, **({'anim': True} if anim else {})); json.dump(J, open(jp, 'w'), indent=1)   # keep the idle-loop flag when the loop is made
    print('figure petunia', room, face, bx)
    if anim:
        s = bpy.context.scene; frames = []
        if os.environ.get('PEC_LOOP_SAMPLES'): s.cycles.samples = int(os.environ['PEC_LOOP_SAMPLES']); s.cycles.use_denoising = True
        test = '--anim-test' in sys.argv
        for i in (range(anim) if not test else (0, anim // 4)):
            idle_pose(arm, i / anim, body); bpy.context.view_layer.update()
            fp = os.path.join(out_dir, '_idle_%03d.png' % i); s.render.filepath = fp; bpy.ops.render.render(write_still=True)
            import numpy as np, cv2 as _cv
            im = _cv.imread(fp, _cv.IMREAD_UNCHANGED).astype(np.float32); a = im[..., 3] / 255
            a = np.where(a < .995, np.clip((a - .22) / .78, 0, 1), a); im[..., 3] = a * 255; _cv.imwrite(fp, im.astype(np.uint8))
            frames.append(fp)
        if test: print('test frames', frames); return
        from PIL import Image
        ims = [Image.open(f).convert('RGBA') for f in frames]
        ims[0].save(os.path.join(out_dir, 'petunia-%s-idle.webp' % room), save_all=True, append_images=ims[1:],
                    duration=int(4000 / anim), loop=0, lossless=False, quality=88, method=4)
        for f in frames: os.remove(f)
        print('idle loop', anim, 'frames')

if __name__ == '__main__':
    main()
