"""Write the list of rendered seasonal pictures into assets/rooms.js (var SEASONS), so the site only asks for ones that exist.
   python3 tools/seasons_manifest.py   (run after rendering a set with PEC_SEASON=... and rooms_finish.py <room>_<season>)"""
import os, re, json, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(ROOT, 'assets/rooms')
S = collections.defaultdict(dict)
for f in sorted(os.listdir(A)):
    m = re.match(r'^([a-z]+)_(bare|snow|spring|summer|autumn)-(front|right|back|left|floor|ceiling)\.webp$', f)
    if m: S[m.group(1)].setdefault(m.group(2), []).append(m.group(3))
line = '  var SEASONS = ' + json.dumps(S, separators=(', ', ': ')) + ';   // written by tools/seasons_manifest.py'
p = os.path.join(ROOT, 'assets/rooms.js'); s = open(p, encoding='utf-8').read()
s = re.sub(r'  var SEASONS = .*?;[^\n]*', lambda _: line, s, count=1); open(p, 'w', encoding='utf-8').write(s); print(line)
