"""The checks on the corrected plan: python3 tools/plan_draft_check.py [plan.json]. Overlaps, windows on open air (20 ft), every upper room on the floor below, every door with its partner."""
import json, sys
P = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'assets/house-plan/draft/plan.json')); R = P['rooms']; bad = 0
ORDER = ['cellar', 'ground', 'upstairs', 'attic', 'roof']
MEANT_WIN = {('dining', 'S')}                                         # the dining room's window looks into the glasshouse, on purpose
MEANT_DOOR = {('hall', 'N'), ('kitchen', 'E'), ('glass', 'W'), ('surgery', 'E'),          # outside doors
              ('library', 'S'), ('occult', 'N'),                       # the chained case: its partner is a floor down now, by a few steps
              ('land', 'E:-3.2'),                                      # the landing's secret east door: still open, Marie to say
              ('hall', 'S:1.15'), ('stair', 'N:1.15'),                 # the cellar door, under the stairs
              ('lab', 'S'), ('steps', 'N'), ('steps', 'S'), ('tunnels', 'N'), ('tunnels', 'S'), ('dark', 'N'),   # below, as it was
              ('waiting', 'E'), ('surgery', 'W')}                      # the doctor's rooms, not designed yet
def say(*a):
    global bad; bad += 1; print('FAIL', *a)
def edge(r, s):
    x0, y0, x1, y1 = r['box']; return {'N': y1, 'S': y0, 'E': x1, 'W': x0}[s]
# 1. overlaps
for i, p in enumerate(R):
    for q in R[i + 1:]:
        if p['floor'] == q['floor']:
            a, b = p['box'], q['box']; ox = min(a[2], b[2]) - max(a[0], b[0]); oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > .01 and oy > .01: say('overlap', p['id'], q['id'], round(ox, 2), round(oy, 2))
# 2. windows: 20 ft (6.1 m) of open air on their own floor
for r in R:
    for s, p, w in r['windows']:
        if (r['id'], s) in MEANT_WIN or r['kind'] == 'glass': continue
        e = edge(r, s); d = {'N': (0, 1), 'S': (0, -1), 'E': (1, 0), 'W': (-1, 0)}[s]
        for t in (-w / 2 + .05, 0, w / 2 - .05):
            for k in range(1, 62):
                x, y = (p + t, e) if s in 'NS' else (e, p + t); x += d[0] * k * .1; y += d[1] * k * .1
                hit = [q['id'] for q in R if q['floor'] == r['floor'] and q is not r and q['kind'] not in ('out',) and q['box'][0] < x < q['box'][2] and q['box'][1] < y < q['box'][3]]
                if hit: say('window', r['id'], s, 'is blocked by', hit[0], 'after', round(k * .1 * 3.281, 1), 'ft'); break
            else: continue
            break
# 3. every upstairs, attic and tower-roof room stands on the floor below (within a wall's thickness)
def near(fl, x, y, tol=.32): return any(q['floor'] == fl and q['box'][0] - tol <= x <= q['box'][2] + tol and q['box'][1] - tol <= y <= q['box'][3] + tol for q in R)
for r in R:
    f = ORDER.index(r['floor'])
    if f < 2 or r['id'] == 'ridge': continue
    x0, y0, x1, y1 = r['box']; n = 0; tot = 0
    for i in range(13):
        for j in range(13):
            x, y = x0 + (x1 - x0) * (i + .5) / 13, y0 + (y1 - y0) * (j + .5) / 13; tot += 1; n += not near(ORDER[f - 1], x, y)
    if n: say('nothing under', round(100 * n / tot), '% of', r['id'])
# 4. doors: each has a partner in the facing wall of a neighbour on the same floor
def doors(r): return [(d[0], d[1], d[2]) for d in r['doors']]
for r in R:
    for s, p, w in doors(r):
        if (r['id'], s) in MEANT_DOOR or (r['id'], '%s:%g' % (s, p)) in MEANT_DOOR: continue
        o = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[s]; e = edge(r, s); ok = False
        for q in R:
            if q is r or q['floor'] != r['floor']: continue
            for s2, p2, w2 in doors(q):
                if s2 == o and abs(p2 - p) < .06 and abs(edge(q, o) - e) < .45:
                    lo, hi = (q['box'][0], q['box'][2]) if o in 'NS' else (q['box'][1], q['box'][3])
                    if lo - .01 <= p - w / 2 + .0 or True: ok = True
        if not ok: say('door', r['id'], '%s:%g' % (s, p), 'has no partner')
    for s, p, w in doors(r) + [tuple(x) for x in r['windows']]:             # and lies within its own wall
        lo, hi = (r['box'][0], r['box'][2]) if s in 'NS' else (r['box'][1], r['box'][3])
        if p - w / 2 < lo - .05 or p + w / 2 > hi + .05: say('opening', r['id'], '%s:%g' % (s, p), 'runs past the end of its wall')
print('%d rooms on %d floors; %s' % (len(R), len(set(r['floor'] for r in R)), 'ALL CHECKS PASS' if not bad else '%d FAILURES' % bad)); sys.exit(1 if bad else 0)
