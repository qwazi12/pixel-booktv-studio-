from pathlib import Path
import zipfile,hashlib,json,subprocess
def package():
 with zipfile.ZipFile('out/Latch-extras.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
  for style in sorted(Path('styles').glob('*.json')):
   root=Path('out')/style.stem
   for k in ['silent','narrated','retimed']:
    f=root/(k+'.mp4');z.write(f,str(f.relative_to('out')))
   for f in root.glob('*.wav'):
    assert f.stem!='temp'
    z.write(f,str(f.relative_to('out')))
   z.write('logs/'+style.stem+'.json')
   z.write('logs/'+style.stem+'.csv')
   z.write('sheets/'+style.stem+'.png')
   z.write(style)
  for name in ['first','second']:z.write('out/voice/'+name+'.wav','voice/'+name+'.wav')
  for name in ['beats.json','sheets/BEAT-5.png','REFERENCE-SPECS.md']:z.write(name)
  z.writestr('OPEN-FIRST.txt','The Latch | Line includes a full-frame flash at 6.200 s. Survival has a planned dark interval at 6.867–7.000. Each folder contains a silent film, narration test, stretched test and stereo WAV stems. The films with sound design and no speech are separate MP4s in the same Drive folder. See logs for exact frame evidence and master hashes. Listen before approving.')
 with zipfile.ZipFile('out/Latch-extras.zip') as z:assert z.testzip()==None;print(len(z.namelist()))
if __name__=='__main__':package()
