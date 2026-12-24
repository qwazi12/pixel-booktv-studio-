"""Writes the scene files.   python3 make_scenes.py scenes"""
import json,os,sys
R=sys.argv[1]
def dump(d,n,o):
    def f(v,ind):
        s=json.dumps(v,ensure_ascii=False)
        if len(s)+ind<150 or not isinstance(v,(dict,list)): return s
        p=' '*(ind+1)
        if isinstance(v,dict): return '{\n'+',\n'.join(p+json.dumps(k)+': '+f(x,ind+1) for k,x in v.items())+'\n'+' '*ind+'}'
        return '[\n'+',\n'.join(p+f(x,ind+1) for x in v)+'\n'+' '*ind+']'
    open(f'{R}/{d}/{n}.json','w').write(f(o,0)+'\n')
B=lambda *b,**k: dict(box=list(b),**k)
# ---------------- The Last Train
parts=[]
for c in range(3):
    z=c*18.4
    parts+=[B(-1.5,-.35,z,1.5,3.1,z+18,tone=165,name='body'),B(-1.3,3.1,z+.3,1.3,3.35,z+17.7,tone=150,name='roof'),B(-1.1,-.6,z+1.5,1.1,-.35,z+4,tone=90),B(-1.1,-.6,z+14,1.1,-.35,z+16.5,tone=90)]
    parts+=[B(x-.06,-.61,z+a-.42,x+.06,.0,z+a+.42,tone=60,name='wheel') for a in (2.0,3.5,14.5,16.0) for x in (-.73,.73)]
    for j,d in enumerate((5.6,12.4)):
        nm='' if c or j else 'door_'
        parts+=[B(-1.51,.05,z+d-.65,-1.5,2.05,z+d+.65,tone=70,**({'name':'doorway'} if nm else {}))]
        parts+=[B(-1.55,.05,z+d-.65,-1.51,2.05,z+d,tone=215,move=dict(key='train_doors',by=[0,0,-.62]),**({'name':'door_a'} if nm else {})),B(-1.55,.05,z+d,-1.51,2.05,z+d+.65,tone=215,move=dict(key='train_doors',by=[0,0,.62]),**({'name':'door_b'} if nm else {}))]
    for w in (1.2,2.9,7.4,9.3,14.2,16):
        parts.append(B(-1.51,.95,z+w-.6,-1.5,1.95,z+w+.6,tone=95))
