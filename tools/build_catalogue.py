"""The library's card catalogue of the whole house (23 Dec 2026, Marie: "Cross-reference all reference points through the game";
"Should we have a card catalog for the library?" "And yeah.")

Reads the house itself (assets/rooms.js): every room, every tappable thing in it with the first thing Petunia says about it, and
every way out of each room. Adds hand-written cards for the people and the episodes, then cross-references everything: a thing
that mentions Atticus or the Ether Dome shows up on Atticus's card and the episode's, and every card says where to find it.
Cards for rooms that open only on Petunia's own devices are marked curator, and the page hides them from everyone else.

   python3 tools/build_catalogue.py      ->  data/catalogue.json   (re-run after adding rooms or things to the house)"""
import re, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = open(os.path.join(ROOT, 'assets/rooms.js'), encoding='utf-8').read()

# rooms that only Petunia's own devices can enter (and those that open on a date)
CURATOR = {'private', 'occult', 'astro', 'beyond', 'celkitchen'}
OPENS = {'tunnels': 'Opens 10 January 2027, with Episode 10.'}

# ---------------------------------------------------------------- the rooms
FIRST = {k: v.replace("\\'", "'") for k, v in re.findall(r"\n    (\w+): '((?:[^'\\\\]|\\\\.)+)',?", JS[JS.index('var FIRST = {'): JS.index('};', JS.index('var FIRST = {'))])}
names = dict(re.findall(r"(\w+): '([^']+)'", re.search(r"var NAMES = \{([^}]*)\}", JS).group(1)))
disp = dict(re.findall(r"(\w+): (\w+)", re.search(r"\(\{ (?:\w+: \w+, )*celkitchen: celkitchen,([^}]*)\}\)", JS).group(0)[2:-2]))
fn2room = {f: r for r, f in disp.items()}

starts = [(m.start(), m.group(1)) for m in re.finditer(r"\n  function (\w+)\(L\) \{", JS)]
segs = {}
for i, (p, f) in enumerate(starts):
    end = starts[i + 1][0] if i + 1 < len(starts) else len(JS)
    nxt = JS.find('\n  /* ====', p + 10)
    if 0 < nxt < end: end = nxt
    if f in fn2room: segs[fn2room[f]] = JS[p:end]

LABEL = re.compile(r"(?:T3\(L, '[\w-]+', |tap\(L, '\w+', |(?:[\w]+|'[\w-]+'): \[)'((?:[^'\\]|\\.)+)'")
TEXT = re.compile(r"'((?:[^'\\]|\\.){40,})'")
GO = re.compile(r"(?:go|build)\('(\w+)'")
EXIT = re.compile(r"(^|\b)(the doors?|a door|doors?|the stairs|stairs|steps|the steps|hatch|archway|an archway|ladder|back to|back out|back through|back down|back up|way (home|down|up|out)|walk|go)\b", re.I)

def clean(s): return s.replace("\\'", "'").replace('\\n', ' ').strip()

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:48]

cards = {}
def add(c):
    cid = c['id']; k = 2
    while cid in cards: cid = c['id'] + '-' + str(k); k += 1
    c['id'] = cid; cards[cid] = c; return cid

for room, seg in segs.items():
    labs = list(LABEL.finditer(seg))
    things, ways = [], set()
    for i, m in enumerate(labs):
        label = clean(m.group(1)); body = seg[m.end(): labs[i + 1].start() if i + 1 < len(labs) else len(seg)]
        targets = [t for t in GO.findall(body) if t in names and t != room]
        if EXIT.search(label) and targets:
            ways.update(targets); continue
        ways.update(targets)
        text = ''
        for t in TEXT.finditer(body):                      # the first real sentence Petunia says about it (not code, not a file name)
            v = re.sub(r'<[^>]+>', ' ', clean(t.group(1))); v = re.sub(r'\s+', ' ', v).strip()
            if re.search(r'[{};=]|function|\.(png|webp|html|json)|\]\)', v) or v[:1] in ',.)]' or len(v) < 30: continue
            text = v; break
        cid = add({'id': 'thing-' + slug(label), 'kind': 'thing', 'title': label, 'text': text, 'where': [room]})
        things.append(cid)
    add({'id': 'room-' + room, 'kind': 'place', 'title': names[room], 'room': room, 'things': things, 'ways': sorted(ways),
         'text': (FIRST.get(room, '') + (' ' + OPENS[room] if room in OPENS else '')).strip(), 'curator': room in CURATOR})

