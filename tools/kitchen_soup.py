"""The mock turtle soup's surface, put back in the kitchen's saved scene and baked by itself (31 Dec 2026). It was made facing down, so seen_only() took it for something nobody sees and dropped it.
The pattern for adding one small face to a finished loose thing: it gets an empty square of the map, and only that square is taken from the new bakes (the maps in the work folder are top row first, the coordinates bottom row first).   python3 tools/kitchen_soup.py"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.update(PEC_ALB_PX='6144', PEC_LM_PX='1280')
import numpy as np, bpy, bmesh, cv2, kitchen_bake as K, roombake as RB
W = RB.R.WORK; f = W + '/scene.blend'; key = 'loose_spread-evening2'; alb = cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED); N = alb.shape[0]; S = 120
bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects[key]; me = o.data
occ = np.zeros((N // 4, N // 4), np.uint8); from PIL import Image, ImageDraw
im = Image.new('L', (N // 4, N // 4)); d = ImageDraw.Draw(im)
for q in RB._loose_objs():
    u = q.data.uv_layers['atlas'].data
    for p in q.data.polygons: d.polygon([(u[l].uv.x * N / 4, u[l].uv.y * N / 4) for l in p.loop_indices], fill=255, outline=255)
occ = np.array(im) > 0; I = np.pad(np.cumsum(np.cumsum(occ, 0), 1), ((1, 0), (1, 0))); s = S // 4 + 8; free = I[s:, s:] - I[:-s, s:] - I[s:, :-s] + I[:-s, :-s]; y, x = np.argwhere(free == 0)[0]; y = (y + 4) * 4; x = (x + 4) * 4; print('an empty square at', x, y, 'of', N)
mi = next(i for i, m in enumerate(me.materials) if m.name == 'mockturtle'); bm = bmesh.new(); bm.from_mesh(me); at = bm.loops.layers.uv['atlas']; C = (K.TX + .04, K.TY - .4, K.T0 + .0225 * 1.15); r = .0735 * 1.15; n = 32
v = [bm.verts.new((C[0] + r * math.cos(2 * math.pi * k / n), C[1] + r * math.sin(2 * math.pi * k / n), C[2])) for k in range(n)]; g = bm.faces.new(v); g.material_index = mi; g.normal_update(); assert g.normal.z > .9
for k, l in enumerate(g.loops): l[at].uv = ((x + S / 2 + S * .46 * math.cos(2 * math.pi * k / n)) / N, (y + S / 2 + S * .46 * math.sin(2 * math.pi * k / n)) / N)
bmesh.ops.triangulate(bm, faces=[g]); bm.to_mesh(me); bm.free(); RB.show_loose(); bpy.ops.wm.save_as_mainfile(filepath=f)
real = RB._loose_objs; calls = [0]
def first():
    calls[0] += 1; return [q for q in real() if q.name == key] if calls[0] == 1 else real()
RB._loose_objs = first
def take(old, new, px): k = px / N; a, b, c, e = [int(round(v * k)) for v in (N - y - S, N - y, x, x + S)]; old[a:b, c:e] = new[a:b, c:e]; return old
g_ = RB.R.GROUPS; RB.R.GROUPS = {}; RB.albedo(); RB.R.GROUPS = g_; cv2.imwrite(W + '/alb-loose.png', take(alb, cv2.imread(W + '/alb-loose.png', cv2.IMREAD_UNCHANGED), N))
for src in RB.R.SOURCES:
    p = W + '/lm-loose-%s.npy' % src; old = np.load(p); calls[0] = 0; RB.bake_light(src, 'loose'); new = np.load(p); px = old.shape[0]; np.save(p, take(old, new, px)); print(src, 'the soup', new[int((N - y - S / 2) * px / N), int((x + S / 2) * px / N)])
RB._loose_objs = real; RB.export()
