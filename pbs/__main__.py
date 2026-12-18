# pbs: pixel video studio (any topic; the name comes from the first test format, book vs show).
#   python -m pbs build episodes/foundation_v2            run every stage, write build/foundation_v2/foundation_v2.mp4
#   python -m pbs build EP --stages video,mux,check       run only some stages
#   python -m pbs build EP --stages captions              add EP.srt and a copy with a selectable subtitle track
#   python -m pbs sheet EP 1.0,5.5,12.0                   contact sheet of single frames (fast preview)
#   python -m pbs contrast EP                             value-contrast check only (fast, no encode)
#   python -m pbs components                              rebuild the art-engine component sheets and their checks
#   python -m pbs review EP --against BASE              visual review against an accepted episode (sheet + measurements)
#   python -m pbs storyboard EP                          shot-by-shot storyboard (markdown) for review
#   python -m pbs doctor                                  check that everything needed is installed
import argparse, shutil, sys, time
from pathlib import Path

STAGES = ['tts', 'timeline', 'sound', 'video', 'mux', 'check', 'captions']   # captions runs only when asked (--stages ...,captions)

def doctor():
    ok = True
    for tool in ('ffmpeg', 'ffprobe'):
        found = shutil.which(tool) is not None; ok &= found
        print(f"  {'ok  ' if found else 'MISSING'} {tool}")
    for mod in ('numpy', 'PIL', 'scipy', 'soundfile', 'kokoro_onnx'):
        try: __import__(mod); print(f'  ok   {mod}')
        except ImportError: ok = False; print(f'  MISSING python package {mod} (pip install -r requirements.txt)')
    try:
        from pbs.engine import pix  # noqa: F401  (finds the pixel font)
        print('  ok   pixel font')
    except SystemExit as e: ok = False; print('  MISSING', e)
    try:
        from pbs.stages.tts import model_paths; model_paths(); print('  ok   Kokoro voice model')
    except SystemExit as e: ok = False; print('  MISSING', e)
    print('Ready.' if ok else 'Fix the items marked MISSING, then run doctor again.')
    return ok

def main(argv=None):
    ap = argparse.ArgumentParser(prog='pbs')
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build'); b.add_argument('episode'); b.add_argument('--stages', default=','.join(STAGES[:-1]))
    b.add_argument('--workers', type=int); b.add_argument('--build-dir')
    b.add_argument('--blocking',choices=['flat','three'],default='flat')
    b.add_argument('--preview',action='store_true')
    b.add_argument('--contact-shift',type=int,default=0)
    s = sub.add_parser('sheet'); s.add_argument('episode'); s.add_argument('times'); s.add_argument('--out')
    s.add_argument('--build-dir')
    k = sub.add_parser('contrast'); k.add_argument('episode'); k.add_argument('--build-dir')
    c = sub.add_parser('components'); c.add_argument('--out', default='out/components'); c.add_argument('which', nargs='*')
    pp = sub.add_parser('palette'); pp.add_argument('--out', default='out/palette_review.png')
    sb = sub.add_parser('storyboard'); sb.add_argument('episode'); sb.add_argument('--out'); sb.add_argument('--build-dir')
    rv = sub.add_parser('review'); rv.add_argument('episode'); rv.add_argument('--against', help='accepted episode to compare with (default: the baseline in studio.json)'); rv.add_argument('--refs'); rv.add_argument('--build-dir')
    me = sub.add_parser('measure'); me.add_argument('episode'); me.add_argument('--out', required=True); me.add_argument('--build-dir')
    sub.add_parser('doctor')
    a = ap.parse_args(argv)
    if a.cmd == 'doctor': sys.exit(0 if doctor() else 1)
    if a.cmd == 'palette':
        from pbs import palette_sheet; palette_sheet.run(a.out); return
    if a.cmd == 'components':
        from pbs import components; components.run(a.out, a.which or None); return
    from pbs.episode import Episode
    ep = Episode(a.episode, a.build_dir)
    if a.cmd == 'build' and ep.cfg.get('format') == 'pbs.shot/1':
        from pbs.shot import build
        if a.stages != ','.join(STAGES[:-1]):   # the default build (captions are opt-in)
            ap.error('shot plans use a complete shot build')
        return build(ep,a.blocking,a.preview,a.contact_shift)
    if a.cmd == 'build' and (a.preview or a.contact_shift or a.blocking!='flat'):
        ap.error('shot options require pbs.shot/1')
    if a.cmd == 'contrast':
        from pbs.stages import contrast; sys.exit(0 if contrast.report(ep) else 1)
    if a.cmd == 'review':
        import json as _j
        against = a.against or _j.loads(Path('studio.json').read_text())['baseline']
        from pbs import review; sys.exit(0 if review.run(ep, against, a.refs) else 1)
    if a.cmd == 'measure':
        from pbs import review; review.run_measure(ep, a.out); return
    if a.cmd == 'storyboard':
        from pbs import storyboard; storyboard.run(ep, a.out or str(ep.build / 'storyboard.md')); return
    if a.cmd == 'sheet':
        from pbs.stages import compose
        compose.sheet(ep, [float(x) for x in a.times.split(',')], a.out or str(ep.build / 'sheet.png')); return
    want = [x.strip() for x in a.stages.split(',')]
    for st in want:
        if st not in STAGES: sys.exit(f'unknown stage {st}; stages are {",".join(STAGES)}')
    for st in STAGES:
        if st not in want: continue
        t0 = time.time(); print(f'[{st}]', flush=True)
        if st == 'tts': from pbs.stages import tts; tts.run(ep)
        elif st == 'timeline': from pbs.stages import timeline; timeline.run(ep)
        elif st == 'sound': from pbs.stages import mix; mix.run(ep)
        elif st == 'video': from pbs.stages import compose; compose.run(ep, a.workers)
        elif st == 'mux': from pbs.stages import mux; mux.run(ep)
        elif st == 'check':
            from pbs.stages import check
            if not check.run(ep): sys.exit(1)
        elif st == 'captions': from pbs.stages import captions; captions.run(ep)
        print(f'  ({time.time() - t0:.0f} s)', flush=True)

if __name__ == '__main__':
    main()
