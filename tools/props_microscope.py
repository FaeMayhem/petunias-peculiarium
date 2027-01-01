"""The brass microscope on the study desk (1 Jan 2027, Marie: "yes to microscope"): the same Zeiss stand as the one in the office under
   Archway Street (props_vault.microscope), on its own, with a slide on the stage. assets/scope.js lets a visitor look through it.
   python3 tools/props_microscope.py [--quick]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_study import *
import props_vault as V

def scope():
    s = reset()
    brass = mat('brass', (.80, .52, .16), rough=.24, metal=1.); black = mat('japan', (.018, .016, .016), rough=.22)
    V.microscope((0, 0, 0), math.radians(-28), brass, black)
    floor_shadow(); shoot(s, SC + 'microscope.png', elev=9, target=((300, 480), (40, 14, 262, 462)), samples=40 if '--quick' in sys.argv else 200)
    pth = os.path.join(ROOT, SC + 'microscope.png'); im = cv2.imread(pth, cv2.IMREAD_UNCHANGED)   # let the shadow fade out before the edge
    im[..., 3] = (im[..., 3] * np.clip((298 - np.arange(300)) / 40., 0, 1)[None] * np.clip(np.arange(300) / 24., 0, 1)[None]).astype(np.uint8); cv2.imwrite(pth, im)
if __name__ == '__main__': scope()
