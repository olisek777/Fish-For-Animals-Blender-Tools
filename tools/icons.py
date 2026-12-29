# Packs the menu pictures into a few atlases the game can read without any upload (same text format as the maps: Z + base64 + zstd).
#   "<Blender python>" -I tools/icons.py [sheet]      sheet: only draws build/icons/sheet.jpg
# Sources: build/icons/raw (blender/icons.py), Fish_Animated_V4/Previews (the 32 new fish), Modele_V43/Ryby/Ikony (the species of V4.3), build/icons/zones (pictures taken in the game).
import sys, os, subprocess, glob, struct, base64, json
import numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW = os.path.join(ROOT, 'build', 'icons', 'raw'); ZONES = os.path.join(ROOT, 'build', 'icons', 'zones'); V4 = os.path.join(os.path.dirname(ROOT), 'Fish_Animated_V4', 'Previews'); GUI = os.path.join(ROOT, 'assets', 'gui')
def load(p):
    head = open(p, 'rb').read(24)
    if head[:4] == b'\x89PNG': w, h = struct.unpack('>II', head[16:24])
    else: w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[:2])
    raw = subprocess.run(['ffmpeg', '-v', 'fatal', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout; return np.frombuffer(raw, np.uint8).reshape(h, w, 4).astype(np.float32)/255
def shrink(a, w, h):  # area average, on light and coverage
    def axis(a, n):
        m = a.shape[0]; edge = np.linspace(0, m, n+1); c = np.concatenate([np.zeros((1,)+a.shape[1:]), np.cumsum(a, 0)]); i = np.minimum(edge.astype(int), m-1); f = (edge-i).reshape((-1,)+(1,)*(a.ndim-1)); q = c[i]+(c[i+1]-c[i])*f; return (q[1:]-q[:-1])*n/m
    return axis(axis(a, h).swapaxes(0, 1), w).swapaxes(0, 1)
def fit(a, size, pad=3):  # cut to the figure, keep its shape, centre it
    ys, xs = np.nonzero(a[..., 3] > .02); a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]; h, w = a.shape[:2]; k = (size-2*pad)/max(w, h); W, H = max(1, round(w*k)), max(1, round(h*k)); q = shrink(np.concatenate([a[..., :3]*a[..., 3:], a[..., 3:]], -1), W, H)
    # the smaller copy gets a touch of its lost edge back
    out = np.zeros((size, size, 4)); y, x = (size-H)//2, (size-W)//2; out[y:y+H, x:x+W] = q; al = np.maximum(out[..., 3:], 1e-4); rgb = out[..., :3]/al; soft = (np.roll(rgb, 1, 0)+np.roll(rgb, -1, 0)+np.roll(rgb, 1, 1)+np.roll(rgb, -1, 1))/4; inside = (out[..., 3:] > .98) & (np.roll(out[..., 3:], 1, 0) > .98) & (np.roll(out[..., 3:], -1, 0) > .98) & (np.roll(out[..., 3:], 1, 1) > .98) & (np.roll(out[..., 3:], -1, 1) > .98); rgb = np.where(inside, rgb+(rgb-soft)*.45, rgb)
    # colour runs on under the edge, so a scaled picture has no dark rim
    fill, have = rgb*(out[..., 3:] > .02), (out[..., 3:] > .02).astype(float)
    for _ in range(3): s = sum(np.roll(fill*have, d, x) for d in (1, -1) for x in (0, 1)); n = sum(np.roll(have, d, x) for d in (1, -1) for x in (0, 1)); fill = np.where(have > 0, fill, s/np.maximum(n, 1)); have = np.maximum(have, (n > 0))
    return np.concatenate([np.clip(fill, 0, 1), np.clip(out[..., 3:], 0, 1)], -1)
THINGS = ('Float', 'Title', 'Coins', 'Spot', 'Tide', 'Ring')
def species():
    d = {}
    for p in sorted(glob.glob(os.path.join(RAW, '*.png'))):
        n = os.path.basename(p)[:-4]
        if '_' not in n and n not in THINGS: d[n] = p
    for p in sorted(glob.glob(os.path.join(V4, 'ffa4_*_ikona.png'))): d[os.path.basename(p)[:8]] = p
    return d
def shoal():  # the species of V4.3, by biome; a sheet stays within 1024 pixels
    q = sorted(glob.glob(os.path.join(os.path.dirname(ROOT), 'Modele_V43', 'Ryby', 'Ikony', 'ffb*.png'))); q = [(os.path.basename(p)[:-4], p) for p in q]; cut = [q[i:i+64] for i in range(0, len(q), 64)]
    return {f'Shoal{i+1}': pack(dict(c), 128, 8) for i, c in enumerate(cut)}
def gear():
    d = {}
    for p in sorted(glob.glob(os.path.join(RAW, '*.png'))):
        n = os.path.basename(p)[:-4]
        if ('_' in n or n in THINGS) and not n.startswith('Item_') and n not in ('Rod_Copperwheel', 'Rod_Lantern'): d[n] = p
    return d
def scales():  # one tile of fish scales, white on nothing: it is laid over slabs of every colour and repeats without a seam
    n, k = 64, 4; m = n*k; y, x = np.mgrid[0:m, 0:m]/m; best = np.zeros((m, m)); r = .25
    for row in range(-1, 5):  # lower rows lie over the upper ones
        for col in range(-1, 3):
            cx, cy = (col+(.5 if row % 2 else 0))*.5+.25, row*.25; d = np.hypot((x-cx+.5) % 1-.5, y-cy); on = (d < r) & (y >= cy-.001); best = np.where(on, .16+.84*np.clip((d/r-.62)/.3, 0, 1)*np.clip((1-d/r)/.06, 0, 1)+.2*np.clip(1-(y-cy)/r, 0, 1), best)
    a = np.ones((n, n, 4)); a[..., 3] = np.clip(best, 0, 1).reshape(n, k, n, k).mean((1, 3)); return a, {}
def pack(d, size, cols):
    names = list(d); rows = -(-len(names)//cols); a = np.zeros((rows*size, cols*size, 4), np.float32); at = {}
    with ThreadPoolExecutor(14) as pool: pics = list(pool.map(lambda n: fit(load(d[n]), size), names))
    for i, n in enumerate(names): y, x = i//cols*size, i % cols*size; a[y:y+size, x:x+size] = pics[i]; at[n] = (x, y, size, size)
    return a, at
def cards():
    names = [f'Zone{i}' for i in range(1, 11)]; W, H = 336, 210; a = np.zeros((4*H, 3*W, 4), np.float32); at = {}
    for i, n in enumerate(names):
        p = os.path.join(ZONES, n+'.jpg')
        if not os.path.exists(p): continue
        q = load(p); h, w = q.shape[:2]; y, x = i//3*H, i % 3*W; a[y:y+H, x:x+W] = shrink(q, W, H); a[y:y+H, x:x+W, 3] = 1; at[n] = (x, y, W, H)
    return a, at
def write(name, a):
    import zstandard
    h, w = a.shape[:2]; q = np.round(a*255).astype(np.uint8); q[..., :3] = np.minimum(q[..., :3].astype(int)+2, 255) & 0xFC; q[q[..., 3] == 0] = 0; b = struct.pack('<HH', w, h)+q.tobytes(); t = 'Z'+base64.b64encode(zstandard.ZstdCompressor(level=19).compress(b)).decode()
    for p in glob.glob(os.path.join(GUI, name+'.txt'))+glob.glob(os.path.join(GUI, name+'~*.txt')): os.remove(p)
    parts = [t[i:i+190000] for i in range(0, len(t), 190000)]
    for i, s in enumerate(parts): open(os.path.join(GUI, name+('' if i == 0 else f'~{i+1}')+'.txt'), 'w', newline='').write(s)
    print(name, f'{w}x{h}', len(t)//1024, 'KB', len(parts), 'parts')
def picture(a, path, k=1):
    bg = np.array((19, 60, 86))/255; q = a[..., :3]*a[..., 3:]+bg*(1-a[..., 3:]); q = (np.clip(q, 0, 1)*255).astype(np.uint8); h, w = q.shape[:2]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-', '-vf', f'scale={int(w*k)}:-2', '-q:v', '2', path], input=q.tobytes())
if __name__ == '__main__':
    A = {'Fish': pack(species(), 128, 8), **shoal(), 'Gear': pack(gear(), 128, 8), 'Scales': scales(), 'Shores': cards()}; out = os.path.join(ROOT, 'build', 'icons')
    for n, (a, at) in A.items(): picture(a, os.path.join(out, n+'.jpg'))
    if 'sheet' not in sys.argv:
        os.makedirs(GUI, exist_ok=True)
        for n, (a, at) in A.items(): write(n, a)
        rows = ['\t'+f'{n} = {{ "{s}", {x}, {y}, {w}, {h} }},' for s, (a, at) in A.items() for n, (x, y, w, h) in at.items()]
        open(os.path.join(ROOT, 'src', 'client', 'PictureIndex.luau'), 'w', newline='\n').write('--!strict\n-- Written by tools/icons.py: where each menu picture lies (atlas, x, y, width, height).\nreturn {\n'+'\n'.join(rows)+'\n} :: { [string]: { any } }\n'); print(len(rows), 'pictures')