parts+=[B(-.45,.05,-.02,.45,2.0,0,tone=140),B(-1.25,1.0,-.02,-.6,1.9,0,tone=95),B(.6,1.0,-.02,1.25,1.9,0,tone=95)]+[B(x-.11,.42,-.05,x+.11,.64,-.02,tone=60,name='tail_lamp') for x in (-1.15,1.15)]
wall=[B(0,0,0,.3,4.2,120,tone=190,name='wall')]
for i in range(20): wall.append(B(.3,1.0,3+i*6,.32,2.7,4.6+i*6,tone=130))
wall.append(B(.3,0,43.4,.33,2.15,44.6,tone=80,name='exit'))
lamps=[dict(id=f'lamp_{i}',kind='lamp',at=[-2.05,0,10+i*12],yaw=0,solid=True,parts=[B(-.06,0,-.06,.06,3.3,.06,tone=90),B(-.2,3.3,-.2,.2,3.55,.2,tone=120,glow='lamps')]) for i in range(9)]
world=dict(name='The Last Train',units='metres',axes='x east, y up, z north; yaw clockwise from north',
 walk=[dict(id='platform',y=0,poly=[[-2.2,-5],[5,-5],[5,115],[-2.2,115]])],
 barred=[dict(id='track',poly=[[5,-60],[8.4,-60],[8.4,400],[5,400]])],
 ground=[dict(id='field',y=-.76,tone=205,poly=[[-60,-60],[300,-60],[300,400],[-60,400]]),dict(id='platform',y=0,tone=228,poly=[[-2.2,-20],[5,-20],[5,115],[-2.2,115]]),dict(id='safety_line',y=.004,tone=175,poly=[[4.2,-20],[4.35,-20],[4.35,115],[4.2,115]]),
         dict(id='puddle',y=.004,tone=195,poly=[[2.9,16.2],[3.9,16.0],[4.1,18.0],[3.6,18.9],[2.8,18.4]])]+[dict(id=f'joint_{i}',y=.003,tone=205,poly=[[-2.2,i*3-3],[5,i*3-3],[5,i*3-2.95],[-2.2,i*3-2.95]]) for i in range(39)],
 sun=dict(azimuth=108,height=7.5),
 objects=[dict(id='platform_edge',kind='structure',at=[5,0,0],yaw=0,solid=False,parts=[B(-.3,-.76,-20,0,-.002,115,tone=150)]),
  dict(id='track',kind='track',at=[6.65,-.76,0],yaw=0,solid=False,anchors=dict(west_rail=dict(at=[-.72,.15,0],normal=[-1,0,0]),far_a=dict(at=[.72,.15,40]),far_b=dict(at=[.72,.15,52]),line=dict(at=[0,.15,46.2],normal=[0,0,1]),view=dict(at=[60,2.6,46.2],normal=[0,0,1])),
   parts=[B(-.77,0,-60,-.69,.15,400,tone=110,name='rail_w'),B(.69,0,-60,.77,.15,400,tone=110,name='rail_e')]+[B(-1.2,-.02,i*2-20,1.2,.03,i*2-19.75,tone=165) for i in range(75)]),
  dict(id='station',kind='building',at=[-2.5,0,-5],yaw=0,solid=True,anchors=dict(exit=dict(at=[.35,1,44],normal=[1,0,0],opening='exit')),parts=wall),
  dict(id='train',kind='train',at=[6.65,0,44],yaw=0,solid=True,front=[0,0,1],anchors=dict(door=dict(at=[-1.55,1.0,5.6],normal=[-1,0,0],opening='doorway'),rear=dict(at=[0,1.5,0],normal=[0,0,-1])),measure=dict(door_height=2.0,door_width=1.3,car_width=3.0),parts=parts),
  dict(id='clock',kind='clock',at=[-2.18,2.32,44.2],yaw=0,solid=False,parts=[B(0,-.44,-.44,.05,.44,.44,tone=60),B(.05,-.39,-.39,.06,.39,.39,tone=225,glow='lamps')]+[B(.06,y-.035,z-.035,.066,y+.035,z+.035,tone=60) for y,z in ((.33,0),(-.33,0),(0,.33),(0,-.33))]+[B(.066,-.04,-.032,.075,.20,.032,tone=30,move=dict(key='clock',spin=[0,0],deg=30)),B(.076,-.05,-.018,.085,.31,.018,tone=30,move=dict(key='clock',spin=[0,0],deg=360))]),
  dict(id='bench',kind='bench',at=[1.62,0,46.2],yaw=90,solid=True,front=[0,0,1],anchors=dict(seat_n=dict(at=[-.5,.45,0],normal=[0,0,1]),seat_s=dict(at=[.5,.45,0],normal=[0,0,1]),centre=dict(at=[0,.45,0],normal=[0,0,1])),measure=dict(seat_height=.45,width=2.4),
   parts=[B(-1.2,.38,-.24,1.2,.45,.23,tone=150,name='seat'),B(-1.2,.55,-.30,1.2,.66,-.25,tone=160,name='back'),B(-1.2,.74,-.33,1.2,.85,-.28,tone=160,name='back'),B(-1.05,0,-.22,-.98,.38,.18,tone=90),B(.98,0,-.22,1.05,.38,.18,tone=90),B(-1.05,.38,-.29,-.98,.85,-.24,tone=90),B(.98,.38,-.29,1.05,.85,-.24,tone=90)]),
  dict(id='trees',kind='backdrop',at=[90,-.76,60],yaw=0,solid=False,parts=[B(0,0,-200+i*14,3,4+(i*37%5),-186+i*14,tone=150) for i in range(32)])]+lamps)
