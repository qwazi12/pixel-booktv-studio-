"""Motion test of the drawn characters: Codex's parts on the scene's own skeleton.

    python3 drawn_test.py out/drawn        two silent 24 fps versions: drawn on ones, and on twos

Eli only, camera following him from the side, on white. Not a shot from the film and not a finished drawing.
"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'collab' / '002-characters')]
W, H, PPM, T0, T1, FPS = 1280, 720, 330, 7.5, 11.0, 24

def one(t):
    from space import Scene, V; from characters import draw_parts, raster
    one.sc = getattr(one, 'sc', None) or Scene.load(HERE / 'scenes/last_train'); a = one.sc.actors['eli']; J = a.body(t); b = a.base(t); side = V(-1, 0, 0)
    J = {k: (v - b * V(1, 0, 1) if k[:3] in ('hip', 'nec', 'hea', 'shL', 'shR', 'elL', 'elR', 'han', 'kne', 'ank', 'toe', 'hee', 'bal') else v) for k, v in J.items() if isinstance(v, np.ndarray)}
    im = np.asarray(raster(draw_parts(J, side, 'eli'), W, H, (W * .5, 650), PPM)).copy(); im[650:652] = np.minimum(im[650:652], 150)
    for m in np.arange(np.floor(b[2]) - 3, b[2] + 4):            # marks fixed to the platform, one metre apart, to show any sliding
        x = round(W / 2 - (m - b[2]) * PPM)          # he faces screen left
        if 0 <= x < W - 2: im[652:668, x:x + 2] = 120
    return im

def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); n = round((T1 - T0) * FPS)
    with ProcessPoolExecutor() as ex: F = list(ex.map(one, [T0 + i / FPS for i in range(n)]))
    for name, step in (('eli-ones', 1), ('eli-twos', 2)):
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', str(out / f'{name}.mp4')], stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(F[i // step * step].tobytes())
        p.stdin.close(); p.wait(); print(name, n, 'frames', len(range(0, n, step)), 'drawings')
    I = [cv2.resize(F[i][:, 280:1000], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for i in range(0, 84, 4)][:21]
    cv2.imwrite(str(out / 'eli-sheet.png'), np.vstack([np.hstack(I[r * 7:r * 7 + 7]) for r in range(3)]))
if __name__ == '__main__': main(sys.argv[1])
