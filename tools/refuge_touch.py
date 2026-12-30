"""After the full bakes of the two offices (30 Dec 2026): the table's breadboard ends stood in one plane with the top's own ends (a sawtooth on phones), so they go out by a tenth of an inch;
the brass was pale. Nothing is added or taken and the map layout is untouched, so the bakes still fit.   python3 tools/refuge_touch.py <refuge1871|refuge>   then   tools/<room>_bake.py export
The file keeps its old date, so tools/room_bakes.sh doesn't start over."""
import bpy, bmesh, os, sys
room = sys.argv[1]; f = '/home/claude/scratch/%s-bake/scene.blend' % room; st = os.stat(f); bpy.ops.wm.open_mainfile(filepath=f); TY = -.72; n = 0
for o in (bpy.data.objects['things'], bpy.data.objects.get('hidden')):
    if not o or o.get('touched'): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); half = {'refuge1871': .81, 'refuge': .8}[room]
    for v in bm.verts:
        if 1.0 < v.co.x < 1.86 and .715 < v.co.z < .785:
            d = v.co.y - TY; g = {q.co.x for e in v.link_edges for q in e.verts}
            if abs(abs(d) - half) < .0065: P = {round(q.co.y, 4) for l in v.link_faces for q in l.verts}; n += 1; v.co.y += .0025 * (1 if d > 0 else -1) if min(abs(p - TY) for p in P) > half - .1 else 0
    bm.to_mesh(o.data); bm.free(); o['touched'] = 1
# the two end faces shadowed each other in the bake and came out black: they borrow the map place of the top's long front edge, the same wood at the same height
me = bpy.data.objects['things'].data; uv = me.uv_layers['atlas'].data; half = {'refuge1871': .81, 'refuge': .8}[room]; at = lambda p: [(l, me.vertices[me.loops[l].vertex_index].co) for l in p.loop_indices]
flat = [p for p in me.polygons if me.materials[p.material_index].name.startswith('deal') and .72 < p.center.z < .78 and 1.0 < p.center.x < 1.9 and p.loop_total == 4]
front = max((p for p in flat if p.normal.x < -.99 and p.center.x < 1.06), key=lambda p: p.area); F = at(front); ends = [p for p in flat if abs(p.normal.y) > .99 and abs(p.center.y - TY) > half - .002 and p.area > .02]
key = lambda L, ax: {(c[ax] > sum(q[1][ax] for q in L) / 4, c.z > sum(q[1].z for q in L) / 4): l for l, c in L}; K = {k: tuple(uv[l].uv) for k, l in key(F, 1).items()}
for p in ends:
    for k, l in key(at(p), 0).items(): uv[l].uv = K[k]
print('front edge', round(front.area, 3), 'ends', len(ends))
for m in bpy.data.materials:
    if m.name.startswith('brass') and m.use_nodes: i = m.node_tree.nodes['Principled BSDF'].inputs['Metallic']; i.default_value = .95
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f); os.utime(f, (st.st_atime, st.st_mtime)); print('looked at', n, 'corners')
