# Stage 7 (optional): captions. Writes build/EP/EP.srt from the voice schedule and the narration WAVs, then a
# copy of the final film with the captions as a selectable subtitle track (off by default; picture and sound
# are copied, not re-encoded). Each line is split into at most two phrases; the split lands on the quietest
# moment of the voice near the word that divides it, so a phrase changes when the narrator pauses.
# After Codex's captions.py for The Last Delivery (Dec 17), made general.
import json, subprocess, textwrap
import numpy as np

def stamp(t):
    n = max(0, round(t * 1000)); return f'{n // 3600000:02}:{n // 60000 % 60:02}:{n // 1000 % 60:02},{n % 1000:03}'

def split_point(tokens):
    """Index of the word that starts the second phrase: near the middle, preferring a sentence or clause break."""
    if len(tokens) < 8: return None
    small = {'the', 'a', 'an', 'to', 'of', 'and', 'or', 'in', 'on', 'at', 'my', 'her', 'his', 'their', 'was', 'is'}
    def cost(j):
        c = abs(0.5 - j / len(tokens)) * 10                   # distance from the middle, as a share of the line
        if tokens[j - 1][-1] in '.?!': c -= 4                  # after a full stop is best
        elif tokens[j - 1][-1] in ',;:': c -= 2
        if tokens[j - 1].lower().strip('.,;:!?') in small: c += 3   # never end a caption on 'the'
        return c
    return min(range(3, len(tokens) - 2), key=cost)

def pause_near(audio, sr, ideal_s, window=0.7):
    """Time (s) of the quietest 10 ms frame within +-window of ideal_s."""
    hop = sr // 100; n = len(audio) // hop
    if n < 3: return ideal_s
    e = np.abs(audio[:n * hop]).reshape(n, hop).mean(1)
    a, b = max(1, int((ideal_s - window) * 100)), min(n - 1, int((ideal_s + window) * 100))
    if b <= a: return ideal_s
    j = min(range(a, b), key=lambda i: e[max(0, i - 4):i + 5].mean() + 0.00004 * abs(i - ideal_s * 100))
    return j / 100

def build(ep):
    import soundfile as sf
    srt, n = [], 0
    for row in ep.schedule():
        a, sr = sf.read(str(ep.build / f"{row['id']}.wav"))
        if a.ndim > 1: a = a.mean(1)
        tokens = row['text'].split(); start, dur = row['start'], row['dur']
        j = split_point(tokens)
        parts = [(tokens, start, start + dur + 0.3)] if j is None else []
        if j is not None:
            k = pause_near(a, sr, dur * j / len(tokens))
            parts = [(tokens[:j], start, start + k), (tokens[j:], start + k, start + dur + 0.3)]
        for words, t0, t1 in parts:
            n += 1; txt = ' '.join(words)
            srt.append(f'{n}\n{stamp(t0)} --> {stamp(t1)}\n{textwrap.fill(txt, 42)}\n')
    return '\n'.join(srt) + '\n'

def run(ep, final=None):
    final = final or ep.build / f'{ep.dir.name}.mp4'
    srt = ep.build / f'{ep.dir.name}.srt'; srt.write_text(build(ep))
    out = ep.build / f'{ep.dir.name}_captioned.mp4'
    lang = ep.cfg.get('language', 'eng')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(final), '-i', str(srt), '-map', '0:v', '-map', '0:a', '-map', '1:s',
                        '-c', 'copy', '-c:s', 'mov_text', '-metadata:s:s:0', f'language={lang}', '-disposition:s:0', '0',
                        '-movflags', '+faststart', str(out)], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'captions mux failed: {r.stderr[-400:]}')
    print(f'  captions -> {srt}\n  captioned copy -> {out}')
