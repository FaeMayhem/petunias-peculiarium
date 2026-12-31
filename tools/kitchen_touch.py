"""One nudge to the kitchen's saved scene after its bakes, with no baking (31 Dec 2026): the wainscot and its rails ended in the very plane of the window's painted jambs, and the two flickered in dots.
Their ends go 3 mm back into the wall. No face is added or taken, so the maps still fit.   python3 tools/kitchen_touch.py && python3 tools/kitchen_bake.py export"""
import bpy, os, sys
W = os.environ.get('PEC_BAKE_DIR', '/home/claude/scratch/kitchen-bake'); f = W + '/scene.blend'; st = os.stat(f); bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects['shell']; M = o.matrix_world; I = M.inverted(); n = 0; mid, half = -.2, .575
for v in o.data.vertices:
    q = M @ v.co; s = 1 if q.y > mid else -1
    if -2.62 < q.x < -2.53 and half - .0005 < abs(q.y - mid) < half + .0025: q.y += s * .003; v.co = I @ q; n += 1
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); os.utime(f, (st.st_atime, st.st_mtime)); print('moved', n)
