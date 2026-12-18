import numpy as np,subprocess,sys,json
from pathlib import Path
items=json.loads(Path('measured.json').read_text())
for x,(start,box) in zip(items,[(169,(42,20,122,82)),(93,(32,12,128,80)),(33,(35,15,130,85)),(246,(35,10,135,80)),(90,(30,10,130,85)),(13,(15,12,142,80)),(102,(12,20,145,81)),(38,(32,12,134,85))]):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',Path(sys.argv[1])/('ref-'+x['id']+'.mp4'),'-t','3','-vf','scale=160:90:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-']),np.uint8).reshape(-1,90,160)
 l,u,r,b=box
 v=abs(np.diff(a[:,u:b,l:r].astype(int),axis=0))
 ticks=np.where((v>15).mean((1,2))>.008)[0]+1
 h=np.diff([0,*ticks,len(a)])
 print(x['id'],start,round((len(ticks)+1)/3,1),np.median(h),max(h),len(a))
