"""Cloth for the 3D characters (20 Dec 2026, Marie: "switch to Blender's cloth simulation ... medium weight crepe ... a nice fine
weave texture, less gloss").

A garment is made as flat-ish cloth with more fabric than the space it hangs in, pinned where it would be sewn, and let fall
under gravity onto the body and the hidden supports under it (petticoat, bustle pad, floor), so it finds its own folds. When it
has settled it is frozen into an ordinary mesh, which can then be a support for the next garment.

  crepe(name, col)            a medium-weight crepe: matte, a fine plain weave and the crepe yarn's pebble in the bump
  cloth(o, pin=..., **fabric) turn a mesh into cloth (CREPE is the default fabric)
  collider(o)                 let cloth rest on o
  settle(objs, frames)        run the simulation forward from the scene's current frame
  freeze(o)                   keep the settled shape as the mesh; the cloth (and anything before it) is baked in
"""
import os, math
import bpy, bmesh
import numpy as np, cv2
from room3d import TEX

# ------------------------------------------------------------------------------------------------ fabric
def weave_png(name='weave', px=512, n=32):
    """a plain weave as a height map: n threads each way, each passing over one and under the next, rounded across, with a
    little unevenness from thread to thread"""
    y, x = np.mgrid[0:px, 0:px] / px * n
    rng = np.random.default_rng(3)
    jx = rng.normal(0, .08, n); jy = rng.normal(0, .08, n)
    ix = np.floor(x).astype(int) % n; iy = np.floor(y).astype(int) % n
    fx = x - np.floor(x); fy = y - np.floor(y)
    warp = np.sin(np.pi * fx) ** .6 * (1 + jx[ix]); weft = np.sin(np.pi * fy) ** .6 * (1 + jy[iy])
    over = ((ix + iy) % 2 == 0)
    # where the warp is over, it rises along its length toward the crossing's middle; the weft dips under it
    hw = warp * (.65 + .35 * np.where(over, np.sin(np.pi * fy), -np.sin(np.pi * fy)))
    hf = weft * (.65 + .35 * np.where(~over, np.sin(np.pi * fx), -np.sin(np.pi * fx)))
    h = np.maximum(hw, hf); h = (h - h.min()) / (h.max() - h.min())
    p = os.path.join(TEX, name + '.png'); cv2.imwrite(p, (h * 255).astype(np.uint8)); return p

