# Visual review: the automatic checks (sound, length, contrast) do not judge the look, so every render is also
# compared against a baseline episode the owner has accepted (and, optionally, reference stills) before it is called
# ready. This writes a side-by-side sheet and a table of look measurements, and flags where the new render falls short.
#   python -m pbs review EP --against episodes/foundation_v3 [--refs DIR_OF_STILLS]
# The measurements catch the obvious regressions (small figures, flat empty sets, flat lighting). They are not the
# review: a person, or Claude, still has to look at the sheet and write what falls short (rule 27).
import json, subprocess, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

def _lstar(a):
    v = a[..., :3].astype(np.float32) / 255.0; v = np.where(v > 0.04045, ((v + 0.055) / 1.055) ** 2.4, v / 12.92)
    Y = 0.2126 * v[..., 0] + 0.7152 * v[..., 1] + 0.0722 * v[..., 2]
    return np.where(Y > 0.008856, 116 * np.cbrt(Y) - 16, 903.3 * Y)

def _native(img):
    return np.asarray(Image.fromarray(img).resize((480, 270), Image.BOX))

def measure(ep, n=12):
    """Look measurements over the middle frame of up to n shots that show characters, plus n shots overall."""
    from pbs.stages import compose
    from pbs.stages.contrast import _hiding
    from pbs.library import scene
    if ep.templated():
        class _S(dict):
            def __setitem__(self, k, v): scene.state['hide_chars'] = v
        state = _S()
    else:
        state = _hiding(ep.module('shots'))
    compose.setup(ep)
    shots = list(zip(compose.SHOTS, ep.cfg['shots']))
    pick = shots[:: max(1, len(shots) // n)][:n]
    rows, frames = [], []
    for (a, b, fn, args, mood), s in pick:
        i = int((a + b) / 2 * compose.FPS)
        state['hide'] = False; w = compose.frame(i)
        state['hide'] = True; wo = compose.frame(i)
        state['hide'] = False
        W, WO = _native(w), _native(wo)
        frames.append(Image.fromarray(w).resize((480, 270), Image.BILINEAR))
        mask = np.abs(W.astype(int) - WO.astype(int)).max(2) > 12
        mask = ndimage.binary_closing(mask, iterations=2)
        lab, nlab = ndimage.label(mask)
        heights = []
        for sl in ndimage.find_objects(lab):
            h = sl[0].stop - sl[0].start; wdt = sl[1].stop - sl[1].start
            if h >= 12 and wdt >= 4: heights.append(h)
        L = _lstar(WO)
        gy, gx = np.gradient(L)
        detail = float((np.hypot(gx, gy) > 6).mean())                      # share of background pixels on an edge
        blur = ndimage.uniform_filter(L, 41)
        rows.append(dict(shot=s['id'], t=round(i / compose.FPS, 2),
                         figure_px=max(heights) if heights else None,
                         bg_detail=round(detail, 3), value_range=round(float(np.percentile(L, 95) - np.percentile(L, 5)), 1),
                         light_variation=round(float(blur.std()), 1), colours=int(len(np.unique(W.reshape(-1, 3), axis=0)))))
    return rows, frames

def _median(rows, k):
    v = [r[k] for r in rows if r[k] is not None]
    return float(np.median(v)) if v else None

KEYS = [('figure_px', 'Figure height (px of 270)'), ('bg_detail', 'Set detail (edge share)'),
        ('value_range', 'Light to dark range (L*)'), ('light_variation', 'Pools of light (L* spread)'),
        ('colours', 'Colours on screen')]

def run_measure(ep, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    rows, frames = measure(ep)
    for k, f in enumerate(frames): f.save(out / f'{k:02d}.png')
    (out / 'metrics.json').write_text(json.dumps(rows, indent=1))

def run(ep, against, refs=None):
    out = ep.build / 'review'; out.mkdir(parents=True, exist_ok=True)
    run_measure(ep, out / 'this')
    base_dir = out / 'baseline'
    subprocess.run([sys.executable, '-m', 'pbs', 'measure', against, '--out', str(base_dir)], check=True)   # own process: own palette
    A = json.loads((out / 'this' / 'metrics.json').read_text()); B = json.loads((base_dir / 'metrics.json').read_text())
    lines = [f'# Visual review: {ep.dir.name} against {Path(against).name}', '',
             '| Measure | This render | Baseline | Verdict |', '|---|---|---|---|']
    short = []
    for k, label in KEYS:
        a, b = _median(A, k), _median(B, k)
        if a is None or b is None: lines.append(f'| {label} | {a} | {b} | not measured |'); continue
        ok = a >= 0.85 * b
        if not ok: short.append(f'{label}: {a:g} against {b:g} in the baseline')
        lines.append(f"| {label} | {a:g} | {b:g} | {'ok' if ok else 'BELOW BASELINE'} |")
    lines += ['', '## Falls short by measurement', ''] + ([f'- {x}' for x in short] or ['- nothing measured below 85% of the baseline'])
    lines += ['', '## Reviewer notes (required before anyone calls this render ready)', '',
              '- Compare review.png row by row: characters, faces, sets, light, composition, motion.',
              '- Write every place this render looks worse than the baseline or the references, even when the checks pass.', '']
    (out / 'review.md').write_text('\n'.join(lines))
    # side-by-side sheet: this render, baseline, then reference stills
    rows = [sorted(glob.glob(str(out / 'this' / '*.png'))), sorted(glob.glob(str(base_dir / '*.png')))]
    names = ['THIS RENDER', 'BASELINE']
    if refs:
        rows.append(sorted(glob.glob(str(Path(refs) / '*.png')) + glob.glob(str(Path(refs) / '*.jpg')))[:12]); names.append('REFERENCES')
    cols, tw, th = 6, 320, 180
    bands = [(nm, files[i:i + cols]) for files, nm in zip(rows, names) for i in range(0, max(1, len(files)), cols)]
    S = Image.new('RGB', (cols * tw, len(bands) * (th + 18)), (16, 16, 20)); d = ImageDraw.Draw(S)
    for r, (nm, files) in enumerate(bands):
        y = r * (th + 18); d.text((4, y + 3), nm, fill=(255, 220, 90))
        for c, f in enumerate(files):
            im = Image.open(f).convert('RGB'); im.thumbnail((tw, th)); S.paste(im, (c * tw + (tw - im.width) // 2, y + 18))
    S.save(out / 'review.png')
    print('\n'.join(lines[:4 + len(KEYS)])); print(f'  review sheet {out / "review.png"}\n  review notes {out / "review.md"}')
    return not short
