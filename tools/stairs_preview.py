# A small private copy of the one-house page for Marie's phone, with only the parlor, the hall, the stairs and the landing: the walked stairs and the opening window, to try (1 Jan 2027).
# It is tools/house_preview.py with fewer rooms and its own list of hours; builds /home/claude/scratch/preview-stairs. Publish its files to the artifact "The stairs, test copy",
# NOT to "The house in 3D, test copy": that one holds other chats' work.
import os, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'house_preview.py'), encoding='utf-8').read()
def swap(a, b, regex=False):
    global src
    n = len(re.findall(a, src, re.S)) if regex else src.count(a); assert n == 1, (n, a[:60]); src = re.sub(a, lambda m: b, src, flags=re.S) if regex else src.replace(a, b)
swap("O = '/home/claude/scratch/preview/'", "O = '/home/claude/scratch/preview-stairs/'")
swap(r"for d in \('parlor-baked'.*?'house3d'\):", "for d in ('parlor-baked', 'hall-baked', 'stairs-baked', 'land-baked', 'house3d'):", True)
swap("<title>The house in 3D, test copy</title>", "<title>Stairs and windows, test copy</title>")
swap(r'content="A private test copy of a Victorian house in 3D:.*?measures how fast the device draws it\.">', 'content="A private test copy of part of a Victorian house in 3D: the front parlor, the front hall, the main stairs and the landing. Tap the stairs to climb them and watch yourself go up, flight by flight, with no dark between floors. In the parlor, tap the street window to raise its sash and let the wind move the curtains. Drag to look round, switch the lamps. A Numbers button measures how fast the device draws it.">', True)
swap(r"links = '<p>The kitchen table:</p>'.*?\n", "links = '<p>The parlor’s window (tap it to open), in:</p>' + tries('parlor', [('A light breeze, 5 mph', '2026-12-29T13:00&wx=0,0,0,5,0'), ('A fair breeze, 14 mph', '2026-12-29T13:00&wx=0,0,0,14,0'), ('A stiff wind, 25 mph', '2026-12-29T13:00&wx=0,0,0,25,20'), ('A gale, 45 mph', '2026-12-29T13:00&wx=3,100,0,45,350'), ('A wind across the window, 20 mph', '2026-12-29T13:00&wx=0,0,0,20,90'), ('In the lee: 30 mph from the south', '2026-12-29T13:00&wx=0,0,0,30,180'), ('A gale at night', '2026-12-28T22:00&wx=3,100,0,45,0'), ('October, a stiff wind: leaves', '2026-10-20T15:00&wx=0,20,0,30,10'), ('October, a gale: leaves', '2026-10-20T15:00&wx=3,100,0,45,0'), ('May, a stiff wind: green leaves', '2026-05-05T15:00&wx=0,20,0,30,0'), ('January, snowing, 18 mph', '2027-01-10T15:00&wx=73,100,5,18,0'), ('Rain on a 20 mph wind, October', '2026-10-20T15:00&wx=63,100,0,20,10'), ('Heavy rain, hardly any wind', '2026-06-10T15:00&wx=65,100,0,3,0'), ('A thunderstorm at night', '2026-07-20T22:30&wx=95,100,0,26,0'), ('A thunderstorm by day, a gale', '2026-07-20T16:00&wx=95,100,0,42,0')]) + '<p>Start in the hall, at:</p>' + tries('hall', [('Evening, lamps lit', '2026-12-28T21:00'), ('Winter, 1:30 p.m.', '2026-12-29T13:30'), ('After midnight', '2026-12-30T01:30')]) + '<p>Start on the landing, at:</p>' + tries('land', [('Evening, lamps lit', '2026-12-28T21:00'), ('Winter, 2:30 p.m.', '2026-12-29T14:30')]) + '<p>Start on the half-landing:</p>' + tries('stairs&from=half', [('Evening', '2026-12-28T21:00'), ('Winter, noon', '2026-12-29T12:00')])\n", True)
swap("<summary>Try the food, or the sun</summary>", "<summary>Start somewhere else, or set the wind</summary>")
swap('sessionStorage.getItem("pec-try") || ""; } catch (e) { window.__pbQ = ""; }', 'sessionStorage.getItem("pec-try") || "?room=hall"; } catch (e) { window.__pbQ = "?room=hall"; }')      # this copy has no parlor: it opens in the hall
exec(compile(src, 'house_preview.py', 'exec'))
# this copy has no kitchen, map room or library: leave their pictures, models and sounds out
import shutil, glob
for d in ('images', 'assets/3d', 'assets/audio', 'assets/img'): shutil.rmtree(O + d, ignore_errors=True)
for f in glob.glob(O + 'assets/rooms/souv-*') + glob.glob(O + 'assets/rooms/icebox-*') + glob.glob(O + 'assets/rooms/kitchen-*') + glob.glob(O + 'assets/rooms/bath-*'): os.remove(f)
for f in glob.glob(O + 'assets/*-baked/flat-*.webp'): os.remove(f)                    # the still pictures for devices without 3D: not needed to try the stairs
n = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(O) for f in fs); print('the stairs copy:', sum(len(fs) for _, _, fs in os.walk(O)), 'files,', round(n / 1e6, 1), 'MB')
