"""Smoothing the lower half of Petunia's face (27 Dec 2026).

Marie, looking at the first 3D Petunia on her phone: the skin below her nose, either side of her mouth and down to her chin
looked mottled, "weirdly like scar tissue". The head mesh is smooth there; the marks are in skin.webp. Two things make them:
the photo detail baked onto the face island carries the photo's own pores, fine lines and shading, which read as texture on a
surface the page lights flat; and the texture's black background bleeds into the skin at the smaller mipmaps the phone draws,
as dark specks wherever the islands are ragged (and they are ragged round the mouth).

This is a post-pass on the baked skin, so it needs no Blender and no face kit: run it after tools/petunia_glb.py.
  1. The black between islands is filled with the nearest skin colour, so nothing dark can bleed in.
  2. Within the lower face (found from the head's own vertices, mapped through its UVs) the fine detail is damped and the
     shading levelled toward the local skin colour, with a soft edge so the smoothed patch has no border of its own.

  python3 tools/petunia_skin_smooth.py            # rewrites assets/petunia3d/skin.webp in place (keeps a .orig once)
"""
import os, sys, numpy as np, cv2, trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'assets', 'petunia3d')
SKIN = os.path.join(D, 'skin.webp'); ORIG = SKIN + '.orig'
if not os.path.exists(ORIG): os.replace(SKIN, ORIG)
t = cv2.imread(ORIG); H, W = t.shape[:2]

# ---- 1. fill the background: push each island's edge colour out until the black is gone
from scipy.ndimage import distance_transform_edt
bg = cv2.dilate((t.max(2) < 70).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0                 # the black, and its dark fringe (webp blurs the island edges)
iy, ix = distance_transform_edt(bg, return_distances=False, return_indices=True)                 # nearest skin pixel to each point
filled = t[iy, ix]
soft_fill = cv2.GaussianBlur(filled, (0, 0), 2); filled[bg] = soft_fill[bg]                      # the fill itself can be soft

# ---- 2. where the lower face lands on the texture
head = trimesh.load(os.path.join(D, 'head.glb')).geometry['body.001']
V, F, uv = head.vertices, head.faces, head.visual.uv
tip = V[np.argmax(V[:, 2])]                                                                      # the nose tip, the most forward point
low = (V[:, 1] < tip[1] - .012) & (V[:, 1] > tip[1] - .105) & (V[:, 2] > .05) & (np.abs(V[:, 0]) < .07)
mask = np.zeros((H, W), np.uint8)
for f in F[low[F].all(1)]:
    cv2.fillConvexPoly(mask, np.stack([uv[f, 0] * (W - 1), (1 - uv[f, 1]) * (H - 1)], 1).astype(np.int32), 255)
# keep the lips themselves: her skin sits at hue 5-6 (OpenCV's 0-179), her lips at 178-179 wrapping to 0, and more saturated
hsv = cv2.cvtColor(filled, cv2.COLOR_BGR2HSV); h, s = hsv[..., 0], hsv[..., 1]
lips = (((h >= 172) | (h <= 2)) & (s > 92)).astype(np.uint8)
lips = cv2.dilate(cv2.morphologyEx(lips, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
m = (mask > 0) & (lips == 0)
soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6)[..., None]

# ---- 3. frequency separation inside the patch: level the shading, damp the pores
f32 = filled.astype(np.float32)
base = cv2.GaussianBlur(f32, (0, 0), 7)               # the colour and the broad form
level = cv2.GaussianBlur(f32, (0, 0), 26)             # the local skin tone, wider than any blotch
detail = f32 - base
smooth = (base * .35 + level * .65) + detail * .2     # most of the blotch gone, a fifth of the grain kept so it is still skin
out = np.clip(f32 * (1 - soft) + smooth * soft, 0, 255).astype(np.uint8)
cv2.imwrite(SKIN, out, [cv2.IMWRITE_WEBP_QUALITY, 92])
print('smoothed %d%% of the texture; wrote %s' % (round(100 * (soft[..., 0] > .5).mean()), SKIN))
