from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
with ZipFile('Studio source.zip','w',ZIP_DEFLATED) as z:
 for folder in ('episodes','pbs','shows','build/foundation_v3'):
  for f in Path(folder).rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts:z.write(f)
 for f in ['captions.py','prepare.py','README.md','requirements.txt','studio.json','The Last Delivery.srt','build/delivery/tts_cache.json','build/delivery/storyboard.md','build/delivery/cues.json','build/delivery/schedule.json',*Path('build/delivery').glob('*.wav')]:
  if Path(f).name not in ('mix.wav','mix_raw.wav'):z.write(f)
with ZipFile('Studio source.zip') as z:
 assert z.testzip() is None
 assert len([n for n in z.namelist() if n.endswith('.wav')])==12
 print(len(z.namelist()),'verified files')