blocking=dict(duration=30,fps=24,
 actors=dict(
  eli=dict(height=1.80,radius=.24,tone=112,enter='moving',bag=True,path=[[0,[3.4,4]],[4.5,[3.4,23.8]],[8.55,[3.4,41.62]],[9,[3.4,43.6]],[9.45,[3.4,45.33]],[9.9,[3.4,46.57]],[10.35,[3.4,47.32]],[10.8,[3.4,47.6]],[14.3,[3.4,47.6]],[15.9,[2.1,46.7]]],
   yaw=[[0,0],[14.0,0],[14.6,-129],[15.75,-129],[16.3,-270]],gait=[[0,10.8,'run',3.05],[14.3,15.9,'walk']],sit=dict(on='bench.seat_n',keys=[[16.2,0],[16.95,1]]),
   gaze=[[0,'train.door'],[9,'train.rear'],[14.6,'bench.centre'],[16.3,'track.view'],[20.2,'stranger'],[22.6,'umbrella.grip'],[24.5,'stranger'],[25.3,'umbrella.grip'],[25.8,'stranger'],[26.5,'track.view']],
   lean=[[10.6,0],[11.3,.16],[12.7,.10],[13.6,.22],[14.2,.10],[16.95,.10],[17,.34],[18.0,.44],[19.0,.36],[20.1,.36],[20.7,.12],[25.2,.10],[26.4,0]],
   nod=[[12.5,0],[13.4,26],[14.1,10],[16.9,14],[17,24],[18.2,34],[19.2,26],[20.1,26],[20.5,0]],breath=dict(rate=1.25,amp=[[10.2,0],[10.8,.022],[13,.016],[16.9,.006],[17,.008],[30,.004]]),smile=[[24.6,0],[25.6,.35],[26.9,1]],
   reach=dict(R=[[9.5,0,[.30,-.05,.45]],[9.95,1,[.36,.05,.46]],[10.8,1,[.36,-.02,.44]],[11.5,0,[.05,-.5,.2]]]),
   shift=dict(L=[[17,[0,0,0]],[17.5,[.12,.05,.02]],[17.9,[.05,.04,.05]],[18.3,[.13,.05,.0]],[18.8,[0,0,0]]],R=[[17,[0,0,0]],[17.5,[-.03,.02,0]],[17.9,[.03,.02,-.03]],[18.3,[-.02,.03,.02]],[18.8,[0,0,0]]])),
  stranger=dict(height=1.64,radius=.23,tone=175,on=[18.92,30],path=[[17,[-.2,43.9]],[19,[2.1,44.35]],[20.5,[2.1,45.7]]],yaw=[[17,79],[18.6,79],[19.2,8],[20.1,8],[20.8,90]],gait=[[17,20.5,'walk']],sit=dict(on='bench.seat_s',keys=[[20.7,0],[21.7,1]]),
   gaze=[[18.92,'bench.centre'],[20.9,'track.view'],[21.9,'eli'],[27.6,'track.view']],smile=[[22,0],[22.6,.6],[26.4,.6],[27,1]])),
 motion=dict(train=dict(dir=[0,0,1],speed=[[0,0],[8.9,0],[17.5,12]])),
 states=dict(train_doors=[[0,1],[7.5,1],[8.6,0]],umbrella_open=[[0,0],[25.4,0],[26.2,1]],sky=[[0,.0],[16.98,.0],[17,.4],[26,.7],[30,1]],light=[[0,.1],[16.98,.1],[17,.5],[26,.75],[30,1]],lamps=[[0,1],[16.98,1],[17,0]],clock=[[0,23.8],[16.98,23.8],[17,29.55]],rain=[[0,1],[16.98,1],[17,.7],[26,.6],[30,.1]],sun=[[0,0],[26.8,0],[30,1]]),
 props=dict(umbrella=dict(length=.86,radius=.66,open='umbrella_open',anchors=dict(grip=0.0,grip_low=.13),
   keys=[dict(t=18.92,frame='stranger',off=[-.27,.92,.16],dir=[0,-1,.12]),dict(t=20.8,frame='stranger',off=[-.27,.92,.16],dir=[0,-1,.12]),dict(t=21.7,frame='stranger',off=[-.24,.92,.46],dir=[0,-1,.12]),dict(t=21.9,frame='stranger',off=[-.24,.92,.46],dir=[0,-1,.12]),dict(t=22.7,frame='stranger',off=[-.32,.95,.46],dir=[.05,-1,.25]),
         dict(t=23.5,frame='stranger',off=[-.46,.98,.44],dir=[.1,-1,.35]),dict(t=24.4,frame='eli',off=[.48,.98,.44],dir=[0,-1,.35]),dict(t=24.95,frame='eli',off=[.48,.94,.40],dir=[0,.1,1]),dict(t=25.4,frame='eli',off=[.48,.90,.28],dir=[0,1,0]),dict(t=30,frame='eli',off=[.48,.90,.28],dir=[0,1,0])])),
 contacts=[dict(id='c1',actor='stranger',hand='L',to='umbrella.grip',t=[18.92,24.3]),dict(id='c2',actor='eli',hand='R',to='umbrella.grip_low',t=[23.7,30])],
 handoffs=[dict(prop='umbrella',giver='stranger',taker='eli',overlap=.25)],
 operates=[dict(actor='eli',state='umbrella_open',contact='c2')],
 acting=dict(
  eli=[[5,'Effort','Runs flat out, eyes on the door'],[10.2,'Refusal','Braking, one arm out to the train'],[13.6,'Loss','Head follows the train, then drops'],[18,'Waiting','Folded forward on the bench, rubbing cold hands'],[21.4,'Notices','Lifts his head to the stranger'],[24,'Accepts','Takes the handle, sits up a little'],[26.8,'Relief','Opens it over both, small smile']],
  stranger=[[19.2,'Arrives','Walks in with the umbrella closed'],[21.5,'Settles','Sits, leaves a space, says nothing'],[23.4,'Offers','Turns, holds the handle out'],[26.8,'Company','Smiles back, hands in lap']]),
 jumps=[dict(t=17,why='Hours pass on the bench: last train at night, then first light. Shown by the station clock, the lamps going out and the lighter sky.',cue=dict(thing='clock',state='clock',change=3))],
 story=[
  dict(id='chase',say='Eli runs the same way the train will leave',at=5,fact='same_way',a='eli',b='train',value=30),
  dict(id='doors_first',say='The doors finish closing before Eli gets there',at=8.6,fact='distance',a='eli',b='train.door',op='>',value=5),
  dict(id='doors_shut',say='Doors are shut before the train moves',at=8.9,fact='state',a='train_doors',op='<',value=.01),
  dict(id='stops_short',say='Eli stops before the point where the doors were',at=11,fact='z_gap',a='eli',b=[5.1,1,49.6],op='>',value=.5),
  dict(id='stopped',say='Eli is standing still',at=11.2,fact='speed',a='eli',op='<',value=.05),
  dict(id='gone',say='The train is well away when Eli turns round',at=14,fact='distance',a='eli',b='train.rear',op='>',value=5),
  dict(id='bench_rails',say='The bench faces the rails',at=16,fact='faces',a='bench',b='track.line',op='<',value=10),
  dict(id='side_by_side',say='They sit next to each other, facing the same way',at=22,fact='same_way',a='eli',b='stranger',value=10),
  dict(id='sheltered_eli',say='The open umbrella covers Eli',at=26.5,fact='covered',a='eli',b='umbrella'),
  dict(id='sheltered_stranger',say='The open umbrella covers the stranger',at=26.5,fact='covered',a='stranger',b='umbrella'),
  dict(id='dawn',say='The sun is up by the end',at=29.5,fact='state',a='sun',op='>',value=.6)])
