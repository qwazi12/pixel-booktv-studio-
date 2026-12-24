"""The approved run (pillar 09) carried by a person in the world.

The run is driven by distance covered, not by the clock, so a planted foot stays where it is at any speed. It lasts while the
path is straight and the speed steady. Then the person brakes in shorter and shorter steps onto the final mark.
"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'pillar-09-run'))
from cycle import Cycle, MAN, sole

STEADY, STRAIGHT = .85, 3.0                                          # share of top speed, and degrees of turn, that still count as running on


class Stride:
    def __init__(self, actor, t0, t1, mark=None):
        self.a = a = actor; self.c = Cycle(MAN, actor.d.get('uneven', .6), 3); self.k = a.h / MAN['H']; self.m = self.c.v * self.k     # metres per phase
        T = np.arange(t0, t1, 1 / 60); v = np.array([a.speed(t) for t in T]); h0 = a.heading(t0 + .05); top = np.median(v[:max(3, len(v) // 3)])
        off = [i for i, t in enumerate(T) if v[i] < STEADY * top or (v[i] > .5 and abs((a.heading(t) - h0 + 180) % 360 - 180) > STRAIGHT)]; self.s = lambda t: float(np.interp(t, a.T, a.S)); self.t = lambda s: float(np.interp(s, a.S, a.T))
        flat = self.c.stance(.6, 'R', .6); self.lead = (flat['ankle'][0] + .6 * self.c.v) * self.k + .05                           # footprint centre ahead of the hips at landing
        s0 = self.s(t0); self.s0 = s0 if mark is None else self.s(mark) - self.lead; self.s0 -= math.ceil((self.s0 - s0) / (4 * self.m)) * 4 * self.m + 8 * self.m
        last = self.s(T[off[0]] if off else t1); self.n = int((last - self.s0) // (4 * self.m)); self.t0, self.end = t0, self.t(self.s0 + self.n * 4 * self.m)   # the last running step lands here

    def side(self, k): return 'RL'[k % 2]
    def print(self, k):
        """Landing time, lifting time and body distance of the footprint of step k."""
        s = self.s0 + 4 * self.m * k; return self.t(s), self.t(s + 3 * self.m), s + self.lead

    def weight(self, t):
        """How much of the running body is left while braking."""
        u = np.clip((t - self.end) / .45, 0, 1); return 1 - u * u * (3 - 2 * u)

    def hold(self, t, sd):
        """1 while this foot follows the run. After its last running footprint it swings over to the braking step."""
        q = self.a.steps[sd]; k = self.n if self.side(self.n) == sd else self.n - 1; lift = self.print(k)[1]; land = next((x[0] for x in q if x[0] > self.print(k)[0] + 1e-6), lift + .3)
        u = np.clip((t - lift) / max(.05, land - lift), 0, 1); return 1 - u * u * (3 - 2 * u)

    def pose(self, t):
        """Joints relative to the point on the ground under the hips: forward, up, right. In metres."""
        p = (self.s(t) - self.s0) / self.m; Q, down = self.c.at(p); k = self.k; C = self.c.C; o = dict(hip=Q['hip'] * k, neck=Q['neck'] * k, p=p)
        for q in 'RL':
            l, m = Q['legs'][q], Q['arms'][q]; S = sole(C, l); z = l['ankle'][2]
            o[q] = dict(hip=l['hip'] * k, ankle=l['ankle'] * k, heel=np.array([*S[0], z]) * k, ball=np.array([*S[1], z]) * k, toe=np.array([*S[2], z]) * k, sh=m['sh'] * k, up=(m['el'] - m['sh']) / np.linalg.norm(m['el'] - m['sh']), fore=(m['wr'] - m['el']) / np.linalg.norm(m['wr'] - m['el']))
        return o


def brake(D):
    """Step lengths from the last running footprint to the final mark, each shorter than the one before."""
    n = max(2, round(D / .85)); w = np.linspace(1.4, .6, n); return D * w / w.sum()