# places that aren't walk-in rooms
for pid, title, link, text, cur in [
    ('study', 'The study', './', 'Where every visit starts: the desk at the window, the jar portrait, the carriage clock, the radio, the drawer. The walk-in behind it holds the house.', False),
    ('copps', 'Copp’s Hill burying ground', 'lab/copps-hill.html', 'Up the hill from the front gate. The chain is on after hours, and somebody keeps forgetting the padlock.', False),
    ('frontparlor', 'The front parlor', 'lab/house.html?room=parlor', 'Off the front hall, between the library doors and the clock. The fire is lit when Petunia is up, the tea is poured, and Caruso is by the window, not singing.', False),
    ('dining', 'The dining room', 'lab/house.html?room=dining', 'Off the hall, past the library doors. Peacock feathers and palms, a long table laid for ten, a dinner gong, and Lord Byron on his pedestal.', False),
    ('waiting', 'The doctor’s waiting room', 'lab/house.html?room=waiting', 'Round at the side door. Nancy, a wax and clockwork receptionist with a real heart in her; a row of chairs, a patient under a sheet, and a door marked NOT THIS ONE.', False),
    ('surgery', 'Petunia’s surgery', 'lab/house.html?room=surgery', 'Through the waiting room. A wax lady asleep in a glass case, a bust that is half skull, wax hands and hearts on strings, and the cabinet of wonders.', False),
    ('pantry', 'The pantry', 'lab/house.html?room=pantry', 'Off the kitchen, by the glasshouse end. Flour, preserves, potatoes, a ham on a hook, and one bulb on a string.', False),
    ('board', 'The board', 'lab/board.html', 'In the house but not part of it: behind Petunia’s wardrobe, a whiteboard of every thread, with red string.', True),
    ('sandbox', 'The sandbox', 'lab/sandbox.html', 'Claude’s workroom of experiments, through the door on the left of Marie’s room in 3D. Every piece is instructions, carried out as you arrive.', True)]:
    add({'id': 'room-' + pid, 'kind': 'place', 'title': title, 'link': link, 'things': [], 'ways': [], 'text': text, 'curator': cur})

# ---------------------------------------------------------------- the people (what visitors can know; nothing from the locked board)
PEOPLE = [
    ('petunia', 'Petunia Pickman', ['Petunia', ' I ', 'my '], 'The curator. An anatomist of the old school, Victorian manners, gloves, notebooks, bones in the sitting room. She tells the stories, and the house is hers.'),
    ('atticus', 'Atticus Nobody', ['Atticus', 'A.N.', 'A. N.'], 'Lives in the tunnels under the house and says he is “coming over”, never “coming home”. Charming, curious, forgetful in ways that aren’t his fault. Carries a cane with a crow-skull head called Saturn.'),
    ('penelope', 'Penelope', ['Penelope'], 'A reporter from the 1920s with a room upstairs, a case wall of clippings and red string, and opinions about fraudulent mediums.'),
    ('bartholomew', 'Bartholomew', ['Bartholomew', 'crow', 'raven', 'Crow'], 'The crow. He follows everyone up to the roof, mobs whatever comes out of the drains, and has a weathervane in his likeness.'),
    ('vesalius', 'Vesalius', ['Vesalius', 'the cat', 'The cat'], 'Petunia’s black cat. Do not feed him after midnight. He will say he hasn’t eaten. He has.'),
    ('celandine', 'Aunt Celandine', ['Celandine', '— C.', 'her telescope', 'Her telescope'], 'Petunia’s great-aunt, who watched the sky from the roof and the attic, and whose stone says NOT HERE.'),
    ('lodger', 'The Lodger Below', ['Lodger Below', 'tentacle', 'Tentacle', 'the drain', 'plughole', 'culvert'], 'Something very large that lives in the drains and the sewers under the house, never seen whole. Atticus says it pays its rent in lost things.'),
    ('bones', 'Mr. Bones', ['Mr. Bones', 'skeleton'], 'The teaching skeleton in the attic, on his iron stand.'),
    ('lodgers', 'The lodgers', ['Max', 'Cassidy', 'lodger'], 'The people renting rooms in the Lodger Wing upstairs. Knock before you peek.'),
]
for pid, title, keys, text in PEOPLE:
    add({'id': 'who-' + pid, 'kind': 'person', 'title': title, 'text': text, 'keys': keys})