def S(id,a,b,beat,keys,subj,axis,size,follow=None,re=None,**k):
    c=dict(keys=[dict(t=x[0],eye=x[1],look=x[2],fov=x[3]) for x in keys]); 
    if follow: c['follow']=follow
    d=dict(id=id,t=[a,b],beat=beat,size=size,camera=c,subjects=subj,axis=axis)
    if re: d['reestablish']=re
    d.update(k); return d
sub=lambda id,part=None,frame=.95,seen=.6,**k: dict(id=id,**({'part':part} if part else {}),in_frame=frame,visible=seen,**k)
run=dict(name='chase',kind='heading',of='eli'); two=dict(name='bench pair',kind='line',a='bench.seat_n',b='bench.seat_s')
TELLS=dict(zip(['01','02','03','04','05','06','07','08','09','10','11','12'],['Someone is running for a train that is still in the station','It is wet and he does not slow down','He is giving everything','The doors shut before he gets there','He missed it','It hurts','There is nothing to do but sit','He has been here all night','Somebody else has come, with an umbrella','The umbrella is offered, and taken','He covers them both, and smiles','The rain is ending and it is morning; he is not alone']))
shots=dict(frame=[960,540],shots=[
 S('01',0,2,'Pursuit: he runs after the train',[[0,[1.7,1.75,-4.2],[4.35,1.35,14],30]],[sub('eli'),sub('train',seen=.3)],run,'wide',follow='eli'),
 S('02',2,4,'Shoes hit the puddle',[[2,[1.3,.42,13.2],[3.4,.32,13.1],42]],[sub('eli','feet')],run,'close',follow='eli'),
 S('03',4,7,'Side view of the run, the train ahead of him',[[4,[-1.0,1.45,17.7],[2.44,1.05,22.6],34]],[sub('eli'),sub('train',frame=.6,seen=.4)],run,'full',follow='eli'),
 S('04',7,9,'The doors close',[[7,[1.9,1.5,45.6],[5.1,1.1,49.5],40]],[sub('train','doorway',seen=0),sub('train','door_a'),sub('train','door_b')],run,'medium'),
 S('05',9,12,'The train leaves, he brakes',[[9,[1.9,1.65,39.4],[4.3,1.1,49.5],44]],[sub('eli'),sub('train',frame=.3,seen=.25)],run,'wide'),
 S('06',12,14,'He takes it in',[[12,[3.3,1.60,50.3],[3.42,1.54,47.6],18]],[sub('eli','head')],run,'close'),
 S('07',14,17,'He turns, walks to the bench and sits',[[14,[4.75,1.55,50.4],[2.6,.85,46.9],46]],[sub('eli'),sub('bench',seen=.5)],dict(name='to the bench',kind='line',a='eli',b='bench.centre'),'full',re='New action: his path to the bench, shown whole in one wide shot'),
 S('08',17,19,'Hours later: wet hands, still waiting',[[17,[3.45,1.05,47.05],[1.75,1.0,46.35],42]],[sub('eli','hands',seen=.4,min_size=.06),sub('eli','head'),sub('clock',seen=.7)],two,'close',re='Hours later: new action line along the bench'),
 S('09',19,22,'A stranger sits down',[[19,[4.9,1.45,45.3],[1.9,.90,45.75],46]],[sub('eli',seen=.5),sub('stranger',seen=.5)],two,'full'),
 S('10',22,25,'Offer, grip, release',[[22,[4.3,1.25,46.0],[1.8,1.08,46.2],42],[22.5,[4.3,1.25,46.0],[1.8,1.08,46.2],42],[23.4,[4.0,1.25,46.0],[2.0,1.02,46.2],25],[25,[4.0,1.25,46.0],[2.0,1.02,46.2],25]],[sub('umbrella',frame=.4,seen=.4),sub('eli','hands',frame=.5,seen=.3,min_size=.1),sub('stranger','hands',frame=.5,seen=.3,min_size=.1)],two,'medium'),
 S('11',25,27,'He opens it and smiles',[[25,[3.9,1.4,47.7],[1.75,1.30,46.3],42],[26,[3.9,1.4,47.7],[1.75,1.30,46.3],42],[26.8,[3.75,1.4,47.5],[1.75,1.28,46.3],36]],[sub('eli','head'),sub('umbrella',frame=.9,seen=.4)],two,'medium'),
 S('12',27,30,'Dawn over the rails',[[27,[-1.8,2.15,46.2],[1.7,1.62,46.2],42],[30,[-2.0,2.15,46.2],[1.7,1.62,46.2],42]],[sub('eli','head'),sub('stranger','head'),sub('umbrella',seen=.6),sub('track','rail_e',frame=.02,seen=.4)],two,'wide',re='Reverse view from behind the bench, wide enough to show both people, bench and rails',level=[['track.far_a','track.far_b']],sky='sun')])
