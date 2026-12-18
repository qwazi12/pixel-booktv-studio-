# Re-time The Last Delivery from its voice (merge step 8). Replaces the first cut's rule (each line cut into equal
# thirds, then 3.6 s of silence after every line to reach exactly 120 s) with cuts on the narrator's own pauses:
# each line's three shots change at the sentence or clause breaks nearest a third and two thirds of the line,
# lines follow each other after a short breath, and the film is as long as the story needs.
# Run after the tts stage:  python episodes/delivery/prepare.py  then  python -m pbs build episodes/delivery
import json, sys
from pathlib import Path
import soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pbs.stages.captions import pause_near

EP = Path(__file__).parent; BUILD = Path('build') / EP.name
GAP, TAIL, LEAD = 0.6, 1.6, 0.4
cfg = json.loads((EP / 'episode.json').read_text())
KIND = {'s26': 'reveal', 's28': 'dockpair'}          # the lid reveal and the open crate replace a portrait and a bay two-shot
for s in cfg['shots']:
    if s['id'] in KIND: s['params']['set'] = KIND[s['id']]
    if s['id'] == 's26': s['purpose'] = 'She turns the lid over and the drawing is inside (hand on the lid throughout)'; s['mood'] = 'night'
    if s['id'] == 's28': s['purpose'] = 'Explain the mission over the open crate (the plan stays in view)'; s['mood'] = 'night'

def breaks(text, dur, a, sr):
    """Candidate cut times inside a line: pauses after sentence/clause ends, placed by word position then snapped."""
    words = text.split(); out = []
    for j in range(1, len(words)):
        if words[j - 1][-1] in '.?!,;:':
            out.append((pause_near(a, sr, dur * j / len(words), 0.5), 2 if words[j - 1][-1] in '.?!' else 1))
    return out

by_line = {}
for s in cfg['shots']: by_line.setdefault(s['serves'], []).append(s['id'])
cues = {}
for line in cfg['lines']:
    line['gap_after'] = GAP
    a, sr = sf.read(BUILD / f"{line['id']}.wav")
    if a.ndim > 1: a = a.mean(1)
    dur = len(a) / sr; cands = breaks(line['text'], dur, a, sr); ids = by_line[line['id']]
    cuts = []
    for k in range(1, len(ids)):
        ideal = dur * k / len(ids)
        best = min(cands, key=lambda c: abs(c[0] - ideal) - 0.35 * c[1], default=None)
        t = best[0] if best and abs(best[0] - ideal) < dur * 0.22 else pause_near(a, sr, ideal, 0.4)
        cuts.append(max(cuts[-1] + 1.0 if cuts else 1.0, min(dur - 0.8, t)))
    for k, sid in enumerate(ids):
        cues[sid] = dict(at=f"{line['id']}.start", offset=round(-0.25 if k == 0 else cuts[k - 1] - 0.08, 3))
cfg['cues'] = cues; cfg['tail'] = TAIL; cfg['lead_in'] = LEAD
cfg['shots'][0]['start'] = 0
(EP / 'episode.json').write_text(json.dumps(cfg, indent=2))
total = LEAD + sum(sf.info(BUILD / f"{l['id']}.wav").duration + GAP for l in cfg['lines']) - GAP + TAIL
print(f'{len(cues)} cues on the voice; film runs about {total:.1f} s')
