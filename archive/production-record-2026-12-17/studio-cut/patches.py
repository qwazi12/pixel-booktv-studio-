from pathlib import Path
p=Path('episodes/delivery/shots.py')
s=p.read_text().replace("sel=m&(D<beam)","sel=m&(D<beam*(.15 if num==2 else 1))")
s=s.replace('def space(t):','''@lru_cache(None)
def orbit():
 y,x=np.mgrid[0:270,0:480]
 a=(x-369)/145;v=(y-243)/145;z=np.sqrt(np.maximum(0,1-a*a-v*v))
 rng=np.random.default_rng(923)
 lon=np.arctan2(a,z);lat=np.arcsin(np.clip(v,-1,1))
 field=np.sin(12*lon+3*np.sin(9*lat))+np.cos(19*lat+3*lon)+np.sin(32*lat-14*lon)*.6+np.cos(63*lon+76*lat)*.24
 shade=-.71*a-.65*v-.45*z
 ramp=np.clip(((shade+.39)*3.7+rng.random(z.shape)*.65).astype(int),0,5)
 idx=np.where(field>.35,np.array([36,38,39,40,41,42])[ramp],np.array([36,30,0,1,2,3])[ramp])
 city=(field>.56)&(rng.random(z.shape)>.73)
 idx[city]=np.where(rng.random(city.sum())>.4,22,23)
 idx[(z<.16)&(z>0)]=5
 idx[(z<.32)&(z>.16)]=4
 halo=np.sqrt((x-369)**2+(y-243)**2)-145
 idx[(z==0)&(halo<13)]=np.where(halo[(z==0)&(halo<13)]<4,3,1)
 mask=(halo<13)&((halo<3)|(rng.random(z.shape)>(halo-3)/10))
 return Image.fromarray(np.array(P,np.uint8)[idx]),Image.fromarray(mask)
def space(t):''')
s=s.replace(' freighter(int(t*24-24),98+int(sin(t)*3))',''' a,m=orbit();im.paste(a,(0,0),m)
 for j in range(4):
  x=int(193+18*j+t*6);y=int(124-13*j+4*sin(j+t))
  l(x,y,x+5,y-1,5);b(x+3,y-2,1,4,23)
 freighter(int(t*24-24),98+int(sin(t)*3))''')
p.write_text(s)
