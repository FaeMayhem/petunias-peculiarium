"""Flat maps of the corrected plan for Marie, sizes in feet: python3 tools/plan_draft_maps.py <outdir> [plan.json]"""
import json, sys, math, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrow, Polygon
out = sys.argv[1]; P = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'assets/house-plan/draft/plan.json')); R = P['rooms']
NEW = {'backhall', 'wc', 'understair', 'cellarhead', 'receiver', 'servfoot', 'tunnels', 'dark', 'vaultway', 'wash', 'canning', 'rootcellar', 'stair', 'stair2', 'backwell', 'backland', 'backtop', 'atticway', 'roof', 'towerhead', 'ridge', 'wingon'}
MOVED = {'occult', 'seance', 'astro', 'towerway', 'towerstair', 'bath', 'crossway', 'study', 'waiting', 'surgery', 'max', 'spare', 'mine', 'cassidy', 'secretstair2', 'glass', 'socway'}
INK = '#2b211a'; C = {'new': '#f2c14e', 'moved': '#a9cfe8', 'same': '#efe6d2', 'planned': '#e4dccb', 'out': '#cfe3c4'}
NAMES = {'stair': 'Main stairs', 'stair2': 'Main stairs', 'backwell': 'Back stair\n(coming up)', 'backtop': '', 'atticway': 'Attic passage', 'cellarhead': '', 'understair': '', 'servfoot': 'Service\nstair', 'receiver': '', 'wash': 'THE WASHROOM', 'canning': 'THE CANNING\nKITCHEN', 'rootcellar': 'ROOT\nCELLAR', 'stair': '', 'stair2': '', 'towerhead': 'Tower stair', 'ridge': 'Ridge walk from the attic hatch (a second way up: yours to keep or cut)',
         'towerstair': 'Tower\nstair', 'towerway': 'Passage', 'secretstair': 'Hidden\nstair', 'secretstair2': 'Hidden\nstair', 'crossway': 'Passage', 'wingon': 'Far corridor,\ntrimmed', 'libway': 'Passage', 'wingway': 'Arch', 'socway': 'Hidden way', 'steps': 'Steps', 'vaultway': 'Passage', 'dark': 'The dark', 'dstair': 'Its stair',
         'lobby1': '', 'lobby2': '', 'mine': 'Marie', 'spare': 'A lodger\n(shut)', 'occult': 'Behind the\nchained case', 'astro': 'Celandine’s\nastrology room', 'seance': 'The séance\nparlor', 'wc': 'W.C.', 'backhall': 'Back\npassage', 'backland': 'Back\nlanding', 'waiting': 'Doctor’s\nwaiting room', 'surgery': 'Doctor’s\nsurgery',
         'private': 'Petunia’s rooms', 'society': 'The Society\nroom', 'refuge': 'Archway St\noffice', 'tunnels': 'Atticus’s\ntunnels', 'penelope': 'Penelope’s\nroom', 'roof': 'THE ROOF WALK\nand the telescope'}
