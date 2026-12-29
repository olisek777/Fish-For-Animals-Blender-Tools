# Packs the photographs of the title screen (taken in the game, see build/v42/tytul.sh) into short texts for ReplicatedFirst.
#   "<Blender python>" -I tools/photo.py
# Same idea as JPEG: 8x8 cosine blocks, brightness in full and colour in half size, rounded coefficients, then zstd. First.Photo reads it.
#   head  <HHB>: width, height, planes (3 = Y Cb Cr, 4 = the same and A); then two tables of KEEP bytes (rounding steps), then for every
#   plane and every kept coefficient the values of all its blocks in one run, one signed byte each (the first one as a difference).
import os, subprocess, struct, base64, glob, sys
import numpy as np, zstandard
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'src', 'first', 'photos'); FILM = os.path.join(ROOT, 'build', 'film')
ICONS = os.path.join(os.path.dirname(ROOT), 'Fish_Animated_V4', 'Previews')
FISH = {'Tropical': 'ffa4_a08', 'Sunset': 'ffa4_d04', 'Galaxy': 'ffa4_c08', 'Thunder': 'ffa4_c04', 'Frozen': 'ffa4_d07', 'Sakura': 'ffa4_b05'}
KEEP = 36
ZIG = sorted(range(64), key=lambda i: (i//8+i % 8, (i//8 if (i//8+i % 8) % 2 else i % 8)))[:KEEP]
C = np.array([[np.cos((2*x+1)*u*np.pi/16)*(np.sqrt(1/8) if u == 0 else .5) for x in range(8)] for u in range(8)])
def table(k): return np.array([max(8 if n == 0 else 1, min(255, round(k*(1.0+.42*(z//8+z % 8)**1.25)))) for n, z in enumerate(ZIG)])
def load(p, w, h, alpha):
    raw = subprocess.run(['ffmpeg', '-v', 'fatal', '-i', p, '-vf', f'scale={w}:{h}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgba' if alpha else 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4 if alpha else 3).astype(float)
def blocks(p):
    h, w = p.shape; p = np.pad(p, ((0, -h % 8), (0, -w % 8)), mode='edge'); H, W = p.shape
    return p.reshape(H//8, 8, W//8, 8).swapaxes(1, 2).reshape(-1, 8, 8), H, W
def pack(name, a, ky, kc, ka=9):
    h, w = a.shape[:2]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = .299*r+.587*g+.114*b; planes = [(y-128, ky)]
    for c in ((b-y)*.564, (r-y)*.713): planes.append((c.reshape(h//2, 2, w//2, 2).mean((1, 3)), kc))
    if a.shape[2] == 4: planes.append((a[..., 3]-128, ka))
    tabs = [table(k) for k in (ky, kc, ka)]; out = [struct.pack('<HHB', w, h, len(planes))]+[t.astype(np.uint8).tobytes() for t in tabs]; back = []
    for i, (p, k) in enumerate(planes):
        t = tabs[0 if i == 0 else 1 if i < 3 else 2]; q, H, W = blocks(p); f = (C @ q @ C.T).reshape(-1, 64)[:, ZIG]; v = np.clip(np.round(f/t), -127, 127).astype(int)
        dc = np.diff(v[:, 0], prepend=0); dc = ((dc+128) % 256)-128
        out.append(dc.astype(np.int8).tobytes()); out += [v[:, n].astype(np.int8).tobytes() for n in range(1, KEEP)]
        full = np.zeros((len(v), 64)); full[:, ZIG] = v*t; d = C.T @ full.reshape(-1, 8, 8) @ C; back.append(d.reshape(H//8, W//8, 8, 8).swapaxes(1, 2).reshape(H, W)[:p.shape[0], :p.shape[1]])
    raw = b''.join(out); text = base64.b64encode(zstandard.ZstdCompressor(level=22).compress(raw)).decode(); open(os.path.join(OUT, name+'.txt'), 'w', newline='').write(text)
    up = lambda p: p.repeat(2, 0).repeat(2, 1); Y, B, R = back[0]+128, up(back[1]), up(back[2]); rgb = np.stack([Y+1.402*R, Y-.344*B-.714*R, Y+1.772*B], -1)
    if len(back) > 3: m = np.clip((back[3]+128)/255, 0, 1)[..., None]; rgb = rgb*m+np.array([60, 120, 190])*(1-m)
    rgb = np.clip(rgb, 0, 255).astype(np.uint8); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-', os.path.join(FILM, f'photo_{name}.png')], input=rgb.tobytes())
    print(name, f'{w}x{h}', len(text)//1024, 'KB', 'text')
def fish(p, W=288):
    a = load(p, 512, 512, True); m = a[..., 3] > 6; ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
    w = W-W % 16; h = int(round(w*(y1-y0)/(x1-x0)/16))*16; tmp = subprocess.run(['ffmpeg', '-v', 'fatal', '-i', p, '-vf', f'scale=512:512,crop={x1-x0}:{y1-y0}:{x0}:{y0},scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout
    a = np.frombuffer(tmp, np.uint8).reshape(h, w, 4).astype(float); have = (a[..., 3] > 200).astype(float); fill = a[..., :3]*have[..., None]
    for _ in range(60):  # the colour runs on outside the body, so its edge stays clean
        n = sum(np.roll(have, d, x) for d in (1, -1) for x in (0, 1)); s = sum(np.roll(fill*have[..., None], d, x) for d in (1, -1) for x in (0, 1)); fill = np.where(have[..., None] > 0, fill, s/np.maximum(n, 1)[..., None]); have = np.maximum(have, (n > 0).astype(float))
    fill = np.where(have[..., None] > 0, fill, fill[have > 0].mean(0)); return np.concatenate([fill, a[..., 3:]], -1)
for v, sp in FISH.items():
    pack(v, load(os.path.join(FILM, f'ph_{v}.png'), 784, 368, False), 11, 16)
    if os.path.exists(os.path.join(FILM, f'pt_{v}.png')): pack(v+'Tall', load(os.path.join(FILM, f'pt_{v}.png'), 240, 520, False), 11, 16)
    pack(v+'Fish', fish(glob.glob(os.path.join(ICONS, sp+'_*_ikona.png'))[0]), 9, 13)
