# Synthesised sound library: score pads, pulses and sound effects, all generated in code (no samples, nothing to license).
import numpy as np

SR = 48000

class Sound:
    """Two buses (music, sfx) of length T seconds plus one second of tail. One seeded random source,
    so the same episode always renders the same audio."""
    def __init__(self, T, seed=7):
        self.T, self.SR = T, SR
        self.N = int(T * SR) + SR
        self.mus, self.sfx = np.zeros(self.N), np.zeros(self.N)
        self.rng = np.random.default_rng(seed)

    # ---- helpers
    def tt(self, n): return np.arange(n) / SR
    def add(self, buf, x, at, g=1.0):
        s = int(at * SR); e = min(len(buf), s + len(x))
        if s < len(buf) and e > s: buf[s:e] += x[:e - s] * g
    @staticmethod
    def lp_fast(x, k): return np.convolve(x, np.ones(k) / k, 'same')   # moving-average low-pass
    def noise(self, n): return self.rng.standard_normal(n)
    @staticmethod
    def mid(m): return 440 * 2 ** ((m - 69) / 12)                       # MIDI note -> Hz

    # ---- music
    def pad(self, freqs, at, dur, g=0.06):
        n = int(dur * SR); t = self.tt(n); x = np.zeros(n)
        for f in freqs:
            for det in (-0.25, 0.25):
                ph = 2 * np.pi * (f * (1 + det / 100)) * t
                x += (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.5          # detuned saw
        x = self.lp_fast(x, 40)
        e = np.minimum(1, t / 0.8) * np.clip((dur - t) / 0.8, 0, 1)
        self.add(self.mus, x * e, at, g)

    # ---- effects
    def whoosh(self, at, dur=0.5, g=0.25, up=True):
        n = int(dur * SR); t = self.tt(n); x = self.noise(n)
        k = (8 + 30 * (t / dur if up else 1 - t / dur)).astype(int)
        y = np.concatenate([self.lp_fast(x[i:i + 2400], int(k[i]))[:2400] for i in range(0, n, 2400)])[:n]
        self.add(self.sfx, y * np.sin(np.pi * t / dur) ** 2, at, g)
    def boom(self, at, g=0.6, f=48):
        n = int(1.6 * SR); t = self.tt(n)
        self.add(self.sfx, np.sin(2 * np.pi * f * t * (1 - 0.25 * t)) * np.exp(-t * 2.4) + self.lp_fast(self.noise(n), 60) * np.exp(-t * 6) * 0.5, at, g)
    def click(self, at, g=0.12, f=2400):
        n = int(0.02 * SR); t = self.tt(n); self.add(self.sfx, np.sin(2 * np.pi * f * t) * np.exp(-t * 300), at, g)
    def chime(self, at, g=0.18, f=1318):
        n = int(1.4 * SR); t = self.tt(n)
        x = sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (2 + m)) / m for m in (1, 2.01, 3.02))
        self.add(self.sfx, x, at, g)
    def thud(self, at, g=0.35):
        n = int(0.3 * SR); t = self.tt(n)
        self.add(self.sfx, np.sin(2 * np.pi * 80 * t) * np.exp(-t * 20) + self.lp_fast(self.noise(n), 30) * np.exp(-t * 30) * 0.6, at, g)
    def shimmer(self, at, g=0.08):
        for i in range(6):
            n = int(0.5 * SR); t = self.tt(n); f = 1500 + 400 * i
            self.add(self.sfx, np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 6 * t)) * np.exp(-t * 5), at + i * 0.09, g)
