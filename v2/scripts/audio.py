# Original score + synthesized sound design + Kokoro narration, ducked and loudness-normalised later with ffmpeg.
import sys, json, math
import numpy as np, soundfile as sf
B = sys.argv[1]; SR = 48000
sched = json.load(open(f'{B}/schedule.json')); cues = json.load(open(f'{B}/cues.json'))
T = cues['total']; N = int(T * SR) + SR
rng = np.random.default_rng(7)
def tt(n): return np.arange(n) / SR
def env(n, a=0.01, r=0.3):
    t = tt(n); e = np.minimum(1, t / max(a, 1e-4)); rel = np.clip((t[-1] - t) / max(r, 1e-4), 0, 1); return e * rel
def add(buf, x, at, g=1.0):
    s = int(at * SR); e = min(len(buf), s + len(x))
    if s < len(buf) and e > s: buf[s:e] += x[:e - s] * g
def lp(x, a):  # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def lp_fast(x, k):  # moving-average low-pass (vectorised)
    return np.convolve(x, np.ones(k) / k, 'same')
def noise(n): return rng.standard_normal(n)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------- score ----------------
mus = np.zeros(N)
def pad(freqs, at, dur, g=0.06):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for f in freqs:
        for det in (-0.25, 0.25):
            ph = 2 * np.pi * (f * (1 + det / 100)) * t
            x += (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.5      # saw
    x = lp_fast(x, 40)
    e = np.minimum(1, t / 0.8) * np.clip((dur - t) / 0.8, 0, 1)
    add(mus, x * e, at, g)
book = [(50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69])]   # Dm Bb Gm A
t0 = 0.0
for k in range(4):
    root, tri = book[k]; pad([mid(n) for n in tri] + [mid(root)], t0 + k * 3.7, 4.4, 0.05)
# pulse that drives the first half (8ths), quiet
for i in range(int(14.6 / 0.25)):
    at = 0.2 + i * 0.25; root = book[min(3, int(at / 3.7))][0]
    n = int(0.18 * SR); t = tt(n); x = np.sin(2 * np.pi * mid(root - 12) * t) * np.exp(-t * 14)
    add(mus, x, at, 0.18 if i % 2 == 0 else 0.1)
# warm book section, then a darker show section (phrygian Eb over D)
pad([mid(n) for n in (62, 66, 69, 50)], 14.6, 3.9, 0.05)
show = [(38, [62, 65, 69]), (39, [63, 67, 70]), (38, [62, 65, 69]), (39, [63, 67, 70])]
for k in range(4):
    root, tri = show[k]; pad([mid(n) for n in tri] + [mid(root + 12)], 18.3 + k * 2.2, 2.8, 0.055)
for i in range(int((T - 18.3) / 0.5)):
    at = 18.3 + i * 0.5; n = int(0.4 * SR); t = tt(n)
    add(mus, np.sin(2 * np.pi * mid(26) * t * (1 - t * 0.3)) * np.exp(-t * 6), at, 0.35)
pad([mid(n) for n in (50, 57, 62, 65, 69)], T - 1.7, 2.4, 0.07)

# ---------------- sound effects ----------------
sfx = np.zeros(N)
def whoosh(at, dur=0.5, g=0.25, up=True):
    n = int(dur * SR); t = tt(n); x = noise(n)
    k = (8 + 30 * (t / dur if up else 1 - t / dur)).astype(int)
    y = np.concatenate([lp_fast(x[i:i + 2400], int(k[i]))[:2400] for i in range(0, n, 2400)])[:n]
    add(sfx, y * np.sin(np.pi * t / dur) ** 2, at, g)
def boom(at, g=0.6, f=48):
    n = int(1.6 * SR); t = tt(n); add(sfx, np.sin(2 * np.pi * f * t * (1 - 0.25 * t)) * np.exp(-t * 2.4) + lp_fast(noise(n), 60) * np.exp(-t * 6) * 0.5, at, g)
def click(at, g=0.12, f=2400):
    n = int(0.02 * SR); t = tt(n); add(sfx, np.sin(2 * np.pi * f * t) * np.exp(-t * 300), at, g)
