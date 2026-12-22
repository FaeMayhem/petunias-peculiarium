"""Copp's Hill: put every stone the city lists on its own spot, with its own words.

Inputs (this folder): marks.json (stone outlines found on the three survey-map sheets by detect.py),
whitmore-raw.json (Whitmore 1878, numbered inscriptions), city-markers-copps-hill.csv (City of Boston
legible-marker list, Copp's Hill rows). Output: assets/copps/stones.json.

How:
 1. Each map mark gets its area (A-J, W) from hand-drawn area outlines on the sheets (thumb coords below).
 2. Each city location (CH-D-86 ...) gets a mark in its area, codes in number order onto marks in row order.
    Areas with more codes than detected marks get the extras beside marks in the same area.
 3. Each city location is matched to Whitmore's inscription by surname and year of death.
    Unmatched locations show the city's names and dates; unmatched inscriptions go in the register.
The famous stones (Malcom, Prince Hall, Newman, the Mather tomb) are checked at the end.
"""
import csv, json, math, os, re, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'assets', 'copps', 'stones.json')
CM = 1.31 / 100            # metres per map pixel (from the map's stated area, 88,743 sq ft)
OX, OZ = 5.80, 13.87       # the offsets used for stones-layout.json
TS = 7.68                  # sheet pixels per thumbnail pixel

def world(sheet, cx, cy):
    if sheet == 0: return cx * CM - OX, cy * CM - OZ
    if sheet == 1: return (cy + 58) * CM - OX, (9712 - cx) * CM - OZ
    # sheet 2 (Part 3, area J) is drawn upside down relative to Part 2 and joins it west of G
    return world(1, 1690 - cx, 8026 - cy)

def inside(p, poly):
    x, y = p; n = len(poly); c = False
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def seg_d(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b; dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy))); return math.hypot(px - ax - t * dx, py - ay - t * dy)

def area_of(sheet, cx, cy):
    x, y = cx / TS, cy / TS
    if sheet == 2: return 'J'
    if sheet == 0:
        if seg_d((x, y), (65, 470), (1040, 130)) < 22 or seg_d((x, y), (1040, 130), (950, 650)) < 22 or x < 92: return 'W'
        if math.hypot(x - 272, y - 650) < 92: return 'E'
        if math.hypot(x - 705, y - 650) < 95: return 'B'
        if y > 632: return 'E' if x < 470 else 'B'
        return 'D' if x < 475 else 'A'
    # sheet 1, Part 2: Hull St along the top, Charter St along the bottom
    if y < 112 or y > 878: return 'W'
    if y < 495: return 'F' if inside((x, y), [(345, 495), (425, 110), (600, 110), (600, 495)]) else 'G'
    if x < 150: return 'I'
    return 'C' if inside((x, y), [(330, 500), (230, 880), (600, 880), (600, 500)]) else 'H'

# the monuments that get their own shape (rough, from written descriptions, until Marie's photos in January)
KINDS = {'CH-D-1': ('mariners', 1227),    # the Mariners' (Seamen's) Tomb, 1851, Phineas Stow; city lists it as a monument
         'CH-D-86': ('malcom', None),      # Capt. Daniel Malcom's slate, chipped by musket balls
         'CH-D-16': ('hall', None),        # Prince Hall's headstone; his Masons' 1895 monument stands beside it
         'CH-D-4': ('newman', None),
         'CH-F-257': ('worthylake', None)} # George, Ann and Ruth Worthylake, 1718: one wide stone for three

def key(loc):
    m = re.match(r'CH-([A-Z])-(\d+)([A-Z]?)', loc); return (m.group(1), int(m.group(2)), m.group(3)) if m else ('Z', 0, loc)

