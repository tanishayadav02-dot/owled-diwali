"""Region satellite texture: Sentinel-2 detail (ESA WorldCover 2021 composite) with NASA Blue Marble colour.
usage: build_texture.py blue_marble.jpg cache_dir ne_dir out.jpg"""
import os, sys
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='5', GDAL_HTTP_RETRY_DELAY='2', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
import numpy as np, rasterio, shapefile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
W, E, S, N, PPD = 66, 110, 5, 36, 180     # must match REGION in map.js
bm_path, cache, ne, out = sys.argv[1:5]
os.makedirs(cache, exist_ok=True)
URL = '/vsicurl/https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N{0:02d}/ESA_WorldCover_10m_2021_v200_N{0:02d}E{1:03d}_S2RGBNIR.tif'

def tile(a):
    lat, lon = a; f = f'{cache}/{lat}_{lon}.npy'
    if os.path.exists(f): return a, np.load(f)
    for k in range(3):
        try:
            with rasterio.open(URL.format(lat, lon)) as d:
                x = d.read([1, 2, 3], out_shape=(3, PPD, PPD), resampling=rasterio.enums.Resampling.average)
            np.save(f, x); return a, x
        except rasterio.errors.RasterioIOError as e:
            if '404' in str(e) or 'not recognized' in str(e) or 'does not exist' in str(e): return a, None
            err = e
    print('FAILED', a, err); return a, None

s2 = np.zeros(((N-S)*PPD, (E-W)*PPD, 3), np.float32); n = 0
with ThreadPoolExecutor(24) as ex:
    for (lat, lon), x in ex.map(tile, [(la, lo) for la in range(S, N) for lo in range(W, E)]):
        if x is not None:
            n += 1; s2[(N-1-lat)*PPD:(N-lat)*PPD, (lon-W)*PPD:(lon-W+1)*PPD] = x.transpose(1, 2, 0)
print('tiles', n, 'of', (N-S)*(E-W), flush=True)
bm = Image.open(bm_path).convert('RGB'); k = bm.width/360
bm = np.asarray(bm.resize((s2.shape[1], s2.shape[0]), Image.BICUBIC, box=((W+180)*k, (90-N)*k, (E+180)*k, (90-S)*k)), np.float32)/255
# the composite also covers squares of sea, so cut it to the real coastline
lm = Image.new('L', (s2.shape[1], s2.shape[0])); dr = ImageDraw.Draw(lm)
for f in ('ne_10m_land', 'ne_10m_minor_islands'):
    for g in shapefile.Reader(f'{ne}/{f}.zip').iterShapes():
        ps = list(g.parts) + [len(g.points)]
        for i, j in zip(ps, ps[1:]):
            q = np.array(g.points[i:j])
            if q[:, 0].max() < W or q[:, 0].min() > E or q[:, 1].max() < S or q[:, 1].min() > N: continue
            hole = ((q[1:, 0]-q[:-1, 0])*(q[1:, 1]+q[:-1, 1])).sum() < 0
            dr.polygon([((x-W)*PPD, (N-y)*PPD) for x, y in q], fill=0 if hole else 255)
land = np.asarray(lm) > 0
mask = (land & (s2.min(2) > 0)).astype(np.float32)
# Blue Marble is coarse: rebuild the sea near the coast from sea pixels only, so no land colour smears into it
def fill(img, m, sg):
    w = gaussian_filter(m, sg) + 1e-5
    return np.dstack([gaussian_filter(img[..., c]*m, sg)/w for c in range(3)])
core = 1 - (gaussian_filter(land.astype(np.float32), 9) > .02).astype(np.float32)
far = gaussian_filter(core, 8)[..., None]
sea = fill(bm, core, 30)
sea = sea*(1-far) + bm*far
no_s2_land = (land & (mask == 0))[..., None]
base = np.where(no_s2_land, bm, sea)
s = np.clip(s2/3500, 0, 2)**(1/1.6)
sig = 0.28*PPD
wm = gaussian_filter(mask, sig) + 1e-4
res = np.empty_like(bm)
for c in range(3):                         # swap S2's low frequencies for Blue Marble's
    lo_s = gaussian_filter(s[..., c]*mask, sig)/wm
    lo_b = gaussian_filter(bm[..., c]*mask, sig)/wm
    res[..., c] = lo_b*np.clip(s[..., c]/np.maximum(lo_s, .02), .35, 2.2)
a = gaussian_filter(mask, 1.2); a = np.clip((a-.5)*2, 0, 1)[..., None]
im = np.clip(res*a + base*(1-a), 0, 1)
Image.fromarray((im*255).astype(np.uint8)).save(out, quality=84, optimize=True)
print(out, os.path.getsize(out)/1e6, 'MB')
