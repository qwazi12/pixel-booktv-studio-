import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
canvas=Image.new('RGB',(1500,980),'#101722')
draw=ImageDraw.Draw(canvas)
def label(x,y,txt,size=22,color='#f3f1df'):
 draw.text((x,y),txt,font=ImageFont.load_default(size=size),fill=color)
label(24,16,'PIXEL STUDIO     /     Scale, action and light',31)
label(24,62,'Read across each film. The reference row is an independent sample, with no shot matching implied.',18,'#94c5c9')
for row,(name,f,times) in enumerate([('Foundation v3   /   fixed reference',sys.argv[1],[3,15,25]),('Last Light   /   coastal signal','proof/harbor/harbor.mp4',[2,14,30]),('First Bloom   /   greenhouse','proof/garden/garden.mp4',[2,14,22])]):
 y=101+row*290
 for j,t in enumerate(times):
  x=24+j*488
  label(x,y,(name if j==0 else '')+f'    {t:02d}.00 s',17,'#ffcd87')
  data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=448:252:flags=area','-c:v','png','-f','image2pipe','-'])
  canvas.paste(Image.open(BytesIO(data)),(x,y+24))
canvas.save('Comparison.png')
