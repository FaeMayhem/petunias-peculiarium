"""The keys in 3D (17 Dec 2026): the brass key that hangs on the study hook and the ring of house keys. See props3d.py."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props3d import *
import props3d as P
from props_study import curve
H = 'assets/house/'

def skeleton_key(loc=(0, 0, 0), s=1., rot=(0, 0, 0), m=None, tag=False):
    """a long skeleton key, bow at the top, bit at the bottom, lying in the x-z plane"""
    before = set(bpy.context.scene.objects); m = m or brass()
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.006, location=(0, 0, .17), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(m)
    for a in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=.011, minor_radius=.004, location=(a * .024, 0, .16), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(m)
    cyl(.006, .02, (0, 0, .14), m, verts=16); cyl(.009, .006, (0, 0, .13), m, verts=16)
    cyl(.0045, .12, (0, 0, .07), m, verts=16); cyl(.007, .005, (0, 0, .04), m, verts=16)
    box((.024, .006, .028), (.014, 0, .018), m, bevel=.001); box((.008, .006, .01), (.026, 0, .008), m, bevel=.001)
    if tag:
        curve([(0, 0, .19), (.02, -.002, .17), (.035, -.004, .15)], .0008, mat('string', (.85, .8, .7), rough=.9), 'str')
        t = box((.03, .002, .045), (.045, -.005, .13), mat('tag', (.9, .86, .74), rough=.85), bevel=.001, rot=(0, math.radians(-12), 0))
    return gather(before, loc, s, rot, 'key')

def key():
    s = reset(); skeleton_key(tag=True)
    shoot(s, H + 'key.png', elev=0, anchor='center', drop=(2, 4, 3, .35), key=1.6)

def keyring():
    s = reset(); iron = ironm((.08, .07, .06), .35)
    bpy.ops.mesh.primitive_torus_add(major_radius=.03, minor_radius=.003, location=(0, 0, .25), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(iron)
    for k, (ang, m) in enumerate(((-18, brass()), (-6, ironm()), (8, brass((.7, .5, .25))), (20, ironm((.06, .06, .07))))):
        sc = 1.05 - k * .05; a = math.radians(ang); bx, bz = math.sin(a) * .19 * sc, math.cos(a) * .19 * sc
        skeleton_key((-bx, -.004 * k, .228 - bz), s=sc, rot=(0, a, 0), m=m)
    shoot(s, H + 'keyring.png', elev=0, anchor='center', drop=(2, 4, 3, .35), key=1.6)

T = {'key': key, 'keyring': keyring}
if __name__ == '__main__': run(T)
