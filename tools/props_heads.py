"""The calf's head and the pig's face, as a butcher and a cook would have them (31 Dec 2026). Marie, of the first two: they "look like water balloons ... Can we not make them look so cute since they're animal heads for food? ... make them look proper".
What made them toys: round blown-up shapes, smiling lines for mouths, shut sleepy eyes, one even colour. So: the skull is drawn section by section (bone at the brow, cheek and nose; hollows between), the eyes are sunk and half open and
have gone dull, the jaw hangs with the teeth showing, the skin is creased, blotched and veined, and the neck is a cut through meat and bone.
calfhead() and pigface() look along +x and stand on z = 0. Parts are named turned-calfhead* and turned-pigface*, which tools/kitchen_victorian.py keeps whole."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy import ndimage
import sdf3d as SD, props_spreads as SP, props_medium as PM
C, mix = SP.C, SP.mix
def V(): import props_victorian as VI; return VI
def nz(P, f, s=0): return V().nz(P, f, s)
def fold(P, w, s=0): return V().F().fold(P, w, s)
mir = lambda P: np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1)
def near(P, c, r, soft=1.): return np.clip((1 - np.linalg.norm((P - np.asarray(c)) / np.asarray(r), axis=-1)) / soft, 0, 1)

def warp(P, x0, k):
    """everything in front of x0 drawn k times as long: a calf's face is short"""
    Q = P.copy(); x = Q[..., 0]; Q[..., 0] = np.where(x > x0, x0 + (x - x0) / k, x); return Q
def back(p, x0, k): return (x0 + (p[0] - x0) * k if p[0] > x0 else p[0], p[1], p[2])
CW, PW = (.02, .84), (-.01, .84)

class Loft:
    """a head drawn as sections along x: each row is x, top height, half width near the top, widest half width and its height, half width at the jaw and its height, bottom height"""
    def __init__(self, rows):
        T = np.array(rows, float); self.x0, self.x1 = T[0, 0], T[-1, 0]; xs = np.linspace(self.x0, self.x1, 240); q = [PchipInterpolator(T[:, 0], T[:, k])(xs) for k in range(1, 8)]; self.cz = (q[0] + q[6]) / 2; th = np.linspace(0, math.pi, 181); self.R = np.zeros((240, 181))
        for i in range(240):
            zt, wt, wm, zm, wj, zj, zb = [v[i] for v in q]; cz = self.cz[i]; pts = [(0, zt), (wt, zt - .16 * (zt - zb)), (wm, zm), (wj, zj), (0, zb)]; a = [math.atan2(y, z - cz) for y, z in pts]; r = [math.hypot(y, z - cz) for y, z in pts]; a[-1] = math.pi
            self.R[i] = np.maximum(CubicSpline(a, r, bc_type='clamped')(th), .002)
        self.xs = xs
    def __call__(self, P):
        Q = mir(P); i = np.clip((Q[..., 0] - self.x0) / (self.x1 - self.x0) * 239, 0, 239); cz = np.interp(Q[..., 0], self.xs, self.cz); dz = Q[..., 2] - cz; a = np.arctan2(Q[..., 1], dz) / math.pi * 180
        R = ndimage.map_coordinates(self.R, [i.ravel(), a.ravel()], order=1, mode='nearest').reshape(a.shape); return np.maximum((np.hypot(Q[..., 1], dz) - R) * .85, np.maximum(self.x0 - Q[..., 0], Q[..., 0] - self.x1))

def one(objs, name):
    """several small parts as one"""
    import bpy; bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.make_single_user(object=True, obdata=True); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    return o
def frame(u, v): u = np.array(u, float); u /= np.linalg.norm(u); v = np.array(v, float); v -= u * (u @ v); v /= np.linalg.norm(v); return u, v, np.cross(u, v)
def eye(c, r, out, along):
    """(the lids' skin, the slit between them, how far across and up the slit): an eye sunk in its socket, its lids slack and a little apart"""
    o, al, up = frame(out, along); c = np.array(c)
    def parts(Q, half, gape, drop=0.):
        e = Q - c; a = e @ al; b = e @ up * (1 if up[2] > 0 else -1); k = e @ o; s = np.linalg.norm(e, axis=-1); h = gape * (1 - (a / half) ** 2); return s, a, b - drop, h, k
    return parts

