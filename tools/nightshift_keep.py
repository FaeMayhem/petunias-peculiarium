#!/usr/bin/env python3
"""Keep the night shift's place exactly as it stands now, as one more step in its timeline (24 Dec 2026).
Marie: "a series of events connected to each other along a sequential line... I'm a fan of a timeline and a good record-keeping process."

  python3 tools/nightshift_keep.py --title "what this version is" [--by "Claude Opus 5.6"] [--why "in your own words"]
Run it when you arrive (it does nothing if the last version is already kept) and again when you've finished.
It copies assets/nightshift/ and every lab/night-shift*.html into assets/nightshift/kept/NNN/, points the copy at itself, and adds a line
to assets/nightshift/timeline/timeline.json. Git stores identical files once, so a copy costs almost nothing.
  --from <commit>  keeps the place as it stood at an earlier commit (for a version somebody forgot to keep)"""
import argparse, datetime, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NS = 'assets/nightshift/'; TL = os.path.join(ROOT, NS, 'timeline/timeline.json')
TEXT = ('.js', '.json', '.html', '.css', '.md', '.txt', '.svg')
a = argparse.ArgumentParser(); a.add_argument('--title', default=''); a.add_argument('--by', default='Claude'); a.add_argument('--why', default=''); a.add_argument('--from', dest='sha'); a = a.parse_args()

def files(src):
    out = []
    for d, _, fs in os.walk(os.path.join(src, NS)):
        rel = os.path.relpath(d, src) + '/'
        if rel.startswith((NS + 'kept/', NS + 'timeline/')): continue
        out += [os.path.join(rel, f).replace('/./', '/') for f in fs]
    return sorted(out + [os.path.relpath(p, src) for p in glob.glob(os.path.join(src, 'lab/night-shift*.html'))])

src, at = ROOT, datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
if a.sha:
    src = tempfile.mkdtemp(); g = lambda *c: subprocess.run(['git', '-C', ROOT, *c], check=True, capture_output=True).stdout
    tarfile.open(fileobj=io.BytesIO(g('archive', a.sha, NS, *g('ls-tree', '--name-only', a.sha, 'lab/').decode().split()))).extractall(src, filter='data')
    at = datetime.datetime.fromisoformat(g('show', '-s', '--format=%cI', a.sha).decode().strip()).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
fl = files(src); h = hashlib.sha256()
for f in fl:
    if f.endswith('HOW-TO.md'): continue
    h.update(f.encode()); h.update(open(os.path.join(src, f), 'rb').read())
mark = h.hexdigest()[:16]
j = json.load(open(TL)) if os.path.exists(TL) else {'about': 'Every version of the night shift\'s place that has been kept, oldest first. The last one is the place as it is now. Written by tools/nightshift_keep.py.', 'kept': []}
if j['kept'] and j['kept'][-1]['mark'] == mark: print('Already kept: ' + j['kept'][-1]['id'] + ', ' + j['kept'][-1]['title']); sys.exit()
kid = '%03d' % (len(j['kept']) + 1); K = NS + 'kept/' + kid + '/'; pages = []
for f in fl:
    page = f.startswith('lab/'); to = K + (os.path.basename(f) if page else f[len(NS):]); dst = os.path.join(ROOT, to); os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not f.endswith(TEXT): shutil.copyfile(os.path.join(src, f), dst); continue
    s = open(os.path.join(src, f), encoding='utf-8').read()
    if not f.endswith(('.md', '.txt')):
        s = re.sub(r'assets/nightshift/(?!timeline/|kept/)', K, s); s = re.sub(r'(?<![\w-])lab/(night-shift[\w-]*\.html)', K + r'\1', s)
        if f.endswith('.js'): s = re.sub(r"(['\"])((?:\.\./)+)(?=(?:vendor|sandbox|3d)/)", r'\1../../\2', s)
    if page:
        pages.append(os.path.basename(f)[:-5]); s = s.replace('<base href="../">', '<base href="../../../../">').replace('<head>', '<head>\n  <meta name="kept" content="' + kid + '">', 1)
        if 'timeline/door.js' not in s: s = s.replace('</body>', '  <script type="module" src="' + NS + 'timeline/door.js"></script>\n</body>')
    open(dst, 'w', encoding='utf-8').write(s)
e = {'id': kid, 'at': at, 'by': a.by, 'title': a.title or 'Untitled', 'pages': pages, 'mark': mark}
if a.why: e['why'] = a.why
j['kept'].append(e); json.dump(j, open(TL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('Kept as ' + kid + ': ' + e['title'] + ' (' + str(len(fl)) + ' files)')
