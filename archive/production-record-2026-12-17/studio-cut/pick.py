from pbs.episode import Episode
from pbs.stages import compose,contrast
from PIL import Image
from pbs.engine.contrast import figure_vs_background
import numpy as np
ep=Episode('episodes/delivery');compose.setup(ep);s=contrast._hiding(ep.module('shots'))
for j in (1,4,8):
 a,b,*_=compose.SHOTS[j-1]
 for q in ([.3,.7] if j==2 else [.5]):
  i=int((a+q*(b-a))*30)
  s['hide']=False;w=compose.frame(i);s['hide']=True;wo=compose.frame(i)
  img=Image.fromarray(w).resize((480,270),Image.BOX);img.save(f'shot{j}.png')
  print(j,q,figure_vs_background(w,wo),len(np.unique(np.asarray(img).reshape(-1,3),axis=0)))
