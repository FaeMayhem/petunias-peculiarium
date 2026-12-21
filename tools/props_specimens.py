"""The ten specimens of the hunt as real things, for the jars in a lodger's room (21 Dec 2026, Marie: "specimens of Marie that are in
her room are just dots in jars. Shouldn't they be objects?"). Each is modelled at life size (metres, resting on z=0, front facing -y)
and exported as a 3D model for the real-3D rooms; the jar is its own model, so the room puts each object inside one.
   PEC_GLB=1 python3 tools/props_specimens.py [spec-key spec-dime ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
from props_study import curve

OUT = 'assets/3d/'
def torus(R_, r, loc, m, rot=(0, 0, 0), name='torus'):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=12)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def jar():
    """a squat specimen jar: thin glass with a rolled lip, a cork, a string tie and a paper label"""
    s = reset(); r, h = .045, .11
    prof = [(.0, 0), (r - .004, 0), (r, .004), (r, h - .016), (r * .84, h - .004), (r * .8, h + .002), (r * .84, h + .006), (r * .8, h + .01)]
    gl = lathe(prof, (0, 0, 0), glass((.9, .96, .93), rough=.02), segs=64); gl.modifiers.new('s', 'SOLIDIFY').thickness = .002
    cyl(r * .78, .02, (0, 0, h + .014), mat('cork', (.55, .38, .2), rough=.9, tex=TX['nap'], scale=8, amt=.3), verts=32)
    torus(r * .82, .0012, (0, 0, h + .003), mat('twine', (.6, .52, .38), rough=.95))
    shoot(s, OUT + 'spec-jar.png')

def key():
    s = reset(); b = brass((.72, .5, .2), rough=.35)
    torus(.011, .0022, (-.03, 0, .0035), b, rot=(0, 0, 0)); cyl(.0024, .05, (0, 0, .0035), b, rot=(0, math.pi / 2, 0))
    box((.007, .004, .012), (.02, 0, -.003 + .0035), b, bevel=.0006); box((.004, .004, .007), (.013, 0, -.001 + .0035), b, bevel=.0006)
    cyl(.0035, .003, (-.017, 0, .0035), b, rot=(0, math.pi / 2, 0))
    o = [x for x in bpy.context.scene.objects]
    for x in o: x.rotation_euler.rotate(Euler((math.pi / 2, 0, 0)))      # stood up, leaning in its jar
    shoot(s, OUT + 'spec-key.png')

def splinter():
    s = reset(); w = woodm((.32, .2, .1), 'oak', rough=.8, coat=0)
    bm = bmesh.new(); rng = random.Random(3); pts = []
    for i in range(9):
        t = i / 8; L = -.03 + t * .065; wd = .007 * (1 - t ** 1.6) + .0008; th = .0035 * (1 - t) + .0006
        pts.append([bm.verts.new((L, -wd, 0)), bm.verts.new((L, wd + rng.uniform(-.001, .001), 0)),
                    bm.verts.new((L, wd, th)), bm.verts.new((L, -wd + rng.uniform(-.001, .001), th))])
    for a, c in zip(pts, pts[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], c[(k + 1) % 4], c[k]))
    bm.faces.new(pts[0][::-1]); me = bpy.data.meshes.new('spl'); bm.to_mesh(me)
    o = bpy.data.objects.new('splinter', me); bpy.context.collection.objects.link(o); o.data.materials.append(w)
    o.rotation_euler = (0, -1.1, .3); o.location = (.0, 0, .028)
    shoot(s, OUT + 'spec-splinter.png')

def notebook():
    s = reset(); cov = mat('oilcloth', (.04, .035, .03), rough=.45, tex=TX['nap'], scale=6, amt=.2)
    pg = mat('pages', (.86, .8, .66), rough=.9)
    box((.05, .075, .012), (0, 0, .006), pg, bevel=.001); box((.052, .077, .0016), (0, 0, .0008), cov, bevel=.0005)
    box((.052, .077, .0016), (0, 0, .0122), cov, bevel=.0005); box((.0035, .077, .0128), (-.0255, 0, .0064), cov, bevel=.001)
    box((.053, .0035, .0135), (.0, .022, .0066), mat('band', (.12, .08, .05), rough=.6), bevel=.0005)
    for x in bpy.context.scene.objects: x.rotation_euler.rotate(Euler((1.2, 0, .2))); x.location = Euler((1.2, 0, .2)).to_matrix() @ x.location + Vector((0, 0, .03))
    shoot(s, OUT + 'spec-notebook.png')

def spiders():
    s = reset(); tin = mat('pillbox', (.5, .42, .28), rough=.35, metal=.8, tex=TX['scratch'], scale=4, amt=.15)
    cyl(.022, .012, (0, 0, .006), tin, verts=48); cyl(.023, .005, (.012, -.006, .02), tin, rot=(.5, .3, 0), verts=48)  # lid tipped up on the rim
    blk = mat('spider', (.03, .025, .02), rough=.4, coat=.6)
    for (x, y, z, a) in ((-.004, .002, .0135, .3), (.008, -.016, .009, 2.)):
        sph(.0035, (x, y, z + .001), blk, scale=(1.1, 1., .8)); sph(.0022, (x + .004 * math.cos(a), y + .004 * math.sin(a), z + .0008), blk)
        for k in range(8):
            side = 1 if k < 4 else -1; j = k % 4; ang = a + side * (.6 + j * .45)
            p0 = Vector((x, y, z + .001)); p1 = p0 + Vector((math.cos(ang) * .006, math.sin(ang) * .006, .004)); p2 = p0 + Vector((math.cos(ang) * .011, math.sin(ang) * .011, -.001))
            curve([tuple(p0), tuple(p1), tuple(p2)], .0005, blk, 'leg')
    shoot(s, OUT + 'spec-spiders.png')

def lantern():
    s = reset(); tin = ironm((.08, .075, .07), rough=.5); gl = glass((.95, .85, .6), rough=.15)
    cyl(.016, .004, (0, 0, .002), tin, verts=24); cyl(.013, .03, (0, 0, .019), gl, verts=24)
    for k in range(4): a = k * math.pi / 2 + .4; cyl(.0012, .032, (.0135 * math.cos(a), .0135 * math.sin(a), .02), tin, verts=8)
    cyl(.016, .016, (0, 0, .042), tin, verts=24, r2=.005); torus(.008, .0012, (0, 0, .056), tin, rot=(math.pi / 2, 0, 0))
    cyl(.004, .012, (0, 0, .01), mat('wick', (.9, .88, .8), rough=.8), verts=12)
    shoot(s, OUT + 'spec-lantern.png')

def orange_oil():
    s = reset(); r, h = .009, .05
    lathe([(.0, 0), (r, 0), (r, h * .7), (r * .45, h * .85), (r * .42, h)], (0, 0, 0), glass((.95, .97, .95), rough=.03), segs=40).modifiers.new('s', 'SOLIDIFY').thickness = .0008
    lathe([(.0, .001), (r - .0009, .001), (r - .0009, h * .55), (.0, h * .55)], (0, 0, 0), mat('oil', (1., .45, .05), rough=.05, transmission=.6), segs=40)
    cyl(.0042, .01, (0, 0, h + .004), mat('stopper', (.5, .34, .18), rough=.8), verts=16)
    shoot(s, OUT + 'spec-orange-oil.png')

def teeth():
    """a full upper denture: pink vulcanite plate, ivory teeth in an arch"""
    s = reset(); gum = mat('vulcanite', (.62, .22, .24), rough=.35, coat=.4); ivory = mat('ivory', (.92, .88, .76), rough=.25, coat=.5)
    bm = bmesh.new(); N = 24; inner = []; outer = []
    for i in range(N + 1):
        a = math.pi * i / N; inner.append((.016 * math.cos(a), .02 * math.sin(a) - .006)); outer.append((.025 * math.cos(a), .03 * math.sin(a) - .008))
    vs = []
    for z in (0, .008):
        vs.append([bm.verts.new((x, y, z)) for x, y in outer] + [bm.verts.new((x, y, z)) for x, y in reversed(inner)])
    M = len(vs[0]); bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    for k in range(M): bm.faces.new((vs[0][k], vs[0][(k + 1) % M], vs[1][(k + 1) % M], vs[1][k]))
    me = bpy.data.meshes.new('plate'); bm.to_mesh(me); o = bpy.data.objects.new('plate', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(gum); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .002; bv.segments = 3
    for i in range(14):
        a = math.pi * (i + .5) / 14; x = .0215 * math.cos(a); y = .026 * math.sin(a) - .007
        wdt = .0045 if 4 <= i <= 9 else .0055; tth = sph(wdt / 2, (x, y, .006), ivory, scale=(1.2, .9, 1.7)); tth.rotation_euler = (0, 0, a)
    for x in bpy.context.scene.objects: x.rotation_euler.rotate(Euler((.5, 0, 0))); x.location = Euler((.5, 0, 0)).to_matrix() @ x.location + Vector((0, 0, .018))
    shoot(s, OUT + 'spec-teeth.png')

def broom():
    s = reset(); w = woodm((.36, .24, .12), 'ash', rough=.6, coat=.1)
    cyl(.0055, .09, (0, 0, .045), w, verts=20)
    cyl(.0058, .004, (0, 0, .062), mat('band', (.5, .45, .4), rough=.3, metal=.8), verts=20)   # a tin ferrule where the straw was bound
    o = bpy.context.scene.objects
    for x in o: x.rotation_euler.rotate(Euler((0, .35, 0))); x.location = Euler((0, .35, 0)).to_matrix() @ x.location
    shoot(s, OUT + 'spec-broom.png')

def dime():
    s = reset(); sil = mat('silver', (.7, .7, .68), rough=.45, metal=1., tex=TX['scratch'], scale=6, amt=.3, bump=.1)
    c = cyl(.0089, .00135, (0, 0, 0), sil, verts=64, rot=(1.25, 0, .2)); c.location = (0, 0, .0089)
    t = text('ONE DIME', (0, -.0012, .0089), (1.25 + math.pi / 2 - math.pi / 2, 0, .2), .0028, sil, extrude=.0002)
    shoot(s, OUT + 'spec-dime.png')

def spectacles():
    s = reset(); frame = brass((.55, .4, .2), rough=.3); amb = glass((1., .62, .2), rough=.05)
    for x in (-.017, .017):
        torus(.0135, .0008, (x, 0, .03), frame, rot=(math.pi / 2, 0, 0)); cyl(.0132, .0012, (x, 0, .03), amb, rot=(math.pi / 2, 0, 0), verts=40)
    curve([(-.004, 0, .031), (0, 0, .035), (.004, 0, .031)], .0007, frame, 'bridge')
    for x, d in ((-.0305, -1), (.0305, 1)):
        curve([(x, 0, .03), (x + d * .002, .03, .03), (x + d * .001, .05, .022)], .0007, frame, 'temple')
    shoot(s, OUT + 'spec-spectacles.png')

T = {'spec-jar': jar, 'spec-key': key, 'spec-splinter': splinter, 'spec-notebook': notebook, 'spec-spiders': spiders, 'spec-lantern': lantern,
     'spec-orange-oil': orange_oil, 'spec-teeth': teeth, 'spec-broom': broom, 'spec-dime': dime, 'spec-spectacles': spectacles}
if __name__ == '__main__': run(T)