for s in shots['shots']: s['tells']=TELLS[s['id']]
for n,o in (('world',world),('blocking',blocking),('shots',shots)): dump('last_train',n,o)
# ---------------- The Shop Door: a different place, action and prop-free contact, same checker
world=dict(name='The Shop Door',units='metres',axes='x east, y up, z north; yaw clockwise from north',
 walk=[dict(id='pavement',y=0,poly=[[-14,0],[14,0],[14,3.6],[-14,3.6]])],barred=[dict(id='road',poly=[[-14,-7],[14,-7],[14,0],[-14,0]])],
 ground=[dict(id='road',y=-.14,tone=170,poly=[[-30,-20],[30,-20],[30,0],[-30,0]]),dict(id='pavement',y=0,tone=228,poly=[[-30,0],[30,0],[30,3.6],[-30,3.6]])],
 objects=[dict(id='kerb',kind='structure',at=[0,0,0],yaw=0,solid=False,parts=[B(-30,-.14,0,30,-.002,.15,tone=150)]),
  dict(id='row',kind='building',at=[0,0,3.6],yaw=0,solid=True,parts=[B(-30,0,.05,1.0,4.5,.4,tone=195,name='wall'),B(1.9,0,.05,30,4.5,.4,tone=195,name='wall'),B(1.0,2.1,.05,1.9,4.5,.4,tone=195,name='wall'),B(-2.6,.8,0,.4,2.3,.05,tone=120),B(3,.8,0,6,2.3,.05,tone=120),B(.8,0,.41,2.1,2.3,.45,tone=70)]),
  dict(id='shop_door',kind='door',at=[1.45,0,3.62],yaw=180,solid=False,front=[0,0,1],measure=dict(door_height=2.08,door_width=.88,handle_height=1.02),anchors=dict(handle=dict(at=[.34,1.02,.08],normal=[0,0,1],part='leaf')),
   parts=[B(-.44,0,-.03,.44,2.08,.02,tone=165,name='leaf',move=dict(key='shop_door',hinge=[-.44,0],deg=-52)),B(.31,.92,.02,.37,1.12,.08,tone=50,name='leaf_handle',move=dict(key='shop_door',hinge=[-.44,0],deg=-52))]),
  dict(id='post',kind='lamp',at=[-4,0,.5],yaw=0,solid=True,parts=[B(-.06,0,-.06,.06,3.4,.06,tone=90)])])
