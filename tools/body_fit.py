"""Petunia's body, fitted to Marie's full-length photos (20 Dec 2026).

Marie: "I do want her body to look relatively like mine ... let's try fitting the full-length photos", and Petunia should look
mid-30s to 40, not a young spring chicken. Until now the body under her fitted head was MakeHuman's stock young woman with
"ideal proportions".

The fit itself (which MakeHuman body shapes, how much of each) is made from her photos, so like the face it lives in the private
face kit: body.json in the work folder (default /home/claude/scratch/face-fresh), never in this repo. This script only reads it.
The shapes are MakeHuman's own CC0 targets (tools/mh-assets/targets/body/), applied below the neck only, so the face fitted from
her photos is left exactly as it was.

  body.json: {"targets": {"<target name>": weight, ...}, "head": {"<head scale target>": weight, ...}, "notes": "..."}
"""
import os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MH = os.path.join(HERE, 'mh-assets'); BODY_T = os.path.join(MH, 'targets', 'body')
MASKED = '/tmp/bodyfit-masked'

def _base_heights():
    """each base vertex's height in metres above the base's feet (as mh_body builds it)"""
    ys = []
    for ln in open(os.path.join(MH, 'base.obj')):
        if ln.startswith('v '): ys.append(float(ln.split()[2]))
    y = np.array(ys) * .1; return y - y.min()

def _mask(z, top, fade):
    """1 on the body, 0 on the head, fading over the neck"""
    return np.clip((top - z) / fade, 0, 1)

def body_targets(wd, top=1.40, fade=.05):
    """the body fit as targets for mh_body.build_body: each named target is rewritten with its head part faded out, so it
    reshapes the body and leaves the fitted face alone"""
    p = os.path.join(wd, 'body.json')
    if not os.path.exists(p): return {}
    fit = json.load(open(p)); os.makedirs(MASKED, exist_ok=True)
    m = _mask(_base_heights(), top, fade); out = {}
    for name, w in fit['targets'].items():
        src = os.path.join(BODY_T, name + '.target')
        if not os.path.exists(src): src = os.path.join(MH, 'targets', name + '.target')
        dst = os.path.join(MASKED, name + '.target')
        with open(dst, 'w') as f:
            for ln in open(src):
                if ln.startswith('#') or not ln.strip(): continue
                a = ln.split(); i = int(a[0]); k = m[i]
                if k > 0: f.write('%d %.5f %.5f %.5f\n' % (i, float(a[1]) * k, float(a[2]) * k, float(a[3]) * k))
        out[dst[:-len('.target')]] = w
    # the head's size against the body (whole-head scale shapes, not masked: they move the face, eyes and hair together)
    for name, w in fit.get('head', {}).items(): out[name] = out.get(name, 0) + w
    return out
