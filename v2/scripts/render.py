# Compositor: per-layer sub-pixel camera (nearest x8 then box filter), grade, bloom, vignette, grain -> ffmpeg.
import sys, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, '/home/user/ext/danielwh2_sprite-stacking/repo/skills/sprite-stacking/scripts')
from pix import clamp, BAYER4
import shots as SH

OW, OH, FPS = 1920, 1080, 30
BUILD = Path(sys.argv[1]); OUT = sys.argv[2]
sched = json.load(open(BUILD / 'schedule.json'))
cues = json.load(open(BUILD / 'cues.json'))
TOTAL = cues['total']
st = {l['id']: l['start'] for l in sched}
S10, S11, S12 = cues['s10'], cues['face'], cues['s12']
SHOTS = [(0.0, 2.2, lambda t: SH.s1(t)), (2.2, 4.0, lambda t: SH.s2(t)), (4.0, 7.2, lambda t: SH.s3(t)),
         (7.2, 10.0, lambda t: SH.s4(t)), (10.0, 12.3, lambda t: SH.s5(t)), (12.3, 14.72, lambda t: SH.s6(t)),
         (14.72, 18.32, lambda t: SH.s7(t)), (18.32, 20.6, lambda t: SH.s8(t)), (20.6, S10, lambda t: SH.s9(t)),
         (S10, S11, lambda t: SH.s10(t, [c - S10 for c in cues['names']])), (S11, S12, lambda t: SH.s11(t)),
         (S12, TOTAL, lambda t: SH.s12(t, TOTAL - S12))]

yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = (1 - 0.38 * np.clip(((xx - OW / 2) / (OW / 2)) ** 2 + ((yy - OH / 2) / (OH / 2)) ** 2 - 0.25, 0, 1) ** 1.3)[..., None]
SCAN = np.ones((OH, 1, 1), np.float32); SCAN[::4] = 0.86; SCAN[1::4] = 0.93

def place(layer, cam):
    img, p, ox, oy = layer
    cx, cy, z = cam
    sx, sy = cx * p + ox, cy * p + oy
    hw, hh = 240 / z, 135 / z
    x0, y0, x1, y1 = sx - hw, sy - hh, sx + hw, sy + hh
    ix0, iy0 = math.floor(x0) - 1, math.floor(y0) - 1
    ix1, iy1 = math.ceil(x1) + 1, math.ceil(y1) + 1
    crop = img.crop((ix0, iy0, ix1, iy1))            # PIL pads outside with transparent
    S = 8 if z <= 2 else 16
    big = crop.resize((crop.width * S, crop.height * S), Image.NEAREST)
    box = ((x0 - ix0) * S, (y0 - iy0) * S, (x1 - ix0) * S, (y1 - iy0) * S)
    return big.resize((OW, OH), Image.BOX, box=box)

def frame(i):
    t = i / FPS
    for k, (a, b, fn) in enumerate(SHOTS):
        if a <= t < b or (k == len(SHOTS) - 1 and t >= a):
            sh = fn(t - a); break
    out = Image.new('RGBA', (OW, OH), (0, 0, 0, 255))
    for L in sh['layers']: out.alpha_composite(place(L, sh['cam']))
    ui = Image.new('RGBA', (480, 270), (0, 0, 0, 0))
    for im, x, y in sh.get('ui', []):
        if im is not None: ui.alpha_composite(im, (int(x), int(y)))
    lb = sh.get('letterbox', 0)
    if lb:
        bar = Image.new('RGBA', (480, lb), (0, 0, 0, 255)); ui.alpha_composite(bar, (0, 0)); ui.alpha_composite(bar, (0, 270 - lb))
    wipe = sh.get('wipe')
    if wipe and wipe[1] < 1:
        k = wipe[1]; wl = Image.new('RGBA', (480, 270), (0, 0, 0, 0))
        from PIL import ImageDraw
        d = ImageDraw.Draw(wl)
        if wipe[0] == 'page':
            x = int(480 * k); d.rectangle((x, 0, 480, 270), fill=(150, 112, 70, 255)); d.rectangle((x - 3, 0, x, 270), fill=(70, 46, 24, 255))
        else:
            for j in range(9):
                h = int(30 * (1 - min(1, k * 1.4 - j * 0.05))); d.rectangle((0, j * 30, 480, j * 30 + max(0, h)), fill=(30, 70, 160, 255))
        ui.alpha_composite(wl)
    # stepped (dithered) end fade
    fo = sh.get('fade_out', 0)
    out.alpha_composite(ui.resize((OW, OH), Image.NEAREST))
    a = np.asarray(out.convert('RGB')).astype(np.float32)
    g = np.array(sh.get('gain', (1, 1, 1)), np.float32); l = np.array(sh.get('lift', (0, 0, 0)), np.float32)
    a = a * g + l
    if sh.get('scan'): a *= SCAN
    # bloom from bright pixels
    small = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((240, 135), Image.BOX)
    sm = np.asarray(small).astype(np.float32)
    lum = sm.max(axis=2, keepdims=True)
    br = sm * np.clip((lum - 150) / 105, 0, 1)
    blur = Image.fromarray(np.clip(br, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).resize((OW, OH), Image.BILINEAR)
    a = a + np.asarray(blur).astype(np.float32) * sh.get('bloom', 0.5) * 0.9
    a = a * VIG
    rng = np.random.default_rng(i)
    noise = rng.normal(0, 1.6, (OH // 2, OW // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    a = a + noise
    if fo > 0:
        th = np.tile(BAYER4, (270 // 4 + 1, 480 // 4 + 1))[:270, :480]
        m = (th < fo).repeat(4, 0).repeat(4, 1)
        a[m] = 0
    return np.clip(a, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    if len(sys.argv) > 3:   # contact sheet mode
        ts = [float(x) for x in sys.argv[3].split(',')]
        ims = [Image.fromarray(frame(int(t * FPS))).resize((640, 360), Image.BILINEAR) for t in ts]
        cols = 4; rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * 640, rows * 360))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
        sheet.save(OUT); print('sheet'); sys.exit()
    n0, n1 = 0, int(TOTAL * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n0, n1):
        p.stdin.write(frame(i).tobytes())
        if i % 60 == 0: print('frame', i, flush=True)
    p.stdin.close(); p.wait(); print('done', p.returncode)
