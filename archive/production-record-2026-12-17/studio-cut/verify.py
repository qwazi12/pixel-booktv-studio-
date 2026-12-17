import subprocess as sp
from PIL import Image
import numpy as np
from pbs.episode import Episode
from pbs.stages import compose as c
ep=Episode("episodes/delivery")
c.setup(ep)
frames=[int((a+b)*15) for a,b,*_ in c.SHOTS]
sheet=Image.new('RGB',(1440,9*203))
for j,i in enumerate(frames):
 a=np.array(Image.fromarray(c.frame(i)).resize((480,270),Image.BOX)).astype(float)
 raw=sp.check_output(['ffmpeg','-v','error','-ss',str(i/30),'-i','The Last Delivery.mp4','-frames:v','1','-vf','scale=480:270:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'])
 b=np.frombuffer(raw,np.uint8).reshape(270,480,3)
 sheet.paste(Image.fromarray(b).resize((360,203)),(360*(j%4),203*(j//4)))
 err=np.mean(abs(a-b))
 print(j+1,i,round(err,2),flush=True)
sheet.save('Final shots.jpg',quality=92)
