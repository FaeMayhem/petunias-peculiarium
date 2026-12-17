"""Bake Petunia's skin to a flat map Marie can paint in Procreate (17 Dec 2026), on the MakeHuman UV layout (CC0).
Writes: <out>/petunia-skin-albedo.png (the colour, no light or shadow), <out>/petunia-skin-uv-guide.png (the UV wireframe, transparent),
<out>/petunia-skin-shading.png (soft shading baked from the shape, to paint over as a guide; not for use as colour)
  python3 tools/skin_bake.py [out_dir] [size]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room3d import *                       # noqa
import char_mh as C, mh_body as MB
from PIL import Image, ImageDraw

out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].isdigit() else '/home/claude/scratch/skin'
size = int([a for a in sys.argv[1:] if a.isdigit()][0]) if any(a.isdigit() for a in sys.argv[1:]) else 4096
os.makedirs(out, exist_ok=True)
s = reset()
body = MB.build_body({'universal-female-young-averagemuscle-averageweight': 1, 'caucasian-female-young': 1,
                      'female-young-averagemuscle-averageweight-idealproportions': .6, 'female-young-averagemuscle-averageweight-maxcup-averagefirmness': .25, 'head-oval': .3})
m = C.skin_mat(body, pallor=.03)
o = body.obj; o.modifiers.clear()
bpy.context.view_layer.objects.active = o; o.select_set(True)
def bake(kind, fname, samples=1, res=None, **kw):
    res = res or size
    img = bpy.data.images.new(fname, res, res, alpha=True); img.generated_color = (0, 0, 0, 0)
    tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; m.node_tree.nodes.active = tn; tn.select = True
    s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.bake.margin = 16
    bpy.ops.object.bake(type=kind, **kw)
    img.filepath_raw = os.path.join(out, fname); img.file_format = 'PNG'; img.save()
    m.node_tree.nodes.remove(tn); print('baked', fname, flush=True)
bake('DIFFUSE', 'petunia-skin-albedo.png', pass_filter={'COLOR'})
bake('AO', 'petunia-skin-shading.png', samples=8, res=size // 2)
Image.open(os.path.join(out, 'petunia-skin-shading.png')).resize((size, size), Image.LANCZOS).save(os.path.join(out, 'petunia-skin-shading.png'))
# the UV guide
g = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
uv = o.data.uv_layers.active.data
for p in o.data.polygons:
    pts = [(uv[li].uv[0] * size, (1 - uv[li].uv[1]) * size) for li in p.loop_indices]
    d.line(pts + [pts[0]], fill=(0, 200, 255, 200), width=max(1, size // 2048))
g.save(os.path.join(out, 'petunia-skin-uv-guide.png')); print('uv guide written')
