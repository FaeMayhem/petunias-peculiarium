"""Real scanned materials for the house (21 Dec 2026, Marie: "apply that to every surface that is currently not up to par").

The house's surfaces were built from nine generated textures (tools/materials.py). This fetches a real photo-scanned material for
each from Poly Haven or ambientCG (both CC0) and turns it into the three maps the room builder uses:
  <key>_detail.jpg  the scan's grain, weave and wear as a greyscale detail map: the room builder keeps each material's own colour
                    (the palette Marie approved) and lets the scan darken and lighten it
  <key>_nor.jpg     how light catches the surface (OpenGL normal map), instead of a bump guessed from the detail
  <key>_rough.jpg   where the surface is glossy and where it's dull
Written to tools/materials-real/. Credits for every scan are in tools/materials-real/CREDITS.txt (and go on the house's credits page).
   python3 tools/real_materials.py [key ...]"""
import io, os, sys, json, zipfile, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'materials-real')
# key -> (source, asset, what it is)
SCANS = {
    'woodv':   ('ph', 'dark_wood', 'dark wood with a long vertical grain: panelling, doors, furniture'),
    'wood':    ('ph', 'american_walnut_veneer', 'walnut veneer: small wooden things'),
    'planks':  ('ph', 'old_wood_floor', 'old wide floorboards'),
    'plaster': ('ph', 'painted_plaster_wall', 'painted lime plaster: walls and ceilings'),
    'stone':   ('ph', 'granite_wall', 'granite: sinks, hearths, steps, walls outdoors'),
    'marble':  ('ph', 'marble_01', 'veined marble: mantels and tabletops'),
    'nap':     ('ph', 'velour_velvet', 'velvet: upholstery, curtains, quilts, rugs'),
    # 'damask' stays generated: it's the wallpapers' printed pattern, and a woven scan wipes it out. Real period papers come from Cooper Hewitt
    'scratch': ('acg', 'Metal038', 'worn, scratched metal: brass, iron, copper'),
}

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'peculiarium-house/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()

def fetch_ph(asset):
    files = json.loads(get('https://api.polyhaven.com/files/' + asset))
    def one(kind, fmt):
        return Image.open(io.BytesIO(get(files[kind]['1k'][fmt]['url'])))
    return one('Diffuse', 'jpg'), one('nor_gl', 'png') if 'png' in files['nor_gl']['1k'] else one('nor_gl', 'jpg'), one('Rough', 'jpg')

def fetch_acg(asset):
    z = zipfile.ZipFile(io.BytesIO(get('https://ambientcg.com/get?file=%s_1K-JPG.zip' % asset)))
    pick = lambda tag: Image.open(io.BytesIO(z.read(next(n for n in z.namelist() if tag in n))))
    return pick('_Color'), pick('_NormalGL'), pick('_Roughness')

def detail(img):
    """the scan's light and dark as a detail map centred on mid-grey: the material's own colour stays, the scan adds its grain"""
    a = np.asarray(img.convert('L'), np.float32) / 255.
    a = (a - a.mean()) / (a.std() * 3 + 1e-6)              # about +-1 over the bulk of the picture
    return Image.fromarray(np.clip((a * .5 + .5) * 255, 0, 255).astype(np.uint8))

def main(keys):
    os.makedirs(OUT, exist_ok=True); credits = []
    for k in keys:
        src, asset, what = SCANS[k]
        try: col, nor, rough = fetch_ph(asset) if src == 'ph' else fetch_acg(asset)
        except Exception as e: print('skipped', k, asset, e, flush=True); continue
        detail(col).save(os.path.join(OUT, k + '_detail.jpg'), quality=90)
        nor.convert('RGB').save(os.path.join(OUT, k + '_nor.jpg'), quality=90)
        rough.convert('L').save(os.path.join(OUT, k + '_rough.jpg'), quality=90)
        credits.append('%s: %s (%s), %s, CC0' % (k, asset, what, 'Poly Haven, polyhaven.com/a/' + asset if src == 'ph' else 'ambientCG, ambientcg.com/a/' + asset))
        print('ok', k, asset, flush=True)
    path = os.path.join(OUT, 'CREDITS.txt'); old = open(path).read().splitlines() if os.path.exists(path) else []
    keep = [l for l in old if l.split(':')[0] not in keys]
    open(path, 'w').write('\n'.join(sorted(keep + credits)) + '\n')

if __name__ == '__main__':
    main([a for a in sys.argv[1:] if a in SCANS] or list(SCANS))
