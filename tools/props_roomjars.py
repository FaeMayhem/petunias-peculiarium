"""The ten specimens in their jars, as pictures for a lodger's room (society.js, the shelf by the window). 21 Dec 2026, Marie: the jars
still had dots in them; only the 3D test room had been given the real things. Same models as props_specimens.py, each scaled to fill
its jar, on a little bed of cotton wool.
   python3 tools/props_roomjars.py [cabinet-key dime ... empty] [--quick]   ->  assets/rooms/roomjar-<specimen id>.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props_specimens as S
from props3d import *
real_shoot, real_reset = S.shoot, S.reset
TURN = {'cabinet-key': (0, -1.15, 0), 'dime': (0, 0, 0)}
WHAT = {'cabinet-key': S.key, 'splinter': S.splinter, 'notebook': S.notebook, 'spiders': S.spiders, 'lantern': S.lantern, 'orange-oil': S.orange_oil,
        'teeth': S.teeth, 'broom': S.broom, 'dime': S.dime, 'spectacles': S.spectacles, 'empty': None}
def one(sid):
    def fn():
        S.shoot = lambda *a, **k: None
        if WHAT[sid]:
            WHAT[sid](); s = bpy.context.scene; bpy.context.view_layer.update()
            obs = [o for o in s.objects if o.type in ('MESH', 'CURVE', 'FONT')]
            root = bpy.data.objects.new('root', None); s.collection.objects.link(root)
            for o in obs:
                if o.parent is None: o.parent = root
            root.rotation_euler = TURN.get(sid, (0, 0, 0)); bpy.context.view_layer.update()
            def box_():
                dg = bpy.context.evaluated_depsgraph_get(); P_ = [o.matrix_world @ Vector(c) for o in obs for c in o.evaluated_get(dg).bound_box]
                return [min(p[i] for p in P_) for i in range(3)], [max(p[i] for p in P_) for i in range(3)]
            lo, hi = box_(); k = min(.066 / max(hi[0] - lo[0], 1e-6), .078 / max(hi[2] - lo[2], 1e-6), .066 / max(hi[1] - lo[1], 1e-6)); root.scale = (k, k, k)
            bpy.context.view_layer.update(); lo, hi = box_()
            root.location = (-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, .012 - lo[2])
            S.reset = lambda *a, **k: bpy.context.scene
            wool = sph(.040, (0, 0, .004), mat('wool', (.9, .88, .82), rough=1., sheen=.4)); wool.scale = (1, 1, .22)
        S.jar(); S.reset = real_reset; S.shoot = real_shoot
        real_shoot(bpy.context.scene, 'assets/rooms/roomjar-%s.png' % sid, elev=5, target=((180, 236), (12, 8, 168, 230)))
    return fn
T = {k: one(k) for k in WHAT}
if __name__ == '__main__': run(T)
