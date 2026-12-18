# Stage 2: timing. Line start times come from the real voice durations plus the gaps in episode.json,
# and every cue is tied to a line, so the picture always lands on the word.
import json
import soundfile as sf

def run(ep):
    t = ep.cfg.get('lead_in', 0.4); sched = []
    for l in ep.cfg['lines']:
        info = sf.info(str(ep.build / f"{l['id']}.wav")); d = info.frames / info.samplerate
        sched.append(dict(id=l['id'], text=l['text'], start=round(t, 3), dur=round(d, 3)))
        t += d + l.get('gap_after', 0.2)
    end = sched[-1]['start'] + sched[-1]['dur']
    by = {s['id']: s for s in sched}
    def at(rule):
        lid, field = rule['at'].split('.')
        v = by[lid]['start'] if field == 'start' else by[lid]['start'] + by[lid]['dur']
        return round(v + rule.get('offset', 0.0), 3)
    cues = {}
    for name, rule in ep.cfg.get('cues', {}).items():
        cues[name] = [at(r) for r in rule] if isinstance(rule, list) else round(at(rule), 2)
    cues['total'] = round(end + ep.cfg.get('tail', 0.75), 2)
    (ep.build / 'schedule.json').write_text(json.dumps(sched, indent=1))
    (ep.build / 'cues.json').write_text(json.dumps(cues))
    print(f"  {len(sched)} lines, total {cues['total']} s")
