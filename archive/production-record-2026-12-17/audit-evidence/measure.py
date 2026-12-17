import numpy as np,subprocess as sp,re,hashlib
from pathlib import Path
for f in [Path('dune.mp4')]+sorted(Path('repo/archive/videos').rglob('*.mp4')):
 a=sp.run(['ffmpeg','-nostats','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True)
 s=a.stderr.decode().split('Summary:')[-1]
 b=sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ar','192000','-ac','2','-f','f32le','-'])
 y=np.abs(np.frombuffer(b,np.float32))
 i=np.argmax(y)
 print(f.name,re.search(r'I:\s+(\S+)',s)[1],re.search(r'Peak:\s+(\S+)',s)[1],round(i//2/192000,4),round(20*np.log10(y[i]),2),hashlib.sha256(b).hexdigest()[:12],flush=True)
