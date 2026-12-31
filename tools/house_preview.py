# a private copy of the one-house page for Marie's phone: the same code and files, without the house's notebook, bar and keys.
# Builds /home/claude/scratch/preview; publish its files to the artifact "Front parlor test copy" (segment 2's), which now holds the house.
import os, re, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; O = '/home/claude/scratch/preview/'
shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'assets/vendor')
for d in ('parlor-baked', 'hall-baked', 'music-baked', 'library-baked', 'map-baked', 'land-baked', 'bath-baked', 'wing-baked', 'society-baked', 'attic-baked', 'penelope-baked', 'seance-baked', 'astro-baked', 'occult-baked', 'refuge1871-baked', 'refuge-baked', 'celkitchen-baked', 'kitchen-baked', 'pantry-baked', 'house3d'): shutil.copytree(R + 'assets/' + d, O + 'assets/' + d)
shutil.copytree(R + 'assets/vendor/three', O + 'assets/vendor/three')
for f in ('sky.js', 'sky-stars.js', 'hours.js', 'instruments.js', 'shelves.js', 'penelope.js', 'pirate.js', 'wireless.js', 'turntable.js'): shutil.copy(R + 'assets/' + f, O + 'assets/' + f)
import glob; os.makedirs(O + 'assets/3d'); [shutil.copy(f, O + 'assets/3d/') for f in glob.glob(R + 'assets/3d/ice-*.glb')]
os.makedirs(O + 'assets/audio'); shutil.copy(R + 'assets/audio/theme-soft.mp3', O + 'assets/audio/theme-soft.mp3')
os.makedirs(O + 'assets/rooms'); [shutil.copy(R + 'assets/rooms/' + f, O + 'assets/rooms/') for f in ('bone-skull.png', 'linen-open.webp', 'bath-jar.png', 'bath-snake.png', 'kitchen-tentacle.png', 'icebox-electric-0.webp', 'icebox-electric-1.webp', 'icebox-electric-2.webp', *map(os.path.basename, glob.glob(R + 'assets/rooms/icebox-left-*.webp')))]; [shutil.copy(R + 'assets/rooms/souv-%d.png' % k, O + 'assets/rooms/') for k in range(99) if os.path.exists(R + 'assets/rooms/souv-%d.png' % k)]      # the map room's souvenirs, and the plan chest's maps
shutil.copytree(R + 'images/maps', O + 'images/maps'); os.makedirs(O + 'assets/img', exist_ok=True); shutil.copy(R + 'assets/img/wireless-console.jpg', O + 'assets/img/wireless-console.jpg')
h = open(R + 'lab/house.html').read()
h = re.sub(r'<title>.*?</title>', '<title>The house in 3D, test copy</title>\n  <meta name="claude:search" content="A private test copy of a Victorian house in 3D: the front parlor, the front hall, the music room, the library, the map room, the landing, the bathroom, the Lodger Wing, the Society room, the attic, Penelope\'s room, the séance parlor, the astrology room and the chained case, joined by real doors. Drag to look round, tap the floor to walk, tap things to hear about them, switch the lamps and slide the gas. A Numbers button measures how fast the device draws it.">', h)
h = h.replace('  <meta name="robots" content="noindex, nofollow">\n', '').replace('  <base href="../">\n', '')
h = re.sub(r'  <script src="assets/(keep|access|curios|fullscreen|bar)\.js[^\n]*\n', '', h)
h = re.sub(r'    <a (data-out )?href[^\n]*\n', '', h)
h = h.replace('The front parlor</span>', 'Test copy</span>').replace('id="pb-straight" data-straighten hidden', 'id="pb-straight" hidden').replace('    <button type="button" id="pb-nb"', '    <button type="button" onclick="document.getElementById(\'pb-straight\').click()">Back to the door</button>\n    <button type="button" id="pb-nb"')
h = re.sub(r'  <link rel="icon"[^\n]*\n', '', h)
h = re.sub(r'    <button type="button" id="pb-note"[^\n]*\n', '', h)
h = h.replace('bottom: 84px', 'bottom: 150px').replace('<script type="module" src="assets/house3d/house.js', '<script>window.__pbOpen = true;</script>\n  <script type="module" src="assets/house3d/house.js')
# the sun, tried at any hour (29 Dec): the test copy alone gets a short list of times, since the real sun only comes in by day. Each is the same page with the clock and the weather set.
SUN = [('Now, as it really is', ''), ('Winter, 9:30 a.m.', '2026-12-29T09:30'), ('Winter, 10:30 a.m.', '2026-12-29T10:30'), ('Winter, noon', '2026-12-29T12:00'), ('Winter, 1:30 p.m.', '2026-12-29T13:30'), ('Winter, 2:30 p.m.', '2026-12-29T14:30'),
       ('March, 11 a.m.', '2026-03-20T11:00'), ('March, 3 p.m.', '2026-03-20T15:00'), ('Midsummer, 1 p.m.', '2026-06-21T13:00'), ('Winter noon, half cloud', '2026-12-29T12:00&wx=2,50'), ('Winter noon, overcast', '2026-12-29T12:00&wx=3,100')]