def ft(m):
    i = round(m / .0254); return '%d ft' % (i // 12) + (' %d' % (i % 12) if i % 12 else '')
def kind(r): return 'new' if r['id'] in NEW else 'moved' if r['id'] in MOVED else 'out' if r['kind'] in ('out', 'glass') else 'planned' if r['kind'] in ('planned', 'idea') else 'same'
def mainstairs(ax, r, fs):
    T = dict(color=INK, lw=.5, zorder=3); lab = dict(ha='center', va='center', fontsize=6.4 * fs, color=INK, zorder=9, clip_on=True, fontweight='bold')
    if r['id'] == 'stair':                                            # ground: the lower flight going up south; the cellar steps under the upper flight
        for k in range(6): ax.plot([-1.6, .02], [-4.55 - k * .27] * 2, **T)
        ax.plot([.02, .02], [-5.9, -4.5], color=INK, lw=1.4, zorder=4); ax.add_patch(FancyArrow(-1.2, -4.75, 0, -1.2, width=.03, head_width=.22, color=INK, zorder=5))
        ax.text(-.55, -5.25, 'MAIN\nSTAIRS\nup', **lab); ax.text(.86, -5.2, 'laboratory\nsteps (the\nhall’s door)', **{**lab, 'fontweight': 'normal'})
    if r['id'] == 'cellarhead': ax.text(.85, -6.9, 'DOWN to the\nwashroom', **lab)
    if r['id'] == 'understair': ax.text(-.8, -7.45, 'lobby under\nthe stairs', **{**lab, 'fontweight': 'normal'})
    if r['id'] == 'receiver': ax.add_patch(Circle((-1.0, -9.4), .28, fc='#8a8f93', ec=INK, lw=1, zorder=5)); ax.text(-.55, -9.4, 'garbage receiver\n(lid in the ground)', ha='left', va='center', fontsize=6.4 * fs, color=INK, zorder=9, clip_on=True)
    if r['id'] == 'stair2':
        for k in range(10): ax.plot([-1.6, .02], [-4.55 - k * .27] * 2, **T)
        for k in range(6): ax.plot([.02, 1.6], [-5.8 + k * .27] * 2, **T)
        ax.plot([.02, .02], [-6.98, -4.5], color=INK, lw=1.4, zorder=4); ax.plot([-1.6, .02], [-6.98] * 2, color=INK, lw=.9, zorder=4); ax.plot([.02, 1.6], [-5.8] * 2, color=INK, lw=.9, zorder=4)
        ax.add_patch(FancyArrow(-1.25, -4.8, 0, -1.7, width=.03, head_width=.22, color=INK, zorder=5)); ax.add_patch(FancyArrow(1.25, -5.75, 0, 1.0, width=.03, head_width=.22, color=INK, zorder=5))
        ax.text(-.55, -5.1, 'up from\nthe hall', **{**lab, 'fontweight': 'normal'}); ax.text(.6, -5.2, 'up to the\nlanding', **{**lab, 'fontweight': 'normal'}); ax.text(0, -7.3, 'HALF-LANDING, 6 ft 7 up', **lab); ax.text(.82, -6.5, 'MAIN STAIRS', **lab); ax.text(-.78, -7.72, 'tall stair window', **{**lab, 'fontweight': 'normal'})
def draw(ax, r, fs=1., size=True, names=True, view=None):
    x0, y0, x1, y1 = r['box']; w, h = x1 - x0, y1 - y0; k = kind(r)
    ax.add_patch(Rectangle((x0, y0), w, h, fc=C[k], ec=INK, lw=1.6, zorder=2, clip_on=True, hatch='//' if r['kind'] in ('planned', 'idea') else None, alpha=.95))
    if r['id'] in ('stair', 'stair2', 'cellarhead', 'understair', 'receiver'): mainstairs(ax, r, fs)
    elif r['kind'] == 'stairs':
        n = int(max(w, h) / .28); lng = h > w
        for i in range(1, n):
            t = i / n
            if lng: ax.plot([x0, x1], [y0 + h * t] * 2, color=INK, lw=.5, zorder=3)
            else: ax.plot([x0 + w * t] * 2, [y0, y1], color=INK, lw=.5, zorder=3)
    for t in r['things']:
        tx, ty, tw, td, th, col = t
        if col == 'stair':
            ax.add_patch(Rectangle((tx - tw / 2, ty - td / 2), tw, td, fc='#d9a63a', ec=INK, lw=.8, zorder=3)); n = int(td / .225)
            for i in range(1, n): ax.plot([tx - tw / 2, tx + tw / 2], [ty - td / 2 + td * i / n] * 2, color=INK, lw=.45, zorder=4)
            ax.add_patch(FancyArrow(tx, ty + td / 2 - .3, 0, -td + .8, width=.03, head_width=.2, color=INK, zorder=5)); ax.text(tx, ty + td / 2 + .12, 'up', ha='center', va='bottom', fontsize=6.4 * fs, color=INK, zorder=9, clip_on=True, fontweight='bold')
        elif col == 'iron' and r['id'] in ('backland', 'backtop'):
            ax.add_patch(Circle((tx, ty), .65, fc='#d9a63a', ec=INK, lw=.8, zorder=3)); ax.add_patch(Circle((tx, ty), .08, fc=INK, zorder=4))
            for a in range(12): ax.plot([tx, tx + .65 * math.cos(a * math.pi / 6)], [ty, ty + .65 * math.sin(a * math.pi / 6)], color=INK, lw=.4, zorder=4)
        elif r['id'] == 'roof' and col == 'brass': ax.add_patch(Circle((tx, ty), .3, fc='#c9a227', ec=INK, lw=1, zorder=4)); ax.text(tx, ty - .62, 'telescope', ha='center', va='top', fontsize=7 * fs, color=INK, zorder=6)
    for s, p, wd in [d[:3] for d in r['doors']]:
        e = {'N': y1, 'S': y0, 'E': x1, 'W': x0}[s]
        if s in 'NS': ax.plot([p - wd / 2, p + wd / 2], [e, e], color='#fffdf6', lw=4.2, zorder=6, solid_capstyle='butt'); ax.plot([p - wd / 2, p + wd / 2], [e, e], color='#a0522d', lw=1.6, zorder=7, ls=(0, (2, 1.2)))
        else: ax.plot([e, e], [p - wd / 2, p + wd / 2], color='#fffdf6', lw=4.2, zorder=6, solid_capstyle='butt'); ax.plot([e, e], [p - wd / 2, p + wd / 2], color='#a0522d', lw=1.6, zorder=7, ls=(0, (2, 1.2)))
    for s, p, wd in r['windows']:
        e = {'N': y1, 'S': y0, 'E': x1, 'W': x0}[s]
        if s in 'NS': ax.plot([p - wd / 2, p + wd / 2], [e, e], color='#1f6fb2', lw=5, zorder=8, solid_capstyle='butt')
        else: ax.plot([e, e], [p - wd / 2, p + wd / 2], color='#1f6fb2', lw=5, zorder=8, solid_capstyle='butt')
    if not names: return
    nm = NAMES.get(r['id'], r['name']);
    if not nm: return
    big = min(w, h) > 2.6; txt = nm + ('\n' + ft(w) + ' × ' + ft(h) if size and (r['name'] or r['id'] in ('backhall', 'wc', 'backland')) and r['kind'] != 'stairs' else '')
    rot = 90 if (h > 2.2 * w and w < 1.6) else 0
    cx, cy = {'backhall': (-2.82, -4.9), 'backland': (-2.4, -7.62), 'atticway': (-2.1, -6.3)}.get(r['id'], ((x0 + x1) / 2, (y0 + y1) / 2))
    if view and not (view[0] < cx < view[1] and view[2] < cy < view[3]):
        vx0, vx1, vy0, vy1 = max(x0, view[0]), min(x1, view[1]), max(y0, view[2]), min(y1, view[3])
        if vx1 - vx0 < 1.2 or vy1 - vy0 < .6: return
        cx, cy = (vx0 + vx1) / 2, (vy0 + vy1) / 2; txt = nm.replace('\n', ' ') if vx1 - vx0 > 2.5 else nm
    if r['id'] == 'wc': txt = 'W.C.  5 ft 3 × 3 ft 7'
    if r['id'] == 'backland': txt = 'Back landing'
    if r['id'] == 'backhall': txt = 'BACK PASSAGE  3 ft 11 × 17 ft 5'
    ax.text(cx, cy, txt, ha='center', va='center', fontsize=(8.5 if big else 6.2) * fs, color=INK, zorder=9, rotation=rot, linespacing=1.15, fontweight='bold' if k == 'new' else 'normal', clip_on=True)
def frame(ax, title, sub, box):
    x0, x1, y0, y1 = box; ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, fontsize=17, color=INK, loc='left', fontweight='bold', pad=30)
    ax.text(0, 1.005, sub, transform=ax.transAxes, fontsize=9.5, color=INK, va='bottom')
    ax.add_patch(FancyArrow(x1 - 1.1, y1 - 2.0, 0, 1.1, width=.06, head_width=.4, color=INK, zorder=10)); ax.text(x1 - 1.1, y1 - 2.25, 'N\nthe street', ha='center', va='top', fontsize=8, color=INK)
    ax.plot([x0 + .6, x0 + .6 + 3.048], [y0 + .5] * 2, color=INK, lw=3); ax.text(x0 + .6 + 1.524, y0 + .75, '10 ft', ha='center', fontsize=9, color=INK)
