# Stage 1: narration. One WAV per line with Kokoro (Apache-2.0, runs locally, free). Lines whose text and voice
# have not changed are reused, so editing one line only re-voices that line.
import hashlib, json, os
from pathlib import Path

def model_paths():
    d = Path(os.environ.get('PBS_MODELS', 'models'))
    m, v = d / 'kokoro-v1.0.onnx', d / 'voices-v1.0.bin'
    if not (m.exists() and v.exists()):
        raise SystemExit(f'Kokoro model files not found in {d}/ (see README, Setup). Set PBS_MODELS to their folder.')
    return str(m), str(v)

def run(ep):
    import soundfile as sf
    vc = ep.cfg['voice']; k = None
    cache_f = ep.build / 'tts_cache.json'
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    for l in ep.cfg['lines']:
        key = hashlib.sha1(f"{vc['voice']}|{vc['speed']}|{l['text']}".encode()).hexdigest()
        wav = ep.build / f"{l['id']}.wav"
        if cache.get(l['id']) == key and wav.exists():
            continue
        if k is None:
            from kokoro_onnx import Kokoro
            k = Kokoro(*model_paths())
        lang = 'en-us' if vc['voice'][0] == 'a' else 'en-gb'
        a, sr = k.create(l['text'], voice=vc['voice'], speed=vc['speed'], lang=lang)
        sf.write(wav, a, sr); cache[l['id']] = key
        print(f"  voiced {l['id']}: {len(a) / sr:.2f} s")
    cache_f.write_text(json.dumps(cache, indent=1))
