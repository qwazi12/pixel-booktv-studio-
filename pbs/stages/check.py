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
    res['loudness'] = (abs(I + 14) <= 1.0 and tp <= -1.5, f'{I} LUFS, true peak {tp} dBTP (target -14 LUFS, true peak at most -1.5 dBTP, rule 22)')
    cues = ep.cues(); lens = []
    for s in ep.cfg['shots']:
        lens.append(ep.resolve_time(s['end'], cues) - ep.resolve_time(s['start'], cues))
    res['shot_length'] = (max(lens) <= 5.0, f'average {sum(lens) / len(lens):.2f} s, longest {max(lens):.2f} s (limit 5 s)')
    res['every_shot_has_a_purpose'] = (all(s.get('purpose') and s.get('serves') for s in ep.cfg['shots']),
                                       'each shot names the line it serves and why')
    # colour decided by the storyboard: every shot names a mood, every character in shots.py has a cast entry
    from pbs.engine.palette import MOODS, MATERIALS
    if ep.cfg.get('cast') is not None:
        bad_mood = [s['id'] for s in ep.cfg['shots'] if s.get('mood') not in MOODS]
        res['every_shot_has_a_mood'] = (not bad_mood, 'missing or unknown mood: ' + ', '.join(bad_mood) if bad_mood else 'all shots name a mood')
        if ep.templated(): used = ep.characters_used()
        else:
            src = (ep.dir / 'shots.py').read_text()
            # characters named in a call, or as the first item of a (name, x, ...) loop tuple
            used = set(re.findall(r"(?:side_char|front_char|front_walk)\('([a-z0-9_]+)'", src))
            used |= set(re.findall(r"\('([a-z][a-z0-9_]*)',\s*\d", src))
        cast = ep.cfg['cast']
        missing = sorted(n for n in used if n not in cast)
        badmat = sorted(f"{n}.{k}" for n, c in cast.items() if c.get('engine', 'doll') == 'doll'
                        for k in ('skin', 'robe', 'hair', 'trim', 'top', 'bottom', 'inner', 'shoes') if k in c and c[k] not in MATERIALS)
        res['every_character_has_a_cast_entry'] = (not missing and not badmat,
            f"{len(used)} characters found; missing: {missing or 'none'}; unknown materials: {badmat or 'none'}")
        # value contrast (rules 23-25): parts of each character, and each figure against its background
        from pbs.stages import contrast as C
        pg = C.part_gaps(ep); bad = [f'{n} {pair} {g:.0f}' for n, pair, g, good in pg if not good]
        res['character_parts_contrast'] = (not bad, f'skin, clothes and hair at least {C.MIN_PART_GAP:.0f} L* apart'
                                           + (': failing ' + ', '.join(bad) if bad else ''))
        fg = [(sid, g) for sid, g in C.figure_gaps(ep) if g is not None]; bad = [f'{sid} {g:.0f}' for sid, g in fg if g < C.MIN_FIGURE_GAP]
        res['figures_stand_out'] = (not bad, f'figures at least {C.MIN_FIGURE_GAP:.0f} L* from the background in {len(fg)} shots'
                                    + (': failing ' + ', '.join(bad) if bad else f' (lowest {min(g for _, g in fg):.0f})'))
    ok = all(p for p, _ in res.values())
    for k, (p, msg) in res.items(): print(f"  {'PASS' if p else 'FAIL'}  {k}: {msg}")
    (ep.build / 'check.json').write_text(json.dumps({k: {'pass': p, 'detail': m} for k, (p, m) in res.items()}, indent=1))
    print('  ALL CHECKS PASS' if ok else '  SOME CHECKS FAILED')
    return ok
