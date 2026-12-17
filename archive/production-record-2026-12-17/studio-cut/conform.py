from pathlib import Path
import subprocess as sp,json
base=Path('build/delivery')
def read(path):
 return sp.Popen(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),'-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE)
cut=sorted(json.loads(Path('segments.json').read_text())+json.loads(Path('tags.json').read_text()))
main=read(base/'video.mp4')
dst=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-threads','5','-crf','17','-tune','grain','corrected.mp4'],stdin=sp.PIPE)
size=1920*1080*3//2
patch=None
for n in range(3600):
 data=main.stdout.read(size);assert len(data)==size
 if cut and n==cut[0][1]:
  j,a,b=cut.pop(0);patch=read(f'actor{j}.mp4')
 if patch:
  data=patch.stdout.read(size);assert len(data)==size
  if n+1==b:
   assert not patch.stdout.read(1) and patch.wait()==0;patch=None
 dst.stdin.write(data)
assert main.wait()==0
dst.stdin.close();assert dst.wait()==0
(base/'video.mp4').rename('before_actors.mp4')
Path('corrected.mp4').rename(base/'video.mp4')
