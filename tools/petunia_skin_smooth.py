"""Smoothing and levelling Petunia's lower face (27 Dec 2026).

Marie, looking at the first 3D Petunia on her phone: the skin below her nose, either side of her mouth and down to her chin
looked mottled, "weirdly like scar tissue". The head mesh is smooth there; the marks are in skin.webp. Three things made
them: the photo detail baked onto the face island carries the photo's own pores, fine lines and shading, which read as
texture on a surface the page lights flat; the texture's black background bled into the skin at the smaller mipmaps a
phone draws, as dark specks wherever the islands are ragged (and they are ragged round the mouth); and the photo-based
face island meets the painted cheek and neck in a different tone, a step along the jaw.

This is a post-pass on the baked skin, so it needs no Blender and no face kit: run it after tools/petunia_glb.py.
Everything that levels colour is worked out on the head itself, vertex by vertex, because the texture round her mouth
is cut into dozens of small islands and anything done in the flat picture lets one island borrow its neighbour's colour.
  1. The black between islands is filled with the nearest skin colour, so nothing dark can bleed in.
  2. Each vertex reads its broad tone off the texture; that tone is diffused over the mesh (which crosses every UV seam)
     across the cheeks, jaw, chin and the front of the neck; the difference is painted back, interpolated across each
     triangle and pushed out past every island edge. The lips and the dark hollows take the shift of the skin around them.
  3. Within the lower face the fine grain is damped to a fifth, with a soft edge.

  python3 tools/petunia_skin_smooth.py            # rewrites assets/petunia3d/skin.webp in place (keeps a .orig once)
"""
import os, numpy as np, cv2, trimesh
from scipy.ndimage import distance_transform_edt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'assets', 'petunia3d')
SKIN = os.path.join(D, 'skin.webp'); ORIG = SKIN + '.orig'
if not os.path.exists(ORIG): os.replace(SKIN, ORIG)
t = cv2.imread(ORIG); H, W = t.shape[:2]

# ---- 1. fill the background: each black pixel takes the nearest skin pixel's colour
bg = cv2.dilate((t.max(2) < 70).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0                 # the black, and its dark fringe (webp blurs the island edges)
iy, ix = distance_transform_edt(bg, return_distances=False, return_indices=True)
filled = t[iy, ix]; soft_fill = cv2.GaussianBlur(filled, (0, 0), 2); filled[bg] = soft_fill[bg]
lab = cv2.cvtColor(filled, cv2.COLOR_BGR2LAB).astype(np.float32)

# ---- the head, and where things land on the texture
head = trimesh.load(os.path.join(D, 'head.glb')).geometry['body.001']
V, F, uv = head.vertices, head.faces, head.visual.uv; n = len(V)
P = np.stack([uv[:, 0] * (W - 1), (1 - uv[:, 1]) * (H - 1)], 1)
px = np.clip(P, 0, [W - 1, H - 1]).astype(int)
tip = V[np.argmax(V[:, 2])]                                                                      # the nose tip, the most forward point
reg = (V[:, 1] < tip[1] + .005) & (V[:, 1] > tip[1] - .17) & (V[:, 2] > -.03)                 # below the eyes, down the neck, front half
low = (V[:, 1] < tip[1] - .012) & (V[:, 1] > tip[1] - .105) & (V[:, 2] > .05) & (np.abs(V[:, 0]) < .07)   # under the nose to the chin
# the lips: her skin sits at hue 5-6 (OpenCV's 0-179), her lips at 178-179 wrapping to 0, and more saturated
hsv = cv2.cvtColor(filled, cv2.COLOR_BGR2HSV); h, s = hsv[..., 0], hsv[..., 1]
lips = (((h >= 172) | (h <= 2)) & (s > 92)).astype(np.uint8)
lips = cv2.dilate(cv2.morphologyEx(lips, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
nose = (V[:, 2] > tip[2] - .028) & (np.abs(V[:, 0]) < .028) & (V[:, 1] > tip[1] - .03)         # the nose keeps its own baked shade
keep = (lips[px[:, 1], px[:, 0]] > 0) | (lab[px[:, 1], px[:, 0], 0] < 95) | nose                # lips, the dark hollows and the nose anchor nothing
E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]])