def face_of_cut(loft, x, k, name, stuff, tint, rough, seed):
    """the neck where the cleaver went through: a fine disc of its own, so that the grain of the meat is drawn on it"""
    import props_glass as GL
    n, m = (30, 84) if x < -.1 else (14, 48); c = loft.cz[2]; A = np.linspace(0, 2 * math.pi, m, endpoint=False); ad = np.degrees(np.abs((A + math.pi) % (2 * math.pi) - math.pi)); rr = np.interp(ad, np.arange(181), loft.R[2]) * k; W = []
    for i in range(1, n + 1): t = i / n; W += [(x, rr[j] * t * math.sin(A[j]), c + rr[j] * t * math.cos(A[j])) for j in range(m)]
    W.append((x, 0, c)); W = np.array(W); W[:, 0] += rough * nz(W, 70, seed) - rough * .9 * np.exp(-(fold(W * [0, 1, 1], .02, seed) / .15) ** 2); F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)] + [((n - 1) * 0 + len(W) - 1, j, (j + 1) % m) for j in range(m)]
    W[:, 2] = np.maximum(W[:, 2], .0008); o = GL._mesh([tuple(v) for v in W], F, stuff, (0, 0, 0), True, name)
    if o.data.polygons[m * 6].normal.x > 0: o.data.flip_normals()
    SP.paint(o, tint); return o

