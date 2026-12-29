# a private copy of the one-house page for Marie's phone: the same code and files, without the house's notebook, bar and keys.
# Builds /home/claude/scratch/preview; publish its files to the artifact "Front parlor test copy" (segment 2's), which now holds the house.
import os, re, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; O = '/home/claude/scratch/preview/'
shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'assets/vendor')
for d in ('parlor-baked', 'hall-baked', 'music-baked', 'library-baked', 'map-baked', 'house3d'): shutil.copytree(R + 'assets/' + d, O + 'assets/' + d)
shutil.copytree(R + 'assets/vendor/three', O + 'assets/vendor/three')
for f in ('sky.js', 'sky-stars.js', 'hours.js', 'instruments.js', 'shelves.js'): shutil.copy(R + 'assets/' + f, O + 'assets/' + f)
os.makedirs(O + 'assets/audio'); shutil.copy(R + 'assets/audio/theme-soft.mp3', O + 'assets/audio/theme-soft.mp3')
os.makedirs(O + 'assets/rooms'); [shutil.copy(R + 'assets/rooms/souv-%d.png' % k, O + 'assets/rooms/') for k in range(99) if os.path.exists(R + 'assets/rooms/souv-%d.png' % k)]      # the map room's souvenirs, and the plan chest's maps
shutil.copytree(R + 'images/maps', O + 'images/maps')
h = open(R + 'lab/house.html').read()
h = re.sub(r'<title>.*?</title>', '<title>The house in 3D, test copy</title>\n  <meta name="claude:search" content="A private test copy of a Victorian house in 3D: the front parlor, the front hall, the music room, the library and the map room, joined by real doors. Drag to look round, tap the floor to walk, tap things to hear about them, switch the lamps and slide the gas. A Numbers button measures how fast the device draws it.">', h)
h = h.replace('  <meta name="robots" content="noindex, nofollow">\n', '').replace('  <base href="../">\n', '')
h = re.sub(r'  <script src="assets/(keep|access|curios|fullscreen|bar)\.js[^\n]*\n', '', h)
h = re.sub(r'    <a (data-out )?href[^\n]*\n', '', h)
h = h.replace('The front parlor</span>', 'Test copy</span>').replace('id="pb-straight" data-straighten hidden', 'id="pb-straight" hidden').replace('    <button type="button" id="pb-nb"', '    <button type="button" onclick="document.getElementById(\'pb-straight\').click()">Back to the door</button>\n    <button type="button" id="pb-nb"')
h = re.sub(r'  <link rel="icon"[^\n]*\n', '', h)
h = re.sub(r'    <button type="button" id="pb-note"[^\n]*\n', '', h)
h = h.replace('bottom: 84px', 'bottom: 150px').replace('<script type="module" src="assets/house3d/house.js', '<script>window.__pbOpen = true;</script>\n  <script type="module" src="assets/house3d/house.js')
open(O + 'index.html', 'w').write(h)
n = 0
for d, _, fs in os.walk(O):
    for f in fs: n += os.path.getsize(os.path.join(d, f))
print(sum(len(fs) for _, _, fs in os.walk(O)), 'files,', round(n / 1e6, 1), 'MB')
