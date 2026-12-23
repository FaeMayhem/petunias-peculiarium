"""A strip of old yellow wallpaper left behind a stack of boxes in the attic (22 Dec 2026, Marie: a nod to The Yellow Wallpaper; the
attic was Celandine's sickroom in the 1860s). Paper is flat by design. Drawn here, no outside art: faded mustard ground, a sprawling
looping pattern in dull olive (our own), torn and curling edges, a water stain, and the ghost of the pattern where the rest was stripped.
   python3 tools/props_yellowpaper.py   ->  assets/rooms/attic-yellowpaper.png"""
import numpy as np, cv2, math, random
W, H = 240, 640; rnd = random.Random(1871); np.random.seed(1871)
a = np.zeros((H, W, 4), np.uint8)
base = np.full((H, W, 3), (70, 168, 196), np.uint8)                                  # BGR: faded mustard
n = cv2.GaussianBlur(np.random.randint(0, 40, (H, W), np.uint8), (0, 0), 6).astype(np.int16) - 20
base = np.clip(base.astype(np.int16) + n[:, :, None], 0, 255).astype(np.uint8)
pat = base.copy()
for row in range(-1, 9):                                                             # the pattern: loose loops and stems that wander
    for col in range(-1, 3):
        cx, cy = 40 + col * 110 + (row % 2) * 55, row * 80
        pts = []
        for t in np.linspace(0, 2 * math.pi, 40):
            r = 26 + 9 * math.sin(3 * t + row)
            pts.append((cx + r * math.cos(t) * .8, cy + r * math.sin(t) * 1.1 + 10 * math.sin(2 * t)))
        cv2.polylines(pat, [np.array(pts, np.int32)], False, (40, 95, 105), 3, cv2.LINE_AA)
        cv2.line(pat, (cx, cy + 30), (cx + rnd.randint(-30, 30), cy + 78), (40, 95, 105), 2, cv2.LINE_AA)
        cv2.circle(pat, (cx, cy), 5, (35, 80, 95), -1, cv2.LINE_AA)
img = cv2.addWeighted(base, .45, pat, .55, 0)
stain = np.zeros((H, W), np.float32); cv2.ellipse(stain, (150, 250), (70, 150), 10, 0, 360, 1., -1); stain = cv2.GaussianBlur(stain, (0, 0), 18)
img = np.clip(img.astype(np.float32) * (1 - .3 * stain[:, :, None]) + np.array([20, 40, 60]) * .3 * stain[:, :, None], 0, 255).astype(np.uint8)
mask = np.zeros((H, W), np.uint8)                                                    # a torn strip: ragged edges, narrower at the top
left = [(int(18 + 10 * math.sin(y / 23) + rnd.randint(-4, 4) + max(0, 140 - y) * .25), y) for y in range(0, H, 8)]
right = [(int(W - 14 - 12 * math.sin(y / 31) - rnd.randint(0, 9) - max(0, 220 - y) * .35), y) for y in range(H - 1, -1, -8)]
cv2.fillPoly(mask, [np.array(left + right, np.int32)], 255)
mask = cv2.GaussianBlur(mask, (3, 3), 0)
edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))          # paper fibres darker at the tears
img[edge > 40] = (img[edge > 40] * .7).astype(np.uint8)
img = (img.astype(np.float32) * .42 + 18).astype(np.uint8)   # in the attic's dim light, not lit like a poster
a[:, :, :3] = img; a[:, :, 3] = (mask * .85).astype(np.uint8)
cv2.imwrite('assets/rooms/attic-yellowpaper.png', a)
print('wrote assets/rooms/attic-yellowpaper.png')
