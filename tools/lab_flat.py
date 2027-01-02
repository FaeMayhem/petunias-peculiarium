#!/usr/bin/env python3
"""The laboratory's walls and floor by the operating lamp, with the slab wound flat: one more light map, swapped in by the page when the hand-wheel is turned (Marie, 2 Jan: "Shouldn't it also pull out and
flatten out?"), so the slab's shadow goes with it. After tools/room_bakes.sh lab:  python3 tools/lab_flat.py scene && PEC_BAKE_DIR=/home/claude/scratch/lab-bake-flat python3 tools/lab_bake.py light lamp shell && python3 tools/lab_flat.py map"""
import sys, os, json, math
W, F, DEST = '/home/claude/scratch/lab-bake', '/home/claude/scratch/lab-bake-flat', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'lab-baked')
if sys.argv[1] == 'scene':
    import bpy; from mathutils import Matrix, Vector; os.makedirs(F, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=W + '/scene.blend'); piv = Vector(json.loads(bpy.context.scene['info'])['spots']['pivot']); T = Matrix.Translation((0, -.92, 0)); R = T @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-78), 4, 'X') @ Matrix.Translation(-piv)
    for o in bpy.data.objects:
        n = o.name[6:] if o.name.startswith('loose_') else ''
        if n == 'slab': o.matrix_world = R @ o.matrix_world
        elif n in ('slabstand', 'slabwheel', 'pail'): o.matrix_world = T @ o.matrix_world
        elif n == 'slabwire' or n.startswith('bone-'): o.location.z -= 50
    bpy.ops.wm.save_as_mainfile(filepath=F + '/scene.blend')
else:
    import numpy as np, cv2; from PIL import Image
    al = cv2.imread(W + '/alb-shell.png', cv2.IMREAD_UNCHANGED)[..., 3]; a = np.nan_to_num(np.load(F + '/lm-shell-lamp.npy').astype(np.float32)); px = a.shape[0]; mk = cv2.resize(al, (px, px), interpolation=cv2.INTER_AREA) > 0; lum = a.max(axis=2); top = float(np.percentile(lum[mk], 99.8)); a = a * np.minimum(1, top / np.maximum(lum, 1e-9))[..., None]       # as roombake.encode
    e = cv2.medianBlur(np.cbrt(np.clip(a / top, 0, 1)), 3); e = cv2.bilateralFilter(e, 7, .05, 2.2); e = cv2.bilateralFilter(e, 5, .035, 1.6); q = np.clip(e * 255 + np.random.default_rng(5).uniform(-.5, .5, e.shape), 0, 255).astype(np.uint8); Image.fromarray(q).save(DEST + '/lm-shell-lampflat.webp', quality=90, method=6)
    p = DEST + '/room.json'; r = json.load(open(p)); r['flatlamp'] = round(top, 5); print('top', top, 'upright', r['tops']['shell']['lamp']); open(p, 'w').write(json.dumps(r, indent=1))
