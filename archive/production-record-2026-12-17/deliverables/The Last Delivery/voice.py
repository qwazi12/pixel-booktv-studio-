from pbs.stages import tts
from types import SimpleNamespace
from pathlib import Path
tts.run(SimpleNamespace(build=Path("audio"),cfg=dict(lines=[dict(id=str(i),text=t) for i,t in enumerate(Path('narration.txt').read_text().splitlines())],voice=dict(voice='af_heart',speed=1.01))))
