from pbs.episode import Episode
from pbs.stages import compose as c
from multiprocessing import Pool
import subprocess as sp,math,json
if __name__=='__main__':
 ep=Episode('episodes/delivery');c.setup(ep)
 segments=[]
 with Pool(5,initializer=c.setup,initargs=(ep,)) as pool:
  for j in [2,3,5,7,14,17,19,20,21,25,26,28,30,31]:
   a,b,*_=c.SHOTS[j-1];a=round(a*100)*3;b=round(b*100)*3
   start=(a+9)//10;end=(b+9)//10
   segments.append([j,start,end])
   proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-threads','2','-crf','12','-preset','veryfast','-pix_fmt','yuv420p',f'actor{j}.mp4'],stdin=sp.PIPE)
   for buf in pool.imap(c._frame_bytes,range(start,end),chunksize=2):proc.stdin.write(buf)
   proc.stdin.close();assert proc.wait()==0
   print(j,start,end,flush=True)
 json.dump(segments,open('segments.json','w'))
