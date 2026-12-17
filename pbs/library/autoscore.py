# Automatic score and sound design for templated episodes, read from the shot list:
# a pad progression from the show's music settings, a whoosh on every cut, footsteps on walks,
# a thud on each gesture, a chime when a tag or title appears, and a low hit under the title card.
import numpy as np

MODES = {'minor': [(0, [0, 3, 7]), (-4, [0, 4, 7]), (-7, [0, 3, 7]), (-5, [0, 4, 7])],      # i  VI  iv  V
         'major': [(0, [0, 4, 7]), (-5, [0, 4, 7]), (-3, [0, 3, 7]), (-7, [0, 4, 7])],      # I  V   vi  IV
         'blues': [(0, [0, 4, 10]), (5, [0, 4, 10]), (0, [0, 4, 10]), (7, [0, 4, 10])]}

def design(S, cues, sched, ep):
    T = S.T; mid = S.mid
    music = (ep.show or {}).get('music', {}) if ep.show else {}
    root = music.get('root', 50); prog = MODES[music.get('mode', 'minor')]; bar = music.get('bar', 2.4)
    pulse = music.get('pulse', 0.5)
    k, t = 0, 0.0
    while t < T:                                   # pads
        r, tri = prog[k % len(prog)]
        S.pad([mid(root + r + n + 12) for n in tri] + [mid(root + r)], t, bar + 0.6, 0.05); t += bar; k += 1
    t = 0.2
    while t < T - 1.0:                             # soft bass pulse
        r = prog[int(t / bar) % len(prog)][0]; n = int(0.25 * S.SR); tt = S.tt(n)
        S.add(S.mus, np.sin(2 * np.pi * mid(root + r - 12) * tt) * np.exp(-tt * 9), t, 0.16); t += pulse
    shots = ep.cfg['shots']
    for s in shots:
        a = ep.resolve_time(s['start'], cues); b = ep.resolve_time(s['end'], cues); p = s.get('params', {})
        if a > 0.1: S.whoosh(a - 0.22, 0.4, 0.1)
        if p.get('tag'): S.click(a + 0.12, 0.05); S.chime(a + 0.2, 0.05, 880)
        if s['template'] == 'walk':
            n = int((b - a) * p.get('walk_part', 1.0) / 0.25)
            for i in range(n): S.click(a + 0.05 + i * 0.25, 0.05, 700 if i % 2 else 900)
        for f in p.get('figures', []):
            if f.get('pose') not in (None, 'idle', 'talk', 'walk'): S.thud(a + f.get('at', 0.3) + 0.2, 0.18)
        if s['template'] == 'versus' and p.get('highlight'): S.chime(a + p['highlight'].get('at', 1.0), 0.12, 1046)
        if s['template'] == 'title': S.boom(a + 0.1, 0.4, 40); S.chime(a + 0.15, 0.1, 587)