blocking=dict(duration=7,fps=24,actors=dict(runner=dict(height=1.70,radius=.22,tone=120,enter='moving',path=[[0,[-9.5,1.9]],[2.2,[-1.6,1.9]],[3.1,[.3,2.25]],[3.9,[.88,3.06]]],yaw=[[0,90],[2.4,90],[3.2,60],[3.9,0]],gait=[[0,3.9,'run']],gaze=[[0,'shop_door.handle']])),
 motion={},states=dict(shop_door=[[0,0],[5.0,0],[6.4,1]]),props={},contacts=[dict(id='h',actor='runner',hand='R',to='shop_door.handle',t=[4.6,7])],handoffs=[],operates=[dict(actor='runner',state='shop_door',contact='h')],jumps=[],
 story=[dict(id='reaches',say='The runner is at the door before pulling it',at=4.6,fact='distance',a='runner',b='shop_door.handle',op='<',value=1.2),dict(id='faces',say='The runner faces the door',at=4.6,fact='faces',a='runner',b='shop_door.handle',op='<',value=45)])
road=dict(name='pavement run',kind='heading',of='runner')
shots=dict(frame=[960,540],shots=[S('A',0,3,'Running along the shops',[[0,[-7.5,1.5,-4.6],[-7.5,1.0,2],36],[3,[1.2,1.5,-4.6],[1.0,1.0,2],36]],[sub('runner')],road,'full',virtual='Camera stands in the road, clear of the runner'),
 S('B',3,7,'Reaches for the handle and opens the door',[[3,[-1.3,1.5,.1],[1.3,1.0,3.2],48]],[sub('runner',seen=.5),sub('shop_door',seen=.2)],dict(name='to the door',kind='line',a='runner',b='shop_door.handle'),'full',re='Runner turns to the door: new line from runner to handle')])
for n,o in (('world',world),('blocking',blocking),('shots',shots)): dump('shop_door',n,o)
