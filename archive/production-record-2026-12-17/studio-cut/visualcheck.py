from PIL import Image,ImageDraw
import subprocess as sp, io
o=Image.new('RGB',(1280,4*385))
d=ImageDraw.Draw(o)
for j,(a,b) in enumerate([(2.93,15.53),(13.1,5.4),(25.4,8.8),(28.33,82.23)]):
 for i,(f,t) in enumerate(zip(['../repo/archive/videos/foundation-v3/foundation_pixel_v3_standard.mp4','The Last Delivery.mp4'],[a,b])):
  im=Image.open(io.BytesIO(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=640:360:flags=area','-f','image2pipe','-c:v','png','-'])))
  o.paste(im,(640*i,j*385+25));d.text((640*i+8,j*385+5),('V3 STANDARD' if not i else 'THE LAST DELIVERY')+f'    {int(t//60):02}:{t%60:05.2f}',fill='#e8c170')
o.save('Acting.jpg',quality=97)
