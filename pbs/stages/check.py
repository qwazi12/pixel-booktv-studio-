# Stage 6: automatic checks before anything is published (the "production ready" gate).
import json, re, subprocess

def probe_dur(path, stream):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', stream, '-show_entries', 'stream=duration',
                        '-of', 'csv=p=0', str(path)], capture_output=True, text=True)
    return float(r.stdout.strip().splitlines()[0])

def run(ep, final=None):
    final = final or ep.build / f'{ep.dir.name}.mp4'
    res = {}
    v, a = probe_dur(final, 'v:0'), probe_dur(final, 'a:0')
    res['picture_and_sound_match'] = (abs(v - a) < 0.1, f'picture {v:.2f} s, sound {a:.2f} s')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(final), '-vf', 'freezedetect=n=0.001:d=1.5,blackdetect=d=0.5:pix_th=0.05',
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    freezes = len(re.findall(r'freeze_start', r.stderr)); blacks = len(re.findall(r'black_start', r.stderr))
    res['no_frozen_picture'] = (freezes == 0, f'{freezes} frozen stretches over 1.5 s')
    res['no_black_frames'] = (blacks == 0, f'{blacks} black stretches over 0.5 s')
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)[-1])
    res['loudness'] = (abs(I + 14) <= 1.0 and tp <= -1.0, f'{I} LUFS, peak {tp} dBFS (target -14, peak at most -1)')
    cues = ep.cues(); lens = []
    for s in ep.cfg['shots']:
        lens.append(ep.resolve_time(s['end'], cues) - ep.resolve_time(s['start'], cues))
    res['shot_length'] = (max(lens) <= 5.0, f'average {sum(lens) / len(lens):.2f} s, longest {max(lens):.2f} s (limit 5 s)')
    res['every_shot_has_a_purpose'] = (all(s.get('purpose') and s.get('serves') for s in ep.cfg['shots']),
                                       'each shot names the line it serves and why')
    ok = all(p for p, _ in res.values())
    for k, (p, msg) in res.items(): print(f"  {'PASS' if p else 'FAIL'}  {k}: {msg}")
    (ep.build / 'check.json').write_text(json.dumps({k: {'pass': p, 'detail': m} for k, (p, m) in res.items()}, indent=1))
    print('  ALL CHECKS PASS' if ok else '  SOME CHECKS FAILED')
    return ok