# ------------------------------------------------------------------ the calf
CALF = Loft([(-.142, .15, .038, .062, .1, .05, .04, .016), (-.105, .172, .048, .068, .112, .058, .04, .012), (-.06, .176, .055, .069, .124, .06, .038, .012), (-.015, .166, .054, .067, .124, .054, .05, .028), (.03, .145, .041, .055, .102, .047, .058, .038), (.075, .126, .031, .046, .088, .042, .06, .046), (.115, .116, .03, .044, .083, .041, .06, .047), (.15, .111, .034, .049, .08, .044, .057, .046), (.172, .101, .034, .048, .076, .041, .056, .048), (.186, .084, .02, .03, .071, .025, .06, .055)])
CJAW = Loft([(-.095, .075, .035, .046, .05, .042, .03, .012), (-.05, .066, .034, .045, .042, .038, .022, .006), (.0, .05, .028, .037, .032, .031, .016, .003), (.06, .036, .018, .026, .022, .021, .01, .002), (.115, .0325, .016, .023, .02, .019, .009, .002), (.145, .034, .019, .026, .021, .02, .01, .003), (.16, .031, .014, .019, .02, .014, .012, .006)])
CE = np.array([-.004, .0485, .124]); CO = (.16, .96, .2); cal_eye = eye(CE, .0155, CO, (1, -.12, -.3))
CEAR = np.array([-.088, .058, .14]); CU = frame((-.3, .74, -.6), (.9, .4, .12))
def ear_sdf(Q, base, F_, L, W_, th, cup, curl): e = Q - base; u, v, w = (e @ k for k in F_); wd = W_ * np.clip(np.sin(np.clip((u / L) * .84 + .13, 0, 1) * math.pi), .05, 1) ** .7; return np.maximum(np.sqrt((np.maximum(np.abs(v) - wd, 0)) ** 2 + np.maximum(np.abs(w + cup * v * v + curl * u * u) * .8 - th, 0) ** 2) - .0012, np.maximum(-u - .01, u - L)), u, v
def calfhead():
    """scalded and scraped, about 14 inches from nose to nape, lying on its jaw"""
    VI = V(); LT = VI.LIGHT
    def f(P):
        P = warp(P, *CW); Q = mir(P); d = CALF(P)
        d = SD.U(d, SD.cap(Q, (-.034, .042, .147), (.012, .043, .1375), .0125, .009), .022)                            # the brow bone
        d = SD.U(d, SD.cap(Q, (.016, .05, .096), (.074, .036, .079), .009, .006), .018)                             # the cheekbone running to the nose
        d = d + .0055 * near(Q, (.03, .05, .122), (.035, .04, .018)) + .005 * near(Q, (-.05, .066, .14), (.032, .04, .02)) + .005 * near(Q, (.085, .04, .07), (.04, .03, .013)) + .003 * near(P, (-.01, 0, .17), (.05, .016, .03))       # the hollows: before the eye, the temple, over the lip, down the forehead
        d = SD.S(d, SD.ell(Q, CE + np.array([.001, .0135, 0]), (.0235, .014, .0165)), .006)                          # the socket
        s, a, b, h, k = cal_eye(Q, .0165, .0052, -.0012); lid = np.maximum(s - .0182, np.maximum((h - np.abs(b)) * .7, -k)); lid = np.maximum(lid, np.abs(a) - .019); d = SD.U(d, lid, .003)
        d = d + .0016 * (s < .034) * np.exp(-((b - .0115 + 9 * a * a) / .0013) ** 2) + .0013 * (s < .034) * np.exp(-((b + .0115 - 9 * a * a) / .0013) ** 2)       # the creases over and under it
        d = SD.S(d, SD.U(SD.ell(Q, (.18, .022, .083), (.014, .0085, .0065)), SD.cap(Q, (.176, .03, .085), (.158, .041, .093), .0045, .002), .004), .003)      # nostrils like commas
        j = CJAW(P); d = SD.U(d, np.maximum(j, Q[..., 0] - .066), .012); m = np.maximum(j, .05 - Q[..., 0]); m = SD.S(m, SD.ell(P, (.105, 0, .038), (.05, .0165, .012)), .003); d = SD.U(d, m, .0035)
        d = SD.S(d, np.maximum(np.maximum(.054 - P[..., 0], P[..., 2] - .0475 - .0 * P[..., 0]), .0335 - P[..., 2] + .09 * np.clip(.1 - P[..., 0], 0, 1)) , .003)                                          # the jaw hangs
        # creases: round the neck, in the slack cheek and over the nose; and a skin that isn't smooth
        nk = np.clip((-.085 - P[..., 0]) / .03, 0, 1); d = d + .0028 * nk * np.exp(-(np.sin((P[..., 0] + .012 * nz(P, 16, 3)) * 2 * math.pi / .0185) - 1) ** 2 / .05); ch = near(Q, (-.03, .06, .062), (.075, .05, .045), .5); d = d + .0022 * ch * np.exp(-(fold(P * [.3, 1, 1], .019, 21) / .3) ** 2)
        mz = np.clip((P[..., 0] - .135) / .02, 0, 1); d = d + .0009 * mz * np.exp(-(fold(P, .0085, 22) / .25) ** 2) + .0016 * np.exp(-((P[..., 0] - .139 + .25 * (P[..., 2] - .09)) / .002) ** 2) * (P[..., 2] > .075)
        d = d + .0022 * nz(P, 24, 2) + .0009 * nz(P, 80, 5); e, u, v = ear_sdf(Q, CEAR, CU, .122, .037, .0032, 9, 1.8); d = SD.U(d, e, .008)                # the ears last, or the creases cut them
        back = -.138 - P[..., 0] + .004 * np.clip((.054 - np.hypot(P[..., 1] * .95, P[..., 2] - .088)) / .006, 0, 1) + .002 * nz(P, 60, 9); d = SD.I(d, back, .002); return np.maximum(d, .0005 - P[..., 2])
    def col(P, N):
        P = warp(P, *CW); Q = mir(P); n1, n2, n3 = nz(P, 22, 1), nz(P, 60, 2), nz(P, 11, 7); c = mix(C(.56, .41, .27), C(.44, .25, .18), .5 + 1.3 * n1); c = mix(c, C(.62, .52, .36), np.clip(n3 * 1.6, 0, .8)); c = mix(c, C(.3, .1, .085), np.clip(nz(P, 30, 14) * 2 - .45, 0, .7)); c = mix(c, c * .72, np.clip(nz(P, 110, 16) * 1.6, 0, 1))      # tallow, pink, and bruised red
        c = mix(c, C(.27, .25, .3), .6 * np.exp(-(fold(P * [1, 1, 1.3], .05, 31) / .09) ** 2) * np.clip(nz(P, 14, 8) * 2 + .4, 0, 1))                                                                         # veins
        c = mix(c, C(.3, .17, .12), .75 * np.exp(-(fold(P * [.3, 1, 1], .019, 21) / .17) ** 2) * near(Q, (-.03, .06, .062), (.075, .05, .045), .5)); c = mix(c, C(.25, .2, .16), np.clip(nz(P, 330, 12) * 3 - 1.5, 0, .5) * np.clip(nz(P, 18, 13) * 2 + .5, 0, 1))      # stubble the razor missed
        s, a, b, h, k = cal_eye(Q, .0165, .0052, -.0012); c = mix(c, C(.4, .16, .13), np.clip((.031 - s) * 60, 0, .75)); c = mix(c, C(.1, .035, .03), np.clip(1.5 - np.abs(np.abs(b) - h) / .0017, 0, .9) * (np.abs(a) < .0175) * (s < .024)); c = mix(c, C(.18, .08, .06), np.clip(1 - np.abs(b - .0115 + 9 * a * a) / .002, 0, .7) * (s < .032))
        mz = np.clip((P[:, 0] - .146) / .014, 0, 1) * np.clip((P[:, 2] - .052) / .012, 0, 1); c = mix(c, mix(C(.3, .2, .18), C(.16, .11, .11), .5 + n2), mz * .85); c = mix(c, C(.09, .05, .05), .6 * mz * np.exp(-(fold(P, .0085, 22) / .2) ** 2)); c = mix(c, C(.03, .012, .012), np.clip(1.4 - np.linalg.norm((Q - [.178, .024, .084]) / [.014, .0115, .0085], axis=1), 0, .95))
        inn = (P[:, 0] > .05) & (P[:, 2] > .027) & (P[:, 2] < .053) & ((np.abs(N[:, 2]) > .55) | (Q[:, 1] < .016)); c = mix(c, mix(C(.42, .14, .12), C(.24, .06, .06), .5 + n2), inn * np.clip((P[:, 0] - .05) / .02, 0, .9)); c = mix(c, C(.16, .07, .06), np.clip(1 - np.abs(P[:, 2] - .04) / .012, 0, 1) * np.clip((P[:, 0] - .045) / .03, 0, .6))
        e, u, v = ear_sdf(Q, CEAR, CU, .122, .037, .0032, 9, 1.8); inear = (Q[:, 1] > .075) & (e < .004); c = mix(c, C(.46, .22, .18), inear * np.clip(.55 + n2 * .6 - np.abs(v) * 12, 0, .8)); c = mix(c, C(.2, .09, .08), inear * np.clip((u - .1) * 30, 0, .6))
        under = np.clip((.022 - P[:, 2]) / .02, 0, 1); c = mix(c, C(.3, .13, .1), under * .6)
        return np.where(((P[:, 0] < -.13) & (N[:, 0] < -.5))[:, None], mix(C(.74, .62, .42), C(.5, .2, .15), .4 + n2), c)
    def meat(P, N):
        r = np.hypot(P[:, 1], P[:, 2] - .1); g = fold(P * [0, 1, 1], .02, 41); m = mix(C(.2, .02, .018), C(.38, .06, .045), .5 + 1.2 * nz(P, 50, 4)); m = mix(m, C(.5, .14, .1), np.clip(nz(P, 220, 6) * 1.5, 0, .7)); m = mix(m, C(.68, .55, .36), .8 * np.exp(-(g / .12) ** 2)); rim = np.hypot(P[:, 1], P[:, 2] - CALF.cz[2]); m = mix(m, C(.72, .6, .4), np.clip((rim - .052) / .005, 0, .9))
        m = mix(m, C(.7, .62, .46), np.clip((.0205 - r) * 700, 0, 1)); m = mix(m, C(.36, .07, .05), np.clip((.0165 - r) * 700, 0, .85)); m = mix(m, C(.78, .7, .56), np.clip((.0068 - r) * 900, 0, 1)); w = np.hypot(P[:, 1], P[:, 2] - .05); m = mix(m, C(.66, .5, .4), np.clip((.0135 - w) * 800, 0, 1)); return mix(m, C(.04, .008, .008), np.clip((.0092 - w) * 900, 0, 1))
    O = [VI.sculpt(f, (-.15, -.19, -.002), (.19, .19, .19), VI.skin('calfskin', .5, .12), 18000 if LT >= 1 else 14000, .0023, 'turned-calfhead', col), face_of_cut(CALF, -.1385, .93, 'turned-calfhead-cut', SP.coloured('calfmeat', .35, VI.coat(.5)), meat, .0028, 41)]
    def ball(P, N): s, a, b, h, k = cal_eye(mir(P), .0165, .0052); c = mix(C(.5, .45, .38), C(.5, .2, .15), np.clip((np.abs(a) - .009) * 200 + .5 * nz(P, 200, 3), 0, .8)); c = mix(c, C(.13, .11, .11), np.clip((.0112 - np.hypot(a, b * 1.1)) * 500, 0, 1)); return mix(c, C(.03, .035, .045), np.clip((.0072 - np.hypot(a * .85, b * 1.7)) * 500, 0, .9))      # clouded over
    for q in (1, -1): e = PM.ico(.0155, tuple(CE * [1, q, 1]), SP.coloured('calfeye', .12, VI.coat(.8)), 3 if LT >= 1 else 2, (1, 1, 1), 0, 1); e.name = 'turned-calfhead-eye'; M_ = np.array(e.matrix_world); SP.paint(e, lambda P, N, t=CE * [1, q, 1]: ball(P if np.abs(P).max() > .05 else P + t, N)); O.append(e)
    tm = VI.M('calfteeth', (.62, .54, .36), rough=.3, coat=VI.coat(.4))
    T = []
    for k in range(8):                                                                       # below only: a calf has none in front above
        a = (k - 3.5) * .3; t = PM.ico(.0044, back((.1385 + .0155 * math.cos(a), .0175 * math.sin(a), .0375), *CW), tm, 2, (.55, .82, 1.5), .06, k); T.append(t)
    O.append(one(T, 'turned-calfhead-teeth'))
    path = np.array([(.07, -.004, .037), (.11, -.014, .042), (.138, -.031, .042), (.152, -.047, .03), (.157, -.056, .0145), (.164, -.067, .0075), (.172, -.08, .0065)]); rad = (.014, .0155, .0165, .0165, .0165, .015, .0105)
    def tongue(P):
        P = warp(P, *CW)
        d = 9.; n = (.0, .0, 1.)
        for a, b, ra, rb in zip(path, path[1:], rad, rad[1:]):
            ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); q = P - a - t[..., None] * ab; L = np.cross(ab / np.linalg.norm(ab), (0, 0, 1.)); L /= np.linalg.norm(L); s = q @ L; o = np.linalg.norm(q - s[..., None] * L, axis=-1); r = ra + (rb - ra) * t; x = np.hypot(s, o * 2.3) - r; d = x if np.isscalar(d) else SD.U(d, x / 1.5, .006)
        return np.maximum(d + .0003 * nz(P, 260, 3) + .0002 * nz(P, 60, 4), .0005 - P[..., 2])
    O.append(VI.sculpt(tongue, (.05, -.115, -.002), (.2, .02, .065), VI.skin('tonguepink', .3, .5), 2600, .0018, 'turned-calfhead-tongue', lambda P, N: mix(mix(C(.48, .22, .2), C(.33, .15, .16), .5 + nz(P, 60, 1)), C(.62, .48, .42), np.clip(nz(P, 260, 6) * 2 + .1, 0, .6) * np.clip(N[:, 2] + .3, 0, 1)))); return O

