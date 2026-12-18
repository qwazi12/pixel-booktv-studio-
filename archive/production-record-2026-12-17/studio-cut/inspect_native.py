from pbs.episode import Episode
from pbs.library import scene
from pbs.engine import palette
from PIL import Image,ImageDraw
import numpy as np,json
ep=Episode('episodes/delivery');ep.apply_cast()
out=Image.new('RGB',(1280,9*200))
for i,(a,b,fn,args,mood) in enumerate(ep.shot_table()):
 scene.state['mood']=mood
 s=fn((b-a)/2,*args)
 img=Image.new('RGBA',(480,270))
 for lay in s['layers']:img.alpha_composite(lay[0])
 x,y,z=s['cam'];v=img.resize((320,180),Image.Resampling.BOX,box=(x-240/z,y-135/z,x+240/z,y+135/z))
 out.paste(v,(i%4*320,i//4*200));ImageDraw.Draw(out).text((i%4*320,i//4*200+181),f'{i+1}    {a:.2f}',fill='white')
out.save('native.jpg',quality=92)