def chime(at, g=0.18, f=1318):
    n = int(1.4 * SR); t = tt(n); x = sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (2 + m)) / m for m in (1, 2.01, 3.02))
    add(sfx, x, at, g)
def thud(at, g=0.35):
    n = int(0.3 * SR); t = tt(n); add(sfx, np.sin(2 * np.pi * 80 * t) * np.exp(-t * 20) + lp_fast(noise(n), 30) * np.exp(-t * 30) * 0.6, at, g)
def shimmer(at, g=0.08):
    for i in range(6):
        n = int(0.5 * SR); t = tt(n); f = 1500 + 400 * i
        add(sfx, np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 6 * t)) * np.exp(-t * 5), at + i * 0.09, g)
st = {l['id']: l['start'] for l in sched}
for cut in (2.2, 4.0, 7.2, 12.3, 20.6): whoosh(cut - 0.25, 0.45, 0.12)
click(0.75, 0.05); chime(0.85, 0.05, 880)                         # window lights
shimmer(2.2 + 0.75)                                                # projection starts
thud(4.0 + 1.2, 0.3); whoosh(4.0 + 1.15, 0.9, 0.2, up=False)      # Trantor cracks
for i in range(14): click(4.0 + 1.85 + i * 0.045, 0.05, 1800)     # 300 counter
for i in range(26): click(7.2 + 0.15 + (i / 26) ** 0.6 * 1.3, 0.05, 2000)   # 30,000 counter
boom(7.2 + 0.3, 0.35, 40)                                          # darkness spreads
# ship: rumble rising in pitch, lift-off thump
n = int(2.4 * SR); t = tt(n); x = lp_fast(noise(n), 30) * (0.4 + 0.6 * np.clip(t / 0.6, 0, 1)) * np.clip((2.4 - t) / 0.8, 0, 1)
add(sfx, x + 0.4 * np.sin(2 * np.pi * (50 + 40 * t) * t) * np.clip(t / 0.4, 0, 1) * np.clip((2.4 - t) / 0.8, 0, 1), 10.0, 0.4)
thud(10.35, 0.35)
for i in range(6): click(12.3 + 0.1 + i * 0.33, 0.04, 900)          # footsteps on dust
thud(12.3 + 1.6, 0.3); thud(12.3 + 1.82, 0.28)                    # crates set down
for i in range(14): click(12.3 + 1.45 + i * 0.05, 0.04, 2000)
chime(12.3 + 1.75, 0.16, 1046)                                     # beacon
whoosh(14.72 - 0.1, 0.35, 0.18)                                    # page turn
thud(14.72 + 2.0, 0.18)                                            # verdict gesture
boom(18.32, 0.55, 44); whoosh(18.2, 0.4, 0.18)                     # THE SHOW
for c in cues['names']: thud(c, 0.3); click(c, 0.08, 400)          # spotlights
chime(cues['face'] + 0.1, 0.06, 660)
boom(T - 1.6, 0.6, 36); chime(T - 1.55, 0.12, 587)                 # title

# ---------------- voice ----------------
vo = np.zeros(N)
for l in sched:
    a, sr = sf.read(f"{B}/{l['id']}.wav")
    if a.ndim > 1: a = a.mean(1)
    x = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    add(vo, x, l['start'], 1.0)
# duck music + sfx-beds under voice (sidechain from voice envelope)
e = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); e = e / (e.max() + 1e-9)
duck = 1 - 0.55 * np.clip(e * 4, 0, 1)
duck = np.convolve(duck, np.ones(9600) / 9600, 'same')
mix = vo * 1.0 + mus * duck * 0.9 + sfx * 0.8
mix = mix[:int(T * SR)]
fade = np.ones_like(mix); nf = int(0.6 * SR); fade[-nf:] = np.linspace(1, 0, nf); mix *= fade
mix /= np.abs(mix).max() / 0.9
sf.write(f'{B}/mix_raw.wav', np.stack([mix, mix], 1).astype(np.float32), SR, subtype='PCM_24')
print('ok', len(mix) / SR)