def diffuse(x, edges, rounds):
    """each vertex becomes the mean of its neighbours along the given edges, rounds times; untouched where it has none"""
    x = x.copy()
    for _ in range(rounds):
        acc = np.zeros_like(x); cnt = np.zeros(n); np.add.at(acc, edges[:, 0], x[edges[:, 1]]); np.add.at(cnt, edges[:, 0], 1)
        ok = cnt > 0; x[ok] = acc[ok] / (cnt[ok][:, None] if x.ndim == 2 else cnt[ok])
    return x

def paint(vals, faces):
    """a per-vertex value interpolated across each triangle in the texture, then pushed out past every island edge"""
    out = np.zeros((H, W) + vals.shape[1:], np.float32); cm = np.zeros((H, W), bool)
    for f in faces:
        p = P[f]; x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); q = np.stack([xs, ys], -1) + 0.5
        (ax, ay), (bx, by), (cx, cy) = p; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(det) < 1e-9: continue
        l1 = ((bx - q[..., 0]) * (cy - q[..., 1]) - (cx - q[..., 0]) * (by - q[..., 1])) / det
        l2 = ((cx - q[..., 0]) * (ay - q[..., 1]) - (ax - q[..., 0]) * (cy - q[..., 1])) / det
        l3 = 1 - l1 - l2; inside = (l1 >= -.02) & (l2 >= -.02) & (l3 >= -.02)
        val = l1[..., None] * vals[f[0]] + l2[..., None] * vals[f[1]] + l3[..., None] * vals[f[2]]
        sub = out[y0:y1 + 1, x0:x1 + 1]; sub[inside] = val[inside]; cm[y0:y1 + 1, x0:x1 + 1][inside] = True
    cy_, cx_ = distance_transform_edt(~cm, return_distances=False, return_indices=True)
    return out[cy_, cx_]

# ---- 2. level the tone across the seams, on the head
broad = cv2.GaussianBlur(lab, (0, 0), 10)
vc = broad[px[:, 1], px[:, 0]]                                                                   # each vertex's broad tone
Ed = E[reg[E[:, 0]] & reg[E[:, 1]] & ~keep[E[:, 1]]]                                           # diffuse within the region, never from the lips or hollows
d = diffuse(vc, Ed, 70)                                                                          # about two centimetres of blur over the surface
corr = d - vc; corr[~reg] = 0; corr[:, 0] = np.clip(corr[:, 0] * 0.9, -15, 15)                  # lightness nearly all the way, colour fully; never a jump
Ek = E[keep[E[:, 0]] & ~keep[E[:, 1]] & reg[E[:, 1]]]; corr[keep] = diffuse(corr, Ek, 1)[keep]  # lips and hollows: the shift of the skin beside them
Ek = E[keep[E[:, 0]] & reg[E[:, 1]]]; corr[keep] = diffuse(corr, Ek, 3)[keep]                   # and inward from there
w = diffuse(reg.astype(np.float32), E, 12); corr *= np.clip(w * 1.1 - .05, 0, 1)[:, None]      # fading out at the region's edge, on the head
cmap = cv2.GaussianBlur(paint(corr, F), (0, 0), 1.5)
lab += cmap

# ---- 3. damp the grain under the nose, with a soft edge found on the head too
wl = np.clip(diffuse(low.astype(np.float32), E, 8) * 1.2 - .1, 0, 1)
soft = cv2.GaussianBlur(paint(wl[:, None], F), (0, 0), 3)
soft[lips > 0] = 0; soft = soft[..., None]
base = cv2.GaussianBlur(lab, (0, 0), 7)                                                          # the colour and the broad form
damped = base + (lab - base) * .2                                                                # a fifth of the grain kept, so it is still skin
lab = lab * (1 - soft) + damped * soft

out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
cv2.imwrite(SKIN, out, [cv2.IMWRITE_WEBP_QUALITY, 92])
print('levelled %d%% of the texture, damped %d%%; wrote %s' % (round(100 * (np.abs(cmap).sum(2) > 1).mean()), round(100 * (soft[..., 0] > .5).mean()), SKIN))
