from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,io
order=['line','heroes','tuesday','survival','monito','orion','cosmos','noseworm']
titles=['Line','The Heroes of This Story','TUESDAY','Survival of the Sublime','Monito','A day in Orion','Cosmos','Noseworm']
def sheet():
 im=Image.new('RGB',(1512,1090),'#101420');d=ImageDraw.Draw(im)
 def text(x,y,s,sz,c='#f5e9d3'):d.text((x,y),s,font=ImageFont.load_default(size=sz),fill=c)
 text(24,15,'THE LATCH    /    Dawn at the lantern',35)
 text(24,61,'BEAT 05      |      Frame 352   /   11.733 s      |      Native 480 x 270      |      Foundation v3 is an independent lighting reference.',19,'#9ec9cb')
 for i,key in enumerate(order+['foundation']):
  x=24+i%3*492;y=105+i//3*322
  if i<8:
   img=Image.open('out/'+key+'/reveal.png');title=titles[i]
  else:
   path='../archive/videos/foundation-v3/foundation_pixel_v3_standard.mp4'
   img=Image.open(io.BytesIO(subprocess.check_output(['ffmpeg','-v','error','-ss','15','-i',path,'-frames:v','1','-vf','scale=480:270:flags=area','-f','image2pipe','-c:v','png','-'])))
   title='Foundation v3    /    15.000 s'
  im.paste(img,(x,y));text(x,y+279,str(i+1).zfill(2) if i<8 else 'REF',18,'#f2ae63');text(x+51,y+277,title,21)
 im.save('sheets/BEAT-5.png');im.resize((1008,727)).save('out/comparison-small.png')
if __name__=='__main__':sheet()
