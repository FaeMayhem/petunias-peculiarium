"""The 3D Petunia, dressed, as a real-time figure with a skeleton (2 Jan 2027).

Marie, 2 Jan: "dress the 3D Petunia ... the burgundy tour gown first, starting from the pieces in tools/costume_tour.py and
making them light enough for my phone. Give her a real body with a skeleton so she can be animated later. Keep the body-fit
shapes off her head."

Two steps, because the first is slow (the gown is hung as real cloth, piece by piece, over its petticoats and bustle pad) and the
second is quick and is the one that gets tuned:

  python3 tools/petunia_dressed.py sim      the still-picture gown (costume_tour.dressed) on her body, with her HEAD LEFT AS THE
                                            FACE FIT MADE IT, saved to the private work folder as dressed.blend (it carries her
                                            face: never into this repo)
  python3 tools/petunia_dressed.py glb      from dressed.blend: each garment thinned to a phone's budget, its folds kept as a
                                            normal map where that pays, everything bound to the MakeHuman skeleton, and written
                                            to assets/petunia3d/dressed/

Her head: body_fit's "head" entries (three head-scale shapes) are what fattened her face by up to 5 mm and sank her eyes. They are
left out here. The body shapes themselves are already faded to nothing above the neck by body_fit, so the face, the eyes and
the lids are exactly face_build's.
"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
STEP = sys.argv[1] if len(sys.argv) > 1 else 'sim'
EXTRA = sys.argv[2:]
WORK = '/home/claude/scratch'; BLEND = os.path.join(WORK, 'dressed.blend')

def head_safe_targets():
    """her face fit, and her body fit below the neck only (no head-scale shapes)"""
    import face_build as FB, body_fit as BF
    t = FB.fitted_targets(); fit = json.load(open(os.path.join(FB.WD, 'body.json'))); skip = set(fit.get('head', {}))
    for k, w in BF.body_targets(FB.WD).items():
        if k in skip: continue
        t[k] = t.get(k, 0) + w
    return t

def sim():
    sys.argv = [sys.argv[0]] + EXTRA
    import costume_tour as CT
    import bpy
    CT.her_targets = head_safe_targets
    CT.FREE_HANG = '--frame' not in EXTRA        # no rigid stand-in under the skirt below her seat (Marie, 2 Jan); --frame builds it the old way
    s, body, got = CT.dressed()
    body.obj['petunia_body'] = 1; body.arm['petunia_rig'] = 1
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print('saved', BLEND)
    if '--look' in EXTRA: print(CT.render(s, body, ['front', 'tq', 'back', 'side']))

if __name__ == '__main__':
    if STEP == 'sim': sim()
    else:
        import petunia_dressed_glb as G
        G.main(BLEND, EXTRA)