def legend(fig):
    items = [('new', 'New or changed tonight'), ('moved', 'Moved in the draft you saw (9:13 p.m.)'), ('same', 'As it is'), ('planned', 'Planned, not built')]
    for i, (k, t) in enumerate(items):
        fig.patches.append(Rectangle((.03 + i * .235, .022), .022, .022, transform=fig.transFigure, fc=C[k], ec=INK, lw=1, hatch='//' if k == 'planned' else None)); fig.text(.058 + i * .235, .033, t, fontsize=9, color=INK, va='center')
    fig.text(.03, .075, 'Blue bar: a window.   Dashed brown gap: a door.', fontsize=9, color=INK)
FL = [('ground', 'Ground floor', 'The back passage is a room now; the back stair, the water closet, the stair bay; the doctor’s rooms reach under the trimmed corridor.', (-18, 21.5, -13.8, 7.6)),
      ('upstairs', 'Upstairs', 'The back stair comes up to its own small landing over the kitchen’s corner. The Lodger Wing’s far corridor stops just past Max’s door.', (-18, 21.5, -10, 7.2)),
      ('attic', 'Attic and tower', 'An iron spiral from the back landing, then a short passage to a new door in the attic’s south wall.', (-18, 6, -10, 3)),
      ('roof', 'Roof', 'The roof walk and its telescope are on top of the astrology room. The tower stair goes on up to it.', (-18, 6, -7, 4)),
      ('cellar', 'Below', 'The canning kitchen is under the kitchen, below its dumbwaiter. Atticus’s vault is moved west, under the glasshouse. Hatched rooms are planned, not built.', (-19, 15.5, -18.5, 9))]
