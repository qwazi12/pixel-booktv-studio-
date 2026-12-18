# Storyboard: a readable shot-by-shot sheet for review, written from the episode file and its timeline.
#   python -m pbs storyboard EP [--out file.md]
import json

def fmt(t): return f'{int(t // 60)}:{t % 60:04.1f}'

def run(ep, out):
    cues = ep.cues(); sched = {s['id']: s for s in ep.schedule()}; cfg = ep.cfg
    L = [f"# {cfg.get('title', ep.dir.name)}", '',
         f"Show pack: {cfg.get('show', 'none')}. Runtime {fmt(cues['total'])}. {len(cfg['shots'])} shots, {len(cfg['lines'])} lines.", '',
         '## Script', '']
    for ln in cfg['lines']:
        s = sched.get(ln['id'], {})
        L.append(f"- **{fmt(s.get('start', 0))}** {ln['text']} _(sources: {', '.join(ln.get('facts', []))})_")
    L += ['', '## Sources', '']
    for k, v in cfg.get('sources', {}).items(): L.append(f'- **{k}:** {v}')
    L += ['', '## Shots', '', '| # | Time | Line | Shot | Purpose |', '|---|---|---|---|---|']
    for s in cfg['shots']:
        a, b = ep.resolve_time(s['start'], cues), ep.resolve_time(s['end'], cues)
        p = s.get('params', {}); who = [f['who'] for f in p.get('figures', [])] or ([p['who']] if p.get('who') else [])
        what = s.get('template', 'custom') + (f" in {p['set']}" if p.get('set') else '') + (f" ({', '.join(who)})" if who else '')
        if p.get('tag'): what += f" tag '{p['tag']}'"
        L.append(f"| {s['id']} | {fmt(a)}–{fmt(b)} ({b - a:.1f} s) | {s.get('serves', '')} | {what} | {s.get('purpose', '')} |")
    open(out, 'w').write('\n'.join(L) + '\n')
    print('  storyboard', out)
