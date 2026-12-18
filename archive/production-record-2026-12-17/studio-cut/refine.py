from pathlib import Path
p=Path('episodes/delivery/shots.py')
s=p.read_text().replace("for j in range(19):o(240,118,230-j*10,[36,37,0,1][min(3,j//6)])","for j in range(19):o(240,118,230-j*10,[36,37,0,0][min(3,j//6)])").replace('z=1.55+.16*v;cy=129','z=1.68+.16*v;cy=128;cx=224 if who=="clerk" else 256')
s=s.replace("if kind=='crate':z=1.72+.24*q;cy=179","""if kind=='crate':z=1.72+.24*q;cy=176
    elif kind=='ask':z=1.42+.19*q;cx=216;cy=161
    elif num==28:z=1.36-.16*q;cx=265;cy=149""")
s=s.replace("elif kind in ('space','depart'):space(3+u*1.7)","""elif kind in ('space','depart'):
   space((5 if kind=='depart' else 3)+u*(2.6 if kind=='depart' else 1.7))
   if num==16:
    for j in range(40):
     x=290+(j*41)%163;y=133+(j*21)%111
     if (x-369)**2+(y-243)**2<19000 and j>q*40:b(x,y,4,2,23)
   elif num==29:ui=[(T.tag('TERMINUS','OUTER RIM'),18,15)]""")
s=s.replace("  layers.append((im.convert('RGBA'),1,0,0))","""  if kind in ('pair','ask','walk','arrive','weigh','listen','crate'):
   # Diffuse overhead beam and small suspended particles, behind the actors.
   a=np.asarray(im).copy()
   m=(a[:,:,0]<32)&(a[:,:,2]<72)&(Y<201)&(Y>=28)
   beam=np.clip((55+Y*.43-abs(X-240))/95,0,1)*(.47+.12*np.cos(X*.12+u*.22))
   sel=m&(D<beam)
   a[sel,:3]=P[1]
   im=Image.fromarray(a);d=ImageDraw.Draw(im)
   for j in range(30):
    x=160+j*59%162;y=32+int((j*17+u*6)%137)
    if y<110 or 216<x<263:b(x,y,1,1,3+j%3)
  layers.append((im.convert('RGBA'),1,0,0))""")
s=s.replace('def make(kind,num):',"""Y,X=np.mgrid[:270,:480]
D=np.random.default_rng(22).uniform(0,1,(270,480))
def make(kind,num):""")
s=s.replace("bloom=.5,fade_out", """gain=(.83,.77,.72) if kind in ('ledger','dash','page','draw') else (1,.96,1.04),bloom=.12 if kind in ('ledger','dash','page','draw') else .42,fade_out""")
s=s.replace("for x in range(0,480,42):b(x,104,40,93,0);b(x+3,108,34,86,37)","""for x in range(0,480,42):
  b(x,104,40,93,0);b(x+3,108,34,86,37)
  for k in range(5):b(x+9,114+4*k,21,1,1)
  b(x+7,186,22,2,1);b(x+7,186,4,2,21)""")
s=s.replace("b(0,0,480,270,3);o(350,81,63,4)","b(0,0,480,270,3);o(350,81,63,4)")
p.write_text(s)
