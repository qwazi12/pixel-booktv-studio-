exec(open('detail.py').read().split("sheet('compare'")[0])
from PIL import ImageFont
font=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',s)
o=Image.new('RGB',(1500,2100),'#111820')
d=ImageDraw.Draw(o)
def label(x,y,s,size=23,color='#f4f2e8'):d.text((x,y),s,fill=color,font=font(size))
label(32,24,'PIXEL STUDIO    /    Render audit                                      17 DEC 2026',28,'#ffc56a')
label(32,75,'What changes when the labels disappear?',51)
label(32,147,'Each row uses decoded frames at the printed times. Dune is the 540p review copy. All other frames are from originals.',23)
rows=[
('01    Foundation   /   Let the legs separate from the costume',[(3,393,'v3   •   low separation'),(4,393,'Contrast fix   •   brighter robe'),(6,393,'Standard   •   clear stride')]),
('02    Foundation   /   Carry the light and the gesture into shared shots',[(3,578,'v3   •   violet carpet'),(6,578,'Standard   •   red carpet'),(6,850,'Standard   •   arm clears torso')]),
('03    Dune   /   Keep both parents visible on both sides of the comparison',[(0,1485,'The caption names a son'),(0,1580,'The landscape takes over'),(0,1650,'Both parents disappear at right')]),
('04    Reacher   /   Keep the original team in place when one ally joins',[(7,355,'Three investigators'),(7,430,'Two figures per panel'),(7,488,'The label supplies the change')]),
('05    Framing   /   Compare the eye line and the space above the actors',[(7,255,'Reacher   •   low profile'),(0,3250,'Dune   •   side view'),(6,762,'Standard   •   front portrait')])]
for r,(title,items) in enumerate(rows):
 y=210+r*375
 label(32,y,title,29,'#ffc56a')
 for j,(i,k,msg) in enumerate(items):
  x=32+483*j
  im=Image.open(io.BytesIO(sp.check_output(['ffmpeg','-v','error','-ss',str(k/30),'-i',files[i],'-frames:v','1','-vf','scale=464:261:flags=area','-c:v','png','-f','image2pipe','-'])))
  o.paste(im,(x,y+48))
  label(x,y+321,f'{k//1800:02}:{(k/30)%60:06.3f}    {msg}',20)
o.save('Pixel-Studio-Frame-Comparisons.jpg',quality=94)
o.thumbnail((600,840))
o.save('thumb.jpg')
