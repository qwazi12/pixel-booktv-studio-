from scene import *
if __name__=='__main__':
 for f in Path('styles').glob('*.json'):
  s=json.loads(f.read_text());pal=palette(s)
  sheet=Image.new('RGB',(1440,540))
  for i,n in enumerate([45,108,160,224,353,429]):
   a,_=draw(s,n);sheet.paste(Image.fromarray(pal[a]),(480*(i%3),270*(i//3)))
  sheet.save('out/'+f.stem+'.png')