def main():
    marks = json.load(open(os.path.join(HERE, 'marks.json')))
    by_area = collections.defaultdict(list)
    for sh in (0, 1, 2):
        for cx, cy, w, h, ang in marks[str(sh)]:
            if sh == 2 and not (85 < cx / TS < 585 and 515 < cy / TS < 945): continue   # Part 3: only area J, not its long wall or title block
            x, z = world(sh, cx, cy); a = area_of(sh, cx, cy)
            rot = math.radians(ang) + (math.pi / 2 if sh == 1 else math.pi if sh == 2 else 0)
            by_area[a].append({'x': round(x, 2), 'z': round(z, 2), 'w': round(max(w, h) * CM, 2), 'rot': round(rot, 3)})
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'city-markers-copps-hill.csv'), encoding='utf-8-sig')) if r['location_number'].startswith('CH')]
    locs = collections.defaultdict(list)
    for r in rows:
        locs[r['location_number']]
        if r['burial_last_name'] or r['burial_first_name']: locs[r['location_number']].append(r)
    # Whitmore
    W = {int(k): re.sub(r'\s+', ' ', v).strip() for k, v in json.load(open(os.path.join(HERE, 'whitmore-raw.json'))).items()}
    used = {1}                                                     # Whitmore 1 is the Mather tomb, CH-I-23
    import difflib
    words = {n: set(re.findall(r"[a-z]+", t.lower())) for n, t in W.items()}
    vocab = sorted(set().union(*words.values()))
    near = {}
    def close(w):
        if w not in near: near[w] = set(difflib.get_close_matches(w, vocab, n=6, cutoff=.8))   # OCR: Kitchery for Ritchery
        return near[w]
    def find(people):
        best = None
        for p in people:
            sur = p['burial_last_name'].strip().lower(); yr = (p['year_of_death'] or '0').strip(); fn = p['burial_first_name'].strip().lower()
            if len(sur) < 3: continue
            sv = close(sur) | {sur}; fv = close(fn) | {fn} if len(fn) > 2 else set()
            for n, ws in words.items():
                if n in used or not (ws & sv): continue
                t = W[n]; score = 0
                if yr != '0' and yr in t: score += 2
                elif yr != '0' and any(sum(a != b for a, b in zip(yr, y)) == 1 for y in re.findall(r'\b1\w\w\w\b', t)): score += 1   # one digit misread or miscopied (1B17, 1806/1816)
                if fv and ws & fv: score += 1.5
                if score >= 2 and (not best or score > best[0]): best = (score, n)
        return best[1] if best else None
    random.seed(4)
    stones = []
    for a in sorted({key(l)[0] for l in locs}):
        codes = sorted((l for l in locs if key(l)[0] == a), key=key)
        ms = sorted(by_area.get(a, []), key=lambda s: (round(s['z'] / 1.5), s['x']))
        spots = list(ms)
        while len(spots) < len(codes) and ms:                      # more stones than marks found: stand the rest beside their neighbours
            b = random.choice(ms); d = random.choice((-1, 1)) * random.uniform(.8, 1.4)
            spots.append({**b, 'x': round(b['x'] + math.cos(b['rot']) * d, 2), 'z': round(b['z'] - math.sin(b['rot']) * d, 2)})
        # spread codes evenly over the row-ordered spots so neighbours in number stay neighbours on the ground
        for i, c in enumerate(codes):
            s = spots[int(i * len(spots) / len(codes))] if len(codes) <= len(spots) else spots[i % len(spots)]
            people = locs[c]; n = find(people)
            if n: used.add(n)
            names = sorted({(p['burial_first_name'].title() + ' ' + p['burial_last_name'].title()).strip() for p in people})
            years = sorted({int(p['year_of_death']) for p in people if (p['year_of_death'] or '0').isdigit() and int(p['year_of_death']) > 0})
            st = {**s, 'code': c, 'name': ', '.join(names[:3]) + (' …' if len(names) > 3 else ''), 'year': years[-1] if years else None}
            if n: st['n'] = n; st['text'] = W[n]
            else: st['text'] = ''
            if c == 'CH-I-23': st.update(kind='mather', n=1, text=W[1])
            elif c in KINDS:
                st['kind'] = KINDS[c][0]
                if KINDS[c][1]: st.update(n=KINDS[c][1], text=W[KINDS[c][1]])
            elif re.match(r"[^.]{0,40}\bTomb\b", W.get(n, '') if n else ''): st['kind'] = 'tomb'
            stones.append(st)
    # stones set beside one another must not stand inside one another: push apart any pair closer than 0.8 m
    RAD = lambda st: 1.25 if st.get('kind') in ('tomb', 'mather', 'mariners') else .4
    for it in range(60):
        grid = collections.defaultdict(list)
        for i, st in enumerate(stones): grid[(int(st['x'] // 3), int(st['z'] // 3))].append(i)
        moved = 0
        for i, a in enumerate(stones):
            gx, gz = int(a['x'] // 3), int(a['z'] // 3)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in grid[(gx + dx, gz + dz)]:
                        if j <= i: continue
                        b = stones[j]; vx, vz = b['x'] - a['x'], b['z'] - a['z']; d = math.hypot(vx, vz)
                        need = RAD(a) + RAD(b)                     # a table tomb needs about 2.4 m to itself, a headstone 0.8 m
                        if d < need:
                            if d < 1e-3: vx, vz, d = math.cos(a['rot']), -math.sin(a['rot']), 1
                            k = (need - d) / 2 / d
                            a['x'] -= vx * k; a['z'] -= vz * k; b['x'] += vx * k; b['z'] += vz * k; moved += 1
        if not moved: break
    for st in stones: st['x'], st['z'] = round(st['x'], 2), round(st['z'], 2)
    reg = [{'n': n, 'text': t, 'year': (lambda y: int(y[-1]) if y else None)(re.findall(r'\b1[6-8]\d\d\b', t)),
            'name': ' '.join(re.findall(r"\b[A-Z][a-z']+", t)[1:3])} for n, t in sorted(W.items()) if n not in used]
    src = ("Places and names: City of Boston, Historic Burying Grounds Initiative, legible-marker list and survey map "
           "(1987, from the 1903 map). Words on the stones: William H. Whitmore, The Graveyards of Boston, Vol. 1: "
           "Copp's Hill Epitaphs (1878), from the scanned text, which keeps some misreadings of the old print.")
    json.dump({'stones': stones, 'register': reg, 'source': src}, open(OUT, 'w'), separators=(',', ':'))
    print(len(stones), 'stones,', sum(1 for s in stones if s['text']), 'with Whitmore words,', len(reg), 'inscriptions not placed')
    print({a: (len(by_area[a]), sum(1 for l in locs if key(l)[0] == a)) for a in sorted(by_area)})
    for c in ('CH-D-86', 'CH-D-102', 'CH-D-16', 'CH-D-4', 'CH-I-23'):
        s = next(s for s in stones if s['code'] == c); print(c, s['name'], s.get('n'), s['text'][:70])

if __name__ == '__main__': main()
