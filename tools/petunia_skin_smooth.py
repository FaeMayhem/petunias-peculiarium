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
out = f32 * (1 - soft) + smooth * soft

# ---- 4. the step along her jaw: the photo-based face island meets the painted cheek and neck in a different tone, and
# the texture's islands are cut where the seam shows. The colour is made continuous across the seams on the head itself:
# each vertex reads its broad local tone off the texture, that tone is diffused over the mesh (which crosses every UV seam),
# and the difference between the diffused tone and the texture's own broad tone is painted back as a correction. Detail
# is untouched; only the slow colour moves. Done over the cheeks, jaw, chin and the front of the neck; the lips, nostrils
# and eye sockets keep their own colour, and the correction fades out at the edge of the region.
lab = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
broad = cv2.GaussianBlur(lab, (0, 0), 10)
px = np.stack([np.clip(uv[:, 0] * (W - 1), 0, W - 1), np.clip((1 - uv[:, 1]) * (H - 1), 0, H - 1)], 1).astype(int)
vc = broad[px[:, 1], px[:, 0]]                                                                   # each vertex's broad tone
reg = (V[:, 1] < tip[1] + .005) & (V[:, 1] > tip[1] - .17) & (V[:, 2] > -.03)                 # below the eyes, down the neck, front half
keep = (lips[px[:, 1], px[:, 0]] > 0) | (lab[px[:, 1], px[:, 0], 0] < 95)                      # lips and the dark hollows anchor nothing
E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]])
E = E[reg[E[:, 0]] & reg[E[:, 1]] & ~keep[E[:, 1]]]                                            # diffuse within the region, never from the lips
d = vc.copy(); n = len(V)
for _ in range(70):                                                                               # about two centimetres of blur over the surface
    acc = np.zeros_like(d); cnt = np.zeros(n)
    np.add.at(acc, E[:, 0], d[E[:, 1]]); np.add.at(cnt, E[:, 0], 1)
    ok = cnt > 0; d[ok] = acc[ok] / cnt[ok][:, None]
corr = d - vc; corr[~reg | keep] = 0
corr[:, 0] *= 0.9                                                                                 # lightness nearly all the way, colour fully
# paint the per-vertex correction into the texture, flat per triangle but blurred, and fade it at the region's edge
cmap = np.zeros((H, W, 3), np.float32); cm = np.zeros((H, W), np.uint8)
for f in F[reg[F].all(1)]:
    tri = np.stack([uv[f, 0] * (W - 1), (1 - uv[f, 1]) * (H - 1)], 1).astype(np.int32)
    cv2.fillConvexPoly(cmap, tri, corr[f].mean(0).tolist()); cv2.fillConvexPoly(cm, tri, 255)
cmap = cv2.GaussianBlur(cmap, (0, 0), 5); fade = cv2.GaussianBlur(cv2.erode(cm, np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 8)
fade[lips > 0] = 0
lab += cmap * fade[..., None]
out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
cv2.imwrite(SKIN, out, [cv2.IMWRITE_WEBP_QUALITY, 92])
print('smoothed %d%% of the texture, levelled %d%%; wrote %s' % (round(100 * (soft[..., 0] > .5).mean()), round(100 * (fade > .5).mean()), SKIN))