for n, (f, title, sub, box) in enumerate(FL):
    w = box[1] - box[0]; h = box[3] - box[2]; fig = plt.figure(figsize=(15, 15 * h / w + 1.7), dpi=150, facecolor='#fbf7ec'); ax = fig.add_axes([.02, .11, .96, .78])
    if f in ('upstairs', 'attic', 'roof'):                                # a ghost of the floor below
        below = {'upstairs': 'ground', 'attic': 'upstairs', 'roof': 'attic'}[f]
        for r in R:
            if r['floor'] == below: x0, y0, x1, y1 = r['box']; ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec='#b9ad98', lw=.8, ls=':', zorder=1))
    for r in R:
        if r['floor'] == f: draw(ax, r)
    frame(ax, 'Pickman House, corrected: ' + title, sub + ('  Dotted: the floor below.' if f in ('upstairs', 'attic', 'roof') else ''), box); legend(fig)
    fig.savefig(os.path.join(out, 'House plan corrected %d - %s.png' % (n + 1, title)), facecolor=fig.get_facecolor()); plt.close(fig)
# the back of the house, close up: three floors side by side
fig = plt.figure(figsize=(9, 15.5), dpi=150, facecolor='#fbf7ec')
for i, (f, t) in enumerate([('ground', 'GROUND FLOOR'), ('upstairs', 'UPSTAIRS'), ('attic', 'ATTIC')]):
    ax = fig.add_axes([.03, .665 - i * .315, .94, .285]); ax.set_clip_on(True); box = (-7.6, 2.6, -10.1, -2.2)
    for r in R:
        if r['floor'] == f: draw(ax, r, fs=1.45, view=box)
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect('equal'); ax.axis('off'); ax.text(.01, .97, t, transform=ax.transAxes, fontsize=13, fontweight='bold', color=INK, va='top', bbox=dict(fc='#fbf7ec', ec='none', pad=2), zorder=20)
    ax.plot([box[0] + .3, box[0] + .3 + 1.524], [box[2] + .25] * 2, color=INK, lw=3, zorder=20); ax.text(box[0] + .3 + .762, box[2] + .4, '5 ft', ha='center', fontsize=9, color=INK, zorder=20)
fig.text(.03, .975, 'The back of the house, close up', fontsize=18, fontweight='bold', color=INK)
fig.text(.03, .018, 'Gold: new tonight.  Blue bar: a window.  Dashed brown gap: a door.  North (the street) is up.', fontsize=10, color=INK)
fig.savefig(os.path.join(out, 'House plan corrected 6 - the back of the house, close up.png'), facecolor=fig.get_facecolor()); plt.close(fig)
