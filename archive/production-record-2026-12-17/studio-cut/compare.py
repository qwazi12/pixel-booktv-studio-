from PIL import Image,ImageDraw,ImageFont
import subprocess as sp,io,sys
from pathlib import Path
files=['../repo/archive/videos/foundation-v3/foundation_pixel_v3_standard.mp4','draft.mp4','build/delivery/delivery.mp4']
rows=[('01   /   ARRIVAL',1.5,2,1.6),('02   /   WALK AND WEIGHT',13.1,13,5.4),('03   /   PORTRAIT',25.4,6,8.8),('04   /   POINT OF VIEW',28.33,65,82.23),('05   /   STORY OBJECT',5.4,87.3,88.4),('06   /   ENDING',30.84,118,118)]
o=Image.new('RGB',(1500,2160),'#10141f');d=ImageDraw.Draw(o)
def text(x,y,msg,sz=20,col='#ebede9'):
 d.text((x,y),msg,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',sz),fill=col)
text(30,20,'PIXEL STUDIO     /     FOUNDATION',22,'#e8c170')
text(30,56,'The Last Delivery    /    Shot comparison',42)
for i,name in enumerate(['Foundation v3 standard','First cut','Rebuilt with the v3 pipeline']):text(30+i*489,125,name,24,'#a4dddb')
for j,(title,*ts) in enumerate(rows):
 y=175+j*329
 text(30,y,title,18,'#e8c170')
 for i,t in enumerate(ts):
  x=30+i*489
  frame=sp.check_output(['ffmpeg','-loglevel','error','-ss',str(t),'-i',files[i],'-frames:v','1','-vf','scale=464:261:flags=area','-f','image2pipe','-c:v','png','-'])
  o.paste(Image.open(io.BytesIO(frame)),(x,y+27));text(x,y+292,f'{int(t//60):02}:{t%60:05.2f}',17)
o.save('Shot comparison.jpg',quality=95)
