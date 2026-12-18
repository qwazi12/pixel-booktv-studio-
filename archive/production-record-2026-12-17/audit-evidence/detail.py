from PIL import Image,ImageDraw
import subprocess as sp,io
from pathlib import Path
files=[Path("dune.mp4")]+sorted(Path("repo/archive/videos").rglob("*.mp4"))
def sheet(n,items,w=336,cols=3):
 h=w*9//16
 o=Image.new('RGB',(cols*w,((len(items)+cols-1)//cols)*(h+18)))
 d=ImageDraw.Draw(o)
 for j,(i,k) in enumerate(items):
  x,y=j%cols*w,j//cols*(h+18)
  im=Image.open(io.BytesIO(sp.check_output(['ffmpeg','-v','error','-ss',str(k/30),'-i',files[i],'-frames:v','1','-vf',f'scale={w}:{h}:flags=area','-c:v','png','-f','image2pipe','-'])))
  o.paste(im,(x,y))
  d.text((x,y+h),f'{i}  {k/30:.3f}',fill='white')
 o.save(n+'.jpg',quality=94)
sheet('compare',[(i,k) for i in range(2,7) for k in (393,578,850)])
sheet('r',[(7,k) for k in (60,82,93,116,175,255,355,430,488,530,579,654)])
sheet('d',[(0,k) for k in (130,650,940,1290,1485,1580,1650,1950,2015,2270,2870,3160,3250,3330,3370)])