# ---------------------------------------------------------------- the episodes
EPS = [
    ('ep01', 'Episode 1: Forty Feet Down From Forever', 'ep01-forty-feet-down', ['Pickwick', '1925'], 'The Pickwick Club collapse, Boston, 4 July 1925.'),
    ('ep01f', 'Footnotes: The Pickwick Club', 'ep01-footnotes-pickwick', ['Benjamin Alexander'], 'What didn’t fit in Episode 1, including Lieutenant Benjamin Alexander and the trial.'),
    ('ep02', 'Episode 2: The Lady in Black', 'ep02-lady-in-black', ['Lady in Black', 'Fort Warren'], 'The Lady in Black of Fort Warren, Boston Harbor.'),
    ('ep03', 'Episode 3: Welcome to the Ether Dome', 'ep03-ether-dome', ['Ether Dome', 'ether', 'Morton', 'Warren', 'humbug'], 'The first public ether surgery, and the three men who claimed it.'),
    ('pad', 'Bonus: Padihershef, the Mummy of the Ether Dome', 'bonus-padihershef', ['Padihershef', 'mummy', 'Mummy'], 'The Egyptian mummy at Massachusetts General Hospital.'),
    ('ep04', 'Episode 4: A Turkey for Mr. Littlefield', 'ep04-turkey-for-mr-littlefield', ['Parkman', 'Webster', 'Littlefield', 'Medical College'], 'The disappearance of Dr. George Parkman and the trial of Professor John White Webster.'),
    ('ep05', 'Episode 5: Worth His Weight in Dimes', 'ep05-worth-his-weight-in-dimes', ['Sprague', 'dime museum', 'Scollay', 'Living Skeleton'], 'Scollay Square’s dime museums and Isaac W. Sprague, the Living Skeleton.'),
    ('ep06', 'Episode 6: Boon Appétit', 'ep06-boon-appetit', ['Boon Island', 'Nottingham'], 'The wreck of the Nottingham Galley on Boon Island, and the two accounts of what the survivors did.'),
    ('ep07', 'Episode 7: A Long Winter’s Nap', 'ep07-a-long-winters-nap', ['whiskey', 'Whiskey', '1919'], 'The poisoned Christmas whiskey of 1919 and the Brooklyn undertaker who sold it.'),
    ('ep08', 'Episode 8: The Telephone in the Tomb', 'ep08-the-telephone-in-the-tomb', ['Mount Auburn', 'receiving tomb', 'Eddy'], 'The guarded receiving tomb at Mount Auburn Cemetery in December 1910, with a telephone on the wall.'),
    ('spider', 'Bonus: The Spider Diary', 'bonus-spider-diary', ['spider diary', 'Quincy Adams'], 'John Quincy Adams’s diary entry of 22 August 1818.'),
]
for eid, title, page, keys, text in EPS:
    add({'id': 'ep-' + eid, 'kind': 'episode', 'title': title, 'text': text, 'keys': keys, 'where': ['map', 'library', 'attic'],
         'page': 'episodes/' + page + '.html', 'transcript': 'transcripts/' + page + '.html'})

# ---------------------------------------------------------------- cross-references
def mentions(card, keys):
    hay = ' ' + card['title'] + ' ' + card.get('text', '') + ' '
    return any(k in hay for k in keys)
for c in list(cards.values()):
    if c['kind'] != 'thing': continue
    c['see'] = []
    for o in cards.values():
        if o['kind'] in ('person', 'episode') and mentions(c, [k for k in o['keys'] if k.strip() and k not in (' I ', 'my ')]):
            c['see'].append(o['id']); o.setdefault('found', []).append(c['id'])
for c in cards.values():
    if c['kind'] == 'thing':
        c['curator'] = all(cards['room-' + r]['curator'] for r in c['where'] if 'room-' + r in cards)
    c.pop('keys', None)
# a person or episode found only in hidden rooms is still shown; the hidden things on it are filtered by the page

out = {'made': 'tools/build_catalogue.py, from assets/rooms.js', 'cards': sorted(cards.values(), key=lambda c: (['place', 'person', 'episode', 'thing'].index(c['kind']), c['title'].lower()))}
os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'data/catalogue.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
k = {}
for c in cards.values(): k[c['kind']] = k.get(c['kind'], 0) + 1
print(k, 'cross-references:', sum(len(c.get('see', [])) for c in cards.values()))