# ------------------------------------------------------------------ the pig
PIG = Loft([(-.085, .09, .034, .055, .05, .05, .022, .002), (-.06, .102, .036, .06, .052, .056, .022, .001), (-.03, .1, .034, .057, .054, .055, .024, .002), (-.005, .088, .029, .047, .054, .047, .03, .012), (.02, .076, .022, .037, .051, .036, .036, .03), (.045, .07, .019, .03, .051, .028, .04, .034), (.07, .068, .018, .026, .051, .025, .041, .035), (.088, .07, .018, .026, .052, .024, .041, .035), (.094, .069, .017, .025, .051, .023, .041, .036)])
PJAW = Loft([(-.05, .04, .03, .038, .024, .034, .012, .002), (-.01, .027, .022, .029, .016, .025, .008, .001), (.03, .0185, .013, .018, .011, .015, .005, .001), (.065, .0165, .01, .0135, .01, .011, .005, .001), (.078, .014, .006, .008, .009, .006, .006, .003)])
PE_ = np.array([.0, .0315, .0655]); pig_eye = eye(PE_, .0075, (.25, .9, .35), (1, -.2, -.28)); PEAR = np.array([-.045, .036, .088]); PU = frame((.1, .8, .5), (.9, -.25, .1))
def pig_ear(Q): e = Q - PEAR; u, v, w = (e @ k for k in PU); L = .056; wd = .025 * np.clip(1 - u / L, .0, 1) ** .5 * np.clip(.75 + u / .03, .5, 1); return np.maximum(np.hypot(np.maximum(np.abs(v + .004 * np.sin(u * 190)) - wd, 0), np.maximum(np.abs(w - 8 * v * v + 15 * np.clip(u - .012, 0, 1) ** 2 + .0018 * np.sin(v * 330)) * .7 - .0016, 0)) - .0009, np.maximum(-u - .012, u - L)), u, v
def pigface():
    """soused, then browned: the skin dark and split, the snout dried, the jaw propped on a lemon"""
    VI = V(); LT = VI.LIGHT; cutln = lambda t: np.abs((t / .0135 + .5) % 1 - .5) * 2; split = lambda P: np.minimum(cutln(P[..., 0] * .8 + P[..., 2] * .6 + .004 * nz(P, 25, 51)), cutln(P[..., 0] * .8 - P[..., 2] * .6 + .004 * nz(P, 25, 52)))      # the cook scored it, crosswise
    def f(P):
        P = warp(P, *PW); Q = mir(P); d = PIG(P); d = SD.U(d, SD.cap(Q, (-.02, .031, .0805), (.008, .029, .0725), .0068, .005), .012); d = SD.U(d, SD.cap(Q, (-.005, .038, .049), (.03, .024, .046), .0045, .003), .008)      # brow, cheekbone
        d = d + .004 * near(Q, (.02, .03, .06), (.022, .02, .011)) + .0035 * near(Q, (-.035, .05, .075), (.02, .02, .014)); d = SD.S(d, SD.ell(Q, PE_ + np.array([.001, .0065, .002]), (.0115, .0065, .0072)), .003)
        s, a, b, h, k = pig_eye(Q, .0075, .0019, -.0006); lid = np.maximum(np.maximum(s - .0094, (h - np.abs(b)) * .7), np.maximum(-k, np.abs(a) - .0088)); d = SD.U(d, lid, .0016); d = d + .001 * (s < .018) * np.exp(-((b - .0062 + 16 * a * a) / .0009) ** 2) + .0009 * (s < .018) * np.exp(-((b + .006 - 16 * a * a) / .0009) ** 2)
        disc = np.maximum(np.hypot(P[..., 1] * .96, (P[..., 2] - .0505) * 1.28) - .0235, np.abs(P[..., 0] - .0925 + .1 * (P[..., 2] - .05)) - .0032); d = SD.U(d, disc - .0008, .0035); d = SD.S(d, SD.ell(Q, (.0985, .0085, .0505), (.009, .0036, .0052)), .0015)
        j = PJAW(P); d = SD.U(d, np.maximum(j, P[..., 0] - .004), .008); m = np.maximum(j, -.006 - P[..., 0]); m = SD.S(m, SD.ell(P, (.045, 0, .02), (.03, .0085, .007)), .002); d = SD.U(d, m, .002)
        sn = np.clip((P[..., 0] - .03) / .02, 0, 1) * (P[..., 2] > .045); d = d + .001 * sn * np.exp(-(np.sin((P[..., 0] + .22 * np.abs(P[..., 1]) + .011 * nz(P, 30, 3)) * 2 * math.pi / .0125) - 1) ** 2 / .08)      # the wrinkled snout
        nk = near(Q, (-.062, .05, .046), (.05, .05, .052), .3); d = d + .0016 * nk * np.exp(-(split(P) / .16) ** 2) + .0014 * nz(P, 40, 2) + .0006 * nz(P, 130, 5); e, u, v = pig_ear(Q); d = SD.U(d, e, .004)
        d = np.maximum(d, -.082 - P[..., 0] + .0025 * nz(P, 60, 9)); return np.maximum(d, .0005 - P[..., 2])
    def col(P, N):
        P = warp(P, *PW); Q = mir(P); n1, n2 = nz(P, 34, 1), nz(P, 90, 2); c = mix(C(.27, .105, .036), C(.13, .038, .014), .45 + 1.3 * n1); c = mix(c, C(.5, .28, .13), np.clip(nz(P, 28, 7) * 2 + .1, 0, .75)); c = mix(c, C(.035, .012, .007), np.clip(nz(P, 32, 15) * 2.4 - .5, 0, .85)); c = mix(c, c * .6, np.clip(nz(P, 200, 16) * 1.8, 0, 1)); c = mix(c, C(.05, .018, .01), np.clip((n2 - .35) * 2, 0, .6))      # browned, caught, and scorched in spots
        nk = near(Q, (-.062, .05, .046), (.05, .05, .052), .3); g = np.abs(split(P)); c = mix(c, C(.06, .018, .01), nk * np.clip(1.3 - g / .2, 0, .9)); c = mix(c, C(.5, .26, .15), nk * np.clip(1 - g / .07, 0, .85))      # where the skin split, the meat shows
        s, a, b, h, k = pig_eye(Q, .0075, .0022, -.0004); c = mix(c, C(.07, .022, .014), np.clip((.0165 - s) * 130, 0, .8)); e, u, v = pig_ear(Q); ear = (e < .003) & (u > .012); c = mix(c, C(.045, .016, .01), ear * np.clip((u - .03) * 28 + np.abs(v) * 14 + n2 * .4, 0, .9)); c = mix(c, C(.34, .12, .05), ear * np.clip(.6 - np.abs(v) * 50, 0, .6))
        sn = np.clip((P[:, 0] - .03) / .02, 0, 1) * (P[:, 2] > .045); c = mix(c, C(.07, .025, .014), sn * .75 * np.exp(-(np.sin((P[:, 0] + .22 * Q[:, 1] + .011 * nz(P, 30, 3)) * 2 * math.pi / .0125) - 1) ** 2 / .12)); d_ = np.clip((P[:, 0] - .0885) * 400, 0, 1) * (P[:, 2] > .03); c = mix(c, mix(C(.32, .13, .07), C(.14, .05, .03), .5 + n2), d_ * .9); c = mix(c, C(.015, .006, .005), np.clip(1.5 - np.linalg.norm((Q - [.097, .0085, .0505]) / [.009, .0042, .006], axis=1), 0, .97))
        inn = (P[:, 0] > -.006) & (P[:, 2] > .011) & (P[:, 2] < .0385) & ((np.abs(N[:, 2]) > .6) | (N[:, 0] > .5)); c = mix(c, C(.12, .03, .02), inn * .9); return c
    def meat(P, N): m = mix(C(.36, .17, .1), C(.2, .07, .04), .5 + 1.2 * nz(P, 70, 1)); m = mix(m, C(.62, .47, .29), .85 * np.exp(-(fold(P * [0, 1, 1], .02, 42) / .15) ** 2)); rim = np.hypot(P[:, 1], P[:, 2] - PIG.cz[2]); m = mix(m, C(.6, .42, .22), np.clip((rim - .038) / .006, 0, .8)); r = np.hypot(P[:, 1], P[:, 2] - .055); m = mix(m, C(.66, .56, .38), np.clip((.0115 - r) * 900, 0, 1)); return mix(m, C(.12, .04, .02), np.clip((.0045 - r) * 900, 0, 1))
    O = [VI.sculpt(f, (-.09, -.095, -.001), (.103, .095, .15), VI.skin('pigglaze', .46, .16), 7500 if VI.F().GLB else 14000 if LT >= 1 else 8500, .0014, 'turned-pigface', col), face_of_cut(PIG, -.0826, 1., 'turned-pigface-cut', SP.coloured('pigmeat', .45, VI.coat(.3)), meat, .0014, 42)]
    def ball(P, N): s, a, b, h, k = pig_eye(mir(P), .0075, .0022); return mix(C(.34, .27, .17), C(.14, .13, .11), np.clip((.0042 - np.hypot(a, b)) * 600, 0, .8))      # cooked white
    for q in (1, -1): e = PM.ico(.0074, tuple(PE_ * [1, q, 1]), SP.coloured('pigeye', .25, VI.coat(.5)), 2, (1, 1, 1), 0, 1); e.name = 'turned-pigface-eye'; SP.paint(e, lambda P, N, t=PE_ * [1, q, 1]: ball(P if np.abs(P).max() > .02 else P + t, N)); O.append(e)
    tm = VI.M('pigteeth', (.5, .38, .2), rough=.3, coat=VI.coat(.3)); T = []
    for q in (1, -1): T += [((.062 + .003 * k, q * (.0095 - .0026 * k), .0165), (.6, .8, 1.1), .0032) for k in range(3)] + [((.048, q * .0115, .0185), (.8, .8, 1.6), .0036)] + [((.05 - .0095 * k, q * (.0175 + .0016 * k), .037), (1.1, .7, 1.), .0036) for k in range(4)] + [((.08, q * (.0035 + .0062 * k), .0368), (.6, .8, 1.3), .0031) for k in range(2)]
    B = []
    for k, (p, sc, r) in enumerate(T): t = PM.ico(r, back(p, *PW), tm, 1, sc, .06, k); B.append(t)
    O.append(one(B, 'turned-pigface-teeth'))
    return O