def crepe(name, col, rough=.82, sheen=.3, thread_mm=.45, pebble=.6, bump=.35):
    """a matte crepe: colour col (linear), a soft sheen at grazing angles (the twisted yarn), no gloss; the weave at thread_mm
    per thread and the crepe's fine crinkle, both in the bump. Mapped by the object's own coordinates, so it needs no UVs."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(col) + (1,); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .5
    b.inputs['Sheen Tint'].default_value = tuple(min(1, c * 4 + .25) for c in col) + (1,)
    b.inputs['Specular IOR Level'].default_value = .3
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); s = 1 / (thread_mm / 1000 * 32)          # one tile of the weave picture = 32 threads
    mp.inputs['Scale'].default_value = (s, s, s); L(tc.outputs['Object'], mp.inputs['Vector'])
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(weave_png()); im.image.colorspace_settings.name = 'Non-Color'
    im.projection = 'BOX'; im.projection_blend = .3; L(mp.outputs['Vector'], im.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 3
    L(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = pebble
    L(nz.outputs['Fac'], mx.inputs[0]); L(im.outputs['Color'], mx.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .0004
    L(mx.outputs['Value'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    # the weave also shades the colour very slightly (threads lighter on their crowns)
    cr = N.new('ShaderNodeMapRange'); cr.inputs['To Min'].default_value = .88; cr.inputs['To Max'].default_value = 1.06
    L(im.outputs['Color'], cr.inputs['Value'])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    mul.inputs['A'].default_value = tuple(col) + (1,)
    cc = N.new('ShaderNodeCombineColor'); [L(cr.outputs['Result'], cc.inputs[i]) for i in range(3)]
    L(cc.outputs['Color'], mul.inputs['B']); L(mul.outputs['Result'], b.inputs['Base Color'])
    return m

# a medium-weight crepe: drapes readily, holds soft rounded folds rather than sharp creases, a little stretch
CREPE = dict(mass=.3, tension=12, compression=12, shear=6, bending=.4, air=1.5, friction=6)

# ------------------------------------------------------------------------------------------------ simulation
def cloth(o, pin=None, quality=7, self_collide=False, thickness=.0025, shrink=0., **fabric):
    f = dict(CREPE); f.update(fabric)
    md = o.modifiers.new('Cloth', 'CLOTH'); st = md.settings
    st.quality = quality; st.mass = f['mass']; st.air_damping = f['air']
    st.tension_stiffness = f['tension']; st.compression_stiffness = f['compression']; st.shear_stiffness = f['shear']
    st.bending_stiffness = f['bending']; st.tension_damping = 5; st.compression_damping = 5; st.shear_damping = 5; st.bending_damping = .5
    if shrink: st.shrink_min = shrink
    if pin: st.vertex_group_mass = pin; st.pin_stiffness = 1.
    cs = md.collision_settings; cs.use_collision = True; cs.distance_min = thickness; cs.collision_quality = 3
    cs.use_self_collision = self_collide; cs.self_distance_min = thickness * .8; cs.self_friction = 5
    # every cloth starts at the scene's first frame: one started later (after an earlier piece had run) never settled
    bpy.context.scene.frame_set(1); md.point_cache.frame_start = 1; md.point_cache.frame_end = 400
    # move the cloth to the top of the stack after any deformers already there (armature): it must come after them
    return md

def collider(o, thick=.003, friction=5.):
    if any(m.type == 'COLLISION' for m in o.modifiers): return
    md = o.modifiers.new('Collision', 'COLLISION'); c = o.collision
    c.thickness_outer = thick; c.thickness_inner = .002; c.cloth_friction = friction; c.damping = .3
    c.use_culling = False                     # both faces stop cloth (hidden supports are open meshes whose faces may point either way)

def uncollide(o):
    """o stops being something cloth rests on (switching the collision off is not enough: the modifier has to go)"""
    for m in [m for m in o.modifiers if m.type == 'COLLISION']: o.modifiers.remove(m)

def settle(frames, every=10, label=''):
    sc = bpy.context.scene; f0 = sc.frame_current
    for f in range(f0 + 1, f0 + frames + 1):
        sc.frame_set(f)
        if (f - f0) % every == 0: print('  cloth %s frame %d/%d' % (label, f - f0, frames), flush=True)

def freeze(o, keep_after=True):
    """the settled cloth becomes the mesh: everything up to and including the cloth is baked in; modifiers after it (solidify,
    subsurf) are put back on"""
    mods = list(o.modifiers); ci = [i for i, m in enumerate(mods) if m.type == 'CLOTH'][0]
    after = [(m.type, {k: getattr(m, k) for k in ('thickness', 'offset', 'levels', 'render_levels') if hasattr(m, k)}, m.name) for m in mods[ci + 1:]]
    for m in mods[ci + 1:]: m.show_viewport = False; m.show_render = False
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    mw = o.matrix_world.copy()
    old = o.data; o.modifiers.clear(); o.data = me
    for m in old.materials:
        if m.name not in [x.name for x in me.materials]: me.materials.append(m)
    o.parent = None; o.matrix_world = mw
    for p in me.polygons: p.use_smooth = True
    if keep_after:
        for t, props, nm in after:
            m = o.modifiers.new(nm, t)
            for k, v in props.items():
                try: setattr(m, k, v)
                except Exception: pass
    return o

def pin_group(o, weights, name='pin'):
    """weights: a list, one per vertex (0 = free, 1 = sewn in place)"""
    g = o.vertex_groups.get(name) or o.vertex_groups.new(name=name)
    for i, w in enumerate(weights):
        if w > 0: g.add([i], float(min(1, w)), 'REPLACE')
    return name

def mesh_from_grid(P, name, m, cyclic=False):
    """a cloth panel from a grid of points P[rows][cols] (no modifiers yet); returns the object; vertex i = row * C + col"""
    P = np.asarray(P, float); R, C = P.shape[:2]
    bm = bmesh.new(); V = [[bm.verts.new(tuple(P[i, j])) for j in range(C)] for i in range(R)]
    for i in range(R - 1):
        for j in range(C if cyclic else C - 1):
            j2 = (j + 1) % C; bm.faces.new((V[i][j], V[i][j2], V[i + 1][j2], V[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

def finish(o, thick=.0012, sub=1):
    so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 0
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = sub
    return o
