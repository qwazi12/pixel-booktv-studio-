from pbs.stages import tts
from pathlib import Path
from types import SimpleNamespace
import soundfile as sf
p=Path('audio')
p.mkdir(exist_ok=True)
lines=[dict(id=str(i),text=t) for i,t in enumerate(Path('narration.txt').read_text().splitlines())]
tts.run(SimpleNamespace(cfg=dict(voice=dict(voice='am_michael',speed=1.09),lines=lines),build=p))
