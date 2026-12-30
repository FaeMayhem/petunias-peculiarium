"""The astrology room's brass, softened in the SAVED scene (30 Dec 2026): python3 tools/astro_brass.py <scene.blend>
Polished brass let into a floor mirrors only the dark end of the room and read as black spots. The floor's brass (rings, spokes, the twelve signs, the sun) becomes a dull,
trodden brass, and the rest keeps a little colour of its own. Only how things shine changes: no faces, no map layout, so no bake has to be run again; export afterwards.
`build` in astro_bake.py calls soften() too, so a new build comes out the same."""
import sys, os


def soften():
    import bpy
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
            i = m.node_tree.nodes['Principled BSDF'].inputs
            if m.name.startswith(('sign', 'sunfloor')): i['Metallic'].default_value = .2; i['Roughness'].default_value = .45
            elif i['Metallic'].default_value > .6: i['Metallic'].default_value = .7
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        mats = [m.name if m else '' for m in o.data.materials]; old = [k for k, n in enumerate(mats) if n.split('.')[0] == 'brass']
        if not old: continue
        low = [p for p in o.data.polygons if p.material_index in old and max((o.matrix_world @ o.data.vertices[v].co).z for v in p.vertices) < .01]
        if not low: continue
        nm = bpy.data.materials.get('floorbrass')
        if not nm: nm = bpy.data.materials[mats[old[0]]].copy(); nm.name = 'floorbrass'; i = nm.node_tree.nodes['Principled BSDF'].inputs; i['Metallic'].default_value = .2; i['Roughness'].default_value = .45
        o.data.materials.append(nm); k = len(o.data.materials) - 1
        for p in low: p.material_index = k
        print('floor brass', o.name, len(low), 'faces')


if __name__ == '__main__':
    import bpy
    f = os.path.abspath(sys.argv[1]); t = os.stat(f).st_mtime; bpy.ops.wm.open_mainfile(filepath=f); soften(); bpy.ops.wm.save_as_mainfile(filepath=f, compress=False); os.utime(f, (t, t))      # the old date: room_bakes.sh must not think the bakes are out of date
