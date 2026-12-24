# Turns the renders into web pictures. python pack.py <folder with renders> <output folder>
# A part (record, arm) is stored only where it differs from the picture without it, so its real shadow comes along.
import sys, json, subprocess, os
import numpy as np
SRC, OUT = sys.argv[1] + '/', sys.argv[2] + '/'
os.makedirs(OUT, exist_ok=True)

def load(name):
    w, h = map(int, subprocess.check_output(['magick', 'identify', '-format', '%w %h', SRC + name + '.png']).split())
    raw = subprocess.check_output(['magick', SRC + name + '.png', '-depth', '8', 'rgb:-'])
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)

def save(a, name, q):
    h, w = a.shape[:2]
    subprocess.run(['magick', '-size', f'{w}x{h}', '-depth', '8', 'rgba:-', '-quality', str(q), '-define', 'webp:method=6', '-define', 'webp:alpha-quality=80', OUT + name + '.webp'], input=a.clip(0, 255).astype(np.uint8).tobytes(), check=True)

def blur(a):
    p = np.pad(a, 1, mode='edge')
    return sum(p[1+j:p.shape[0]-1+j, 1+i:p.shape[1]-1+i] for j in (-1, 0, 1) for i in (-1, 0, 1)) / 9

def diff(a, b):
    d = blur(np.abs(a - b).max(2))
    al = np.clip((d - 2.5) / 7, 0, 1)
    ys, xs = np.where(al > .25)
    y0, y1, x0, x1 = max(0, ys.min() - 3), ys.max() + 4, max(0, xs.min() - 3), xs.max() + 4
    return np.dstack([a, al * 255])[y0:y1, x0:x1], x0, y0

info = {}
for mode, scale in (('wide', 1.8), ('tall', 2.7)):
    subprocess.run(['magick', SRC + mode + '-base.png', '-resize', '2160x', '-quality', '80', '-define', 'webp:method=6', OUT + mode + '-tallcrop.webp'], check=True) if mode == 'wide' else None
    crop = ['-gravity', 'center', '-crop', '2592x1620+0+0', '+repage'] if mode == 'wide' else []
    subprocess.run(['magick', SRC + mode + '-base.png', *crop, '-quality', '86', '-define', 'webp:method=6', OUT + mode + '.webp'], check=True)
    empty, rec = load(mode + '-empty'), load(mode + '-record')
    im, x, y = diff(rec, empty)
    save(im, mode + '-record', 84)
    m = {'record': [int(x), int(y), im.shape[1], im.shape[0]], 'arm': []}
    parts = [diff(load(f'{mode}-arm{i:02d}'), rec) for i in range(13)]
    W = max(p[0].shape[1] for p in parts); H = sum(p[0].shape[0] for p in parts)
    sheet = np.zeros((H, W, 4), np.float32); top = 0
    for p, x, y in parts:
        h, w = p.shape[:2]; sheet[top:top+h, :w] = p; m['arm'].append([int(x), int(y), int(w), int(h), top]); top += h
    save(sheet, mode + '-arm', 82)
    m['sheet'] = [W, H]; m['scale'] = scale; info[mode] = m
subprocess.run(['magick', SRC + 'wide-disc.png', '-resize', '480x480', '-quality', '84', OUT + 'disc.webp'], check=True)
os.rename(OUT + 'wide-tallcrop.webp', OUT + 'wide-more.webp')
open(OUT + 'parts.js', 'w').write('window.PARTS=' + json.dumps(info, separators=(',', ':')) + ';\n')
print(json.dumps(info)[:600])
