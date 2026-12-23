"""The map room globe's map (23 Dec 2026): an old varnished globe, drawn here from Natural Earth's coastlines (public domain,
naturalearthdata.com, via geopandas' bundled copy). Equirectangular, for a UV sphere. Aged ocean, parchment land, coastline
hatching, a graticule every 15 degrees, the equator and the tropics.
   python3 tools/globe_map.py   ->  tools/room3d-art/globe-map.jpg"""
import os, random
import numpy as np, geopandas as gpd
from PIL import Image, ImageDraw, ImageFilter
W, H = 2048, 1024
def xy(lon, lat): return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)
im = Image.new('RGB', (W, H), (176, 150, 104)); d = ImageDraw.Draw(im)
import warnings; warnings.filterwarnings('ignore')
world = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
polys = []
land = world.geometry.buffer(0).unary_union          # one landmass outline, no modern borders: the globe is older than most of them
for p in (land.geoms if land.geom_type == 'MultiPolygon' else [land]): polys.append([xy(*c) for c in p.exterior.coords])
# a coastal wash: the ocean darkens a little near the shore, as engraved globes were shaded
wash = Image.new('L', (W, H), 0); dw = ImageDraw.Draw(wash)
for pts in polys: dw.polygon(pts, fill=255); dw.line(pts + [pts[0]], fill=255, width=18)
wash = wash.filter(ImageFilter.GaussianBlur(10))
ocean = np.array(im, np.float32); k = (np.array(wash, np.float32) / 255)[..., None]
ocean = ocean * (1 - .22 * k)
im = Image.fromarray(ocean.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
rnd = random.Random(3)
cols = [(226, 206, 160), (214, 190, 140), (222, 196, 150), (205, 188, 150), (230, 214, 172)]
for pts in polys: d.polygon(pts, fill=rnd.choice(cols)); d.line(pts + [pts[0]], fill=(92, 62, 36), width=2)
for lon in range(-180, 181, 15): d.line([xy(lon, 90), xy(lon, -90)], fill=(110, 82, 52), width=1)
for lat in range(-75, 76, 15): d.line([xy(-180, lat), xy(180, lat)], fill=(110, 82, 52), width=1)
for lat, w_ in ((0, 3), (23.44, 1), (-23.44, 1)): d.line([xy(-180, lat), xy(180, lat)], fill=(130, 40, 30), width=w_)
# age: varnish yellowing, foxing, a little grime toward the poles
a = np.array(im, np.float32); yy = np.linspace(-1, 1, H)[:, None, None]
a *= 1 - .18 * np.abs(yy) ** 3; a[..., 2] *= .9
n = np.random.default_rng(4).normal(0, 6, (H, W, 1)); a += n
im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for _ in range(220):
    x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 6); d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 112, 70))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room3d-art', 'globe-map.jpg'); im.save(out, quality=88); print(out)