WEST = [('Winter, 1:30 p.m.', '2026-12-29T13:30'), ('Winter, 2:30 p.m.', '2026-12-29T14:30'), ('Winter, 3:15 p.m.', '2026-12-29T15:15'), ('March, 4:30 p.m.', '2026-03-20T16:30'), ('Midsummer, 5 p.m.', '2026-06-21T17:00'), ('Midsummer, 6:30 p.m.', '2026-06-21T18:30')]
EAST = [('Winter, 8:15 a.m.', '2026-12-29T08:15'), ('Winter, 9:15 a.m.', '2026-12-29T09:15'), ('March, 8:30 a.m.', '2026-03-20T08:30'), ('Midsummer, 7:30 a.m.', '2026-06-21T07:30'), ('Midsummer, 9:30 a.m.', '2026-06-21T09:30')]
# A page inside claude.ai can't be given a ?query, so the choice is kept for the tab (sessionStorage) and the page loaded again; the copies of sky.js and house.js read it where they would read the address.
def tries(room, L): return ''.join('<button type="button" data-try="%s">%s</button>' % (('?room=%s&skyt=%s&hourt=%s%s' % (room, t.split('&')[0], t.split('&')[0], '&' + t.split('&')[1] if '&' in t else '&wx=0,0')) if t else '', n) for n, t in L)
OFFICE = [('By day', '2026-12-29T13:00'), ('At night', '2026-12-28T21:00')]      # no door in the test copy leads to these two
KITCHEN = [('Winter, 8:15 a.m.', '2026-12-29T08:15'), ('Winter, 9:15 a.m.', '2026-12-29T09:15'), ('Midday', '2026-12-29T12:30'), ('Afternoon', '2026-12-29T15:00'), ('Evening', '2026-12-29T20:00'), ('After midnight', '2026-12-30T01:00'), ('Saturday supper', '2027-01-02T19:00'), ('Midsummer, 7:30 a.m.', '2026-06-21T07:30'), ('Something up the drain', '2026-12-31T20:00&lodger=drain')]
ICE = [('Beef Wellington', 'wellington', 0), ('Lo mein', 'lomein', 1), ('Stargazy pie', 'stargazy', 2), ('Duck with orange', 'duck', 0), ('Ham bananas', 'bananas', 1), ('Pierogi', 'pierogi', 2), ('Aspic', 'aspic', 0), ('Sushi', 'maki', 1), ('Pickle sandwich', 'sandwich', 2), ('Tamales', 'tamales', 0)]
icebox = ''.join('<button type="button" data-try="?room=kitchen&amp;skyt=2026-12-31T20:00&amp;hourt=2026-12-31T20:00&amp;wx=0,0&amp;ice=%d&amp;left=%s">%s</button>' % (i, k, n) for n, k, i in ICE)
links = '<p>The icebox, with:</p>' + icebox + '<p>Petunia’s kitchen, at:</p>' + tries('kitchen', KITCHEN) + '<p>The library, at:</p>' + tries('library', SUN) + '<p>The landing, at:</p>' + tries('land', WEST) + '<p>Penelope’s room, at:</p>' + tries('penelope', SUN[1:9]) + '<p>The astrology room, at:</p>' + tries('astro', EAST) + '<p>The bathroom, at:</p>' + tries('bath', WEST) + '<p>Petunia’s office, 1871:</p>' + tries('refuge1871', OFFICE) + '<p>Her office today:</p>' + tries('refuge', OFFICE) + '<p>Celandine’s kitchen, 1871, at:</p>' + tries('celkitchen', OFFICE[1:] + EAST + [('Winter morning, overcast', '2026-12-29T09:15&wx=3,100')])
h = re.sub(r'<head>', '<head>\n  <script>try { window.__pbQ = sessionStorage.getItem("pec-try") || ""; } catch (e) { window.__pbQ = ""; }</script>', h, 1); assert '__pbQ' in h
h = h.replace('</body>', '<details id="suntry"><summary>Try the icebox, or the sun</summary>' + links + '</details>\n<style>#suntry{position:fixed;top:6px;right:8px;z-index:60;background:rgba(20,14,12,.9);color:#eadfc8;border:1px solid #6b5a3c;border-radius:8px;padding:6px 10px;font:15px/1.3 Georgia,serif;max-width:230px;max-height:70vh;overflow:auto}#suntry summary{cursor:pointer;padding:4px 0}#suntry p{margin:6px 0 2px}#suntry button{display:block;width:100%;text-align:left;background:none;border:0;border-top:1px solid #3a2f22;color:#f1d9a0;padding:9px 0;font:inherit;cursor:pointer}#suntry button.on{color:#fff;font-weight:bold}</style>\n'
  '<script>document.querySelectorAll("#suntry button").forEach(function (b) { if ((window.__pbQ || "") === b.dataset.try) { b.className = "on"; if (b.dataset.try) document.querySelector("#suntry summary").textContent = "Sun: " + b.textContent; } b.onclick = function () { try { if (b.dataset.try) sessionStorage.setItem("pec-try", b.dataset.try); else sessionStorage.removeItem("pec-try"); } catch (e) {} location.reload(); }; });</script>\n</body>')
for f in ('assets/sky.js', 'assets/house3d/house.js'):
    t = open(O + f, encoding='utf-8').read()
    if f.endswith('house.js'): assert "may: r => curator ||" in t; t = t.replace("may: r => curator ||", "may: r => ['society', 'penelope', 'astro', 'occult', 'refuge', 'refuge1871', 'celkitchen'].includes(r) || curator ||")      # in the test copy the members' plate and the red door open for whoever has the copy
    assert 'location.search' in t; open(O + f, 'w', encoding='utf-8').write(t.replace('location.search', '(window.__pbQ || location.search)'))
open(O + 'index.html', 'w').write(h)
n = 0
for d, _, fs in os.walk(O):
    for f in fs: n += os.path.getsize(os.path.join(d, f))
print(sum(len(fs) for _, _, fs in os.walk(O)), 'files,', round(n / 1e6, 1), 'MB')
