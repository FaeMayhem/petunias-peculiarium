"""Sculpting by signed distance (17 Dec 2026): a shape is written as a function of space (ellipsoids, capsules, smooth
unions and carved-out hollows), sampled on a grid and turned into a mesh by marching cubes. Used for the skull and the
creatures (cats, crows, the frog), which are too organic for boxes and lathes. Numpy and scikit-image only."""
import numpy as np
from skimage import measure

def ell(P, c, r):
    """approximate distance to an ellipsoid at c with radii r (good near the surface)"""
    q = (P - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.asarray(r, np.float32), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(P, a, b, r, r2=None):
    """a capsule from a to b, radius r (tapering to r2)"""
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32); pa = P - a; ba = b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    rr = r if r2 is None else r + (r2 - r) * h
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - rr
def box(P, c, half, round_=0.):
    q = np.abs(P - np.asarray(c, np.float32)) - np.asarray(half, np.float32) + round_
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - round_
def U(a, b, k=.01):
    """smooth union"""
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def S(a, b, k=.006):
    """smooth subtraction: a with b carved out"""
    h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) + (-b) * h + k * h * (1 - h)
def I(a, b, k=.004):
    h = np.clip(.5 - .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)

def mesh(fn, lo, hi, step):
    """sample fn over the box lo..hi and return (verts, faces) in world units"""
    lo = np.asarray(lo, np.float32); hi = np.asarray(hi, np.float32)
    n = np.ceil((hi - lo) / step).astype(int) + 1
    ax = [np.linspace(lo[i], lo[i] + step * (n[i] - 1), n[i], dtype=np.float32) for i in range(3)]
    X, Y, Z = np.meshgrid(*ax, indexing='ij'); P = np.stack([X, Y, Z], -1)
    d = fn(P)
    v, f, _, _ = measure.marching_cubes(d, 0., spacing=(step, step, step))
    return v + lo, f[:, ::-1]

def to_blender(v, f, name='sdf'):
    import bpy
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in o.data.polygons: p.use_smooth = True
    return o
