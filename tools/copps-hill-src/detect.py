import cv2, numpy as np, json, sys
cv2.setNumThreads(2)
out = {}
for i in range(3):
    im = cv2.imread('sheet-%03d.png' % i, cv2.IMREAD_GRAYSCALE)
    bw = (im < 128).astype(np.uint8) * 255
    cnts, hier = cv2.findContours(bw, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    marks = []
    for k, c in enumerate(cnts):
        if hier[0][k][3] < 0: continue               # holes only: the inside of an outlined stone
        x, y, w, h = cv2.boundingRect(c); a = cv2.contourArea(c)
        if a < 40 or w * h > 20000: continue
        rect = cv2.minAreaRect(c); (cx, cy), (rw, rh), ang = rect
        long, short = max(rw, rh), min(rw, rh)
        if short < 3 or long < 18 or long / short < 2.2 or long > 260: continue
        if a / (rw * rh + 1e-6) < .75: continue        # nearly a full rectangle
        if rw < rh: ang += 90
        marks.append([round(cx, 1), round(cy, 1), round(long, 1), round(short, 1), round(ang, 1)])
    out[i] = marks
    print('sheet', i, len(marks), flush=True)
json.dump(out, open('marks.json', 'w'))
