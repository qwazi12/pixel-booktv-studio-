# Stage 3: sound. The episode's sound.py writes the score and effects; this stage lays in the voice,
# ducks music and effects under it, fades out and writes mix_raw.wav (loudness is set in the mux stage).
import numpy as np, soundfile as sf
from pbs.library.sound import Sound, SR

def run(ep):
    cues, sched = ep.cues(), ep.schedule()
    S = Sound(cues['total'])
    if (ep.dir / 'sound.py').exists(): ep.module('sound').design(S, cues, sched)
    else:
        from pbs.library import autoscore; autoscore.design(S, cues, sched, ep)
    vo = np.zeros(S.N)
    for l in sched:
        a, sr = sf.read(str(ep.build / f"{l['id']}.wav"))
        if a.ndim > 1: a = a.mean(1)
        x = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
        S.add(vo, x, l['start'], 1.0)
    e = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); e = e / (e.max() + 1e-9)
    duck = 1 - 0.55 * np.clip(e * 4, 0, 1)
    duck = np.convolve(duck, np.ones(9600) / 9600, 'same')
    mix = vo * 1.0 + S.mus * duck * 0.9 + S.sfx * 0.8
    mix = mix[:int(S.T * SR)]
    fade = np.ones_like(mix); nf = int(0.6 * SR); fade[-nf:] = np.linspace(1, 0, nf); mix *= fade
    mix /= np.abs(mix).max() / 0.9
    sf.write(str(ep.build / 'mix_raw.wav'), np.stack([mix, mix], 1).astype(np.float32), SR, subtype='PCM_24')
    print(f'  mix {len(mix) / SR:.2f} s')
